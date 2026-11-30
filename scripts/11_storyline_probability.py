"""11 - Storyline probability ratio (H4) of a 2022 -> 2024-25-type sequence, per district and warming level.

Event in monsoon year y: max JJAS SPEI-3 >= w_d AND, within the following 30 months (Oct y ... Mar y+3), a Rabi
(Oct-Mar) month with SPEI-3 <= d_d.
Thresholds from the observed reference (CHIRPS + ERA5-Land Hargreaves SPEI-3, baseline 1985-2014):
  w_d = clip(observed max JJAS 2022 SPEI-3, +1.0, P98 = +2.054);  d_d = min(observed min Rabi 2024-25 SPEI-3, -1.0).
p0 = pooled multi-model event frequency in 1985-2014; p1 at each warming level (20-year windows, both scenarios pooled
per model) and in each scenario period. PR = p1/p0; 90% CI from 1000 bootstrap resamples of models; waiting time 1/p1.
PR is reported as NA where fewer than 3 baseline events occur across all models (p0 unresolved).
Reference sensitivity: indices are fitted on 1985-2014, so in-sample tail exceedances are slightly under-counted; PR is
also reported against the out-of-fit historical reference 1951-1984 (index "<idx>_vs1951_1984") as a conservative bound.
Hist-nat FAR (optional in the design): SKIPPED - Paper 7's hist-nat pr is on native CMIP6 grids without the same models'
native historical runs, so a like-for-like p_nat/p_hist is not possible with local data.
"""
import numpy as np
import pandas as pd

from p10common import (BASE, CFG, PROC, RES, SEED, Run, area_mean, dtable, load_obs_pr, monthly_sum, runs, spei, spi,
                       windows_for, update_key_numbers, PC)

ST = CFG["storyline"]


def events(S: pd.DataFrame, w_thr, d_thr):
    """Annual event indicator (year x district) for monthly index S."""
    yrs = np.arange(S.index.year.min(), S.index.year.max() - 2)
    out = np.zeros((len(yrs), S.shape[1]), dtype=np.int8)
    valid = np.zeros(len(yrs), dtype=bool)
    mon = S.index.month.values; yy = S.index.year.values
    V = S.values
    for i, y in enumerate(yrs):
        jj = (yy == y) & (mon >= 6) & (mon <= 9)
        after = ((yy == y) & (mon >= 10)) | ((yy > y) & (yy < y + 3)) | ((yy == y + 3) & (mon <= 3))
        rabi = after & ((mon >= 10) | (mon <= 3))
        if jj.sum() < 4 or rabi.sum() < 12:
            continue
        valid[i] = True
        wet = np.nanmax(V[jj], 0) >= w_thr
        dry = np.nanmin(V[rabi], 0) <= d_thr
        out[i] = wet & dry
    return pd.DataFrame(out[valid], index=yrs[valid], columns=S.columns)


if __name__ == "__main__":
    with Run("11_storyline_probability") as R:
        PCs = PC(); D = dtable()
        R.inp(PROC / "obs_daily.parquet"); R.inp(PROC / "spei")
        Po = load_obs_pr("CHIRPS"); Eo = pd.read_parquet(PROC / "obs_daily.parquet")["et0_hg"][PCs].astype("float64")
        Pm, Em = monthly_sum(Po), monthly_sum(Eo.reindex(Po.index))
        so = spei(Pm - Em, 3); po = spi(Pm, 3)
        pd.concat({"SPEI3": so, "SPI3": po}, axis=1).to_parquet(R.out(PROC / "obs_spei_spi.parquet"))
        thr = {}
        for lab, S in (("spei", so), ("spi", po)):
            o22 = S.loc["2022-06":"2022-09"].max()
            o25 = S.loc["2024-10":"2025-03"].min()
            thr[lab] = (o22.clip(ST["wet_floor"], ST["wet_cap_p98"]), np.minimum(o25, ST["dry_cap"]), o22, o25)
        TH = pd.DataFrame({"obs_JJAS2022_SPEI3": thr["spei"][2], "obs_Rabi2024_25_SPEI3": thr["spei"][3],
                           "w_thr": thr["spei"][0], "d_thr": thr["spei"][1], "obs_JJAS2022_SPI3": thr["spi"][2],
                           "obs_Rabi2024_25_SPI3": thr["spi"][3]})
        TH["observed_sequence"] = (TH.obs_JJAS2022_SPEI3 >= 1.0) & (TH.obs_Rabi2024_25_SPEI3 <= -1.0)
        ev_obs = events(so, thr["spei"][0].values, thr["spei"][1].values)
        TH["obs_events_1981_2022"] = ev_obs.loc[:2022].sum()
        TH.to_csv(R.out(RES / "storyline_thresholds.csv"))
        R.note(f"Observed 2022->2024-25 sequence (JJAS-2022 SPEI-3 >= 1 and Rabi 2024-25 SPEI-3 <= -1) in "
               f"{int(TH.observed_sequence.sum())} of 160 districts")

        # ---------------- model event frequencies
        rows = []
        for m, s in runs():
            S = pd.read_parquet(PROC / "spei" / f"{m}_{s}.parquet")
            for lab in ("SPEI3", "SPI3"):
                tl = "spei" if lab == "SPEI3" else "spi"
                E = events(S[lab].astype("float64"), thr[tl][0].reindex(PCs).values, thr[tl][1].reindex(PCs).values)
                for wk, w in list(windows_for(m, s).items()) + [("early", (1951, 1984))]:
                    e = E.loc[w[0]:w[1]]
                    if len(e) < 0.75 * (w[1] - w[0] + 1):
                        continue
                    rows.append(pd.DataFrame({"model": m, "scenario": s, "index": lab, "window": wk, "pcode": PCs,
                                              "n_events": e.sum().values, "n_years": len(e)}))
        EV = pd.concat(rows)
        EV.to_parquet(R.out(PROC / "storyline_event_counts.parquet"))

        rng = np.random.default_rng(SEED)
        out = []
        for lab, bkey in (("SPEI3", "base"), ("SPI3", "base"), ("SPEI3", "early"), ("SPI3", "early")):
            E1 = EV[EV["index"] == lab]
            base = E1[E1.window == bkey].groupby(["model", "pcode"])[["n_events", "n_years"]].mean()  # model-level
            for wk in sorted(set(E1.window) - {"base", "early"}):
                groups = [("gwl", E1[E1.window == wk])] if wk.startswith("gwl") else \
                    [(sc, E1[(E1.window == wk) & (E1.scenario == sc)]) for sc in CFG["scenarios"]]
                for sc, g in groups:
                    fut = g.groupby(["model", "pcode"])[["n_events", "n_years"]].mean()
                    ms = sorted(set(fut.index.get_level_values(0)) & set(base.index.get_level_values(0)))
                    if len(ms) < 5:
                        continue
                    b_e = base.n_events.unstack().reindex(ms)[PCs].values; b_n = base.n_years.unstack().reindex(ms)[PCs].values
                    f_e = fut.n_events.unstack().reindex(ms)[PCs].values; f_n = fut.n_years.unstack().reindex(ms)[PCs].values
                    p0 = b_e.sum(0) / b_n.sum(0); p1 = f_e.sum(0) / f_n.sum(0)
                    pr = np.where(b_e.sum(0) >= 3, p1 / np.where(p0 > 0, p0, np.nan), np.nan)
                    bs = np.empty((1000, len(PCs)))
                    for b in range(1000):
                        ii = rng.integers(0, len(ms), len(ms))
                        q0 = b_e[ii].sum(0) / b_n[ii].sum(0); q1 = f_e[ii].sum(0) / f_n[ii].sum(0)
                        bs[b] = q1 / np.where(q0 > 0, q0, np.nan)
                    lo, hi = np.nanquantile(bs, 0.05, 0), np.nanquantile(bs, 0.95, 0)
                    # national pooled PR
                    P0n, P1n = b_e.sum() / b_n.sum(), f_e.sum() / f_n.sum()
                    bsn = []
                    for b in range(1000):
                        ii = rng.integers(0, len(ms), len(ms))
                        bsn.append((f_e[ii].sum() / f_n[ii].sum()) / (b_e[ii].sum() / b_n[ii].sum()))
                    out.append(pd.DataFrame({"index": lab if bkey == "base" else f"{lab}_vs1951_1984", "window": wk, "scenario": sc, "pcode": PCs, "n_models": len(ms),
                                             "p0": p0, "p1": p1, "PR": pr, "PR_p05": np.where(np.isfinite(pr), lo, np.nan),
                                             "PR_p95": np.where(np.isfinite(pr), hi, np.nan),
                                             "waiting_time_yr": np.where(p1 > 0, 1 / p1, np.inf),
                                             "PR_national": P1n / P0n, "PR_national_p05": np.quantile(bsn, 0.05),
                                             "PR_national_p95": np.quantile(bsn, 0.95), "p0_national": P0n, "p1_national": P1n}))
        PRT = pd.concat(out).merge(D[["district", "province"]], left_on="pcode", right_index=True)
        PRT.to_csv(R.out(RES / "storyline_PR.csv"), index=False)
        k = {}
        for (lab, w, sc), g in PRT.groupby(["index", "window", "scenario"]):
            tag = f"{lab}_{w}_{sc}" if sc != "gwl" else f"{lab}_{w}"
            k[f"H4_{tag}_PR_national"] = float(g.PR_national.iloc[0])
            k[f"H4_{tag}_PR_national_p05"] = float(g.PR_national_p05.iloc[0])
            k[f"H4_{tag}_PR_national_p95"] = float(g.PR_national_p95.iloc[0])
            k[f"H4_{tag}_p0_national"] = float(g.p0_national.iloc[0]); k[f"H4_{tag}_p1_national"] = float(g.p1_national.iloc[0])
            k[f"H4_{tag}_PR_median_district"] = float(g.PR.median())
            k[f"H4_{tag}_n_PR_ge2"] = int((g.PR >= 2).sum())
            k[f"H4_{tag}_n_PR_ge2_robust"] = int(((g.PR >= 2) & (g.PR_p05 > 1)).sum())
            k[f"H4_{tag}_n_PR_gt1_robust"] = int((g.PR_p05 > 1).sum())
            k[f"H4_{tag}_n_PR_defined"] = int(g.PR.notna().sum())
            k[f"H4_{tag}_waiting_time_median_yr"] = float(np.median(g.waiting_time_yr[np.isfinite(g.waiting_time_yr)])) \
                if np.isfinite(g.waiting_time_yr).any() else None
        k["H4_obs_sequence_districts"] = int(TH.observed_sequence.sum())
        update_key_numbers(k)
        R.skip("Hist-nat FAR: Paper 7 hist-nat pr (15 models) is on native CMIP6 grids and the matching native historical "
               "runs are not local; a consistent p_nat/p_hist cannot be formed without downloads. FAR not computed.")
        print(PRT.groupby(["index", "window", "scenario"])[["PR_national", "PR_national_p05", "PR_national_p95"]].first().round(2))
