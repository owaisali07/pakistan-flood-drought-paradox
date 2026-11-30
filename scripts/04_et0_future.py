"""04 - Hargreaves reference evapotranspiration per district, historical + SSP2-4.5 + SSP5-8.5, 1950-2100.

ET0 = 0.0023 * 0.408 * Ra * (Tmean + 17.8) * sqrt(Tmax - Tmin), Tmean = (Tmax + Tmin)/2, Ra (FAO-56 eq. 21) at the
district representative-point latitude. National method throughout (hard rule 3): Penman-Monteith needs NEX
hurs/rsds/sfcWind, which are download-only; p10common.penman_monteith_stub is the (unrun) hook.
Raw (not yet bias-corrected) model ET0 is written here; 06 recomputes ET0 from bias-corrected Tmax/Tmin.
The observed reference ET0 is recomputed in the same way from Paper 9's ERA5-Land district Tmax/Tmin so that model
and reference ET0 are computed identically (and compared with Paper 9's grid-based Hargreaves and PM ET0).
"""
import numpy as np
import pandas as pd

from p10common import CFG, PROC, RAW, RES, Run, dtable, hargreaves, load_obs_e5, models, nex_temp_raw, update_key_numbers

OUT = PROC / "et0_raw"
OUT.mkdir(exist_ok=True)

with Run("04_et0_future") as R:
    D = dtable(); lat = D.lat.values; PCs = D.index.tolist()
    R.inp(PROC / "districts.csv")
    # -------- observed reference
    fo = PROC / "obs_daily.parquet"
    src = RAW / "paper9_processed" / "era5land_district_daily.parquet"
    R.inp(src)
    if not R.up_to_date([fo], [src]):
        E5 = load_obs_e5()
        tmax, tmin = E5["tmax"][PCs], E5["tmin"][PCs]
        et0 = hargreaves(tmax, tmin, lat)
        obs = pd.concat({"tmax": tmax, "tmin": tmin, "et0_hg": et0, "et0_hg_p9grid": E5["et0_hg"][PCs],
                         "et0_pm_p9": E5["et0_pm"][PCs]}, axis=1).astype("float32")
        obs.to_parquet(fo)
    obs = pd.read_parquet(fo)
    R.out(fo)
    b = obs.loc["1985":"2014"]
    ann = lambda v: b[v].resample("YE").sum().mean()
    hg, hgg, pm = ann("et0_hg"), ann("et0_hg_p9grid"), ann("et0_pm_p9")
    R.note(f"Observed annual ET0 1985-2014 (district median): Hargreaves at district scale {hg.median():.0f} mm, "
           f"Paper 9 grid Hargreaves {hgg.median():.0f} mm, Paper 9 Penman-Monteith {pm.median():.0f} mm; "
           f"HG/PM ratio median {(hg/pm).median():.2f}")
    update_key_numbers({"ET0_HG_obs_median_mm": float(hg.median()), "ET0_PM_obs_median_mm": float(pm.median()),
                        "ET0_HG_over_PM_median": float((hg / pm).median())})

    # -------- model ET0 (raw temperatures)
    n = 0
    for m in models():
        for s in ["historical"] + CFG["scenarios"]:
            ft = [PROC / "nex_district_temp" / v / f"{m}_{s}.parquet" for v in ("tasmax", "tasmin")]
            if not ft[0].exists():
                continue
            fout = OUT / f"{m}_{s}.parquet"
            if R.up_to_date([fout], ft):
                continue
            tx, tn = nex_temp_raw("tasmax", m, s), nex_temp_raw("tasmin", m, s)
            hargreaves(tx, tn, lat).astype("float32").to_parquet(fout)
            n += 1
    R.inputs[str(PROC / "nex_district_temp")] = "dir (03 outputs)"
    R.out(OUT)
    R.note(f"{n} model ET0 files written (others up to date)")
    R.note("Penman-Monteith: not run (NEX hurs/rsds/sfcWind not local). Hargreaves is the national method.")
