"""01 - Link existing local datasets into data_raw\\ with Windows directory junctions (no copies, no downloads).

The first five links are exactly DATA_INVENTORY_AND_DOWNLOADS.md section C; the others follow the same principle for
inputs the inventory lists by path (Paper 9 processed observations, boundaries, Paper 8 indicator tables, ...).
Verifies that every link resolves and that the expected files exist, and prints a coverage report.
"""
import subprocess
from pathlib import Path

import pandas as pd

from p10common import CFG, RAW, RES, Run

EXPECT = {   # link -> (glob, minimum count) checks
    "nex_district": ("*.parquet", 99),
    "nex_grids": ("*/*/*.nc", 7000),
    "socioeconomic": ("relative_wealth_index/*.csv", 1),
    "ssp_population": ("SSP*.zip", 2),
    "gwl": ("cmip6_warming_levels_one_ens_1850_1900.csv", 1),
    "obs_district": ("CHIRPS.parquet", 1),
    "boundaries": ("pak_admin2.shp", 1),
    "paper9_processed": ("era5land_district_daily.parquet", 1),
    "paper9_raw": ("soilgrids/*.tif", 1),
    "paper8_tables": ("district_socioeconomic_indicators.csv", 1),
    "population_p3": ("worldpop2020_district.csv", 1),
    "flood_maps_p7": ("*", 1),
    "histnat_pr": ("*/hist-nat/*/*.nc", 10),
    "ne_countries": ("ne_10m_admin_0_countries.shp", 1),
    "ne_rivers": ("ne_10m_rivers_lake_centerlines.shp", 1),
}

with Run("01_link_existing_data") as R:
    rows = []
    for name, target in CFG["links"].items():
        tgt = Path(target)
        link = RAW / name
        if not tgt.exists():
            R.skip(f"{name}: target {tgt} not found locally - link not created")
            rows.append(dict(link=name, target=str(tgt), status="TARGET MISSING", files=0)); continue
        if not link.exists():
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(tgt)], capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"mklink failed for {name}: {r.stdout} {r.stderr}")
            R.note(f"junction created: data_raw\\{name} -> {tgt}")
        assert link.resolve().exists(), f"{link} does not resolve"
        pat, nmin = EXPECT.get(name, ("*", 1))
        n = len(list(link.glob(pat)))
        status = "OK" if n >= nmin else f"INCOMPLETE ({n} < {nmin})"
        if n < nmin:
            R.skip(f"{name}: expected >= {nmin} files matching {pat}, found {n}")
        R.inp(tgt) if name not in ("nex_grids",) else R.inputs.__setitem__(str(tgt), f"dir, {n} yearly NetCDF files")
        rows.append(dict(link=name, target=str(tgt), status=status, files=n, pattern=pat))
    cov = pd.DataFrame(rows)
    cov.to_csv(R.out(RES / "coverage_links.csv"), index=False)
    print(cov.to_string(index=False))
    if (cov.status != "OK").any():
        R.note("some links are incomplete - see coverage_links.csv")
