"""08 - Paradox (co-intensification) classification (H2), FDY, CoI and flood-to-drought transitions.

Per run (QDM P and ET0): SPEI-3 (Hargreaves, log-logistic, baseline 1985-2014 of the run), SPI-3 (PET-free sensitivity).
Annual: drought months (SPEI-3 <= -1), SPI-3 drought months, flood months (SPEI-3 >= 1 and monthly Rx5day > baseline
P95), FDY (>= 1 flood and >= 3 drought months), wet months; plus Rx5day, R95pTOT, CDD, PRCPTOT from 07.
Classification per district, window and scenario (robust = >= 80% sign agreement AND Wilcoxon FDR q < 0.05):
- flood side up   = Rx5day or R95pTOT robustly up;  drought side up = SPEI-3 drought months or CDD robustly up
- paradox = both up; wetter-only = flood up only; drier-only = drought up only; no robust change otherwise
- "wetter yet drier" (SPEI) = PRCPTOT robustly up and SPEI-3 drought months robustly up (H3 uses modelled SSI in 09)
Mapped flooding (Paper 9 flood months) has no projected counterpart and is not used.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from p10common import (BASE, CFG, PROC, RES, Run, dtable, ensemble_table, fdy_table, flood_drought_states, load_bc,
                       monthly_sum, runs, run_window_values, spei, spi, transitions_rate, update_key_numbers, windows_for,
                       PROVS, PC)

ANN = PROC / "annual"
SPD = PROC / "spei"
SPD.mkdir(exist_ok=True)
VARS = ["drought_months", "drought_months_spi", "flood_months", "FDY", "wet_months"]


def one(args):
    m, s, force = args
    fa, fs = ANN / f"{m}_{s}_paradox.parquet", SPD / f"{m}_{s}.parquet"
    if fa.exists() and fs.exists() and not force:
        return m, s, None
    P = load_bc("pr", m, s).astype("float64"); E = load_bc("et0", m, s).astype("float64")
    j = P.index.intersection(E.index)
    P, E = P.loc[j], E.loc[j]
    Pm, Em = monthly_sum(P), monthly_sum(E)
    fit = []
    s3 = spei(Pm - Em, 3, fit_log=fit)
    p3 = spi(Pm, 3)
    fl, dr = flood_drought_states(P, s3)
    fdy, nf, nd = fdy_table(fl, dr)
    out = pd.concat({"drought_months": nd, "drought_months_spi": (p3 <= -1).groupby(p3.index.year).sum(),
                     "flood_months": nf, "FDY": fdy, "wet_months": (s3 >= 1).groupby(s3.index.year).sum()}, axis=1)
    out = out.loc[1951:2100]
    out.to_parquet(fa)
    pd.concat({"SPEI3": s3, "SPI3": p3}, axis=1).astype("float32").to_parquet(fs)
    # national co-existence index and flood->drought transitions per window
    fw, fd = (s3 >= 1).mean(1), (s3 <= -1).mean(1)
    coi = np.minimum(fw, fd)
    rows = []
    for k, w in windows_for(m, s).items():
        sl = s3.loc[f"{w[0]}":f"{w[1]}"]
        wpy, share = transitions_rate(sl, CFG["transition_window_months"])
        rows.append(pd.DataFrame({"window": k, "pcode": s3.columns, "FDT_rate": wpy * np.nan_to_num(share),
                                  "wet_episodes_per_yr": wpy, "FDT_share": share,
                                  "CoI": float(coi.loc[f"{w[0]}":f"{w[1]}"].mean())}))
    tr = pd.concat(rows); tr["model"], tr["scenario"] = m, s
    return m, s, (tr, float(np.mean(fit)))


if __name__ == "__main__":
    with Run("08_paradox_classification") as R:
        R.inp(PROC / "qdm"); R.inp(ANN); R.inp(RES / "gcm_skill_weights.csv")
        RU = runs()
        TR, FITS = [], []
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            for m, s, extra in ex.map(one, [(m, s, R.force) for m, s in RU]):
                if extra is not None:
                    TR.append(extra[0]); FITS.append(extra[1])
        ftr = PROC / "transitions_windows.parquet"
        if TR:
            old = pd.read_parquet(ftr) if ftr.exists() else None
            new = pd.concat(TR)
            if old is not None:
                keep = ~old.set_index(["model", "scenario"]).index.isin(new.set_index(["model", "scenario"]).index)
                new = pd.concat([old[keep], new])
            new.to_parquet(ftr)
        TRW = pd.read_parquet(R.out(ftr))
        if FITS:
            R.note(f"SPEI log-logistic fit accepted for {100*np.mean(FITS):.1f}% of district-months (rest: empirical Gringorten)")
        R.out(SPD)

        per = {v: {} for v in VARS + ["Rx5day", "R95pTOT", "CDD", "prcptot"]}
        for m, s in RU:
            A = pd.read_parquet(ANN / f"{m}_{s}_paradox.parquet")
            M1 = pd.read_parquet(ANN / f"{m}_{s}_m1.parquet")
            for v in VARS:
                per[v][(m, s)] = run_window_values(A[v], m, s)
            for v in ("Rx5day", "R95pTOT", "CDD", "prcptot"):
                per[v][(m, s)] = run_window_values(M1[v], m, s)
        for v in ("FDT_rate", "CoI"):
            per[v] = {}
            for (m, s), g in TRW.groupby(["model", "scenario"]):
                per[v][(m, s)] = g.pivot(index="window", columns="pcode", values=v)[PC()]
        pd.to_pickle(per, PROC / "paradox_window_values.pkl"); R.out(PROC / "paradox_window_values.pkl")
        REL = {"Rx5day", "R95pTOT", "prcptot"}
        T = pd.concat([ensemble_table(per[v], v, rel=v in REL) for v in per], ignore_index=True)
        T.to_csv(R.out(RES / "paradox_indicator_changes.csv"), index=False)

        # ------------------------------------------------ classification
        D = dtable()
        piv = lambda v, col: T[T["index"] == v].set_index(["window", "scenario", "pcode"])[col]
        keys = T[T["index"] == "drought_months"][["window", "scenario", "pcode"]]
        C = keys.set_index(["window", "scenario", "pcode"]).copy()
        for v in ("Rx5day", "R95pTOT", "drought_months", "CDD", "prcptot", "drought_months_spi", "FDY", "FDT_rate"):
            C[f"d_{v}"] = piv(v, "median")
            C[f"up_{v}"] = piv(v, "robust_up").astype(bool)
            C[f"dn_{v}"] = piv(v, "robust_down").astype(bool)
            C[f"agree_{v}"] = piv(v, "agreement")
        C["flood_up"] = C.up_Rx5day | C.up_R95pTOT
        C["drought_up"] = C.up_drought_months | C.up_CDD
        C["class"] = np.select([C.flood_up & C.drought_up, C.flood_up, C.drought_up],
                               ["paradox", "wetter-only", "drier-only"], "no robust change")
        C["wetter_yet_drier_spei"] = C.up_prcptot & C.up_drought_months
        C["wetter_yet_drier_spei_likely"] = (C.d_prcptot > 0) & (C.d_drought_months > 0) & \
            (C.agree_prcptot >= 0.66) & (C.agree_drought_months >= 0.66)
        # sensitivity: PET-free drought side (SPI-3) and strict pair (Rx5day & SPEI-3 months)
        C["class_spi"] = np.select([C.flood_up & (C.up_drought_months_spi | C.up_CDD), C.flood_up,
                                    C.up_drought_months_spi | C.up_CDD], ["paradox", "wetter-only", "drier-only"],
                                   "no robust change")
        C["class_strict"] = np.select([C.up_Rx5day & C.up_drought_months, C.up_Rx5day, C.up_drought_months],
                                      ["paradox", "wetter-only", "drier-only"], "no robust change")
        C = C.reset_index().merge(D[["district", "province"]], left_on="pcode", right_index=True)
        C.to_csv(R.out(RES / "paradox_classification.csv"), index=False)

        cnt = C.groupby(["window", "scenario", "class"]).size().unstack(fill_value=0)
        cnt.to_csv(R.out(RES / "paradox_class_counts.csv"))
        prov = C.groupby(["window", "scenario", "province", "class"]).size().unstack(fill_value=0)
        prov.to_csv(R.out(RES / "paradox_class_counts_by_province.csv"))
        print(cnt.to_string())

        # ------------------------------------------------ historical validation (FDY, FDT, drought months)
        obs = pd.read_csv(RES / "obs_process_metrics_1985_2014.csv", index_col=0)
        rows = []
        for v, ob in (("FDY", obs.FDY), ("FDT_rate", obs.FDT), ("drought_months", obs.drought_months)):
            ens = pd.concat([per[v][r].loc["base"] for r in per[v] if r[1] == "ssp585"], axis=1).median(1).reindex(ob.index)
            rows.append(dict(index=v, spatial_r=np.corrcoef(ens, ob)[0, 1], bias_median=float((ens - ob).median()),
                             obs_median=float(ob.median()), model_median=float(ens.median())))
        VAL = pd.DataFrame(rows)
        VAL.to_csv(R.out(RES / "validation_hist_paradox.csv"), index=False)
        print(VAL.round(3).to_string())

        k = {}
        for (w, sc), row in cnt.iterrows():
            tag = f"{w}_{sc}" if sc != "gwl" else w
            for cl in ("paradox", "wetter-only", "drier-only", "no robust change"):
                k[f"H2_{tag}_n_{cl.replace(' ', '_').replace('-', '_')}"] = int(row.get(cl, 0))
            sub = C[(C.window == w) & (C.scenario == sc)]
            k[f"H2_{tag}_n_wetter_yet_drier_spei"] = int(sub.wetter_yet_drier_spei.sum())
            k[f"H2_{tag}_n_wetter_yet_drier_spei_likely"] = int(sub.wetter_yet_drier_spei_likely.sum())
            k[f"H2_{tag}_n_paradox_spi"] = int((sub.class_spi == "paradox").sum())
            k[f"H2_{tag}_n_paradox_strict"] = int((sub.class_strict == "paradox").sum())
            k[f"H2_{tag}_paradox_provinces"] = sub[sub["class"] == "paradox"].province.value_counts().to_dict()
            for v in ("drought_months", "FDY", "Rx5day", "prcptot", "CDD", "drought_months_spi", "FDT_rate"):
                k[f"H2_{tag}_median_d_{v}"] = float(sub[f"d_{v}"].median())
        coi = T[(T["index"] == "CoI")].groupby(["window", "scenario"])["median"].median()
        for (w, sc), v in coi.items():
            k[f"H2_CoI_change_{w}_{sc}"] = float(v)
        for _, r in VAL.iterrows():
            k[f"VAL_hist_{r['index']}_spatial_r"] = float(r.spatial_r)
        update_key_numbers(k)
        R.note("Drought side uses Hargreaves-SPEI; Hargreaves responds to temperature only and is known to overstate "
               "warming-driven PET increases relative to Penman-Monteith - class_spi (PET-free) is reported as a bound.")
