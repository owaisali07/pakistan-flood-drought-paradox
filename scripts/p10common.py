"""Shared helpers for the Paper 10 pipeline (paths, provenance, district table, indices, bucket model, statistics).

Every numbered script imports this module. Nothing here downloads data: all inputs resolve to local folders under
D:\\Papers through the junctions in data_raw\\ (see 01_link_existing_data.py and config.yaml).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats
from scipy.special import gamma as _G

warnings.filterwarnings("ignore", category=RuntimeWarning)

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load(open(ROOT / "config.yaml", encoding="utf-8"))
RAW, PROC, RES, FIG, POL, LOG = (ROOT / d for d in ("data_raw", "data_processed", "results", "figures", "policy", "logs"))
MAN = ROOT / "manuscript"
for _d in (PROC, RES, FIG, POL, LOG, MAN):
    _d.mkdir(exist_ok=True)
RUN_LOG = LOG / "RUN_LOG.md"
BASE = tuple(CFG["baseline"])
SEED = int(CFG["seed"])
SCEN = list(CFG["scenarios"])


# ----------------------------------------------------------------------------------------------- provenance
def _fmt_mtime(p: Path) -> str:
    return _dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


class Run:
    """Provenance context: records inputs (path + mtime), outputs, notes, fallbacks and skips; writes
    logs/manifest_<step>.json and appends a dated entry to logs/RUN_LOG.md."""

    def __init__(self, step: str, argv=None):
        ap = argparse.ArgumentParser()
        ap.add_argument("--force", action="store_true", help="recompute even if outputs are newer than inputs")
        ap.add_argument("--quick", action="store_true", help="development subset (never used for results)")
        self.args, _ = ap.parse_known_args(argv)
        self.force = self.args.force
        self.step = step
        self.inputs: dict[str, str] = {}
        self.outputs: dict[str, str] = {}
        self.notes: list[str] = []
        self.fallbacks: list[str] = []
        self.skips: list[str] = []
        self.t0 = time.time()
        np.random.seed(SEED)
        print(f"=== {step}  ({_dt.datetime.now():%Y-%m-%d %H:%M})")

    # inputs ---------------------------------------------------------------
    def inp(self, p, required=True):
        p = Path(p)
        if not p.exists():
            if required:
                raise FileNotFoundError(f"[{self.step}] required LOCAL input is missing: {p}\n"
                                        f"No download is allowed (hard rule 1). Check the junctions (01_link_existing_data.py).")
            return p
        if p.is_dir():
            files = [f for f in p.rglob("*") if f.is_file()]
            last = max((f.stat().st_mtime for f in files), default=p.stat().st_mtime)
            self.inputs[str(p)] = f"dir, {len(files)} files, newest {_dt.datetime.fromtimestamp(last):%Y-%m-%d %H:%M}"
        else:
            self.inputs[str(p)] = _fmt_mtime(p)
        return p

    def out(self, p):
        p = Path(p)
        self.outputs[str(p)] = ""
        return p

    def note(self, s):
        print("  NOTE:", s); self.notes.append(s)

    def fallback(self, s):
        print("  FALLBACK:", s); self.fallbacks.append(s)

    def skip(self, s):
        print("  SKIP:", s); self.skips.append(s)

    def up_to_date(self, outputs, inputs=()) -> bool:
        """True when every output exists and is newer than every input (and --force not given)."""
        if self.force:
            return False
        outs = [Path(o) for o in outputs]
        if not outs or not all(o.exists() for o in outs):
            return False
        t_out = min(o.stat().st_mtime for o in outs)
        t_in = max((Path(i).stat().st_mtime for i in inputs if Path(i).exists()), default=0)
        return t_out >= t_in

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        for k in list(self.outputs):
            p = Path(k)
            self.outputs[k] = _fmt_mtime(p) if p.exists() else "MISSING"
        status = "OK" if et is None else f"FAILED: {et.__name__}: {ev}"
        dt = time.time() - self.t0
        man = dict(step=self.step, finished=f"{_dt.datetime.now():%Y-%m-%d %H:%M:%S}", status=status, seconds=round(dt, 1),
                   seed=SEED, inputs=self.inputs, outputs=self.outputs, notes=self.notes, fallbacks=self.fallbacks,
                   skips=self.skips)
        (LOG / f"manifest_{self.step}.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
        new = not RUN_LOG.exists()
        with open(RUN_LOG, "a", encoding="utf-8") as f:
            if new:
                f.write("# RUN_LOG - Paper 10 pipeline\n\nEach entry: step, status, runtime, inputs (path + mtime), outputs, "
                        "notes, fallbacks and skips. Full lists in `logs/manifest_<step>.json`.\n\n")
            f.write(f"\n## {_dt.datetime.now():%Y-%m-%d %H:%M} - {self.step} - {status} ({dt/60:.1f} min)\n")
            f.write("**Inputs:**\n" + "".join(f"- `{k}` ({v})\n" for k, v in self.inputs.items()))
            f.write("**Outputs:**\n" + "".join(f"- `{k}` ({v})\n" for k, v in self.outputs.items()))
            for lab, lst in (("Notes", self.notes), ("Fallbacks", self.fallbacks), ("Skips", self.skips)):
                if lst:
                    f.write(f"**{lab}:**\n" + "".join(f"- {s}\n" for s in lst))
        print(f"=== {self.step} {status} in {dt/60:.1f} min")
        return False


# ----------------------------------------------------------------------------------------------- districts
def districts():
    """160 OCHA districts (Paper 8 boundaries), sorted by pcode, with centroid lat/lon, province and area."""
    import geopandas as gpd
    g = gpd.read_file(RAW / "boundaries" / "pak_admin2.shp")[["adm2_pcode", "adm2_name", "adm1_name", "area_sqkm", "geometry"]]
    g = g.sort_values("adm2_pcode").reset_index(drop=True)
    c = g.geometry.representative_point()
    g["lat"], g["lon"] = c.y.values, c.x.values
    assert len(g) == 160
    return g


_D = None


def dtable() -> pd.DataFrame:
    global _D
    if _D is None:
        f = PROC / "districts.csv"
        if f.exists():
            _D = pd.read_csv(f).set_index("pcode")
        else:
            g = districts()
            _D = pd.DataFrame({"pcode": g.adm2_pcode, "district": g.adm2_name, "province": g.adm1_name,
                               "area_km2": g.area_sqkm, "lat": g.lat, "lon": g.lon}).set_index("pcode")
            _D.to_csv(f)
    return _D


def PC():
    return dtable().index.tolist()


PROVS = ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Gilgit Baltistan", "Azad Kashmir", "Islamabad"]


# ----------------------------------------------------------------------------------------------- ensemble
def models():
    """The 33 GCMs: models with NEX district series, minus the exclusions in config."""
    names = sorted({f.name.rsplit("_", 1)[0] for f in (RAW / "nex_district").glob("*_historical.parquet")})
    return [m for m in names if m not in CFG["gcms_exclude"]]


def runs():
    """(model, scenario) pairs available locally for the projection scenarios."""
    out = []
    for m in models():
        for s in SCEN:
            if (RAW / "nex_district" / f"{m}_{s}.parquet").exists():
                out.append((m, s))
    return out


def gwl_table():
    """Hauser et al. warming-level windows (start/end year), one ensemble member per model."""
    g = pd.read_csv(RAW / "gwl" / "cmip6_warming_levels_one_ens_1850_1900.csv", comment="#", skipinitialspace=True)
    g.columns = [c.strip() for c in g.columns]
    g = g[g.exp.isin(SCEN) & g.warming_level.isin(CFG["gwls"])]
    return g[["model", "exp", "warming_level", "start_year", "end_year"]].reset_index(drop=True)


def windows_for(model: str, scen: str) -> dict:
    """All analysis windows for one run: baseline, the three periods and the reached GWLs."""
    w = {"base": tuple(BASE)}
    for k, v in CFG["periods"].items():
        w[k] = tuple(v)
    g = gwl_table()
    g = g[(g.model == model) & (g.exp == scen)]
    for r in g.itertuples():
        if r.end_year <= 2100:
            w[f"gwl{r.warming_level:.1f}"] = (int(r.start_year), int(r.end_year))
    return w


# ----------------------------------------------------------------------------------------------- loaders
def read_parquet_cols(f, cols=None):
    df = pd.read_parquet(f)
    if cols is not None:
        df = df[cols]
    return df


def load_obs_pr(product="CHIRPS"):
    df = pd.read_parquet(RAW / "obs_district" / f"{product}.parquet")[PC()]
    y0, y1 = CFG["obs_period"]
    return df.loc[f"{y0}":f"{y1}"].astype("float64")


def load_obs_e5():
    """Paper 9 ERA5-Land district daily (tmax, tmin, et0_hg, et0_pm, pr_e5, ...) 1981-2025."""
    return pd.read_parquet(RAW / "paper9_processed" / "era5land_district_daily.parquet")


def load_obs_smro():
    return pd.read_parquet(RAW / "paper9_processed" / "era5land_sm_ro_district_daily.parquet")


def nex_pr_raw(model, scen):
    return pd.read_parquet(RAW / "nex_district" / f"{model}_{scen}.parquet")[PC()].astype("float64")


def nex_temp_raw(var, model, scen):
    return pd.read_parquet(PROC / "nex_district_temp" / var / f"{model}_{scen}.parquet")[PC()].astype("float64")


def bc_path(var, model, scen):
    return PROC / "qdm" / var / f"{model}_{scen}.parquet"


def load_bc(var, model, scen):
    """Bias-corrected daily district series 1950-2100 (historical + scenario, continuous)."""
    return pd.read_parquet(bc_path(var, model, scen))


# ----------------------------------------------------------------------------------------------- ET0
def ra_fao56(lat_deg, doy):
    """Extraterrestrial radiation, FAO-56 eq. 21 (MJ m-2 d-1). lat (n,), doy (t,) -> (t, n)."""
    phi = np.deg2rad(np.asarray(lat_deg))[None, :]
    doy = np.asarray(doy)[:, None]
    dr = 1 + 0.033 * np.cos(2 * np.pi * doy / 365)
    dec = 0.409 * np.sin(2 * np.pi * doy / 365 - 1.39)
    ws = np.arccos(np.clip(-np.tan(phi) * np.tan(dec), -1, 1))
    return 24 * 60 / np.pi * 0.0820 * dr * (ws * np.sin(phi) * np.sin(dec) + np.cos(phi) * np.cos(dec) * np.sin(ws))


def hargreaves(tmax: pd.DataFrame, tmin: pd.DataFrame, lat) -> pd.DataFrame:
    """Hargreaves-Samani ET0 (mm/day), deg C inputs: 0.0023*0.408*Ra*(Tmean+17.8)*sqrt(Tmax-Tmin)."""
    ra = ra_fao56(lat, tmax.index.dayofyear.values)
    tm = (tmax.values + tmin.values) / 2
    e = 0.0023 * 0.408 * ra * (tm + 17.8) * np.sqrt(np.clip(tmax.values - tmin.values, 0, None))
    return pd.DataFrame(np.clip(e, 0, None), index=tmax.index, columns=tmax.columns)


def penman_monteith_stub(*_a, **_k):
    """FAO-56 Penman-Monteith hook. NOT RUN: national NEX hurs/rsds/sfcWind are download-only (inventory B2,
    forbidden by hard rule 1). Implement with the Paper 9 formulation (p01_setup_data.py) once those exist."""
    raise NotImplementedError("PM ET0 needs NEX hurs, rsds, sfcWind (not available locally).")


# ----------------------------------------------------------------------------------------------- standardised indices
def monthly_sum(df, min_count=20):
    return df.resample("MS").sum(min_count=min_count)


def _bmask(idx, base=None):
    b = base or BASE
    return (idx.year >= b[0]) & (idx.year <= b[1])


def _llpwm(x):
    """Unbiased PWM log-logistic fit, columns of x (n, k) sorted along axis 0. Returns alpha, beta, gamma (k,)."""
    x = np.sort(x, axis=0)
    n = x.shape[0]
    F = ((np.arange(1, n + 1) - 0.35) / n)[:, None]
    w0, w1, w2 = x.mean(0), np.mean((1 - F) * x, 0), np.mean((1 - F) ** 2 * x, 0)
    beta = (2 * w1 - w0) / (6 * w1 - w0 - 6 * w2)
    g1, g2 = _G(1 + 1 / beta), _G(1 - 1 / beta)
    alpha = (w0 - 2 * w1) * beta / (g1 * g2)
    gam = w0 - alpha * g1 * g2
    return alpha, beta, gam


def _gring(xb, x):
    """Empirical Gringorten probabilities of x against baseline sample xb (1-D)."""
    bs = np.sort(xb[np.isfinite(xb)])
    if len(bs) < 8:
        return np.full_like(x, np.nan)
    F = (np.searchsorted(bs, x, side="right") - 0.44) / (len(bs) + 0.12)
    F = np.clip(F, 0.5 / len(bs), 1 - 0.5 / len(bs))
    return np.where(np.isfinite(x), F, np.nan)


def spei(Wm: pd.DataFrame, k=3, base=None, fit_log=None) -> pd.DataFrame:
    """SPEI-k (log-logistic, unbiased PWM; Paper 9 goodness-of-fit gate with empirical Gringorten fallback).
    Distribution fitted per calendar month on the baseline and applied to the full record."""
    X = Wm.rolling(k, min_periods=k).sum()
    V = X.values
    out = np.full(V.shape, np.nan)
    bm = _bmask(X.index, base)
    mon = X.index.month.values
    for m in range(1, 13):
        sel = mon == m
        xb_all = V[sel & bm]
        xs = V[sel]
        ok_col = np.isfinite(xb_all).sum(0) >= 20
        if not ok_col.any():
            continue
        xb = np.where(np.isfinite(xb_all), xb_all, np.nanmean(xb_all, 0))
        a, b, g = _llpwm(xb)
        with np.errstate(all="ignore"):
            def cdf(v):
                r = a / (v - g)
                return np.where(r > 0, 1 / (1 + r ** b), np.where(b > 0, 1e-4, 1 - 1e-4))
            Fb, F = cdf(xb), cdf(xs)
            zb = stats.norm.ppf(np.clip(Fb, 1e-4, 1 - 1e-4))
        n = xb.shape[0]
        for j in np.flatnonzero(ok_col):
            good = np.isfinite(b[j]) and np.isfinite(a[j]) and np.mean(np.abs(zb[:, j]) > 3.09) <= 1.0 / n
            if good:
                good = stats.kstest(Fb[:, j], "uniform").pvalue > 0.05
            if fit_log is not None:
                fit_log.append(bool(good))
            col = F[:, j] if good else _gring(xb_all[:, j], xs[:, j])
            out[sel, j] = stats.norm.ppf(np.clip(col, 1e-4, 1 - 1e-4))
    out[~np.isfinite(V)] = np.nan
    return pd.DataFrame(out, index=X.index, columns=X.columns)


def spi(Pm: pd.DataFrame, k=3, base=None) -> pd.DataFrame:
    """Gamma SPI-k with a probability of zero (Paper 9 definition)."""
    X = Pm.rolling(k, min_periods=k).sum()
    V = X.values
    out = np.full(V.shape, np.nan)
    bm = _bmask(X.index, base)
    mon = X.index.month.values
    for m in range(1, 13):
        sel = mon == m
        for j in range(V.shape[1]):
            xb = V[sel & bm, j]; xb = xb[np.isfinite(xb)]
            if len(xb) < 20:
                continue
            q = np.mean(xb <= 0.01); pos = xb[xb > 0.01]
            if len(pos) < 8 or np.std(pos) == 0:
                continue
            a_, _, sc = stats.gamma.fit(pos, floc=0)
            x = V[sel, j]
            H = q + (1 - q) * stats.gamma.cdf(np.where(x > 0.01, x, 0), a_, loc=0, scale=sc)
            H = np.where(x <= 0.01, q / 2 if q > 0 else 1e-3, H)
            out[sel, j] = stats.norm.ppf(np.clip(H, 1e-4, 1 - 1e-4))
    out[~np.isfinite(V)] = np.nan
    return pd.DataFrame(out, index=X.index, columns=X.columns)


def npsi(Xm: pd.DataFrame, k=1, base=None) -> pd.DataFrame:
    """Non-parametric standardised index (Gringorten; SSI), per calendar month, baseline-referenced, k-month mean."""
    X = Xm.rolling(k, min_periods=k).mean()
    V = X.values
    out = np.full(V.shape, np.nan)
    bm = _bmask(X.index, base)
    mon = X.index.month.values
    for m in range(1, 13):
        sel = mon == m
        xb = V[sel & bm]
        for j in range(V.shape[1]):
            out[sel, j] = stats.norm.ppf(_gring(xb[:, j], V[sel, j]))
    return pd.DataFrame(out, index=X.index, columns=X.columns)


# ----------------------------------------------------------------------------------------------- M1 + flood indices
def _run_lengths(b):
    """Lengths of True runs in a 1-D boolean array."""
    if not b.any():
        return np.array([], dtype=int)
    d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]]))
    return np.flatnonzero(d == -1) - np.flatnonzero(d == 1)


def annual_m1(P: pd.DataFrame, base=None, wet=1.0) -> dict:
    """Annual M1 and flood indices per district (Paper 9 definitions).
    Returns dict of DataFrames (year x district): ptot, prcptot, wetdays, D50, PCI, R95share, R95pTOT, CDD, SDII, DSL,
    HYINT, Rx5day."""
    b = base or BASE
    V = P.values
    yrs = P.index.year.values
    wetmask = V >= wet
    bsel = (yrs >= b[0]) & (yrs <= b[1])
    wv = np.where(wetmask & bsel[:, None], V, np.nan)
    p95 = np.nanquantile(wv, 0.95, axis=0)
    rx5_daily = P.rolling(5, min_periods=5).sum()
    mon_tot = P.resample("MS").sum(min_count=1)
    uy = np.unique(yrs)
    nd = V.shape[1]
    keys = ["ptot", "prcptot", "wetdays", "D50", "PCI", "R95share", "R95pTOT", "CDD", "SDII", "DSL", "Rx5day"]
    O = {k: np.full((len(uy), nd), np.nan) for k in keys}
    rx5y = rx5_daily.groupby(rx5_daily.index.year).max()
    monv = mon_tot.values; mony = mon_tot.index.year.values
    for i, y in enumerate(uy):
        s = yrs == y
        if s.sum() < 330:
            continue
        x = V[s]
        w = wetmask[s]
        tot = np.nansum(x, 0)
        prc = np.where(w, x, 0).sum(0)
        nw = w.sum(0)
        srt = -np.sort(-np.nan_to_num(x), axis=0)
        cs = np.cumsum(srt, 0)
        d50 = (cs < 0.5 * tot[None, :]).sum(0) + 1.0
        d50[tot <= 0] = np.nan
        pm = monv[mony == y]
        pci = 100 * np.sum(pm ** 2, 0) / np.sum(pm, 0) ** 2
        r95 = np.where(w & (x > p95[None, :]), x, 0).sum(0)
        cdd = np.zeros(nd); dsl = np.full(nd, np.nan)
        for j in range(nd):
            dl = _run_lengths(~w[:, j])
            if len(dl):
                cdd[j] = dl.max(); dsl[j] = dl.mean()
        O["ptot"][i] = tot; O["prcptot"][i] = prc; O["wetdays"][i] = nw; O["D50"][i] = d50; O["PCI"][i] = pci
        O["R95pTOT"][i] = r95; O["R95share"][i] = np.where(prc > 0, r95 / np.where(prc > 0, prc, 1), np.nan)
        O["CDD"][i] = cdd; O["SDII"][i] = np.where(nw > 0, prc / np.maximum(nw, 1), np.nan); O["DSL"][i] = dsl
        O["Rx5day"][i] = rx5y.loc[y].values if y in rx5y.index else np.nan
    out = {k: pd.DataFrame(v, index=uy, columns=P.columns) for k, v in O.items()}
    bs = (out["SDII"].index >= b[0]) & (out["SDII"].index <= b[1])
    out["HYINT"] = (out["SDII"] / out["SDII"][bs].mean()) * (out["DSL"] / out["DSL"][bs].mean())
    return {k: v.dropna(how="all") for k, v in out.items()}


def flood_drought_states(Pd: pd.DataFrame, spei3: pd.DataFrame, ssi3: pd.DataFrame | None = None, base=None, thr=1.0):
    """Paper 9 flood / drought months (without mapped flooding, which does not exist for projections).
    Flood month: SPEI-3 >= +1 and monthly Rx5day > baseline P95 of monthly Rx5day. Drought: SPEI-3 <= -1 (or SSI-3 <= -1)."""
    b = base or BASE
    rx5 = Pd.rolling(5, min_periods=5).sum().resample("MS").max().reindex(spei3.index)
    p95 = rx5.loc[str(b[0]):str(b[1])].quantile(0.95)
    flood = (spei3 >= thr) & (rx5 > p95)
    drought = spei3 <= -thr
    if ssi3 is not None:
        drought = drought | (ssi3.reindex(spei3.index) <= -thr)
    return flood, drought


def fdy_table(flood, drought):
    g = flood.index.year
    nf = flood.groupby(g).sum(); nd = drought.groupby(g).sum()
    return ((nf >= CFG["fdy_min_flood_months"]) & (nd >= CFG["fdy_min_drought_months"])).astype(int), nf, nd


def transitions_rate(S: pd.DataFrame, L=30):
    """Flood-to-drought transitions (Paper 9 / Chen & Wang 2022 reversed): per district, number of wet episodes
    (SPEI-3 >= 1 runs) per year and the share followed by SPEI-3 <= -1 within L months. Returns (wet_per_yr, share)."""
    v = S.values
    nyr = len(S) / 12
    wet_per_yr = np.full(v.shape[1], np.nan); share = np.full(v.shape[1], np.nan)
    for j in range(v.shape[1]):
        x = v[:, j]
        wet = np.flatnonzero(x >= 1)
        if not len(wet):
            wet_per_yr[j] = 0; continue
        runs_ = np.split(wet, np.flatnonzero(np.diff(wet) > 1) + 1)
        hit = 0
        for r in runs_:
            tw = r[np.argmax(x[r])]
            if np.any(x[tw + 1: tw + 1 + L] <= -1):
                hit += 1
        wet_per_yr[j] = len(runs_) / nyr; share[j] = hit / len(runs_)
    return wet_per_yr, share


# ----------------------------------------------------------------------------------------------- bucket model
try:
    from numba import njit
except Exception:  # pragma: no cover
    def njit(*a, **k):
        def deco(f):
            return f
        return deco(a[0]) if a and callable(a[0]) else deco


@njit(cache=True)
def bucket_run(P, E, smax, a_rr, b_ssi, b_int, mu_int, sd_int, mu_rel, sd_rel, rr_cap, s0):
    """Daily soil-water bucket with the Paper 9 runoff-ratio function (logit form).
    P, E: (nt, nd) mm/day. Per district: smax, a_rr (logit intercept), b_ssi, b_int (logit slopes per SD),
    mu_int/sd_int (intensity z-scaling, mm/day), mu_rel/sd_rel (relative-saturation z-scaling, (366, nd) day-of-year).
    R_t = RR(P_t, z_{t-1}) * P_t; I_t = P_t - R_t; ETa = E_t * S_{t-1}/Smax; S_t = min(Smax, max(0, S_{t-1} + I_t - ETa)).
    Returns S (nt, nd), R (nt, nd), D (drainage above Smax, nt, nd)."""
    nt, nd = P.shape
    S = np.empty((nt, nd)); R = np.empty((nt, nd)); D = np.empty((nt, nd))
    for j in range(nd):
        s = s0[j] * smax[j]
        for t in range(nt):
            p = P[t, j]; e = E[t, j]
            if not np.isfinite(p):
                p = 0.0
            if not np.isfinite(e):
                e = 0.0
            rel = s / smax[j]
            zi = (p - mu_int[j]) / sd_int[j]
            zs = (rel - mu_rel[t, j]) / sd_rel[t, j]
            lg = a_rr[j] + b_ssi[j] * zs + b_int[j] * zi
            rr = 1.0 / (1.0 + np.exp(-lg)) if p > 0 else 0.0
            if rr > rr_cap:
                rr = rr_cap
            r = rr * p
            inf = p - r
            eta = e * rel
            snew = s + inf - eta
            if snew < 0.0:
                snew = 0.0
            d = 0.0
            if snew > smax[j]:
                d = snew - smax[j]; snew = smax[j]
            S[t, j] = snew; R[t, j] = r; D[t, j] = d
            s = snew
    return S, R, D


def doy_index(idx: pd.DatetimeIndex):
    d = idx.dayofyear.values.copy() - 1
    d[d > 364] = 364
    return d


# ----------------------------------------------------------------------------------------------- statistics
def kge(sim, obs):
    s, o = np.asarray(sim, float), np.asarray(obs, float)
    m = np.isfinite(s) & np.isfinite(o)
    s, o = s[m], o[m]
    if len(s) < 10 or np.std(o) == 0 or np.std(s) == 0:
        return np.nan
    r = np.corrcoef(s, o)[0, 1]
    beta = s.mean() / o.mean() if o.mean() != 0 else np.nan
    gam = (np.std(s) / s.mean()) / (np.std(o) / o.mean()) if s.mean() != 0 and o.mean() != 0 else np.std(s) / np.std(o)
    return 1 - np.sqrt((r - 1) ** 2 + (beta - 1) ** 2 + (gam - 1) ** 2)


def kge_anom(sim, obs):
    """KGE for standardised anomalies (mean ~0): r, variability ratio and bias in SD units (Gupta 2009 components)."""
    s, o = np.asarray(sim, float), np.asarray(obs, float)
    m = np.isfinite(s) & np.isfinite(o)
    s, o = s[m], o[m]
    if len(s) < 10:
        return np.nan
    r = np.corrcoef(s, o)[0, 1]
    a = np.std(s) / np.std(o)
    bb = (s.mean() - o.mean()) / np.std(o)
    return 1 - np.sqrt((r - 1) ** 2 + (a - 1) ** 2 + bb ** 2)


def bh_fdr(p, alpha=None):
    alpha = alpha if alpha is not None else CFG["fdr_alpha"]
    p = np.asarray(p, float)
    ok = np.isfinite(p)
    q = np.full(p.shape, np.nan)
    if ok.sum():
        pv = p[ok]; n = len(pv)
        o = np.argsort(pv)
        r = np.empty(n); r[o] = np.arange(1, n + 1)
        qq = pv * n / r
        qs = np.minimum.accumulate(qq[o][::-1])[::-1]
        qv = np.empty(n); qv[o] = np.minimum(qs, 1)
        q[ok] = qv
    return q, (q < alpha)


def robust_change(delta: np.ndarray, weights=None, agree_thr=None, alpha=None):
    """delta: (n_models, n_districts) future-minus-baseline change of one index.
    Returns DataFrame-ready dict: weighted median, p05, p95, sign agreement with the median sign, Wilcoxon p, FDR q,
    robust_up, robust_down (>= agreement threshold AND FDR-significant)."""
    d = np.asarray(delta, float)
    nm, nd = d.shape
    w = np.ones(nm) if weights is None else np.asarray(weights, float)
    med = np.full(nd, np.nan); p05 = np.full(nd, np.nan); p95 = np.full(nd, np.nan)
    agree = np.full(nd, np.nan); pw = np.full(nd, np.nan); frac_up = np.full(nd, np.nan)
    for j in range(nd):
        x = d[:, j]; ok = np.isfinite(x)
        if ok.sum() < 5:
            continue
        xv, wv = x[ok], w[ok]
        o = np.argsort(xv); cw = np.cumsum(wv[o]) / wv.sum()
        med[j] = xv[o][np.searchsorted(cw, 0.5)]
        p05[j], p95[j] = np.quantile(xv, [0.05, 0.95])
        frac_up[j] = np.mean(xv > 0)
        sgn = np.sign(med[j])
        agree[j] = np.mean(np.sign(xv) == sgn) if sgn != 0 else 0.0
        if np.all(xv == 0):
            pw[j] = 1.0
        else:
            try:
                pw[j] = stats.wilcoxon(xv, zero_method="zsplit").pvalue
            except ValueError:
                pw[j] = 1.0
    q, sig = bh_fdr(pw, alpha)
    thr = CFG["robust_agreement"] if agree_thr is None else agree_thr
    rob = (agree >= thr) & sig
    return dict(median=med, p05=p05, p95=p95, agreement=agree, frac_up=frac_up, p_wilcoxon=pw, q_fdr=q,
                robust_up=rob & (med > 0), robust_down=rob & (med < 0))


def area_mean(s: pd.Series | pd.DataFrame, pcs=None):
    a = dtable()["area_km2"]
    if pcs is not None:
        a = a.reindex(pcs)
    if isinstance(s, pd.DataFrame):
        cols = [c for c in s.columns if c in a.index]
        w = a.reindex(cols)
        return (s[cols] * w).sum(1, min_count=1) / (s[cols].notna() * w).sum(1)
    s = s.reindex(a.index)
    return float((s * a).sum() / a[s.notna()].sum())


def save_json(obj, path):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)
    Path(path).write_text(json.dumps(obj, indent=1, default=conv), encoding="utf-8")


def update_key_numbers(d: dict):
    """Merge into results/key_numbers.json (the single source for every manuscript number)."""
    f = RES / "key_numbers.json"
    k = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for a, b in d.items():
        if isinstance(b, (np.floating, float)):
            b = None if not np.isfinite(b) else float(b)
        elif isinstance(b, np.integer):
            b = int(b)
        k[a] = b
    save_json(dict(sorted(k.items())), f)


# ----------------------------------------------------------------------------------------------- ensemble summaries
def model_weights():
    f = RES / "gcm_skill_weights.csv"
    return pd.read_csv(f, index_col=0)["weight"] if f.exists() else None


def window_mean(annual: pd.DataFrame, win) -> pd.Series:
    a = annual.loc[(annual.index >= win[0]) & (annual.index <= win[1])]
    return a.mean() if len(a) >= 0.75 * (win[1] - win[0] + 1) else pd.Series(np.nan, index=annual.columns)


def run_window_values(annual: pd.DataFrame, model: str, scen: str) -> pd.DataFrame:
    """Window means (rows = windows) of one run's annual index (year x district)."""
    return pd.DataFrame({k: window_mean(annual, w) for k, w in windows_for(model, scen).items()}).T


def ensemble_table(per_run: dict, index_name: str, rel=False, weights=None) -> pd.DataFrame:
    """per_run: {(model, scen): DataFrame(windows x districts) of window means}.
    Changes vs each run's own baseline (difference, or % change if rel). Scenario periods are summarised per scenario;
    warming levels pool scenarios (per model, the mean change over the scenarios that reach the level).
    Returns long table: index, window, scenario, pcode, n_models, median (weighted), p05, p95, agreement, ..."""
    w_all = weights if weights is not None else model_weights()
    rows = []
    deltas = {}
    for (m, s), T in per_run.items():
        b = T.loc["base"]
        D_ = (T / b.replace(0, np.nan) - 1) * 100 if rel else T - b
        deltas[(m, s)] = D_
    wins = sorted({w for D_ in deltas.values() for w in D_.index if w != "base"})
    PCs_ = next(iter(per_run.values())).columns
    for w in wins:
        groups = {}
        if w.startswith("gwl"):
            per_model = {}
            for (m, s), D_ in deltas.items():
                if w in D_.index and D_.loc[w].notna().any():
                    per_model.setdefault(m, []).append(D_.loc[w].values)
            groups["gwl"] = {m: np.nanmean(np.vstack(v), 0) for m, v in per_model.items()}
        else:
            for (m, s), D_ in deltas.items():
                if w in D_.index:
                    groups.setdefault(s, {})[m] = D_.loc[w].values
        for s, dd in groups.items():
            ms = sorted(dd)
            if len(ms) < 5:
                continue
            X = np.vstack([dd[m] for m in ms])
            ww = None if w_all is None else w_all.reindex(ms).fillna(w_all.min()).values
            rc = robust_change(X, ww)
            eq = robust_change(X, None)
            df = pd.DataFrame(rc, index=pd.Index(PCs_, name="pcode"))
            df["median_equal"] = eq["median"]
            df["n_models"] = len(ms)
            df["index"], df["window"], df["scenario"] = index_name, w, s
            rows.append(df.reset_index())
    return pd.concat(rows, ignore_index=True)


def per_model_deltas(per_run: dict, window: str, scen: str | None, rel=False) -> pd.DataFrame:
    """Model x district change for one window (scenario period, or GWL pooled when scen is None)."""
    d = {}
    for (m, s), T in per_run.items():
        if window not in T.index or (scen is not None and s != scen):
            continue
        b = T.loc["base"]
        x = (T.loc[window] / b.replace(0, np.nan) - 1) * 100 if rel else T.loc[window] - b
        d.setdefault(m, []).append(x.values)
    cols = next(iter(per_run.values())).columns
    return pd.DataFrame({m: np.nanmean(np.vstack(v), 0) for m, v in d.items()}, index=cols).T
