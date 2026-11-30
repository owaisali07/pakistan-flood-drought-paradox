"""14 - Uncertainty partition and sensitivity suite.

A. Hawkins & Sutton (2009) partition of annual district (and national area-mean) series into model, scenario and
   internal-variability fractions: 4th-order polynomial fits 1950-2100 of anomalies vs 1985-2014 per run; internal =
   multi-run mean residual variance; model = mean over scenarios of the across-model variance of the fits; scenario =
   variance of the two scenario multi-model means.
B. Sensitivities of the headline counts (paradox and wetter-yet-drier districts at +2 / +3 C, storyline PR):
   observational reference (ERA5-Land instead of CHIRPS for the QDM target), ET0 method (observed HG vs PM comparison;
   projected PET change damped by 50% as a stylised PM-like bound; PET-free SPI), thresholds (drought -1.5; agreement
   66% / 90%; FDR 0.10), bucket S_max +/-25%, runoff-function form (no antecedent feedback; constant RR), model weighting
   (equal vs skill/independence), vulnerability weighting (equal vs PCA).
C. Hotspot rank stability across GCMs (Spearman of each model's 2050 SSP2-4.5 risk ranking vs the ensemble) and
   bootstrap (models resampled) 90% CIs for paradox / wetter-yet-drier counts.
"""
import os
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats

from p10common import (BASE, CFG, PROC, RAW, RES, SEED, Run, annual_m1, area_mean, dtable, load_bc, model_weights,
                       monthly_sum, robust_change, runs, run_window_values, spei, update_key_numbers, windows_for, PC)

ANN = PROC / "annual"
SENS = PROC / "sensitivity"
SENS.mkdir(exist_ok=True)
WINS = ["gwl2.0", "gwl3.0"]


# ------------------------------------------------------------------ helpers
def gwl_deltas(per_run, w, rel=False):
    d = {}
    for (m, s), T in per_run.items():
        if w in T.index:
            b = T.loc["base"]
            x = (T.loc[w] / b.replace(0, np.nan) - 1) * 100 if rel else T.loc[w] - b
            d.setdefault(m, []).append(x.values)
    ms = sorted(d)
    return ms, np.vstack([np.nanmean(np.vstack(d[m]), 0) for m in ms])


def flags(per_run, v, w, weights=None, rel=False, agree=None, alpha=None):
    ms, X = gwl_deltas(per_run, v if False else w, rel) if False else gwl_deltas(per_run[v], w, rel)
    ww = None if weights is None else weights.reindex(ms).fillna(weights.min()).values
    rc = robust_change(X, ww, agree, alpha)
    return rc


def classify(per, w, weights="default", agree=None, alpha=None, drought_key="drought_months"):
    W = model_weights() if isinstance(weights, str) else weights
    f = {v: flags(per, v, w, W, v in ("Rx5day", "R95pTOT", "prcptot"), agree, alpha)
         for v in ("Rx5day", "R95pTOT", "CDD", drought_key, "prcptot")}
    fu = f["Rx5day"]["robust_up"] | f["R95pTOT"]["robust_up"]
    du = f[drought_key]["robust_up"] | f["CDD"]["robust_up"]
    return dict(paradox=int((fu & du).sum()), wetter_only=int((fu & ~du).sum()), drier_only=int((~fu & du).sum()),
                wetter_yet_drier_spei=int((f["prcptot"]["robust_up"] & f[drought_key]["robust_up"]).sum()))


def wyd_ssi(perb, perp, w, weights="default"):
    W = model_weights() if isinstance(weights, str) else weights
    a = flags(perp, "prcptot", w, W, True); b = flags(perb, "ssi_drought_months", w, W); e = flags(perb, "EF", w, W)
    return dict(wetter_yet_drier_ssi=int((a["robust_up"] & b["robust_up"]).sum()), EF_robust_down=int(e["robust_down"].sum()),
                ssi_robust_up=int(b["robust_up"].sum()), median_dEF_pp=float(100 * np.nanmedian(e["median"])))


# ------------------------------------------------------------------ worker: alternative obs reference / damped PET / -1.5
def alt_run(args):
    m, s = args
    import sys
    sys.path.insert(0, str(PROC.parent / "scripts"))
    from importlib import import_module
    q6 = import_module("06_bias_correction_qdm_daily")
    out = {}
    f = SENS / f"{m}_{s}_alt.parquet"
    if f.exists():
        return m, s
    rng = np.random.default_rng(SEED + zlib.crc32(f"{m}_{s}_alt".encode()) % 10_000)
    PCs = PC()
    O = pd.read_parquet(RAW / "obs_district" / "ERA5L_adj.parquet")[PCs].astype("float64").loc[f"{BASE[0]}":f"{BASE[1]}"]
    X = q6.model_series("pr", m, s)
    corr = q6.qdm(O.values, O.index.month.values, X.values, X.index, BASE, "mult", rng)
    Pa = pd.DataFrame(corr, index=X.index, columns=X.columns)
    E = load_bc("et0", m, s).astype("float64")
    j = Pa.index.intersection(E.index); Pa, E = Pa.loc[j], E.loc[j]
    A = annual_m1(Pa)
    Pm, Em = monthly_sum(Pa), monthly_sum(E)
    s3 = spei(Pm - Em, 3)
    # damped PET change (50%): ET0' = clim_base * (1 + 0.5 * (ET0/clim_base - 1)) on the CHIRPS-QDM precipitation
    P = load_bc("pr", m, s).astype("float64").loc[j]
    Pm0 = monthly_sum(P)
    bm = (Em.index.year >= BASE[0]) & (Em.index.year <= BASE[1])
    cl = Em[bm].groupby(Em[bm].index.month).mean()
    clf = pd.DataFrame(cl.loc[Em.index.month].values, index=Em.index, columns=Em.columns)
    Ed = clf * (1 + 0.5 * (Em / clf - 1))
    s3d = spei(Pm0 - Ed, 3)
    S0 = pd.read_parquet(PROC / "spei" / f"{m}_{s}.parquet")["SPEI3"].astype("float64")
    yr = lambda S, thr: (S <= thr).groupby(S.index.year).sum()
    df = pd.concat({"alt_Rx5day": A["Rx5day"], "alt_R95pTOT": A["R95pTOT"], "alt_CDD": A["CDD"], "alt_prcptot": A["prcptot"],
                    "alt_drought_months": yr(s3, -1), "damped_drought_months": yr(s3d, -1),
                    "thr15_drought_months": yr(S0, -1.5)}, axis=1).loc[1951:2100]
    df.to_parquet(f)
    return m, s


def bucket_variant(args):
    m, s, tag, smax_scale, ssi_on, const_rr = args
    import sys
    sys.path.insert(0, str(PROC.parent / "scripts"))
    from importlib import import_module
    b9 = import_module("09_effective_rain_bucket")
    f = ANN / f"{m}_{s}_bucket{tag}.parquet"
    if f.exists():
        return m, s
    pfile = SENS / "bucket_params_constRR.pkl" if const_rr else PROC / "bucket_params.pkl"
    b9.project((m, s, False, pfile, smax_scale, tag, ssi_on))
    return m, s


# ------------------------------------------------------------------ Hawkins-Sutton
def hs_partition(series: dict, years=(2030, 2050, 2080)):
    """series: {(model, scen): Series(year)} anomalies. Returns dict of fractions per year."""
    t = np.arange(1950, 2101)
    fits, resid = {}, []
    for k, x in series.items():
        x = x.reindex(t)
        ok = np.isfinite(x.values)
        if ok.sum() < 100:
            continue
        c = np.polyfit(t[ok] - 2025, x.values[ok], 4)
        fit = np.polyval(c, t - 2025)
        fits[k] = pd.Series(fit, index=t)
        resid.append(np.nanvar(x.values[ok] - fit[ok]))
    Vint = np.mean(resid)
    out = {}
    for y in years:
        per_s = {}
        for (m, s), f in fits.items():
            per_s.setdefault(s, []).append(f.loc[y])
        M = np.mean([np.var(v) for v in per_s.values()])
        Sv = np.var([np.mean(v) for v in per_s.values()])
        tot = M + Sv + Vint
        out[y] = dict(model=M / tot, scenario=Sv / tot, internal=Vint / tot, total_var=tot)
    return out


if __name__ == "__main__":
    with Run("14_uncertainty_partition") as R:
        PCs = PC(); D = dtable(); RU = runs()
        R.inp(ANN); R.inp(PROC / "spei"); R.inp(RAW / "obs_district" / "ERA5L_adj.parquet")
        per8 = pd.read_pickle(PROC / "paradox_window_values.pkl")
        per9 = pd.read_pickle(PROC / "bucket_window_values.pkl")
        rows = []
        add = lambda var, **kv: rows.append(dict(variant=var, **kv))
        for w in WINS:
            add("reference (CHIRPS, HG-SPEI, weights, 80%/FDR 0.05)", window=w, **classify(per8, w),
                **wyd_ssi(per9, per8, w))

        # ---------------- A. Hawkins-Sutton
        fhs = RES / "uncertainty_partition.csv"
        hsrows = []
        loaders = {"drought_months": ("paradox", "drought_months"), "Rx5day": ("m1", "Rx5day"), "prcptot": ("m1", "prcptot"),
                   "ssi_drought_months": ("bucket", "ssi_drought_months"), "EF": ("bucket", "EF"), "FDY_full": ("bucket", "FDY_full")}
        cache = {}
        for (m, s) in RU:
            cache[(m, s)] = {k: pd.read_parquet(ANN / f"{m}_{s}_{k}.parquet") for k in ("paradox", "m1", "bucket")}
        for var, (src, col) in loaders.items():
            nat, dist = {}, {pc: {} for pc in PCs}
            for k, c in cache.items():
                x = c[src][col].astype("float64")
                an = x - x.loc[BASE[0]:BASE[1]].mean()
                if var in ("Rx5day", "prcptot"):
                    an = 100 * an / x.loc[BASE[0]:BASE[1]].mean()
                nat[k] = area_mean(an)
                for pc in PCs:
                    dist[pc][k] = an[pc]
            for y, fr in hs_partition(nat).items():
                hsrows.append(dict(variable=var, region="Pakistan", year=y, **fr))
            for pc in PCs:
                for y, fr in hs_partition(dist[pc]).items():
                    hsrows.append(dict(variable=var, region=pc, year=y, **fr))
        HS = pd.DataFrame(hsrows)
        HS.to_csv(R.out(fhs), index=False)
        k = {}
        for (v, y), g in HS[HS.region != "Pakistan"].groupby(["variable", "year"]):
            for c in ("model", "scenario", "internal"):
                k[f"HS_{v}_{y}_district_median_{c}"] = float(g[c].median())
        for _, r in HS[HS.region == "Pakistan"].iterrows():
            for c in ("model", "scenario", "internal"):
                k[f"HS_{r.variable}_{r.year}_national_{c}"] = float(r[c])

        # ---------------- B1. alternative obs / damped PET / -1.5 threshold
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            list(ex.map(alt_run, RU))
        alt = {v: {} for v in ("alt_Rx5day", "alt_R95pTOT", "alt_CDD", "alt_prcptot", "alt_drought_months",
                               "damped_drought_months", "thr15_drought_months")}
        for m, s in RU:
            A = pd.read_parquet(SENS / f"{m}_{s}_alt.parquet")
            for v in alt:
                alt[v][(m, s)] = run_window_values(A[v].astype("float64"), m, s)
        perA = {"Rx5day": alt["alt_Rx5day"], "R95pTOT": alt["alt_R95pTOT"], "CDD": alt["alt_CDD"],
                "prcptot": alt["alt_prcptot"], "drought_months": alt["alt_drought_months"]}
        perD = dict(per8, drought_months=alt["damped_drought_months"])
        perT = dict(per8, drought_months=alt["thr15_drought_months"])
        for w in WINS:
            add("obs reference ERA5-Land (adjusted) instead of CHIRPS", window=w, **classify(perA, w))
            add("PET change damped by 50% (stylised PM-like bound)", window=w, **classify(perD, w))
            add("PET-free drought side (SPI-3)", window=w, **classify(per8, w, drought_key="drought_months_spi"))
            add("drought threshold -1.5", window=w, **classify(perT, w))
            add("agreement 66%", window=w, **classify(per8, w, agree=0.66))
            add("agreement 90%", window=w, **classify(per8, w, agree=0.90))
            add("FDR alpha 0.10", window=w, **classify(per8, w, alpha=0.10))
            add("equal model weights", window=w, **classify(per8, w, weights=None), **wyd_ssi(per9, per8, w, weights=None))
        # observed HG vs PM (Paper 9 indices)
        I9 = pd.read_parquet(RAW / "paper9_processed" / "indices_monthly.parquet")
        a, b = I9["SPEI3"][PCs] <= -1, I9["SPEI3_HG"][PCs] <= -1
        k["ET0_obs_SPEI3_PM_vs_HG_drought_month_jaccard"] = float((a & b).values.sum() / (a | b).values.sum())
        yrs_ = I9.index.year
        tr = lambda X: np.polyfit(np.unique(yrs_), X.groupby(yrs_).sum().mean(1).values, 1)[0] * 10
        k["ET0_obs_drought_month_trend_PM_per_decade"] = float(tr(a)); k["ET0_obs_drought_month_trend_HG_per_decade"] = float(tr(b))
        R.note(f"Observed 1981-2025: PM vs HG SPEI-3 drought months Jaccard agreement "
               f"{k['ET0_obs_SPEI3_PM_vs_HG_drought_month_jaccard']:.2f}; district-mean drought-month trend PM "
               f"{k['ET0_obs_drought_month_trend_PM_per_decade']:+.2f} vs HG {k['ET0_obs_drought_month_trend_HG_per_decade']:+.2f} per decade")

        # ---------------- B2. bucket variants
        variants = [("_smax075", 0.75, True, False), ("_smax125", 1.25, True, False), ("_noSSIfb", 1.0, False, False),
                    ("_constRR", 1.0, True, True)]
        z = pd.read_pickle(PROC / "bucket_params.pkl")
        prm = dict(z["prm"])
        # constant RR = baseline-mean runoff ratio of the calibrated model (logit of mean RR), no intensity / SSI terms
        cal = pd.read_csv(RES / "bucket_calibration.csv", index_col=0)
        rr = cal.runoff_frac_model.reindex(PCs).clip(1e-3, 0.9).values
        prm["a"] = np.log(rr / (1 - rr)); prm["b_int"] = np.zeros_like(rr); prm["b_ssi"] = np.zeros_like(rr)
        pd.to_pickle({"prm": prm, "clim": z["clim"]}, SENS / "bucket_params_constRR.pkl")
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            list(ex.map(bucket_variant, [(m, s, t, sc, so, cr) for t, sc, so, cr in variants for m, s in RU]))
        labels = {"_smax075": "S_max -25%", "_smax125": "S_max +25%", "_noSSIfb": "RR without antecedent-SSI feedback",
                  "_constRR": "constant runoff ratio (no intensity / SSI dependence)"}
        for t, *_ in variants:
            pb = {v: {} for v in ("EF", "ssi_drought_months")}
            for m, s in RU:
                A = pd.read_parquet(ANN / f"{m}_{s}_bucket{t}.parquet")
                for v in pb:
                    pb[v][(m, s)] = run_window_values(A[v].astype("float64"), m, s)
            for w in WINS:
                add(labels[t], window=w, **wyd_ssi(pb, per8, w))

        # ---------------- B3. vulnerability weighting + C. hotspot rank stability
        RK = pd.read_csv(RES / "risk_district.csv")
        r50 = RK[(RK.scenario == "ssp245") & (RK.epoch == "2050")].set_index("pcode").reindex(PCs)
        rho_v = stats.spearmanr(r50.R, r50.R_equalV).correlation
        top = lambda s_: set(s_.sort_values(ascending=False).index[:20])
        k["SENS_risk_equalV_spearman"] = float(rho_v)
        k["SENS_risk_equalV_top20_overlap"] = len(top(r50.R) & top(r50.R_equalV))
        HZ = pd.read_parquet(PROC / "hazard_per_model.parquet")
        hz = HZ[(HZ.scenario == "ssp245") & (HZ.epoch == "2050")]
        hl, hh = RK.H.min(), RK.H.max()
        rhos, ov = [], []
        for m, g in hz.groupby("model"):
            Hm = ((g.set_index("pcode").H_raw.reindex(PCs) - hl) / (hh - hl))
            Rm = Hm * r50.E * r50.V
            rhos.append(stats.spearmanr(Rm, r50.R, nan_policy="omit").correlation)
            ov.append(len(top(Rm) & top(r50.R)))
        k["SENS_hotspot_rank_spearman_median"] = float(np.median(rhos)); k["SENS_hotspot_rank_spearman_min"] = float(np.min(rhos))
        k["SENS_hotspot_top20_overlap_median"] = float(np.median(ov))
        pd.DataFrame({"model": sorted(hz.model.unique()), "spearman_vs_ensemble": rhos, "top20_overlap": ov}).to_csv(
            R.out(RES / "hotspot_rank_stability.csv"), index=False)

        # ---------------- C2. bootstrap CIs (models resampled)
        rng = np.random.default_rng(SEED)
        boot = []
        Wt = model_weights()
        for w in WINS:
            dd = {}
            for v in ("Rx5day", "R95pTOT", "CDD", "drought_months", "prcptot"):
                dd[v] = gwl_deltas(per8[v], w, v in ("Rx5day", "R95pTOT", "prcptot"))
            ms = dd["Rx5day"][0]
            bb = {v: gwl_deltas(per9[v], w) for v in ("ssi_drought_months", "EF")}
            for b in range(200):
                ii = rng.integers(0, len(ms), len(ms))
                fl = {v: robust_change(dd[v][1][ii], Wt.reindex([ms[i] for i in ii]).values) for v in dd}
                fb = {v: robust_change(bb[v][1][ii], Wt.reindex([bb[v][0][i] for i in ii]).values) for v in bb}
                fu = fl["Rx5day"]["robust_up"] | fl["R95pTOT"]["robust_up"]
                du = fl["drought_months"]["robust_up"] | fl["CDD"]["robust_up"]
                boot.append(dict(window=w, b=b, paradox=int((fu & du).sum()),
                                 wetter_yet_drier_ssi=int((fl["prcptot"]["robust_up"] & fb["ssi_drought_months"]["robust_up"]).sum()),
                                 EF_robust_down=int(fb["EF"]["robust_down"].sum())))
        BO = pd.DataFrame(boot)
        BO.to_csv(R.out(RES / "bootstrap_counts.csv"), index=False)
        for w, g in BO.groupby("window"):
            for c in ("paradox", "wetter_yet_drier_ssi", "EF_robust_down"):
                k[f"BOOT_{w}_{c}_p05"] = float(g[c].quantile(0.05)); k[f"BOOT_{w}_{c}_p95"] = float(g[c].quantile(0.95))
        SV = pd.DataFrame(rows)
        SV.to_csv(R.out(RES / "sensitivity_summary.csv"), index=False)
        print(SV.to_string())
        for _, r in SV.iterrows():
            tag = r.variant.split(" (")[0].replace(" ", "_").replace("%", "pct").replace("-", "m").replace("/", "_")[:40]
            for c in ("paradox", "wetter_yet_drier_ssi", "EF_robust_down"):
                if c in r and pd.notna(r[c]):
                    k[f"SENS_{r.window}_{tag}_{c}"] = int(r[c])
        update_key_numbers(k)
        print(HS[HS.region == "Pakistan"].round(3).to_string())
