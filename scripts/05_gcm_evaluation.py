"""05 - District-scale GCM evaluation (raw NEX-GDDP-CMIP6 vs CHIRPS / ERA5-Land, 1985-2014) and ensemble weights.

Criteria per model and district:
- KGE of monthly P and of monthly ET0. Free-running GCMs are not synchronous with observations, so the correlation term
  uses the mean annual cycle (12 monthly climatologies) while the bias (beta) and variability (gamma, CV ratio) terms
  use the full 360-month series (Gupta et al. 2009 components).
- Perkins skill score (Perkins et al. 2007) of the daily wet-day (>= 1 mm) rain distribution.
- Process skill S_proc = 1 - |m_mod - m_obs| / m_obs averaged over D50, CDD, flood-and-drought-year (FDY) frequency and
  flood-to-drought-transition (FDT) frequency, computed with the Paper 9 definitions (SPEI-3 with Hargreaves ET0;
  drought = SPEI-3 <= -1; flood month = SPEI-3 >= 1 and monthly Rx5day > baseline P95; FDY = >=1 flood and >=3 drought
  months; FDT = wet episode followed by SPEI-3 <= -1 within 30 months). Each term is clipped to [-1, 1].
Ranking: compromise programming (L2 distance to the ideal point of min-max-normalised criteria).
Weights: skill weight exp(-(D/sigma_D)^2) divided by (1 + sum_j exp(-(S_ij/sigma_S)^2)) for independence (Knutti et al.
2017; Sanderson et al. 2017), S_ij = RMS distance between models' standardised district climatologies.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from p10common import (BASE, PROC, RAW, RES, Run, annual_m1, fdy_table, flood_drought_states, kge, load_obs_pr, models,
                       monthly_sum, nex_pr_raw, spei, transitions_rate, update_key_numbers, PC)

BINS = np.r_[np.arange(1, 51, 1), np.arange(55, 101, 5), 125, 150, 200, 300, 1e9]


def kge_clim(sim_m: pd.Series, obs_m: pd.Series):
    s, o = sim_m.dropna(), obs_m.dropna()
    if len(s) < 120 or o.mean() <= 0 or s.mean() <= 0:
        return np.nan
    cs, co = s.groupby(s.index.month).mean(), o.groupby(o.index.month).mean()
    r = np.corrcoef(cs.values, co.values)[0, 1]
    beta = s.mean() / o.mean()
    gam = (s.std() / s.mean()) / (o.std() / o.mean())
    return 1 - np.sqrt((r - 1) ** 2 + (beta - 1) ** 2 + (gam - 1) ** 2)


def pss(sim, obs):
    s, o = sim[sim >= 1], obs[obs >= 1]
    if len(s) < 30 or len(o) < 30:
        return np.nan
    hs = np.histogram(s, BINS)[0] / len(s); ho = np.histogram(o, BINS)[0] / len(o)
    return np.minimum(hs, ho).sum()


def process_metrics(Pd: pd.DataFrame, E0d: pd.DataFrame):
    """D50, CDD (annual means), FDY frequency (per year) and FDT frequency (per year) over the baseline."""
    Pm, Em = monthly_sum(Pd), monthly_sum(E0d)
    s3 = spei(Pm - Em, 3)
    fl, dr = flood_drought_states(Pd, s3)
    sb = slice(f"{BASE[0]}", f"{BASE[1]}")
    fdy, nf, nd = fdy_table(fl.loc[sb], dr.loc[sb])
    m1 = annual_m1(Pd.loc[f"{BASE[0] - 1}":f"{BASE[1]}"])
    yb = lambda d: d.loc[BASE[0]:BASE[1]].mean()
    wpy, share = transitions_rate(s3.loc[sb], 30)
    return pd.DataFrame({"D50": yb(m1["D50"]), "CDD": yb(m1["CDD"]), "FDY": fdy.mean(), "FDT": wpy * share,
                         "Pann": yb(m1["ptot"]), "ET0ann": Em.loc[sb].resample("YE").sum().mean(),
                         "drought_months": dr.loc[sb].sum() / 30.0})


def eval_model(m):
    from p10common import PROC as _P
    PCs = PC()
    obs = pd.read_parquet(_P / "obs_daily.parquet")
    P_o = load_obs_pr("CHIRPS").loc["1981":"2014"]
    E_o = obs["et0_hg"][PCs].astype("float64").loc["1981":"2014"]
    P_m = nex_pr_raw(m, "historical").loc["1981":"2014"]
    E_m = pd.read_parquet(_P / "et0_raw" / f"{m}_historical.parquet").astype("float64").loc["1981":"2014"]
    sb = slice(f"{BASE[0]}", f"{BASE[1]}")
    Pmo, Pmm = monthly_sum(P_o.loc[sb]), monthly_sum(P_m.loc[sb])
    Emo, Emm = monthly_sum(E_o.loc[sb]), monthly_sum(E_m.loc[sb])
    rows = []
    for c in PCs:
        rows.append(dict(pcode=c, KGE_P=kge_clim(Pmm[c], Pmo[c]), KGE_ET0=kge_clim(Emm[c], Emo[c]),
                         PSS=pss(P_m.loc[sb, c].values, P_o.loc[sb, c].values)))
    sk = pd.DataFrame(rows).set_index("pcode")
    pm_ = process_metrics(P_m, E_m)
    return m, sk, pm_


if __name__ == "__main__":
    with Run("05_gcm_evaluation") as R:
        R.inp(PROC / "obs_daily.parquet"); R.inp(RAW / "obs_district" / "CHIRPS.parquet"); R.inp(RAW / "nex_district")
        R.inp(PROC / "et0_raw")
        PCs = PC(); M = models()
        fobs = RES / "obs_process_metrics_1985_2014.csv"
        obs = pd.read_parquet(PROC / "obs_daily.parquet")
        P_o = load_obs_pr("CHIRPS").loc["1981":"2014"]
        OBS = process_metrics(P_o, obs["et0_hg"][PCs].astype("float64").loc["1981":"2014"])
        OBS.to_csv(R.out(fobs))
        # cross-check with Paper 9's own CHIRPS M1 file
        p9 = pd.read_parquet(R.inp(RAW / "paper9_processed" / "M1_concentration_CHIRPS.parquet"))
        p9b = p9[(p9.year >= BASE[0]) & (p9.year <= BASE[1])].groupby("pcode")[["D50", "CDD"]].mean().reindex(PCs)
        R.note(f"Observed D50/CDD agree with Paper 9 M1 file: r(D50) = {np.corrcoef(p9b.D50, OBS.D50)[0,1]:.4f}, "
               f"max |diff| D50 {np.abs(p9b.D50 - OBS.D50).max():.3f} d, CDD {np.abs(p9b.CDD - OBS.CDD).max():.3f} d")
        with ProcessPoolExecutor(max_workers=min(11, os.cpu_count() - 1)) as ex:
            res = list(ex.map(eval_model, M))
        SK, PM = {}, {}
        for m, sk, pm_ in res:
            SK[m], PM[m] = sk, pm_
        # per-model, per-district process skill
        rows, dist_rows = [], []
        for m in M:
            sp_terms = {}
            for k in ("D50", "CDD", "FDY", "FDT"):
                o, s = OBS[k], PM[m][k]
                t = 1 - np.abs(s - o) / o.where(o > 0)
                sp_terms[k] = t.clip(-1, 1)
            SP = pd.DataFrame(sp_terms)
            SP["S_proc"] = SP.mean(1)
            d = SK[m].join(SP)
            d["model"] = m
            dist_rows.append(d.reset_index())
            rows.append(dict(model=m, KGE_P=d.KGE_P.median(), KGE_ET0=d.KGE_ET0.median(), PSS=d.PSS.median(),
                             S_D50=d.D50.median(), S_CDD=d.CDD.median(), S_FDY=d.FDY.median(), S_FDT=d.FDT.median(),
                             S_proc=d.S_proc.median()))
        DIST = pd.concat(dist_rows)
        DIST.to_csv(R.out(RES / "gcm_skill_by_district.csv"), index=False)
        T = pd.DataFrame(rows).set_index("model")
        crit = ["KGE_P", "KGE_ET0", "PSS", "S_proc"]
        Z = (T[crit] - T[crit].min()) / (T[crit].max() - T[crit].min())
        T["CP_distance"] = np.sqrt(((1 - Z) ** 2).mean(1))
        T["CP_rank"] = T.CP_distance.rank().astype(int)
        # independence
        feats = []
        for k in ("Pann", "D50", "CDD", "ET0ann"):
            A = pd.DataFrame({m: PM[m][k] for m in M})
            feats.append((A - A.values.mean()) / A.values.std())
        F = pd.concat(feats)                                # (4*160, models)
        S = np.sqrt(((F.values[:, :, None] - F.values[:, None, :]) ** 2).mean(0))
        sigS = np.median(S[np.triu_indices(len(M), 1)])
        sigD = T.CP_distance.median()
        wq = np.exp(-(T.CP_distance.values / sigD) ** 2)
        ind = 1 + (np.exp(-(S / sigS) ** 2).sum(1) - 1)
        w = wq / ind
        T["w_skill"] = wq / wq.sum(); T["independence_denominator"] = ind; T["weight"] = w / w.sum()
        T = T.sort_values("CP_rank")
        T.to_csv(R.out(RES / "gcm_skill_weights.csv"))
        pd.DataFrame(S, index=M, columns=M).to_csv(R.out(RES / "gcm_intermodel_distance.csv"))
        print(T.round(3).to_string())
        update_key_numbers({"GCM_n": len(M), "GCM_best": T.index[0], "GCM_worst": T.index[-1],
                            "GCM_weight_max": float(T.weight.max()), "GCM_weight_min": float(T.weight.min()),
                            "GCM_effective_n": float(1 / (T.weight ** 2).sum()),
                            "GCM_KGE_P_median": float(T.KGE_P.median()), "GCM_KGE_ET0_median": float(T.KGE_ET0.median()),
                            "GCM_PSS_median": float(T.PSS.median()), "GCM_Sproc_median": float(T.S_proc.median()),
                            "obs_D50_median": float(OBS.D50.median()), "obs_CDD_median": float(OBS.CDD.median()),
                            "obs_FDY_per_decade_median": float(10 * OBS.FDY.median()),
                            "obs_FDT_per_decade_median": float(10 * OBS.FDT.median())})
        R.note(f"Top-3 by compromise programming: {', '.join(T.index[:3])}; effective ensemble size "
               f"{1 / (T.weight ** 2).sum():.1f} of {len(M)}")
        R.note("Evaluation uses raw NEX-GDDP-CMIP6 (already BCSD-adjusted by NASA against GMFD); 06 then applies daily QDM.")
