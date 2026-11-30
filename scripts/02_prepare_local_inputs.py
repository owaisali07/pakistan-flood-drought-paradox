"""02 - Prepare and validate all local inputs (replaces the old 02_download_... : NOTHING is downloaded).

1. District table (160 OCHA districts).
2. Validates the NEX ensemble (33 GCMs after exclusions; per-run pr series and yearly grid files).
3. District available water capacity (AWC -> bucket S_max prior): Saxton & Rawls (2006) pedotransfer applied to SoilGrids
   clay/sand 0-30 cm (1 km, national, downloaded earlier by Paper 9 and present locally).
4. District cropland fraction (ESA WorldCover 2021 class 40, national tiles present in Paper 9; district values from the
   Paper 9 flood-map table).
5. SSP2/SSP5 1-km population (Wang et al. 2022) -> district totals for 2020, 2030, 2050, 2080, scaled to the
   WorldPop-2020 district totals of Paper 3 (same convention as Paper 9).
6. District vulnerability indicators (Paper 8 table built from Census 2023, PSLM 2019-20, MPI 2016, Meta RWI and the
   Agricultural Census): coverage report.
"""
import numpy as np
import pandas as pd
import rasterio
from rasterio import features
from rasterio.transform import Affine
from rasterio.windows import from_bounds

from p10common import CFG, PROC, RAW, RES, Run, districts, gwl_table, models, runs

with Run("02_prepare_local_inputs") as R:
    g = districts()
    PCs = g.adm2_pcode.tolist()
    R.inp(RAW / "boundaries" / "pak_admin2.shp")
    dt = pd.DataFrame({"pcode": g.adm2_pcode, "district": g.adm2_name, "province": g.adm1_name, "area_km2": g.area_sqkm,
                       "lat": g.lat, "lon": g.lon}).set_index("pcode")

    # ---------------------------------------------------------------- 2. ensemble validation
    M = models()
    allm = sorted({f.name.rsplit("_", 1)[0] for f in (RAW / "nex_district").glob("*_historical.parquet")})
    R.note(f"NEX district series: {len(allm)} models; excluded {CFG['gcms_exclude']} -> {len(M)} GCMs")
    assert len(M) == 33, f"expected 33 GCMs, found {len(M)}: {M}"
    RU = runs()
    miss = [(m, s) for m in M for s in CFG["scenarios"] if (m, s) not in RU]
    for m, s in miss:
        R.skip(f"{m} {s}: no NEX run available locally (not produced by NEX-GDDP-CMIP6) - run omitted")
    gw = gwl_table()
    ens = []
    for m in M:
        row = dict(model=m)
        for s in ["historical"] + CFG["scenarios"]:
            nfile = len(list((RAW / "nex_grids" / m / s).glob("*.nc"))) if (RAW / "nex_grids" / m / s).exists() else 0
            row[f"grid_years_{s}"] = nfile
            row[f"pr_series_{s}"] = (RAW / "nex_district" / f"{m}_{s}.parquet").exists()
            if s != "historical":
                gg = gw[(gw.model == m) & (gw.exp == s)]
                for wl in CFG["gwls"]:
                    x = gg[gg.warming_level == wl]
                    row[f"gwl{wl}_{s}"] = int(x.start_year.iloc[0]) if len(x) and x.end_year.iloc[0] <= 2100 else np.nan
        ens.append(row)
    ENS = pd.DataFrame(ens)
    for s, ny in (("historical", 65), ("ssp245", 86), ("ssp585", 86)):
        bad = ENS[(ENS[f"pr_series_{s}"]) & (ENS[f"grid_years_{s}"] < ny)]
        for r in bad.itertuples():
            R.skip(f"{r.model} {s}: only {getattr(r, f'grid_years_{s}')} of {ny} yearly grid files - temperature incomplete")
    ENS.to_csv(R.out(RES / "ensemble_inventory.csv"), index=False)
    R.inp(RAW / "nex_district"); R.inp(RAW / "gwl" / "cmip6_warming_levels_one_ens_1850_1900.csv")
    for s in CFG["scenarios_skipped"]:
        R.skip(f"scenario {s}: {CFG['scenarios_skipped'][s]} - omitted; SSP2-4.5 and SSP5-8.5 retained")

    # ---------------------------------------------------------------- 3. soils -> AWC
    f = R.inp(RAW / "paper9_raw" / "soilgrids" / "soilgrids_clay_sand_0_30cm_PAK_1km.tif")
    with rasterio.open(f) as r:
        a = r.read().astype("float64"); tr = r.transform
    ids = features.rasterize([(geom, i + 1) for i, geom in enumerate(g.geometry)], out_shape=a.shape[1:], transform=tr, fill=0)
    clay, sand = a[0] / 1000.0, a[1] / 1000.0                     # g/kg -> fraction
    ok = (ids > 0) & (a[0] > 0) & (a[1] > 0)
    OM = 1.0                                                     # % organic matter (arid/semi-arid default; SoilGrids SOC not local)
    S, C = sand, clay
    t1500t = -0.024 * S + 0.487 * C + 0.006 * OM + 0.005 * S * OM - 0.013 * C * OM + 0.068 * S * C + 0.031
    t1500 = t1500t + (0.14 * t1500t - 0.02)
    t33t = -0.251 * S + 0.195 * C + 0.011 * OM + 0.006 * S * OM - 0.027 * C * OM + 0.452 * S * C + 0.299
    t33 = t33t + (1.283 * t33t ** 2 - 0.374 * t33t - 0.015)
    awc = np.clip(t33 - t1500, 0.02, 0.30)                       # m3/m3
    nb = len(PCs) + 1
    cnt = np.bincount(ids[ok], minlength=nb)[1:]
    tot = np.bincount(ids[ids > 0], minlength=nb)[1:]
    soil = pd.DataFrame({"clay": np.bincount(ids[ok], clay[ok], nb)[1:] / np.maximum(cnt, 1),
                         "sand": np.bincount(ids[ok], sand[ok], nb)[1:] / np.maximum(cnt, 1),
                         "awc_m3m3": np.bincount(ids[ok], awc[ok], nb)[1:] / np.maximum(cnt, 1),
                         "soil_coverage": cnt / np.maximum(tot, 1)}, index=PCs)
    low = soil.soil_coverage < 0.2
    for c in ("clay", "sand", "awc_m3m3"):
        soil.loc[low, c] = np.nan
    soil["soil_filled"] = soil.awc_m3m3.isna()
    if soil.soil_filled.any():
        # fallback: provincial median texture/AWC for districts with <20% valid SoilGrids pixels (glacier/rock)
        prov = dt.province.reindex(PCs)
        for c in ("clay", "sand", "awc_m3m3"):
            soil[c] = soil[c].fillna(soil[c].groupby(prov).transform("median")).fillna(soil[c].median())
        R.fallback(f"SoilGrids: {int(soil.soil_filled.sum())} districts with <20% valid soil pixels (glacier/rock) take the "
                   f"provincial median AWC: {', '.join(dt.district.reindex(soil.index[soil.soil_filled]))}")
    soil["smax_prior_mm"] = soil.awc_m3m3 * CFG["bucket"]["root_depth_mm"]
    R.note("Inventory listed SoilGrids as 'south only'; Paper 9 has since produced a NATIONAL 1-km clay/sand layer "
           "(D:\\Papers\\Paper 9\\data\\raw\\soilgrids). Used as-is: the texture-lookup fallback was not needed. "
           "AWC = Saxton & Rawls (2006) theta33 - theta1500 with OM = 1% (SOC not local); S_max is then calibrated (09).")

    # ---------------------------------------------------------------- 4. cropland + flood maps (Paper 9 national layers)
    fm = pd.read_parquet(R.inp(RAW / "paper9_processed" / "district_flood_maps.parquet"))
    nwc = len(list((RAW / "paper9_raw" / "worldcover_cropland").glob("*.tif")))
    R.inp(RAW / "paper9_raw" / "worldcover_cropland")
    R.note(f"Cropland: ESA WorldCover 2021 class 40, {nwc} 1-degree tiles covering 23-38N (national; Paper 9). "
           "The inventory's 23-31N limit and the MODIS-mask fallback no longer apply.")
    R.note("Flood maps: Paper 9 district table holds GFD 2010 and NATIONAL Sentinel-1 2022 and 2025 flood fractions; "
           "used as the flooded-district reference (Paper 7 UNOSAT 2022 not needed).")
    dt = dt.join(soil).join(fm[["cropland_frac", "flood_2010_frac", "flood_2022_frac", "flood_2025_frac", "s1cover_2022",
                                "pop_flooded_2022", "pop_flooded_2025"]])
    dt["cropland_km2"] = dt.cropland_frac * dt.area_km2

    # ---------------------------------------------------------------- 5. SSP population
    wp = pd.read_csv(R.inp(RAW / "population_p3" / "worldpop2020_district.csv")).set_index("adm2_pcode").worldpop2020
    zf = {s: R.inp(RAW / "ssp_population" / f"SSP{s}.zip") for s in (2, 5)}
    R.skip("SSP3 population is local but SSP3-7.0 climate is not; SSP3 exposure not computed")
    bounds = g.total_bounds  # minx, miny, maxx, maxy
    popf = PROC / "ssp_population_district.csv"
    if R.up_to_date([popf], list(zf.values())):
        POP = pd.read_csv(popf, index_col=0)
    else:
        POP = pd.DataFrame(index=PCs)
        ids_pop = None
        for s, z in zf.items():
            for y in (2020, 2030, 2050, 2080):
                folder = f"SPP{s}"
                src = f"/vsizip/{str(z).replace(chr(92), '/')}/{folder}/SSP{s}_{y}.tif"
                tfw = f"/vsizip/{str(z).replace(chr(92), '/')}/{folder}/SSP{s}_{y}.tfw"
                import zipfile
                with zipfile.ZipFile(z) as zz:
                    A, D_, B, E, Cx, Fy = [float(v) for v in zz.read(f"{folder}/SSP{s}_{y}.tfw").decode().split()]
                T = Affine(A, B, Cx - A / 2, D_, E, Fy - E / 2)          # world file gives the centre of the UL pixel
                with rasterio.open(src) as r:
                    win = from_bounds(bounds[0] - 0.1, bounds[1] - 0.1, bounds[2] + 0.1, bounds[3] + 0.1, transform=T)
                    win = win.round_offsets().round_lengths()
                    arr = r.read(1, window=win).astype("float64")
                    wt = rasterio.windows.transform(win, T)
                arr[(arr < 0) | (arr == 255) | ~np.isfinite(arr)] = 0.0
                if ids_pop is None:
                    ids_pop = features.rasterize([(geom, i + 1) for i, geom in enumerate(g.geometry)], out_shape=arr.shape,
                                                 transform=wt, fill=0, dtype="int32")
                POP[f"ssp{s}_{y}"] = np.bincount(ids_pop.ravel(), arr.ravel(), len(PCs) + 1)[1:]
                print(f"  SSP{s} {y}: Pakistan total {POP[f'ssp{s}_{y}'].sum()/1e6:.1f} M")
        POP.to_csv(popf)
    R.out(popf)
    for c in POP.columns:   # growth factors relative to each SSP's 2020 grid, applied to WorldPop 2020 district totals
        s = c.split("_")[0]
        dt[f"pop_{c}"] = wp.reindex(PCs).values * (POP[c] / POP[f"{s}_2020"].replace(0, np.nan)).fillna(1.0).values
    dt["pop2020_worldpop"] = wp.reindex(PCs).values
    R.note("SSP population: district growth factors from the Wang et al. (2022) 1-km grids (world-file georeferencing "
           "applied), multiplied by WorldPop-2020 district totals (Paper 3) - same convention as Paper 9.")

    # ---------------------------------------------------------------- 6. vulnerability indicators
    si = pd.read_csv(R.inp(RAW / "paper8_tables" / "district_socioeconomic_indicators.csv")).set_index("adm2_pcode")
    have = dt.index.isin(si.index)
    R.fallback(f"Vulnerability indicators (Paper 8, from Census 2023/PSLM/MPI/RWI/AgCensus) cover {have.sum()} of 160 "
               f"districts; missing: {dt.province[~have].value_counts().to_dict()}. Missing districts are imputed in 12 "
               "(provincial pattern not available -> national median of each indicator) and flagged V_imputed.")
    R.note("Tube-well irrigation share is not tabulated in the local Agricultural Census extracts; rainfed_share "
           "(complement of irrigated cultivated area) is used as the irrigation-dependence indicator.")

    dt.to_csv(R.out(PROC / "districts.csv"))
    cov = pd.DataFrame([
        dict(input="NEX pr district series (33 GCMs)", status="OK", detail=f"{len(RU)} runs"),
        dict(input="NEX tasmax/tasmin/tas grids", status="OK" if (ENS.filter(like="grid_years").min().min() > 0) else "PARTIAL",
             detail=f"min yearly files per run {int(ENS.filter(like='grid_years').replace(0, np.nan).min().min())}"),
        dict(input="NEX hurs/rsds/sfcWind (PM ET0)", status="NOT LOCAL -> Hargreaves", detail="inventory B2 download-only"),
        dict(input="CHIRPS district daily", status="OK", detail="1981-2025"),
        dict(input="ERA5-Land district Tmax/Tmin/HG-ET0/SM/runoff (Paper 9)", status="OK", detail="1981-2025"),
        dict(input="SoilGrids texture -> AWC", status="OK (national)", detail=f"{int(soil.soil_filled.sum())} districts filled"),
        dict(input="WorldCover cropland", status="OK (national)", detail=f"{nwc} tiles"),
        dict(input="Flood maps 2010/2022/2025", status="OK", detail="GFD 2010; Sentinel-1 2022, 2025 national (Paper 9)"),
        dict(input="GRACE TWS", status="NOT USED", detail="storage memory not projected (no projection of TWS possible)"),
        dict(input="SSP2/SSP5 population", status="OK", detail="2020, 2030, 2050, 2080"),
        dict(input="Vulnerability indicators", status="PARTIAL", detail=f"{have.sum()}/160 districts (GB, AJK missing)"),
        dict(input="SSP1-2.6 / SSP3-7.0 climate", status="NOT LOCAL -> omitted", detail="inventory B12"),
    ])
    cov.to_csv(R.out(RES / "coverage_local_inputs.csv"), index=False)
    print(cov.to_string(index=False))
    print(dt[["awc_m3m3", "smax_prior_mm", "cropland_frac", "pop_ssp2_2050"]].describe().round(3))
