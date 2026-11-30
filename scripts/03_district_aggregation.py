"""03 - Aggregate NEX-GDDP-CMIP6 grids (tasmax, tasmin, tas, pr) to the 160 districts.

Weights: exact polygon-cell overlap area x cos(latitude), row-normalised (the Paper 9 implementation of the Paper 3
area-weighted masks), on the NEX 0.25 deg grid; NaN cells excluded with renormalisation; districts whose own cells are
all missing take weights from polygons buffered by 1.5 cells.
Outputs per run: daily tasmax/tasmin (deg C) parquet; monthly tas and monthly pr (for the confirmation check).
Daily precipitation itself is taken from the ready-made Paper 3 NEX district series (regionmask fractional weights,
NEX_PR_MAX masking); this script confirms that both aggregations agree (results/check_pr_aggregation.csv).
"""
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

from p10common import PROC, RAW, RES, Run, models, CFG

OUT = PROC / "nex_district_temp"
SCENS = ["historical"] + CFG["scenarios"]
LAT = np.round(np.arange(23.125, 37.876, 0.25), 3)
LON = np.round(np.arange(60.125, 78.876, 0.25), 3)


def build_weights(buffer=0.0):
    import geopandas as gpd
    from shapely.geometry import box
    from p10common import districts
    g = districts()
    PCs = g.adm2_pcode.tolist()
    LA, LO = np.meshgrid(LAT, LON, indexing="ij")
    cells = gpd.GeoDataFrame({"cell": np.arange(LA.size), "lat": LA.ravel()},
                             geometry=[box(x - 0.125, y - 0.125, x + 0.125, y + 0.125) for y, x in zip(LA.ravel(), LO.ravel())],
                             crs="EPSG:4326")
    polys = g[["adm2_pcode", "geometry"]].copy()
    if buffer:
        polys["geometry"] = polys.geometry.buffer(buffer)
    ov = gpd.overlay(cells, polys, how="intersection", keep_geom_type=True)
    ov["w"] = ov.geometry.area * np.cos(np.deg2rad(ov.lat))
    rows = ov.adm2_pcode.map({p: i for i, p in enumerate(PCs)}).values
    W = sp.csr_matrix((ov.w.values, (rows, ov.cell.values)), shape=(len(PCs), LA.size))
    return (sp.diags(1 / np.asarray(W.sum(1)).ravel()) @ W).tocsr(), PCs


def agg(W, Wb, arr):
    a = arr.reshape(arr.shape[0], -1).astype("float64")
    m = np.isfinite(a)
    num = np.where(m, a, 0) @ W.T
    den = m.astype("float64") @ W.T
    out = np.where(den > 0.5, num / np.where(den > 0, den, 1), np.nan)
    weak = (den <= 0.5).all(axis=0)
    if weak.any():
        nb = np.where(m, a, 0) @ Wb.T; db = m.astype("float64") @ Wb.T
        out[:, weak] = (nb / np.where(db > 0, db, np.nan))[:, weak]
    return out


def one_run(model, scen, wfile, PCs):
    import h5py  # noqa: F401  (h5netcdf backend)
    import xarray as xr
    z = np.load(wfile, allow_pickle=True)
    W = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=tuple(z["shape"]))
    Wb = sp.csr_matrix((z["bdata"], z["bindices"], z["bindptr"]), shape=tuple(z["bshape"]))
    files = sorted((RAW / "nex_grids" / model / scen).glob("*.nc"))
    parts = {v: [] for v in ("tasmax", "tasmin", "tas", "pr")}
    with xr.open_dataset(files[0], engine="h5netcdf") as d0:
        has_tx = "tasmax" in d0 and "tasmin" in d0
    if not has_tx:                 # NEX-GDDP provides only pr + tas for this model -> tas +/- DTR/2 (observed DTR)
        parts = {v: [] for v in ("tas", "pr")}
    idx = []
    for f in files:
        ds = xr.open_dataset(f, engine="h5netcdf")
        assert np.allclose(ds.lat.values, LAT) and np.allclose(ds.lon.values, LON), f"grid mismatch {f}"
        t = pd.DatetimeIndex(ds.time.values)
        for v in parts:
            x = ds[v].values.astype("float64")
            x = x - 273.15 if v != "pr" else x * 86400.0
            if v == "pr":
                x[x > 2000] = np.nan
            parts[v].append(agg(W, Wb, x))
        idx.append(t)
        ds.close()
    t = idx[0].append(idx[1:])
    o = {}
    for v in parts:
        o[v] = pd.DataFrame(np.concatenate(parts[v]).astype("float32"), index=t, columns=PCs)
    if not has_tx:
        dtr = pd.read_parquet(PROC / "obs_dtr_doy_clim.parquet")          # (365 doy, district), deg C
        d = np.clip(t.dayofyear.values - 1, 0, 364)
        half = 0.5 * dtr.values[d].astype("float32")
        o["tasmax"] = o["tas"] + half
        o["tasmin"] = o["tas"] - half
    for v in ("tasmax", "tasmin"):
        p = OUT / v / f"{model}_{scen}.parquet"
        o[v].to_parquet(p)
    o["tas"].resample("MS").mean().to_parquet(OUT / "tas_monthly" / f"{model}_{scen}.parquet")
    o["pr"].resample("MS").sum(min_count=20).to_parquet(OUT / "pr_monthly_check" / f"{model}_{scen}.parquet")
    return model, scen, len(files), len(t), has_tx


if __name__ == "__main__":
    with Run("03_district_aggregation") as R:
        for v in ("tasmax", "tasmin", "tas_monthly", "pr_monthly_check"):
            (OUT / v).mkdir(parents=True, exist_ok=True)
        wfile = PROC / "weights_nex_0p25.npz"
        if not wfile.exists():
            W, PCs = build_weights(); Wb, _ = build_weights(buffer=0.375)
            np.savez(wfile, data=W.data, indices=W.indices, indptr=W.indptr, shape=W.shape,
                     bdata=Wb.data, bindices=Wb.indices, bindptr=Wb.indptr, bshape=Wb.shape, pcodes=np.array(PCs))
        PCs = list(np.load(wfile, allow_pickle=True)["pcodes"])
        R.out(wfile)
        fdtr = PROC / "obs_dtr_doy_clim.parquet"
        if not fdtr.exists():
            E5 = pd.read_parquet(RAW / "paper9_processed" / "era5land_district_daily.parquet")
            R.inp(RAW / "paper9_processed" / "era5land_district_daily.parquet")
            dtr = (E5["tmax"][PCs] - E5["tmin"][PCs]).loc["1985":"2014"]
            dd = np.clip(dtr.index.dayofyear.values - 1, 0, 364)
            c = dtr.groupby(dd).mean()
            c = pd.concat([c.iloc[-15:], c, c.iloc[:15]]).rolling(31, center=True).mean().iloc[15:-15]
            c.index = range(365); c.to_parquet(fdtr)
        R.out(fdtr)
        R.inp(RAW / "boundaries" / "pak_admin2.shp")
        R.inputs[str(RAW / "nex_grids")] = "dir, yearly NetCDF per model/scenario (tasmax, tasmin, tas, pr)"
        todo = []
        for m in models():
            for s in SCENS:
                d = RAW / "nex_grids" / m / s
                if not d.exists() or not (RAW / "nex_district" / f"{m}_{s}.parquet").exists():
                    continue
                outs = [OUT / v / f"{m}_{s}.parquet" for v in ("tasmax", "tasmin", "tas_monthly", "pr_monthly_check")]
                if R.up_to_date(outs, [d]):
                    continue
                todo.append((m, s))
        print(f"{len(todo)} runs to aggregate")
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            futs = [ex.submit(one_run, m, s, wfile, PCs) for m, s in todo]
            for i, fu in enumerate(as_completed(futs), 1):
                m, s, nf, nt, htx = fu.result()
                print(f"  [{i}/{len(todo)}] {m} {s}: {nf} files, {nt} days", flush=True)
                if not htx:
                    R.fallback(f"{m} {s}: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); "
                               "Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR "
                               "climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).")
        R.out(OUT)

        # -------- confirmation against the ready-made Paper 3 NEX district pr series
        rows = []
        for m in models():
            for s in SCENS:
                f = OUT / "pr_monthly_check" / f"{m}_{s}.parquet"
                if not f.exists():
                    continue
                mine = pd.read_parquet(f)
                p3 = pd.read_parquet(RAW / "nex_district" / f"{m}_{s}.parquet")[PCs].resample("MS").sum(min_count=20)
                j = mine.index.intersection(p3.index)
                a, b = mine.loc[j].values.ravel(), p3.loc[j].values.ravel()
                ok = np.isfinite(a) & np.isfinite(b)
                rows.append(dict(model=m, scenario=s, months=len(j), r=np.corrcoef(a[ok], b[ok])[0, 1],
                                 rel_bias_pct=100 * (a[ok].sum() / b[ok].sum() - 1),
                                 district_r_min=min(np.corrcoef(mine.loc[j, c].fillna(0), p3.loc[j, c].fillna(0))[0, 1] for c in PCs)))
        chk = pd.DataFrame(rows)
        chk.to_csv(R.out(RES / "check_pr_aggregation.csv"), index=False)
        R.note(f"pr confirmation vs Paper 3 NEX district series ({len(chk)} runs): pooled r median {chk.r.median():.4f}, "
               f"min {chk.r.min():.4f}; total bias median {chk.rel_bias_pct.median():+.2f}% "
               f"(range {chk.rel_bias_pct.min():+.2f} to {chk.rel_bias_pct.max():+.2f}%); worst single-district r {chk.district_r_min.min():.3f}")
        R.note("Daily precipitation used downstream = Paper 3 ready-made NEX district series (as designed); "
               "tasmax/tasmin from this aggregation.")
        R.inp(RAW / "nex_district")
