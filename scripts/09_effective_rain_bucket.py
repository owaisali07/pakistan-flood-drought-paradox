"""09 - Effective rainfall and modelled soil moisture (H3, mechanisms M3 + M4).

Runoff function: Paper 9's observed runoff-ratio model, refitted here from Paper 9's event catalogue with exactly its
specification (mixed model, district random intercept):
    logit(RR) = b0 + b1 z(antecedent SSI) + b2 z(intensity) + b3 z(clay) + b4 z(cropland) + u_d
Daily application: R_t = RR(P_t, z_{t-1}) P_t with intensity = P_t and the antecedent wetness z_{t-1} = standardised
relative saturation S_{t-1}/S_max (day-of-year climatology of the observation-forced run, held fixed in projections).
Bucket: I_t = P_t - R_t;  ET_a = ET0_t S_{t-1}/S_max;  S_t = min(S_max, max(0, S_{t-1} + I_t - ET_a)).
EF = sum(I)/sum(P). Modelled SSI = Gringorten-standardised monthly mean S (baseline 1985-2014 of each run).
Calibration (per district, 1985-2014): S_max = k x AWC-prior (k grid) and a logit intercept shift d (grid), maximising
KGE of modelled vs ERA5-Land (0-100 cm) monthly SSI-3, with FORCING-CONSISTENT inputs (ERA5-Land precipitation, the
rainfall that produced the target soil moisture, + ERA5-Land Hargreaves ET0). Skill is then reported both for that
forcing (structural skill) and for CHIRPS forcing (transfer skill, limited by CHIRPS-ERA5-Land rainfall disagreement and
by the 2000s shift in CHIRPS). The relative-saturation climatology used in projections comes from the CHIRPS-forced run,
because projections are QDM-mapped to CHIRPS. Split-sample: calibrate 1985-1999, evaluate 2000-2014; out-of-sample 2015-25.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from p10common import (BASE, CFG, PROC, RAW, RES, Run, bucket_run, doy_index, dtable, ensemble_table, kge_anom, load_bc,
                       load_obs_pr, npsi, runs, run_window_values, update_key_numbers, PC, spei)

ANN = PROC / "annual"
BK = CFG["bucket"]
DSHIFT = np.array([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5])


def fit_rr():
    D = dtable()
    EV = pd.read_parquet(RAW / "paper9_processed" / "M3_event_catalogue.parquet")
    EV["clay"] = EV.pcode.map(D.clay); EV["cropland"] = EV.pcode.map(D.cropland_frac)
    ev = EV.dropna(subset=["RR", "ant_SSI", "intensity", "clay", "cropland"]).copy()
    ev = ev[(ev.RR >= 0) & (ev.RR <= 1)]
    sc = {}
    for v in ["ant_SSI", "intensity", "clay", "cropland"]:
        sc[v] = (ev[v].mean(), ev[v].std())
        ev[f"z_{v}"] = (ev[v] - sc[v][0]) / sc[v][1]
    ev["logit_RR"] = np.log((ev.RR + 0.005) / (1 - ev.RR + 0.005))
    mm = smf.mixedlm("logit_RR ~ z_ant_SSI + z_intensity + z_clay + z_cropland", ev, groups=ev["pcode"]).fit(reml=True)
    re = pd.Series({k: v.iloc[0] for k, v in mm.random_effects.items()}).reindex(D.index).fillna(0.0)
    fe = mm.params
    zc = (D.clay - sc["clay"][0]) / sc["clay"][1]; zk = (D.cropland_frac - sc["cropland"][0]) / sc["cropland"][1]
    a_d = fe["Intercept"] + fe["z_clay"] * zc + fe["z_cropland"] * zk + re
    return mm, sc, a_d, len(ev)


def rel_clim(S, smax, idx):
    """Day-of-year mean/sd of relative saturation over the baseline (31-day smoothed), expanded to idx."""
    rel = pd.DataFrame(S / smax[None, :], index=idx)
    b = rel[(idx.year >= BASE[0]) & (idx.year <= BASE[1])]
    d = doy_index(b.index)
    mu = b.groupby(d).mean(); sd = b.groupby(d).std()
    ext = lambda x: pd.concat([x.iloc[-15:], x, x.iloc[:15]]).rolling(31, center=True, min_periods=1).mean().iloc[15:-15]
    mu, sd = ext(mu).values, np.maximum(ext(sd).values, 0.02)
    return mu, sd


def run_bucket(P, E, prm, clim=None, ssi_on=True):
    """P, E DataFrames (same index). prm: dict of per-district arrays. clim: (mu_doy, sd_doy) or None (two-pass)."""
    idx = P.index; nd = P.shape[1]
    Pv, Ev = np.ascontiguousarray(P.values, dtype=np.float64), np.ascontiguousarray(E.values, dtype=np.float64)
    di = doy_index(idx)
    b_ssi = prm["b_ssi"] if ssi_on else np.zeros(nd)
    if clim is None:
        z0 = np.zeros((len(idx), nd)); one_ = np.ones((len(idx), nd))
        S, _, _ = bucket_run(Pv, Ev, prm["smax"], prm["a"], np.zeros(nd), prm["b_int"], prm["mu_int"], prm["sd_int"],
                             z0, one_, BK["rr_cap"], np.full(nd, 0.5))
        clim = rel_clim(S, prm["smax"], idx)
    mu, sd = clim
    S, R, Dr = bucket_run(Pv, Ev, prm["smax"], prm["a"], b_ssi, prm["b_int"], prm["mu_int"], prm["sd_int"],
                          np.ascontiguousarray(mu[di]), np.ascontiguousarray(sd[di]), BK["rr_cap"], np.full(nd, 0.5))
    return S, R, Dr, clim


def ssi3_from_S(S, idx, cols, base=None):
    Sm = pd.DataFrame(S, index=idx, columns=cols).resample("MS").mean()
    return npsi(Sm, 3, base=base), Sm


def project(args):
    m, s, force, prm_file, smax_scale, tag, ssi_on = args
    f = ANN / f"{m}_{s}_bucket{tag}.parquet"
    if f.exists() and not force:
        return m, s
    z = pd.read_pickle(prm_file)
    prm = dict(z["prm"]); prm["smax"] = prm["smax"] * smax_scale
    clim = z["clim"] if smax_scale == 1.0 and ssi_on else None
    P = load_bc("pr", m, s).astype("float64"); E = load_bc("et0", m, s).astype("float64")
    j = P.index.intersection(E.index); P, E = P.loc[j].fillna(0), E.loc[j].ffill().fillna(0)
    if clim is not None:
        clim = (clim[0], clim[1])
    S, R, Dr, _ = run_bucket(P, E, prm, clim, ssi_on)
    ssi3, Sm = ssi3_from_S(S, P.index, P.columns)
    yr = P.index.year
    I = P.values - R
    ann = lambda X: pd.DataFrame(X, index=P.index, columns=P.columns).groupby(yr).sum()
    Pa, Ia, Ra, Da = ann(P.values), ann(I), ann(R), ann(Dr)
    jj = P.index.month.isin([6, 7, 8, 9])
    Ijjas = pd.DataFrame(np.where(jj[:, None], I, 0), index=P.index, columns=P.columns).groupby(yr).sum()
    Djjas = pd.DataFrame(np.where(jj[:, None], Dr, 0), index=P.index, columns=P.columns).groupby(yr).sum()
    out = {"EF": Ia / Pa.replace(0, np.nan), "EF_root": (Ia - Da) / Pa.replace(0, np.nan), "I": Ia, "R": Ra, "Drain": Da,
           "I_jjas": Ijjas, "Drain_jjas": Djjas, "ssi_drought_months": (ssi3 <= -1).groupby(ssi3.index.year).sum(),
           "S_mean": Sm.groupby(Sm.index.year).mean()}
    # full Paper 9 drought definition (SPEI-3 or SSI-3) -> agricultural FDY
    sp = pd.read_parquet(PROC / "spei" / f"{m}_{s}.parquet")["SPEI3"].astype("float64")
    ssi3 = ssi3.reindex(sp.index)
    from p10common import flood_drought_states, fdy_table
    fl, dr = flood_drought_states(P, sp, ssi3)
    fdy, nf, nd = fdy_table(fl, dr)
    out["FDY_full"] = fdy; out["drought_months_full"] = nd
    pd.concat(out, axis=1).loc[1951:2100].astype("float32").to_parquet(f)
    if tag == "":
        ssi3.astype("float32").to_frame().to_parquet(PROC / "ssi" / f"{m}_{s}.parquet") if False else \
            ssi3.astype("float32").to_parquet(PROC / "ssi" / f"{m}_{s}.parquet")
    return m, s


if __name__ == "__main__":
    with Run("09_effective_rain_bucket") as R:
        D = dtable(); PCs = PC(); nd = len(PCs)
        R.inp(RAW / "paper9_processed" / "M3_event_catalogue.parquet"); R.inp(PROC / "districts.csv")
        mm, sc, a_d, nev = fit_rr()
        coef = pd.DataFrame({"coef": mm.params, "se": mm.bse, "p": mm.pvalues})
        coef.to_csv(R.out(RES / "bucket_rr_function.csv"))
        p9 = pd.read_csv(RAW / "paper9_processed" / "tables" / "Table_M3_runoff_ratio_mixedlm.csv", index_col=0)
        R.inp(RAW / "paper9_processed" / "tables" / "Table_M3_runoff_ratio_mixedlm.csv")
        R.note(f"RR refit on {nev} Paper 9 events; slopes vs Paper 9 table: " + ", ".join(
            f"{v} {coef.loc[v,'coef']:.4f} (P9 {p9.loc[v,'coef']:.4f})" for v in p9.index))

        # ---------------- observed forcing and target
        Po = load_obs_pr("CHIRPS")
        obs = pd.read_parquet(PROC / "obs_daily.parquet")
        Eo = obs["et0_hg"][PCs].astype("float64").reindex(Po.index).ffill()
        SM = pd.read_parquet(RAW / "paper9_processed" / "era5land_sm_ro_district_daily.parquet")["sm_rz"][PCs]
        R.inp(RAW / "paper9_processed" / "era5land_sm_ro_district_daily.parquet")
        tgt = npsi(SM.resample("MS").mean(), 3)
        tgt1 = npsi(SM.resample("MS").mean(), 1)
        base = dict(a=a_d.values.astype(float), b_ssi=np.full(nd, mm.params["z_ant_SSI"]),
                    b_int=np.full(nd, mm.params["z_intensity"]), mu_int=np.full(nd, sc["intensity"][0]),
                    sd_int=np.full(nd, sc["intensity"][1]), smax0=D.smax_prior_mm.values.astype(float))
        # ---------------- calibration grid
        cal_sl, val_sl = slice(f"{BASE[0]}", f"{BASE[1]}"), None
        Pe5 = pd.read_parquet(RAW / "paper9_processed" / "era5land_district_daily.parquet")["pr_e5"][PCs].astype("float64")
        Pcal = Pe5.reindex(Po.index).fillna(0.0).clip(lower=0)
        R.note("Bucket calibration forcing: ERA5-Land precipitation (forcing-consistent with the ERA5-Land SSI target).")
        grid = []
        for k in BK["smax_multipliers"]:
            for dsh in DSHIFT:
                prm = dict(base, smax=base["smax0"] * k, a=base["a"] + dsh)
                S, Rr, Dr, clim = run_bucket(Pcal, Eo, prm)
                s3, _ = ssi3_from_S(S, Po.index, PCs)
                s3c, t3c = s3.loc[cal_sl], tgt.loc[cal_sl]
                kg = np.array([kge_anom(s3c[c], t3c[c]) for c in PCs])
                k1 = np.array([kge_anom(s3c[c], t3c[c]) for c in PCs])
                h1 = s3.loc["1985":"1999"]; h2 = s3.loc["2000":"2014"]
                kg_a = np.array([kge_anom(h1[c], tgt.loc["1985":"1999", c]) for c in PCs])
                kg_b = np.array([kge_anom(h2[c], tgt.loc["2000":"2014", c]) for c in PCs])
                rf = (Rr[(Po.index.year >= BASE[0]) & (Po.index.year <= BASE[1])].sum(0) /
                      Pcal.loc[cal_sl].sum().values)
                grid.append(dict(k=k, d=dsh, kge=kg, kge_a=kg_a, kge_b=kg_b, runoff_frac=rf))
                print(f"  k={k:4.2f} d={dsh:+.1f}: median KGE(SSI-3) {np.nanmedian(kg):.3f}", flush=True)
        KG = np.array([g["kge"] for g in grid])                     # (ncombo, nd)
        best = np.nanargmax(np.where(np.isfinite(KG), KG, -9), axis=0)
        KA = np.array([g["kge_a"] for g in grid]); KB = np.array([g["kge_b"] for g in grid])
        best_a = np.nanargmax(np.where(np.isfinite(KA), KA, -9), axis=0)
        kge_split = KB[best_a, np.arange(nd)]
        kk = np.array([grid[i]["k"] for i in best]); dd = np.array([grid[i]["d"] for i in best])
        prm = dict(base, smax=base["smax0"] * kk, a=base["a"] + dd)
        Se, _, _, _ = run_bucket(Pcal, Eo, prm)                       # forcing-consistent (structural) skill
        s3e = ssi3_from_S(Se, Po.index, PCs)[0]
        S, Rr, Dr, clim = run_bucket(Po, Eo, prm)                     # CHIRPS forcing; clim used in projections
        s3, _ = ssi3_from_S(S, Po.index, PCs)
        s1 = ssi3_from_S(S, Po.index, PCs)[1]
        s1 = npsi(s1, 1)
        CAL = pd.DataFrame({"smax_mm": prm["smax"], "smax_prior_mm": base["smax0"], "k": kk, "logit_shift": dd,
                            "a_rr": prm["a"],
                            "KGE_SSI3": [kge_anom(s3e.loc[cal_sl, c], tgt.loc[cal_sl, c]) for c in PCs],
                            "r_SSI3": [s3e.loc[cal_sl, c].corr(tgt.loc[cal_sl, c]) for c in PCs],
                            "KGE_SSI3_split_2000_2014": kge_split,
                            "KGE_SSI3_oos_2015_2025": [kge_anom(s3e.loc["2015":"2025", c], tgt.loc["2015":"2025", c]) for c in PCs],
                            "KGE_SSI3_chirps": [kge_anom(s3.loc[cal_sl, c], tgt.loc[cal_sl, c]) for c in PCs],
                            "r_SSI3_chirps": [s3.loc[cal_sl, c].corr(tgt.loc[cal_sl, c]) for c in PCs],
                            "KGE_SSI1_chirps": [kge_anom(s1.loc[cal_sl, c], tgt1.loc[cal_sl, c]) for c in PCs],
                            "KGE_SSI3_chirps_oos_2015_2025": [kge_anom(s3.loc["2015":"2025", c], tgt.loc["2015":"2025", c]) for c in PCs],
                            "r_SSI3_chirps_oos_2015_2025": [s3.loc["2015":"2025", c].corr(tgt.loc["2015":"2025", c]) for c in PCs],
                            "runoff_frac_model": Rr[(Po.index.year >= BASE[0]) & (Po.index.year <= BASE[1])].sum(0) /
                            Po.loc[cal_sl].sum().values}, index=PCs)
        ro = pd.read_parquet(RAW / "paper9_processed" / "era5land_sm_ro_district_daily.parquet")["ro"][PCs].loc[cal_sl].sum()
        pe5 = obs["et0_hg"].iloc[:0]  # placeholder (not used)
        e5p = pd.read_parquet(RAW / "paper9_processed" / "era5land_district_daily.parquet")["pr_e5"][PCs].loc[cal_sl].sum()
        CAL["runoff_frac_era5l"] = (ro / e5p).values
        I_obs = Po.values - Rr
        yrs = Po.index.year
        bsel = (yrs >= BASE[0]) & (yrs <= BASE[1])
        CAL["EF_obs_1985_2014"] = I_obs[bsel].sum(0) / Po.values[bsel].sum(0)
        CAL = CAL.join(D[["district", "province"]])
        CAL.to_csv(R.out(RES / "bucket_calibration.csv"))
        pd.to_pickle({"prm": {k_: v for k_, v in prm.items() if k_ != "smax0"}, "clim": clim}, PROC / "bucket_params.pkl")
        R.out(PROC / "bucket_params.pkl")
        med = CAL.KGE_SSI3.median()
        R.note(f"Bucket calibration (1985-2014, ERA5-Land forcing) KGE(SSI-3) median {med:.3f} (IQR {CAL.KGE_SSI3.quantile(.25):.2f}-"
               f"{CAL.KGE_SSI3.quantile(.75):.2f}); {int((CAL.KGE_SSI3 >= BK['kge_target']).sum())}/160 districts >= "
               f"{BK['kge_target']}; split-sample (cal 1985-99 -> 2000-14) median {np.nanmedian(kge_split):.3f}; "
               f"out-of-sample 2015-2025 median {CAL.KGE_SSI3_oos_2015_2025.median():.3f}. CHIRPS forcing: KGE(SSI-3) "
               f"median {CAL.KGE_SSI3_chirps.median():.3f}, r {CAL.r_SSI3_chirps.median():.3f}; 2015-25 KGE "
               f"{CAL.KGE_SSI3_chirps_oos_2015_2025.median():.3f} (r {CAL.r_SSI3_chirps_oos_2015_2025.median():.3f}; the drop "
               f"is a mean wet bias from the CHIRPS 2000s shift)")
        if med < BK["kge_target"]:
            R.note("FLAG: median bucket KGE below the 0.6 target - see bucket_calibration.csv and the S_max sensitivity (14).")
        update_key_numbers({"BUCKET_KGE_SSI3_median": float(med), "BUCKET_KGE_SSI3_p25": float(CAL.KGE_SSI3.quantile(.25)),
                            "BUCKET_n_districts_kge_ge_target": int((CAL.KGE_SSI3 >= BK["kge_target"]).sum()),
                            "BUCKET_KGE_SSI3_split_median": float(np.nanmedian(kge_split)),
                            "BUCKET_KGE_SSI3_oos_median": float(CAL.KGE_SSI3_oos_2015_2025.median()),
                            "BUCKET_KGE_SSI3_chirps_median": float(CAL.KGE_SSI3_chirps.median()),
                            "BUCKET_r_SSI3_chirps_median": float(CAL.r_SSI3_chirps.median()),
                            "BUCKET_KGE_SSI3_chirps_oos_median": float(CAL.KGE_SSI3_chirps_oos_2015_2025.median()),
                            "BUCKET_r_SSI3_chirps_oos_median": float(CAL.r_SSI3_chirps_oos_2015_2025.median()),
                            "BUCKET_KGE_SSI1_chirps_median": float(CAL.KGE_SSI1_chirps.median()),
                            "BUCKET_r_SSI3_median": float(CAL.r_SSI3.median()),
                            "BUCKET_EF_obs_median": float(CAL.EF_obs_1985_2014.median()),
                            "BUCKET_smax_median_mm": float(CAL.smax_mm.median()),
                            "RR_n_events": int(nev), "RR_coef_antSSI": float(mm.params["z_ant_SSI"]), "RR_coef_intensity": float(mm.params["z_intensity"]),
                            "BUCKET_pass_kge_target": bool(med >= BK["kge_target"])})

        # ---------------- projections
        (PROC / "ssi").mkdir(exist_ok=True)
        RU = runs()
        jobs = [(m, s, R.force, PROC / "bucket_params.pkl", 1.0, "", True) for m, s in RU]
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            list(ex.map(project, jobs))
        R.out(ANN)
        VARS = ["EF", "EF_root", "I", "I_jjas", "Drain", "ssi_drought_months", "FDY_full", "drought_months_full", "S_mean"]
        per = {v: {} for v in VARS}
        for m, s in RU:
            A = pd.read_parquet(ANN / f"{m}_{s}_bucket.parquet")
            for v in VARS:
                per[v][(m, s)] = run_window_values(A[v].astype("float64"), m, s)
        pd.to_pickle(per, PROC / "bucket_window_values.pkl"); R.out(PROC / "bucket_window_values.pkl")
        T = pd.concat([ensemble_table(per[v], v, rel=v in ("I", "I_jjas", "Drain")) for v in VARS], ignore_index=True)
        T.to_csv(R.out(RES / "bucket_changes.csv"), index=False)

        # ---------------- H3 classification: wetter yet drier (modelled SSI)
        PX = pd.read_csv(RES / "paradox_indicator_changes.csv")
        pr_ = PX[PX["index"] == "prcptot"].set_index(["window", "scenario", "pcode"])
        bt = lambda v: T[T["index"] == v].set_index(["window", "scenario", "pcode"])
        ssi, ef = bt("ssi_drought_months"), bt("EF")
        H3 = pd.DataFrame({"d_prcptot_pct": pr_["median"], "prcptot_up": pr_.robust_up, "prcptot_agree": pr_.agreement,
                           "d_ssi_drought_months": ssi["median"], "ssi_up": ssi.robust_up, "ssi_agree": ssi.agreement,
                           "d_EF": ef["median"], "EF_down": ef.robust_down, "EF_agree": ef.agreement}).dropna(subset=["d_EF"])
        H3["wetter_yet_drier"] = H3.prcptot_up.astype(bool) & H3.ssi_up.astype(bool)
        H3["wetter_yet_drier_likely"] = (H3.d_prcptot_pct > 0) & (H3.d_ssi_drought_months > 0) & \
            (H3.prcptot_agree >= 0.66) & (H3.ssi_agree >= 0.66)
        H3["wetter_less_effective"] = (H3.d_prcptot_pct > 0) & H3.EF_down.astype(bool)
        H3 = H3.reset_index().merge(D[["district", "province"]], left_on="pcode", right_index=True)
        H3.to_csv(R.out(RES / "H3_wetter_yet_drier.csv"), index=False)
        k = {}
        for (w, sc), g in H3.groupby(["window", "scenario"]):
            tag = f"{w}_{sc}" if sc != "gwl" else w
            k[f"H3_{tag}_n_wetter_yet_drier"] = int(g.wetter_yet_drier.sum())
            k[f"H3_{tag}_n_wetter_yet_drier_likely"] = int(g.wetter_yet_drier_likely.sum())
            k[f"H3_{tag}_n_EF_robust_down"] = int(g.EF_down.sum())
            k[f"H3_{tag}_n_wetter_less_effective"] = int(g.wetter_less_effective.sum())
            k[f"H3_{tag}_median_d_EF_pctpts"] = float(100 * g.d_EF.median())
            k[f"H3_{tag}_median_d_ssi_drought_months"] = float(g.d_ssi_drought_months.median())
            k[f"H3_{tag}_n_ssi_robust_up"] = int(g.ssi_up.sum())
            k[f"H3_{tag}_wetter_yet_drier_provinces"] = g[g.wetter_yet_drier].province.value_counts().to_dict()
        update_key_numbers(k)
        print(H3.groupby(["window", "scenario"])[["wetter_yet_drier", "wetter_yet_drier_likely", "EF_down"]].sum())
