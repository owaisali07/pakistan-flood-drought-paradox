"""10 - Drivers of the change in drought months: rain timing vs total rain vs PET.

Agricultural drought (modelled SSI-3 <= -1 from the calibrated bucket, 09), per run, district and window
(+2 C, +3 C, 2076-2100), against 1985-2014. Counterfactual forcings (each run through the bucket with one-year spin-up;
every SSI standardised against the baseline run's monthly S distribution):
  B   = (Pb, Eb)            baseline
  F   = (Pf, Ef)            future                          -> total change dD = D(F) - D(B)
  PET = (Pb, Eb x r_E)      baseline rain, future monthly ET0 climatology       -> PET contribution
  TOT = (Pb x r_P, Eb)      baseline daily timing scaled to future monthly totals -> total-rain contribution
  TIM = [D(Pf,Eb) - D(shuffle(Pf),Eb)] - [D(Pb,Eb) - D(shuffle(Pb),Eb)]            -> rain-timing (within-month
        concentration) contribution; shuffle = random permutation of days within each month (monthly totals fixed)
  OTHER P = D(Pf,Eb) - D(B) - TOT - TIM (sequencing / interannual changes);  INTERACTION = dD - [D(Pf,Eb)-D(B)] - PET
r_P, r_E are calendar-month ratios of future to baseline climatological means.
Also SPEI-3 P-only (ET0 fixed at its baseline monthly climatology) and PET-only (P fixed at its climatology)
counterfactual drought months (Paper 9's PCLIM approach).
"""
import os
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from p10common import (BASE, PROC, RES, SEED, Run, area_mean, dtable, load_bc, monthly_sum, runs, spei, windows_for,
                       update_key_numbers, PC)

WINS = ["gwl2.0", "gwl3.0", "far"]


def ssi3_months_vs(Sm_x: pd.DataFrame, Sm_b: pd.DataFrame):
    """Drought months per year of SSI-3 <= -1 for monthly mean S (x), standardised against baseline sample (b)."""
    xr_, br = Sm_x.rolling(3, min_periods=3).mean(), Sm_b.rolling(3, min_periods=3).mean()
    out = np.zeros(Sm_x.shape[1]); ny = len(Sm_x) / 12
    from scipy import stats
    thr = stats.norm.cdf(-1.0)
    for m in range(1, 13):
        xb = br[br.index.month == m].values; xx = xr_[xr_.index.month == m].values
        for j in range(xb.shape[1]):
            bs = np.sort(xb[np.isfinite(xb[:, j]), j])
            if len(bs) < 8:
                continue
            v = xx[:, j]; v = v[np.isfinite(v)]
            F = (np.searchsorted(bs, v, side="right") - 0.44) / (len(bs) + 0.12)
            F = np.clip(F, 0.5 / len(bs), 1 - 0.5 / len(bs))
            out[j] += np.sum(F <= thr)
    return out / ny


def shuffle_within_month(P: pd.DataFrame, rng):
    V = P.values.copy()
    key = P.index.year.values * 100 + P.index.month.values
    for k in np.unique(key):
        idx = np.flatnonzero(key == k)
        for j in range(V.shape[1]):
            V[idx, j] = V[rng.permutation(idx), j]
    return pd.DataFrame(V, index=P.index, columns=P.columns)


def clim_ratio(Xf, Xb):
    cf, cb = Xf.groupby(Xf.index.month).mean(), Xb.groupby(Xb.index.month).mean()
    return cf / cb.replace(0, np.nan)


def bucket_S(P, E, prm, clim):
    from importlib import import_module
    b9 = import_module("09_effective_rain_bucket")
    sp = pd.concat([P.iloc[:365], P]); se = pd.concat([E.iloc[:365], E])      # one-year spin-up
    sp.index = pd.RangeIndex(len(sp)); se.index = sp.index
    Pp = pd.DataFrame(sp.values, index=pd.DatetimeIndex(list(P.index[:365] - pd.Timedelta(days=365)) + list(P.index)), columns=P.columns)
    Ee = pd.DataFrame(se.values, index=Pp.index, columns=P.columns)
    S, _, _, _ = b9.run_bucket(Pp, Ee, prm, clim)
    S = pd.DataFrame(S[365:], index=P.index, columns=P.columns)
    return S.resample("MS").mean()


def one(args):
    m, s = args
    import sys
    sys.path.insert(0, str(PROC.parent / "scripts"))
    z = pd.read_pickle(PROC / "bucket_params.pkl")
    prm, clim = z["prm"], z["clim"]
    rng = np.random.default_rng(SEED + zlib.crc32(f"{m}_{s}_dec".encode()) % 10_000)
    P = load_bc("pr", m, s).astype("float64"); E = load_bc("et0", m, s).astype("float64")
    j = P.index.intersection(E.index); P, E = P.loc[j].fillna(0), E.loc[j].ffill().fillna(0)
    W = windows_for(m, s)
    sl = lambda w: slice(f"{w[0]}", f"{w[1]}")
    Pb, Eb = P.loc[sl(BASE)], E.loc[sl(BASE)]
    ecl = Eb.groupby(Eb.index.dayofyear).mean()
    on = lambda idx: pd.DataFrame(ecl.reindex(idx.dayofyear, method="nearest").values, index=idx, columns=P.columns)
    Ecl_b = on(Pb.index)
    Smb = bucket_S(Pb, Eb, prm, clim)                                    # reference distribution (actual baseline)
    D_B = ssi3_months_vs(Smb, Smb)
    D_Bc = ssi3_months_vs(bucket_S(Pb, Ecl_b, prm, clim), Smb)
    D_Bcsh = ssi3_months_vs(bucket_S(shuffle_within_month(Pb, rng), Ecl_b, prm, clim), Smb)
    rows = []
    # SPEI counterfactuals on the full series
    Pm, Em = monthly_sum(P), monthly_sum(E)
    bmask = (Pm.index.year >= BASE[0]) & (Pm.index.year <= BASE[1])
    Ecl = Em[bmask].groupby(Em[bmask].index.month).mean(); Pcl = Pm[bmask].groupby(Pm[bmask].index.month).mean()
    Ecl_s = pd.DataFrame(Ecl.loc[Em.index.month].values, index=Em.index, columns=Em.columns)
    Pcl_s = pd.DataFrame(Pcl.loc[Pm.index.month].values, index=Pm.index, columns=Pm.columns)
    sp_full, sp_p, sp_e = spei(Pm - Em, 3), spei(Pm - Ecl_s, 3), spei(Pcl_s - Em, 3)
    dm = lambda X, w: (X.loc[sl(w)] <= -1).sum().values / (w[1] - w[0] + 1)
    for wk in WINS:
        if wk not in W:
            continue
        w = W[wk]
        Pf, Ef = P.loc[sl(w)], E.loc[sl(w)]
        rP = clim_ratio(Pf, Pb).fillna(1.0).clip(0, 10); rE = clim_ratio(Ef, Eb).fillna(1.0)
        Pb_tot = Pb * rP.loc[Pb.index.month].values
        Eb_fut = Eb * rE.loc[Eb.index.month].values
        Ecl_f = on(Pf.index)
        D_F = ssi3_months_vs(bucket_S(Pf, Ef, prm, clim), Smb)
        D_Pf = ssi3_months_vs(bucket_S(Pf, Ecl_f, prm, clim), Smb)
        D_Pfsh = ssi3_months_vs(bucket_S(shuffle_within_month(Pf, rng), Ecl_f, prm, clim), Smb)
        D_TOT = ssi3_months_vs(bucket_S(Pb_tot, Ecl_b, prm, clim), Smb)
        D_PET = ssi3_months_vs(bucket_S(Pb, Eb_fut, prm, clim), Smb)
        dD = D_F - D_B
        peff = D_Pf - D_Bc
        tim = (D_Pf - D_Pfsh) - (D_Bc - D_Bcsh)
        tot = D_TOT - D_Bc
        othp = peff - tot - tim
        pet = D_PET - D_B
        inter = dD - peff - pet
        spei_d = dm(sp_full, w) - dm(sp_full, BASE); spei_p = dm(sp_p, w) - dm(sp_p, BASE); spei_e = dm(sp_e, w) - dm(sp_e, BASE)
        rows.append(pd.DataFrame({"model": m, "scenario": s, "window": wk, "pcode": P.columns, "D_base": D_B, "dD_ssi": dD,
                                  "timing": tim, "total_rain": tot, "pet": pet, "other_p": othp, "interaction": inter,
                                  "dD_spei": spei_d, "spei_P_only": spei_p, "spei_PET_only": spei_e}))
    return pd.concat(rows) if rows else None


if __name__ == "__main__":
    with Run("10_decomposition_drivers") as R:
        R.inp(PROC / "qdm"); R.inp(PROC / "bucket_params.pkl")
        fo = PROC / "decomposition_runs.parquet"
        if not R.up_to_date([fo], [PROC / "bucket_params.pkl"]):
            with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
                parts = [x for x in ex.map(one, runs()) if x is not None]
            pd.concat(parts).to_parquet(fo)
        DR = pd.read_parquet(R.out(fo))
        comp = ["dD_ssi", "timing", "total_rain", "pet", "other_p", "interaction", "dD_spei", "spei_P_only", "spei_PET_only"]
        # per model (GWLs pooled over scenarios), then ensemble median per district
        DR["grp"] = np.where(DR.window.str.startswith("gwl"), "gwl", DR.scenario)
        pm = DR.groupby(["window", "grp", "model", "pcode"])[comp].mean().reset_index()
        ens = pm.groupby(["window", "grp", "pcode"])[comp].median().reset_index().rename(columns={"grp": "scenario"})
        agree = pm.groupby(["window", "grp", "pcode"])["dD_ssi"].apply(lambda x: np.mean(np.sign(x) == np.sign(x.median()))).values
        ens["agree_dD_ssi"] = agree
        trio = ens[["timing", "total_rain", "pet"]]
        ens["dominant_driver"] = np.where(ens.dD_ssi > 0, trio.idxmax(axis=1), trio.idxmin(axis=1))
        ens["dominant_driver"] = ens.dominant_driver.map({"timing": "rain timing", "total_rain": "total rain", "pet": "PET"})
        ens = ens.merge(dtable()[["district", "province"]], left_on="pcode", right_index=True)
        ens.to_csv(R.out(RES / "decomposition_drivers.csv"), index=False)
        k = {}
        for (w, sc), g in ens.groupby(["window", "scenario"]):
            tag = f"{w}_{sc}" if sc != "gwl" else w
            for c in ("dD_ssi", "timing", "total_rain", "pet", "other_p", "interaction", "dD_spei", "spei_P_only", "spei_PET_only"):
                k[f"DEC_{tag}_{c}_natmean"] = area_mean(g.set_index("pcode")[c])
            k[f"DEC_{tag}_dominant_counts"] = g.dominant_driver.value_counts().to_dict()
        update_key_numbers(k)
        print(ens.groupby(["window", "scenario"])[["dD_ssi", "timing", "total_rain", "pet", "other_p", "interaction",
                                                   "dD_spei", "spei_P_only", "spei_PET_only"]].median().round(3))
        print(ens.groupby(["window", "scenario"]).dominant_driver.value_counts().unstack(fill_value=0))
