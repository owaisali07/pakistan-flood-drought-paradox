"""07 - M1 concentration projections (H1): D50, PCI, R95pTOT share, CDD, wet days, SDII, HY-INT (+ PRCPTOT, Rx5day,
R95pTOT) per district x period x warming level x scenario, from QDM-corrected daily precipitation.

Definitions are Paper 9's (p03): wet day >= 1 mm; R95 threshold = baseline (1985-2014) wet-day 95th percentile of each
run; HY-INT = (SDII/SDII_ref)(DSL/DSL_ref) with the run's own baseline references.
Outputs: data_processed/annual/<model>_<ssp>_m1.parquet (annual indices), results/M1_changes.csv (ensemble change,
robustness), results/M1_province_gwl.csv, results/validation_hist_M1.csv (bias-corrected historical vs observed).
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from p10common import (BASE, PROC, RES, Run, annual_m1, area_mean, dtable, ensemble_table, load_bc, load_obs_pr, runs,
                       run_window_values, update_key_numbers, PROVS)

ANN = PROC / "annual"
ANN.mkdir(exist_ok=True)
IDX = ["ptot", "prcptot", "wetdays", "D50", "PCI", "R95share", "R95pTOT", "CDD", "SDII", "DSL", "HYINT", "Rx5day"]
REL = {"ptot", "prcptot", "R95pTOT", "Rx5day", "SDII"}      # reported as % change


def one(args):
    m, s, force = args
    f = ANN / f"{m}_{s}_m1.parquet"
    if f.exists() and not force:
        return m, s
    P = load_bc("pr", m, s).astype("float64")
    A = annual_m1(P)
    pd.concat({k: A[k] for k in IDX}, axis=1).to_parquet(f)
    return m, s


if __name__ == "__main__":
    with Run("07_M1_concentration_future") as R:
        R.inp(PROC / "qdm" / "pr"); R.inp(RES / "gcm_skill_weights.csv")
        RU = runs()
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            list(ex.map(one, [(m, s, R.force) for m, s in RU]))
        R.out(ANN)
        per = {k: {} for k in IDX}
        for m, s in RU:
            A = pd.read_parquet(ANN / f"{m}_{s}_m1.parquet")
            for k in IDX:
                per[k][(m, s)] = run_window_values(A[k], m, s)
        tabs = [ensemble_table(per[k], k, rel=k in REL) for k in IDX]
        T = pd.concat(tabs, ignore_index=True)
        T.to_csv(R.out(RES / "M1_changes.csv"), index=False)
        pd.to_pickle(per, PROC / "M1_window_values.pkl"); R.out(PROC / "M1_window_values.pkl")

        # province x warming level (area-weighted district changes, per model -> ensemble median and 10-90%)
        D = dtable()
        rows = []
        for k in ("D50", "CDD", "HYINT", "PCI", "R95share", "prcptot", "Rx5day"):
            for wl in ("gwl1.5", "gwl2.0", "gwl3.0", "gwl4.0"):
                per_model = {}
                for (m, s), Tw in per[k].items():
                    if wl in Tw.index:
                        b = Tw.loc["base"]
                        d = (Tw.loc[wl] / b - 1) * 100 if k in REL else Tw.loc[wl] - b
                        per_model.setdefault(m, []).append(d)
                if len(per_model) < 5:
                    continue
                for pv in ["Pakistan"] + PROVS:
                    pcs = D.index.tolist() if pv == "Pakistan" else D.index[D.province == pv].tolist()
                    vals = np.array([area_mean(pd.concat(v, axis=1).mean(1), pcs) for v in per_model.values()])
                    rows.append(dict(index=k, gwl=float(wl[3:]), region=pv, n_models=len(vals), median=np.median(vals),
                                     p10=np.quantile(vals, 0.1), p90=np.quantile(vals, 0.9)))
        PG = pd.DataFrame(rows)
        PG.to_csv(R.out(RES / "M1_province_gwl.csv"), index=False)

        # validation: bias-corrected historical (1985-2014) vs observed spatial pattern
        obsA = annual_m1(load_obs_pr("CHIRPS"))
        ob = {k: obsA[k].loc[BASE[0]:BASE[1]].mean() for k in ("D50", "CDD", "PCI", "R95share", "HYINT", "wetdays")}
        rows = []
        for k in ob:
            ens = pd.concat([per[k][r].loc["base"] for r in per[k] if r[1] == "ssp585"], axis=1).median(1)
            rows.append(dict(index=k, spatial_r=np.corrcoef(ens, ob[k])[0, 1], bias_median=float((ens - ob[k]).median()),
                             rel_bias_pct_median=float(((ens / ob[k] - 1) * 100).median()), obs_median=float(ob[k].median())))
        VAL = pd.DataFrame(rows)
        VAL.to_csv(R.out(RES / "validation_hist_M1.csv"), index=False)
        print(VAL.round(3).to_string())

        # key numbers (SSP5-8.5 far; +2 and +3 C)
        k = {}
        for idx in ("D50", "PCI", "R95share", "CDD", "HYINT", "prcptot", "Rx5day", "wetdays", "SDII"):
            for w, sc in (("far", "ssp585"), ("far", "ssp245"), ("gwl2.0", "gwl"), ("gwl3.0", "gwl")):
                x = T[(T["index"] == idx) & (T.window == w) & (T.scenario == sc)]
                if not len(x):
                    continue
                tag = f"{w}_{sc}" if sc != "gwl" else w
                k[f"M1_{idx}_{tag}_median_change"] = float(x["median"].median())
                k[f"M1_{idx}_{tag}_n_robust_up"] = int(x.robust_up.sum())
                k[f"M1_{idx}_{tag}_n_robust_down"] = int(x.robust_down.sum())
        for _, r in VAL.iterrows():
            k[f"VAL_hist_{r['index']}_spatial_r"] = float(r.spatial_r)
            k[f"VAL_hist_{r['index']}_rel_bias_pct"] = float(r.rel_bias_pct_median)
        update_key_numbers(k)
        R.note("H1 summary (SSP5-8.5, 2076-2100): " + "; ".join(
            f"{i}: median change {k.get(f'M1_{i}_far_ssp585_median_change', np.nan):+.2f}, robust up "
            f"{k.get(f'M1_{i}_far_ssp585_n_robust_up', 0)}, down {k.get(f'M1_{i}_far_ssp585_n_robust_down', 0)}"
            for i in ("D50", "PCI", "R95share", "CDD", "HYINT", "prcptot")))
