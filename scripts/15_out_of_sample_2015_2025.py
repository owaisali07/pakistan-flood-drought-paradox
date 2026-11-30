"""15 - Out-of-sample check: SSP2-4.5 ensemble (QDM, 33 GCMs) vs observed 2015-2025 paradox metrics.

Observed reference: CHIRPS + ERA5-Land Hargreaves ET0 (indices standardised on 1985-2014, as for every run).
Per district, 2015-2025 means of D50, CDD, Rx5day, PRCPTOT, SPEI-3 drought months, FDY (SPEI-only definition) and
the change from 1985-2014. Tests: (i) coverage - share of districts whose observed value lies within the ensemble
5-95% range; (ii) spatial correlation of the ensemble median with the observations; (iii) the 2022 -> 2024-25
sequence: probability (share of models) of at least one storyline event in monsoon years 2015-2022 vs the observed
occurrence, with Brier scores against the baseline-climatology forecast.
Free-running GCMs are not phase-synchronised with observed variability (ENSO etc.), so (i) is the appropriate test.
"""
import numpy as np
import pandas as pd

from p10common import (BASE, PROC, RES, Run, annual_m1, dtable, fdy_table, flood_drought_states, load_bc, load_obs_pr,
                       models, update_key_numbers, PC)

OOS = (2015, 2025)


def metrics(P, S3, y0=OOS[0], y1=OOS[1]):
    A = annual_m1(P)
    fl, dr = flood_drought_states(P, S3)
    fdy, nf, nd = fdy_table(fl, dr)
    w = lambda X, a, b: X.loc[a:b].mean()
    out = {}
    for k, X in (("D50", A["D50"]), ("CDD", A["CDD"]), ("Rx5day", A["Rx5day"]), ("prcptot", A["prcptot"]),
                 ("drought_months", nd), ("FDY", fdy)):
        out[k] = w(X, y0, y1)
        out[f"d_{k}"] = w(X, y0, y1) - w(X, *BASE) if k not in ("Rx5day", "prcptot") else \
            100 * (w(X, y0, y1) / w(X, *BASE) - 1)
    return pd.DataFrame(out)


if __name__ == "__main__":
    import importlib, sys
    sys.path.insert(0, str(PROC.parent / "scripts"))
    st = importlib.import_module("11_storyline_probability")
    with Run("15_out_of_sample_2015_2025") as R:
        PCs = PC(); D = dtable()
        R.inp(PROC / "obs_spei_spi.parquet"); R.inp(PROC / "spei"); R.inp(PROC / "qdm" / "pr")
        Po = load_obs_pr("CHIRPS")
        So = pd.read_parquet(PROC / "obs_spei_spi.parquet")["SPEI3"]
        OBS = metrics(Po, So)
        MOD = {}
        for m in models():
            f = PROC / "spei" / f"{m}_ssp245.parquet"
            if not f.exists():
                continue
            P = load_bc("pr", m, "ssp245").astype("float64").loc["1980":"2025"]
            S3 = pd.read_parquet(f)["SPEI3"].astype("float64").loc["1980":"2025"]
            MOD[m] = metrics(P, S3)
        rows = []
        for k in OBS.columns:
            A = pd.DataFrame({m: v[k] for m, v in MOD.items()})
            lo, hi, med = A.quantile(0.05, axis=1), A.quantile(0.95, axis=1), A.median(axis=1)
            inside = (OBS[k] >= lo) & (OBS[k] <= hi)
            rows.append(dict(metric=k, coverage_5_95=float(inside.mean()), spatial_r=float(np.corrcoef(med, OBS[k])[0, 1]),
                             obs_median=float(OBS[k].median()), model_median=float(med.median()),
                             n_models=A.shape[1]))
        OOSV = pd.DataFrame(rows)
        OOSV.to_csv(R.out(RES / "out_of_sample_2015_2025.csv"), index=False)
        print(OOSV.round(3).to_string())

        # ---- storyline sequence 2022 -> 2024-25
        TH = pd.read_csv(RES / "storyline_thresholds.csv", index_col=0).reindex(PCs)
        obs_seq = TH.observed_sequence.astype(bool)
        hit, base = [], []
        for m in MOD:
            S3 = pd.read_parquet(PROC / "spei" / f"{m}_ssp245.parquet")["SPEI3"].astype("float64")
            E = st.events(S3, TH.w_thr.values, TH.d_thr.values)
            hit.append((E.loc[2015:2022].sum() > 0).astype(float).values)
            base.append(E.loc[BASE[0]:BASE[1]].mean().values)
        p_mod = np.mean(hit, 0)                                   # P(>=1 event in 8 monsoon years) under SSP2-4.5
        p_clim = 1 - (1 - np.mean(base, 0)) ** 8                  # baseline-climatology forecast for 8 years
        o = obs_seq.values.astype(float)
        bs_m, bs_c = np.mean((p_mod - o) ** 2), np.mean((p_clim - o) ** 2)
        SEQ = pd.DataFrame({"district": D.district, "province": D.province, "observed_sequence": obs_seq,
                            "p_model_ssp245_2015_2022": p_mod, "p_baseline_climatology": p_clim}, index=PCs)
        SEQ.to_csv(R.out(RES / "out_of_sample_sequence_2022_2025.csv"))
        k = {f"OOS_{r.metric}_coverage": r.coverage_5_95 for r in OOSV.itertuples()}
        k.update({f"OOS_{r.metric}_spatial_r": r.spatial_r for r in OOSV.itertuples()})
        k.update({"OOS_seq_obs_districts": int(obs_seq.sum()),
                  "OOS_seq_p_model_mean_where_observed": float(p_mod[obs_seq].mean()),
                  "OOS_seq_p_model_mean_where_not": float(p_mod[~obs_seq].mean()),
                  "OOS_seq_p_clim_mean_where_observed": float(p_clim[obs_seq].mean()),
                  "OOS_seq_brier_model": float(bs_m), "OOS_seq_brier_climatology": float(bs_c),
                  "OOS_seq_brier_skill": float(1 - bs_m / bs_c)})
        update_key_numbers(k)
        R.note(f"2022->2024-25 sequence observed in {int(obs_seq.sum())} districts; SSP2-4.5 ensemble probability of >=1 such "
               f"event in 2015-2022 monsoons: {p_mod[obs_seq].mean():.2f} where observed vs {p_mod[~obs_seq].mean():.2f} "
               f"elsewhere (baseline climatology {p_clim[obs_seq].mean():.2f}); Brier skill vs climatology {1 - bs_m / bs_c:+.3f}")
