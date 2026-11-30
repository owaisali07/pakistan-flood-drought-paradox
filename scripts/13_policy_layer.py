"""13 - Policy layer: district action archetypes, policy indicators, adaptation storage stress-test, instrument mapping,
policy outputs (table, priority matrix, top-20 list, district briefs, storage-gap curve, recommendations).

Built only from the hazard / paradox / effectiveness / driver / storyline / risk outputs of 07-12 (no new data).
Primary planning horizon: +2 C (paradox class, EF, drivers, storyline) and 2050 under SSP2-4.5 (hazard, risk).

Archetype rules (applied in this order):
  Dual-urgent               H-hat (2050, SSP2-4.5) in the top tertile AND V-hat in the top tertile
  Store-and-recharge        paradox class, or "wetter yet drier" (modelled SSI, robust or likely), or wetter with a
                            robust fall in effective-rain fraction and rising SPEI-3 drought months
  Flood-defence-first       wetter-only (flood indicators robustly up, drought side not robust)
  Drought-resilience-first  drier-only
  Watch                     no robust change
Stress test (store-and-recharge and dual-urgent districts): a managed-aquifer-recharge / storage buffer captures the
flood-season (JJAS) water that leaves the root zone (bucket runoff + drainage) up to capacity C, and releases it to the
root zone outside JJAS when the bucket is below half its capacity. C = f x mean wet-year JJAS surplus (baseline),
f in {0, 10, 25, 50, 75, 100, 150}%. Modelled SSI-3 drought months (vs the no-storage baseline distribution) at +2 and
+3 C give the "flood surplus -> drought buffer" curve; the storage gap is the smallest f that brings future drought
months back to the baseline level. Stored-water evaporation is ignored (sub-surface MAR).
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from p10common import (BASE, CFG, FIG, POL, PROC, RAW, RES, Run, doy_index, dtable, load_bc, njit, runs, windows_for,
                       update_key_numbers, PC)

FGRID = [0.0, 0.10, 0.25, 0.50, 0.75, 1.00, 1.50]
ARCH_ORDER = ["Dual-urgent", "Store-and-recharge", "Flood-defence-first", "Drought-resilience-first", "Watch"]
ARCH_COL = {"Dual-urgent": "#CC3311", "Store-and-recharge": "#0077BB", "Flood-defence-first": "#33BBEE",
            "Drought-resilience-first": "#EE7733", "Watch": "#BBBBBB"}

INSTR = {  # verified instruments (Paper 9 refs/policy_context_notes.md, checked 23-24 Nov 2026)
    "NAP2023": ("National Adaptation Plan 2023 (MoCC&EC): agriculture-water nexus and disaster-risk-management priority "
                "areas; conjunctive ground-surface water management; managing drought-flood cycles",
                "https://unfccc.int/sites/default/files/resource/National_Adaptation_Plan_Pakistan.pdf"),
    "NWP2018": ("National Water Policy 2018: drought management plans and drought-prone planning zones; regulate "
                "groundwater withdrawals; recharge aquifers during floods and periods of surplus flow",
                "https://lpr.adb.org/sites/default/files/resource/619/pakistan-national-water-policy-april-2018-final-3.pdf"),
    "NFPP4": ("National Flood Protection Plan-IV (2015-25; revised version submitted 2025): 84% structural flood works; "
              "groundwater recharge and flood-water retention not included", "https://ffc.gov.pk/national-flood-protection-plan-iv/"),
    "NDP": ("National Drought Plan 2025-2035 (MoCC&EC/UNCCD): monitoring and early warning, local drought response, "
            "groundwater regulation; hill-torrent flood management for drought mitigation in DG Khan, DI Khan and Kirthar",
            "https://mocc.gov.pk/SiteImage/Misc/files/NDP_ShortVersion.pdf"),
    "NDMA": ("National Disaster Management Act 2010 (NDMA-PDMA-DDMA system) and National DRR Policy 2013",
             "https://leap.unep.org/en/countries/pk/national-legislation/national-disaster-management-act-2010-act-no-xxiv-2010"),
    "LIVINGINDUS": ("Living Indus Initiative (2022, GoP-UN): ground recharge, groundwater governance, green infrastructure",
                    "https://www.dawn.com/news/1712688"),
    "RECHARGE": ("Recharge Pakistan (GCF FP207, 2023-2030): nature-based flood-water retention and recharge (127 recharge "
                 "basins/retention areas; DI Khan, Ramak watershed, Manchar Lake)", "https://www.greenclimate.fund/project/fp207"),
    "PUNJABWA": ("Punjab Water Act 2019: Punjab Water Resources Commission and groundwater-abstraction licensing (commission "
                 "not yet formed)", "https://www.dawn.com/news/1568756"),
    "SINDHWP": ("Sindh Water Policy 2023: groundwater management and a unified water-resources department",
                "https://faolex.fao.org/en/documents/LEX-FAOC220637/sindh-water-policy-2023-pak-2023"),
    "IRSA": ("IRSA inter-provincial water apportionment and reservoir operations (Tarbela, Mangla, Chashma): seasonal "
             "release planning that can bank Kharif surplus for Rabi demand", ""),
    "CROPCAL": ("Provincial wheat sowing advisories (crop calendar, Paper 8 compilation)", ""),
}
PROV_INSTR = {"Punjab": "PUNJABWA", "Sindh": "SINDHWP"}

INTERV = {
    ("Store-and-recharge", "PET"): ("Managed aquifer recharge of monsoon surplus (sub-surface storage to avoid evaporation)",
                                    "Demand-side irrigation efficiency to absorb rising evaporative demand"),
    ("Store-and-recharge", "rain timing"): ("Delay-action / small dams and hill-torrent spate management to capture bursts",
                                            "Recharge basins and flood-water harvesting on cropland"),
    ("Store-and-recharge", "total rain"): ("Flood-water harvesting and recharge basins sized to the growing monsoon surplus",
                                           "Managed aquifer recharge linked to canal-command groundwater banking"),
    ("Flood-defence-first", None): ("Early warning and drainage upgrades for heavier multi-day rain (Rx5day)",
                                    "Floodplain zoning and embankment maintenance"),
    ("Drought-resilience-first", None): ("Groundwater regulation and demand management",
                                         "Efficient irrigation and drought-tolerant varieties"),
    ("Dual-urgent", None): ("Combined storage-recharge and flood defence (retention areas that double as recharge sites)",
                            "Shock-responsive social protection and crop insurance for high-vulnerability households"),
    ("Watch", None): ("Monitoring through the national drought early-warning system", "Periodic reassessment"),
}


@njit(cache=True)
def bucket_storage(P, E, smax, a_rr, b_ssi, b_int, mu_int, sd_int, mu_rel, sd_rel, rr_cap, jjas, cap):
    """Bucket (as p10common.bucket_run) plus a storage buffer G <= cap filled in JJAS by runoff + drainage and
    released to the root zone outside JJAS while S < Smax/2. Returns S (nt, nd)."""
    nt, nd = P.shape
    S = np.empty((nt, nd))
    for j in range(nd):
        s = 0.5 * smax[j]; g = 0.0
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
            snew = s + (p - r) - e * rel
            if snew < 0.0:
                snew = 0.0
            d = 0.0
            if snew > smax[j]:
                d = snew - smax[j]; snew = smax[j]
            if jjas[t]:
                add = r + d
                room = cap[j] - g
                g += add if add < room else room
            elif snew < 0.5 * smax[j] and g > 0.0:
                need = 0.5 * smax[j] - snew
                rel_ = need if need < g else g
                snew += rel_; g -= rel_
            S[t, j] = snew
            s = snew
    return S


def stress_run(args):
    m, s = args
    import sys
    sys.path.insert(0, str(PROC.parent / "scripts"))
    from importlib import import_module
    dec = import_module("10_decomposition_drivers")
    z = pd.read_pickle(PROC / "bucket_params.pkl"); prm, clim = z["prm"], z["clim"]
    P = load_bc("pr", m, s).astype("float64"); E = load_bc("et0", m, s).astype("float64")
    j = P.index.intersection(E.index); P, E = P.loc[j].fillna(0), E.loc[j].ffill().fillna(0)
    W = windows_for(m, s)
    out = []
    sl = lambda w: slice(f"{w[0] - 1}", f"{w[1]}")                  # one spin-up year
    surplus = None
    Sb_ref = None
    for wk in ("base", "gwl2.0", "gwl3.0"):
        if wk not in W:
            continue
        w = W[wk]
        Pw, Ew = P.loc[sl(w)], E.loc[sl(w)]
        idx = Pw.index; di = doy_index(idx)
        jj = np.asarray(idx.month.isin([6, 7, 8, 9]))
        mu, sd = np.ascontiguousarray(clim[0][di]), np.ascontiguousarray(clim[1][di])
        args_ = (np.ascontiguousarray(Pw.values), np.ascontiguousarray(Ew.values), prm["smax"], prm["a"], prm["b_ssi"],
                 prm["b_int"], prm["mu_int"], prm["sd_int"], mu, sd, CFG["bucket"]["rr_cap"], jj)
        if wk == "base":
            from p10common import bucket_run
            S0, R0, D0 = bucket_run(*args_[:10], CFG["bucket"]["rr_cap"], np.full(P.shape[1], 0.5))
            yrs = idx.year.values
            jjp = pd.DataFrame(np.where(jj[:, None], Pw.values, 0), index=idx).groupby(yrs).sum()
            sur = pd.DataFrame(np.where(jj[:, None], R0 + D0, 0), index=idx).groupby(yrs).sum()
            wet = jjp > jjp.median()
            surplus = sur.where(wet).mean().values                   # mean wet-year JJAS surplus (mm)
        for f in FGRID:
            cap = np.maximum(f * surplus, 0.0)
            Sx = bucket_storage(*args_, cap)
            Sm = pd.DataFrame(Sx, index=idx, columns=P.columns).loc[f"{w[0]}":].resample("MS").mean()
            if wk == "base" and f == 0.0:
                Sb_ref = Sm
            out.append(pd.DataFrame({"model": m, "scenario": s, "window": wk, "f": f, "pcode": P.columns,
                                     "drought_months": dec.ssi3_months_vs(Sm, Sb_ref), "surplus_mm": surplus}))
    return pd.concat(out)


PRETTY = {"small_farm_share": "small-farm share", "tenant_share": "tenant-operated farms", "rainfed_share": "rainfed cultivated area",
          "rural_literacy": "rural illiteracy", "mpi_headcount": "poverty headcount (MPI)", "mpi_intensity": "poverty intensity (MPI)",
          "housing_deprivation": "housing deprivation", "travel_time_min": "travel time to cities", "rwi": "low relative wealth",
          "no_electricity": "no electricity access"}


def pretty(s):
    return ", ".join(PRETTY.get(x.strip(), x.strip()) for x in str(s).split(","))


def tertile(x):
    return pd.qcut(x.rank(method="first"), 3, labels=["low", "medium", "high"])


if __name__ == "__main__":
    with Run("13_policy_layer") as R:
        D = dtable(); PCs = PC()
        for f in ("paradox_classification.csv", "H3_wetter_yet_drier.csv", "risk_district.csv", "decomposition_drivers.csv",
                  "storyline_PR.csv", "vulnerability_index.csv", "exposure_decomposition.csv"):
            R.inp(RES / f)
        PCL = pd.read_csv(RES / "paradox_classification.csv")
        H3 = pd.read_csv(RES / "H3_wetter_yet_drier.csv")
        RK = pd.read_csv(RES / "risk_district.csv")
        DEC = pd.read_csv(RES / "decomposition_drivers.csv")
        PR = pd.read_csv(RES / "storyline_PR.csv")
        V = pd.read_csv(RES / "vulnerability_index.csv", index_col=0)
        sel = lambda df, w: df[(df.window == w) & (df.scenario == "gwl")].set_index("pcode").reindex(PCs)
        c2, c3 = sel(PCL, "gwl2.0"), sel(PCL, "gwl3.0")
        h2 = sel(H3, "gwl2.0"); d2 = sel(DEC, "gwl2.0")
        pr2 = PR[(PR["index"] == "SPEI3") & (PR.window == "gwl2.0")].set_index("pcode").reindex(PCs)
        rk = lambda sc, ep: RK[(RK.scenario == sc) & (RK.epoch == ep)].set_index("pcode").reindex(PCs)
        r50, rb, r50h = rk("ssp245", "2050"), rk("ssp245", "base"), rk("ssp585", "2050")
        T = pd.DataFrame(index=pd.Index(PCs, name="pcode"))
        T["district"], T["province"] = D.district, D.province
        T["hazard_H_2050_ssp245"] = r50.H_hat
        T["hazard_tier"] = tertile(r50.H_hat).astype(str)
        T["vulnerability_V"] = V.V.reindex(PCs)
        T["vulnerability_tier"] = tertile(T.vulnerability_V).astype(str)
        T["V_imputed"] = V.V_imputed.reindex(PCs)
        T["paradox_class_2C"] = c2["class"]; T["paradox_class_3C"] = c3["class"]
        T["paradox_class_2C_PETfree"] = c2["class_spi"]
        T["d_Rx5day_pct_2C"] = c2.d_Rx5day; T["d_prcptot_pct_2C"] = c2.d_prcptot
        T["d_SPEI3_drought_months_2C"] = c2.d_drought_months; T["d_SPI3_drought_months_2C"] = c2.d_drought_months_spi
        T["d_FDY_2C"] = c2.d_FDY
        T["d_EF_pctpts_2C"] = 100 * h2.d_EF; T["EF_robust_decline_2C"] = h2.EF_down.astype(bool)
        T["d_SSI_drought_months_2C"] = h2.d_ssi_drought_months
        T["wetter_yet_drier_SSI_2C"] = h2.wetter_yet_drier.astype(bool)
        T["wetter_yet_drier_SSI_likely_2C"] = h2.wetter_yet_drier_likely.astype(bool)
        T["risk_R_base"] = rb.R; T["risk_R_2050_ssp245"] = r50.R; T["risk_R_2050_ssp585"] = r50h.R
        T["risk_quintile_base"] = rb.R_quintile; T["risk_quintile_2050_ssp245"] = r50.R_quintile
        T["risk_quintile_change_2050_ssp245"] = r50.R_quintile_shift; T["risk_quintile_2050_ssp585"] = r50h.R_quintile
        T["LISA_2050_ssp245"] = r50.LISA
        T["dominant_driver_2C"] = d2.dominant_driver
        T["timing_contrib_2C"] = d2.timing; T["total_rain_contrib_2C"] = d2.total_rain; T["PET_contrib_2C"] = d2.pet
        T["V_dominant_PC"] = V.V_dominant_PC.reindex(PCs); T["V_dominant_indicators"] = V.V_dominant_indicators.reindex(PCs)
        T["V_top_indicator"] = V.V_top_indicator.reindex(PCs)
        T["storyline_PR_2C"] = pr2.PR; T["storyline_PR_2C_p05"] = pr2.PR_p05; T["storyline_PR_2C_p95"] = pr2.PR_p95
        T["pop_2050_ssp2"] = D["pop_ssp2_2050"]; T["cropland_km2"] = D.cropland_km2

        store = (T.paradox_class_2C == "paradox") | T.wetter_yet_drier_SSI_2C | T.wetter_yet_drier_SSI_likely_2C | \
            ((T.d_prcptot_pct_2C > 0) & T.EF_robust_decline_2C & (T.d_SPEI3_drought_months_2C > 0) &
             (T.paradox_class_2C != "wetter-only"))
        dual = (T.hazard_tier == "high") & (T.vulnerability_tier == "high") & ~T.V_imputed
        T["archetype"] = np.select([dual, store, T.paradox_class_2C == "wetter-only", T.paradox_class_2C == "drier-only"],
                                   ARCH_ORDER[:4], "Watch")
        iv1, iv2, why = [], [], []
        for p, r in T.iterrows():
            key = (r.archetype, r.dominant_driver_2C if r.archetype == "Store-and-recharge" else None)
            a, b = INTERV.get(key, INTERV.get((r.archetype, None), ("", "")))
            iv1.append(a); iv2.append(b)
            bits = [f"+2 C class: {r.paradox_class_2C}", f"Rx5day {r.d_Rx5day_pct_2C:+.0f}%",
                    f"SPEI-3 drought months {r.d_SPEI3_drought_months_2C:+.1f}/yr (SPI-3 {r.d_SPI3_drought_months_2C:+.1f})",
                    f"EF {r.d_EF_pctpts_2C:+.1f} pp{' (robust)' if r.EF_robust_decline_2C else ''}",
                    f"dominant driver: {r.dominant_driver_2C}", f"hazard {r.hazard_tier}, vulnerability {r.vulnerability_tier}"
                    + (" (V imputed)" if r.V_imputed else "")]
            why.append("; ".join(bits))
        T["intervention_1"], T["intervention_2"], T["rationale"] = iv1, iv2, why
        T["instruments"] = [", ".join(x for x in (
            ["NAP2023", "NWP2018", "LIVINGINDUS", "RECHARGE", "IRSA"] if a in ("Store-and-recharge", "Dual-urgent") else
            ["NFPP4", "NDMA", "NAP2023"] if a == "Flood-defence-first" else
            ["NDP", "NWP2018", "NAP2023"] if a == "Drought-resilience-first" else ["NDP"]) + [PROV_INSTR.get(pv, "")]
            + (["NDMA", "NDP"] if a == "Dual-urgent" else []) if x) for a, pv in zip(T.archetype, T.province)]

        # sowing-window soil-moisture drought frequency (Oct-Nov SSI-3 <= -1) change at +2 C
        sow = {}
        for m, s in runs():
            S = pd.read_parquet(PROC / "ssi" / f"{m}_{s}.parquet").astype("float64")
            W = windows_for(m, s)
            if "gwl2.0" not in W:
                continue
            sl = S[S.index.month.isin([10, 11])]
            f = lambda w: (sl.loc[f"{w[0]}":f"{w[1]}"] <= -1).mean()
            sow.setdefault(m, []).append((f(W["gwl2.0"]) - f(W["base"])).values)
        T["d_sowing_window_SSI_drought_freq_2C"] = np.median(np.vstack([np.mean(v, 0) for v in sow.values()]), 0)
        T.to_csv(R.out(POL / "district_policy_table.csv"))
        print(T.archetype.value_counts())

        # ------------------------------------------------ adaptation stress-test
        fst = PROC / "storage_stress_runs.parquet"
        if not R.up_to_date([fst], [PROC / "bucket_params.pkl"]):
            with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
                parts = list(ex.map(stress_run, runs()))
            pd.concat(parts).to_parquet(fst)
        ST = pd.read_parquet(R.out(fst))
        base0 = ST[(ST.window == "base") & (ST.f == 0)].groupby(["model", "scenario", "pcode"]).drought_months.first()
        ST = ST.join(base0.rename("dm_base_nostore"), on=["model", "scenario", "pcode"])
        ST["dm_change"] = ST.drought_months - ST.dm_base_nostore
        pm = ST[ST.window != "base"].groupby(["window", "model", "f", "pcode"])[["drought_months", "dm_change", "surplus_mm"]].mean()
        ens = pm.groupby(["window", "f", "pcode"]).median().reset_index()
        tgt = T.index[T.archetype.isin(["Store-and-recharge", "Dual-urgent"])]
        G = []
        for (w, pc), g in ens.groupby(["window", "pcode"]):
            g = g.sort_values("f")
            d0 = g[g.f == 0].dm_change.iloc[0]
            ok = g[g.dm_change <= 0]
            fstar = 0.0 if d0 <= 0 else (ok.f.iloc[0] if len(ok) else np.nan)
            sur = g.surplus_mm.iloc[0]
            G.append(dict(window=w, pcode=pc, dSSI_drought_months_no_storage=d0,
                          drought_month_reduction_f50=d0 - g[g.f == 0.5].dm_change.iloc[0],
                          drought_month_reduction_f100=d0 - g[g.f == 1.0].dm_change.iloc[0],
                          storage_gap_fraction=fstar, wet_year_JJAS_surplus_mm=sur,
                          storage_gap_volume_MCM=(fstar * sur * D.area_km2[pc] * 1e-3) if np.isfinite(fstar) else np.nan,
                          capacity_f50_MCM=0.5 * sur * D.area_km2[pc] * 1e-3,
                          gap_status="no projected rise" if d0 <= 0 else ("offset" if np.isfinite(fstar) else "not offset at 150%")))
        GAP = pd.DataFrame(G).merge(T[["district", "province", "archetype"]], left_on="pcode", right_index=True)
        GAP["in_scope"] = GAP.pcode.isin(tgt)
        GAP.to_csv(R.out(POL / "adaptation_storage_gap.csv"), index=False)
        ens.merge(T[["archetype"]], left_on="pcode", right_index=True).to_csv(R.out(POL / "adaptation_storage_curve.csv"), index=False)

        # ------------------------------------------------ priority list + briefs
        T["priority_score"] = T.risk_R_2050_ssp245.rank(pct=True) + T.hazard_H_2050_ssp245.rank(pct=True)
        top = T[T.archetype == "Dual-urgent"].sort_values("risk_R_2050_ssp245", ascending=False)
        top20 = pd.concat([top, T[~T.index.isin(top.index) & ~T.V_imputed].sort_values("risk_R_2050_ssp245",
                                                                                         ascending=False)]).head(20)
        top20.to_csv(R.out(POL / "top20_priority_districts.csv"))
        g2 = GAP[GAP.window == "gwl2.0"].set_index("pcode"); g3 = GAP[GAP.window == "gwl3.0"].set_index("pcode")
        (POL / "briefs").mkdir(exist_ok=True)
        nb = 0
        for pc, r in top.head(15).iterrows():
            ins = "\n".join(f"- {INSTR[k][0]}" + (f" ({INSTR[k][1]})" if INSTR[k][1] else "") for k in r.instruments.split(", "))
            gap2 = g2.loc[pc] if pc in g2.index else None
            gtxt = ("No projected rise in modelled soil-moisture drought months at +2 C; storage still buffers wet-year surplus."
                    if gap2 is None or gap2.gap_status == "no projected rise" else
                    f"Offsetting the projected rise in soil-moisture drought months at +2 C needs storage of about "
                    f"{100*gap2.storage_gap_fraction:.0f}% of the wet-year flood-season surplus "
                    f"(~{gap2.storage_gap_volume_MCM:.0f} million m³)." if gap2.gap_status == "offset" else
                    "Even storage of 150% of the wet-year surplus does not offset the projected rise.")
            md = f"""# District policy brief - {r.district} ({r.province})

*Auto-generated by `scripts/13_policy_layer.py` from `policy/district_policy_table.csv`. Every number traces to the
pipeline outputs; ensemble = 33 CMIP6 GCMs (NEX-GDDP-CMIP6, daily QDM), +2 C global warming level unless stated.*

**Archetype: {r.archetype}** - hazard tier **{r.hazard_tier}**, vulnerability tier **{r.vulnerability_tier}**,
risk quintile {int(r.risk_quintile_base)} today -> {int(r.risk_quintile_2050_ssp245)} by 2050 (SSP2-4.5).

## What changes at +2 C
| Indicator | Change |
|---|---|
| Paradox class (+2 C / +3 C) | {r.paradox_class_2C} / {r.paradox_class_3C} |
| Wettest 5-day rain (Rx5day) | {r.d_Rx5day_pct_2C:+.1f}% |
| Annual wet-day rain (PRCPTOT) | {r.d_prcptot_pct_2C:+.1f}% |
| SPEI-3 drought months (Hargreaves) | {r.d_SPEI3_drought_months_2C:+.2f} month yr⁻¹ |
| SPI-3 drought months (rain only) | {r.d_SPI3_drought_months_2C:+.2f} month yr⁻¹ |
| Effective-rain fraction | {r.d_EF_pctpts_2C:+.2f} percentage points{' (robust decline)' if r.EF_robust_decline_2C else ''} |
| Modelled soil-moisture drought months | {r.d_SSI_drought_months_2C:+.2f} month yr⁻¹ |
| Dominant driver of drought change | {r.dominant_driver_2C} |
| 2022-flood -> 2024-25-drought storyline, probability ratio | {r.storyline_PR_2C:.2f} (90% CI {r.storyline_PR_2C_p05:.2f}-{r.storyline_PR_2C_p95:.2f}) |
| Sowing-window (Oct-Nov) soil-moisture drought frequency | {100*r.d_sowing_window_SSI_drought_freq_2C:+.1f} percentage points |

## Who is exposed
Population 2050 (SSP2): {r.pop_2050_ssp2/1e6:.2f} million; cropland {r.cropland_km2:,.0f} km². Vulnerability is driven
mainly by {pretty(r.V_dominant_indicators)} (largest single indicator: {pretty(r.V_top_indicator)}).

## Recommended actions
1. **{r.intervention_1}**
2. **{r.intervention_2}**

Storage stress-test: {gtxt}

## Relevant instruments
{ins}

*Limitations: Hargreaves ET0 (temperature-only) likely overstates the PET-driven drought rise; the bucket is a statistical
soil-water model, not a land-surface model; groundwater and reservoir storage (M5) are not projected.*
"""
            (POL / "briefs" / f"{r.district.replace('/', '-').replace(' ', '_')}.md").write_text(md, encoding="utf-8")
            nb += 1
        R.out(POL / "briefs")

        # ------------------------------------------------ key numbers (COP31 / loss-and-damage framing)
        du = T[T.archetype == "Dual-urgent"]
        k = {f"POL_n_{a.replace('-', '_').replace(' ', '_')}": int((T.archetype == a).sum()) for a in ARCH_ORDER}
        k.update({"POL_dual_urgent_pop_2050_ssp2_M": float(du.pop_2050_ssp2.sum() / 1e6),
                  "POL_dual_urgent_pop_2020_M": float(D.loc[du.index, "pop2020_worldpop"].sum() / 1e6),
                  "POL_dual_urgent_cropland_km2": float(du.cropland_km2.sum()),
                  "POL_dual_urgent_districts": du.district.tolist(),
                  "POL_dual_urgent_provinces": du.province.value_counts().to_dict(),
                  "POL_store_recharge_provinces": T[T.archetype == "Store-and-recharge"].province.value_counts().to_dict(),
                  "POL_top10_priority": top20.district.head(10).tolist(), "POL_n_briefs": nb})
        for w in ("gwl2.0", "gwl3.0"):
            g = GAP[(GAP.window == w) & GAP.in_scope]
            k[f"POL_gap_{w}_n_in_scope"] = int(len(g))
            k[f"POL_gap_{w}_n_rise"] = int((g.gap_status != "no projected rise").sum())
            k[f"POL_gap_{w}_n_offset"] = int((g.gap_status == "offset").sum())
            k[f"POL_gap_{w}_median_fraction_rise"] = float(g[g.gap_status == "offset"].storage_gap_fraction.median()) \
                if (g.gap_status == "offset").any() else None
            k[f"POL_gap_{w}_total_volume_MCM"] = float(g.storage_gap_volume_MCM.sum())
            k[f"POL_gap_{w}_median_reduction_f50"] = float(g.drought_month_reduction_f50.median())
            k[f"POL_gap_{w}_median_reduction_f100"] = float(g.drought_month_reduction_f100.median())
        update_key_numbers(k)
        R.note(f"Archetypes: {T.archetype.value_counts().to_dict()}; {nb} briefs written")
        R.note("Instrument mapping uses only facts verified in Paper 9's refs/policy_context_notes.md; IRSA and the crop "
               "calendar are named as instruments without additional factual claims.")

        # ------------------------------------------------ priority matrix figure (also redrawn in 16)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
        fig, ax = plt.subplots(figsize=(6.5, 5))
        for a in ARCH_ORDER:
            x = T[T.archetype == a]
            ax.scatter(x.hazard_H_2050_ssp245, x.vulnerability_V, s=14 + 60 * x.pop_2050_ssp2 / T.pop_2050_ssp2.max(),
                       c=ARCH_COL[a], label=f"{a} ({len(x)})", edgecolor="k", linewidth=0.3,
                       marker="o")
        imp = T[T.V_imputed]
        ax.scatter(imp.hazard_H_2050_ssp245, imp.vulnerability_V, s=30, facecolor="none", edgecolor="k", linewidth=0.6,
                   marker="s", label="V imputed (GB, AJK)")
        for q in T.hazard_H_2050_ssp245.quantile([1/3, 2/3]):
            ax.axvline(q, color="0.6", lw=0.6, ls="--")
        for q in T.vulnerability_V.quantile([1/3, 2/3]):
            ax.axhline(q, color="0.6", lw=0.6, ls="--")
        for pc, r in top.head(8).iterrows():
            ax.annotate(r.district, (r.hazard_H_2050_ssp245, r.vulnerability_V), fontsize=6, xytext=(3, 2),
                        textcoords="offset points")
        ax.set_xlabel("Paradox hazard H (2050, SSP2-4.5; normalised)")
        ax.set_ylabel("Vulnerability V (PCA index; normalised)")
        ax.legend(fontsize=6.5, frameon=False, loc="lower right")
        ax.set_title("Policy priority matrix: hazard x vulnerability, coloured by action archetype", loc="left", fontsize=8.5)
        fig.tight_layout()
        fig.savefig(R.out(POL / "policy_priority_matrix.png"), dpi=300); fig.savefig(POL / "policy_priority_matrix.pdf")
        plt.close(fig)
