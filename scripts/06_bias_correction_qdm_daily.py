"""06 - Daily quantile delta mapping (QDM; Cannon et al. 2015) per district and calendar month, 1950-2100.

Precipitation (multiplicative QDM) against CHIRPS; Hargreaves ET0 (multiplicative QDM) against the ERA5-Land
Hargreaves ET0 (04), both over the 1985-2014 baseline.
Wet-day frequency adjustment: singularity stochastic removal (SSR; Vrac et al. 2016) - values below the trace threshold
(0.1 mm) in observations and model are replaced by U(0, 0.1) draws before mapping and set back to 0 afterwards, so the
mapped wet-day frequency follows the observed one in both directions (drizzle and dry-day biases).
Non-stationarity: each 10-year target block uses the model CDF of the 30-year window centred on it, so model-projected
changes in every quantile are preserved (QDM).
Output: data_processed/qdm/{pr,et0}/<model>_<ssp>.parquet, continuous 1950-2100 (historical + scenario).
Split-sample validation: calibrate on 1985-1999, map 2000-2014, compare with observed 2000-2014.
"""
import os
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from p10common import BASE, CFG, PROC, RAW, RES, SEED, Run, bc_path, load_obs_pr, models, nex_pr_raw, runs, PC, update_key_numbers

TRACE = CFG["ssr_trace_mm"]
WIN, BLK = CFG["qdm"]["window_years"], CFG["qdm"]["block_years"]


def _ecdf_pos(n):
    return (np.arange(1, n + 1) - 0.5) / n


def qdm(obs: np.ndarray, obs_mon: np.ndarray, mod: np.ndarray, mod_idx: pd.DatetimeIndex, cal_years, kind="mult",
        rng=None, blocks=None):
    """QDM for one variable, all districts. obs: (n_obs, nd) baseline obs values with obs_mon month labels.
    mod: (nt, nd) full model series. Model reference = model values in cal_years. Returns corrected (nt, nd)."""
    nt, nd = mod.shape
    yrs, mon = mod_idx.year.values, mod_idx.month.values
    out = np.full(mod.shape, np.nan)
    o = obs.copy(); x = mod.copy()
    if kind == "mult":
        o = np.where(o < TRACE, rng.uniform(0, TRACE, o.shape), o)
        x = np.where(np.isfinite(x) & (x < TRACE), rng.uniform(0, TRACE, x.shape), x)
    y0, y1 = int(yrs.min()), int(yrs.max())
    if blocks is None:
        blocks = [(b, min(b + BLK - 1, y1)) for b in range(y0, y1 + 1, BLK)]
        if blocks[-1][1] - blocks[-1][0] < 4 and len(blocks) > 1:      # merge a short tail block
            blocks[-2] = (blocks[-2][0], blocks[-1][1]); blocks.pop()
    refsel = (yrs >= cal_years[0]) & (yrs <= cal_years[1])
    for m in range(1, 13):
        om = o[obs_mon == m]
        rm = x[refsel & (mon == m)]
        for (b0, b1, *win) in blocks:
            if win:
                w0, w1 = win
            else:
                c = (b0 + b1) // 2
                w0 = max(y0, c - WIN // 2); w1 = w0 + WIN - 1
                if w1 > y1:
                    w1 = y1; w0 = max(y0, y1 - WIN + 1)
            tsel = (yrs >= b0) & (yrs <= b1) & (mon == m)
            wsel = (yrs >= w0) & (yrs <= w1) & (mon == m)
            if not tsel.any():
                continue
            xt, xw = x[tsel], x[wsel]
            res = np.full(xt.shape, np.nan)
            for j in range(nd):
                ws = np.sort(xw[np.isfinite(xw[:, j]), j]); rs = np.sort(rm[np.isfinite(rm[:, j]), j])
                os_ = np.sort(om[np.isfinite(om[:, j]), j])
                if len(ws) < 30 or len(rs) < 30 or len(os_) < 30:
                    continue
                v = xt[:, j]
                tau = np.interp(v, ws, _ecdf_pos(len(ws)))
                qo = np.interp(tau, _ecdf_pos(len(os_)), os_)
                qm = np.interp(tau, _ecdf_pos(len(rs)), rs)
                if kind == "mult":
                    delta = v / np.maximum(qm, 1e-6)
                    delta = np.where(qm < 1.0, np.minimum(delta, 5.0), delta)
                    res[:, j] = qo * delta
                else:
                    res[:, j] = qo + (v - qm)
            out[tsel] = res
    if kind == "mult":
        out = np.where(out < TRACE, 0.0, out)
    out[~np.isfinite(mod)] = np.nan
    return out


def obs_arrays(var, years):
    PCs = PC()
    if var == "pr":
        O = load_obs_pr("CHIRPS")
    else:
        O = pd.read_parquet(PROC / "obs_daily.parquet")["et0_hg"][PCs].astype("float64")
    O = O.loc[f"{years[0]}":f"{years[1]}"]
    return O.values, O.index.month.values, O


def model_series(var, m, s):
    if var == "pr":
        h, f = nex_pr_raw(m, "historical"), nex_pr_raw(m, s)
    else:
        h = pd.read_parquet(PROC / "et0_raw" / f"{m}_historical.parquet").astype("float64")
        f = pd.read_parquet(PROC / "et0_raw" / f"{m}_{s}.parquet").astype("float64")
    X = pd.concat([h, f]).sort_index()
    X = X[~X.index.duplicated()]
    return X                                                   # native model calendar (as delivered by NEX/GEE)


def correct_run(args):
    m, s, force = args
    rng = np.random.default_rng(SEED + zlib.crc32(f"{m}_{s}".encode()) % 10_000)
    outs = []
    for var in ("pr", "et0"):
        fo = bc_path(var, m, s)
        if fo.exists() and not force:
            outs.append(str(fo)); continue
        fo.parent.mkdir(parents=True, exist_ok=True)
        ov, omon, _ = obs_arrays(var, BASE)
        X = model_series(var, m, s)
        X = X[X.index.notna()]
        corr = qdm(ov, omon, X.values, X.index, BASE, "mult", rng)
        pd.DataFrame(corr.astype("float32"), index=X.index, columns=X.columns).to_parquet(fo)
        outs.append(str(fo))
    return m, s, outs


class _Idx:
    """Minimal stand-in for a DatetimeIndex (qdm only needs .year.values and .month.values)."""
    def __init__(self, years, months):
        from types import SimpleNamespace as N
        self.year, self.month = N(values=np.asarray(years)), N(values=np.asarray(months))


def split_interleaved(m):
    """Odd/even-year split-sample test (calibrate on odd years 1985-2013, validate on even years 1986-2014). Removes the
    decadal shift in CHIRPS (2000-14 vs 1985-99) from the test, so it isolates the method's transfer error."""
    rng = np.random.default_rng(SEED + 11)
    rows = []
    for var in ("pr", "et0"):
        _, _, O = obs_arrays(var, BASE)
        X = nex_pr_raw(m, "historical") if var == "pr" else             pd.read_parquet(PROC / "et0_raw" / f"{m}_historical.parquet").astype("float64")
        X = X.loc["1985":"2014"]
        odd_o, even_o = O[O.index.year % 2 == 1], O[O.index.year % 2 == 0]
        odd_m, even_m = X[X.index.year % 2 == 1], X[X.index.year % 2 == 0]
        mod = np.vstack([odd_m.values, even_m.values])
        yrs = np.r_[odd_m.index.year.values, even_m.index.year.values + 1000]     # even years shifted -> separate block
        mon = np.r_[odd_m.index.month.values, even_m.index.month.values]
        corr = qdm(odd_o.values, odd_o.index.month.values, mod, _Idx(yrs, mon), (1985, 2013), "mult", rng,
                   blocks=[(1985, 2013, 1985, 2013), (2986, 3014, 2986, 3014)])
        C = pd.DataFrame(corr[len(odd_m):], index=even_m.index, columns=X.columns)
        for lab, S in (("raw", even_m), ("qdm", C)):
            ann_b = 100 * (S.resample("YE").sum().replace(0, np.nan).dropna(how="all").mean() /
                           even_o.resample("YE").sum().replace(0, np.nan).dropna(how="all").mean() - 1)
            r = dict(model=m, var=var, version=lab, annual_bias_pct_median=float(ann_b.median()),
                     annual_abs_bias_pct_median=float(ann_b.abs().median()))
            if var == "pr":
                wf = 100 * ((S >= 1).mean() / (even_o >= 1).mean() - 1)
                p95 = 100 * (S[S >= 1].quantile(0.95) / even_o[even_o >= 1].quantile(0.95) - 1)
                r.update(wetday_freq_bias_pct_median=float(wf.median()), wetday_freq_abs_bias_pct_median=float(wf.abs().median()),
                         p95_abs_bias_pct_median=float(p95.abs().median()))
            rows.append(r)
    return rows


def split_sample(m):
    """Calibrate on 1985-1999, apply to 2000-2014 (historical run only); compare raw and corrected with obs 2000-2014."""
    rng = np.random.default_rng(SEED + 7)
    cal, val = tuple(CFG["validation_split"]["calibrate"]), tuple(CFG["validation_split"]["validate"])
    rows = []
    for var in ("pr", "et0"):
        ov, omon, O = obs_arrays(var, cal)
        Ov = obs_arrays(var, val)[2]
        if var == "pr":
            X = nex_pr_raw(m, "historical")
        else:
            X = pd.read_parquet(PROC / "et0_raw" / f"{m}_historical.parquet").astype("float64")
        X = X.loc["1985":"2014"]
        corr = qdm(ov, omon, X.values, X.index, cal, "mult", rng, blocks=[(1985, 1999, 1985, 1999), (2000, 2014, 2000, 2014)])
        C = pd.DataFrame(corr, index=X.index, columns=X.columns).loc["2000":"2014"]
        Rw = X.loc["2000":"2014"]
        for lab, S in (("raw", Rw), ("qdm", C)):
            ann_b = 100 * (S.resample("YE").sum().mean() / Ov.resample("YE").sum().mean() - 1)
            mo_s = S.resample("MS").sum(); mo_o = Ov.resample("MS").sum()
            clim_b = (mo_s.groupby(mo_s.index.month).mean() - mo_o.groupby(mo_o.index.month).mean()).abs().mean() / \
                mo_o.groupby(mo_o.index.month).mean().mean() * 100
            r = dict(model=m, var=var, version=lab, annual_bias_pct_median=float(ann_b.median()),
                     annual_abs_bias_pct_median=float(ann_b.abs().median()),
                     monthly_clim_mae_pct_median=float(clim_b.median()))
            if var == "pr":
                wf = 100 * ((S >= 1).mean() / (Ov >= 1).mean() - 1)
                p95 = 100 * (S[S >= 1].quantile(0.95) / Ov[Ov >= 1].quantile(0.95) - 1)
                rx1 = 100 * (S.resample("YE").max().mean() / Ov.resample("YE").max().mean() - 1)
                r.update(wetday_freq_bias_pct_median=float(wf.median()), wetday_freq_abs_bias_pct_median=float(wf.abs().median()),
                         p95_abs_bias_pct_median=float(p95.abs().median()), rx1day_abs_bias_pct_median=float(rx1.abs().median()))
            rows.append(r)
    return rows


if __name__ == "__main__":
    with Run("06_bias_correction_qdm_daily") as R:
        R.inp(RAW / "obs_district" / "CHIRPS.parquet"); R.inp(PROC / "obs_daily.parquet"); R.inp(RAW / "nex_district")
        R.inp(PROC / "et0_raw")
        RU = runs()
        with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
            for i, (m, s, outs) in enumerate(ex.map(correct_run, [(m, s, R.force) for m, s in RU]), 1):
                print(f"  [{i}/{len(RU)}] {m} {s}", flush=True)
        R.out(PROC / "qdm")
        fval = RES / "qdm_split_sample_validation.csv"
        if not R.up_to_date([fval], [PROC / "qdm" / "pr"]):
            with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
                rows = [r for lst in ex.map(split_sample, models()) for r in lst]
            pd.DataFrame(rows).to_csv(fval, index=False)
        V = pd.read_csv(R.out(fval))
        S = V.groupby(["var", "version"]).median(numeric_only=True)
        S.to_csv(R.out(RES / "qdm_split_sample_summary.csv"))
        print(S.round(2).to_string())
        k = {}
        for var in ("pr", "et0"):
            for ver in ("raw", "qdm"):
                k[f"QDM_val_{var}_{ver}_annual_abs_bias_pct"] = float(S.loc[(var, ver), "annual_abs_bias_pct_median"])
                k[f"QDM_val_{var}_{ver}_monthly_clim_mae_pct"] = float(S.loc[(var, ver), "monthly_clim_mae_pct_median"])
        for ver in ("raw", "qdm"):
            k[f"QDM_val_pr_{ver}_wetday_abs_bias_pct"] = float(S.loc[("pr", ver), "wetday_freq_abs_bias_pct_median"])
            k[f"QDM_val_pr_{ver}_p95_abs_bias_pct"] = float(S.loc[("pr", ver), "p95_abs_bias_pct_median"])
            k[f"QDM_val_pr_{ver}_rx1day_abs_bias_pct"] = float(S.loc[("pr", ver), "rx1day_abs_bias_pct_median"])
        fint = RES / "qdm_split_sample_interleaved.csv"
        if not R.up_to_date([fint], [PROC / "qdm" / "pr"]):
            with ProcessPoolExecutor(max_workers=min(10, os.cpu_count() - 1)) as ex:
                rows = [r for lst in ex.map(split_interleaved, models()) for r in lst]
            pd.DataFrame(rows).to_csv(fint, index=False)
        VI = pd.read_csv(R.out(fint))
        SI = VI.groupby(["var", "version"]).median(numeric_only=True)
        SI.to_csv(R.out(RES / "qdm_split_sample_interleaved_summary.csv"))
        print(SI.round(2).to_string())
        Pobs = load_obs_pr("CHIRPS")
        a_, b_ = Pobs.loc["1985":"1999"], Pobs.loc["2000":"2014"]
        shift_wd = float(100 * (((b_ >= 1).mean() / (a_ >= 1).mean()).median() - 1))
        shift_p = float(100 * ((b_.resample("YE").sum().mean() / a_.resample("YE").sum().mean()).median() - 1))
        k["CHIRPS_shift_2000_14_vs_1985_99_wetdays_pct"] = shift_wd; k["CHIRPS_shift_2000_14_vs_1985_99_annual_pct"] = shift_p
        tol = {"annual_abs_bias_pct_median": 15.0, "wetday_freq_abs_bias_pct_median": 15.0}
        qi = SI.loc[("pr", "qdm")]
        passed_i = bool(qi.annual_abs_bias_pct_median <= 15 and qi.wetday_freq_abs_bias_pct_median <= 15)
        for ver in ("raw", "qdm"):
            for c in ("annual_abs_bias_pct_median", "wetday_freq_abs_bias_pct_median", "p95_abs_bias_pct_median"):
                k[f"QDM_valint_pr_{ver}_{c}"] = float(SI.loc[("pr", ver), c])
            k[f"QDM_valint_et0_{ver}_annual_abs_bias_pct_median"] = float(SI.loc[("et0", ver), "annual_abs_bias_pct_median"])
        k["QDM_split_interleaved_pass"] = passed_i
        R.note(f"Interleaved odd/even split (primary test): |annual bias| {qi.annual_abs_bias_pct_median:.1f}% "
               f"(raw {SI.loc[('pr','raw'),'annual_abs_bias_pct_median']:.1f}%), |wet-day frequency bias| "
               f"{qi.wetday_freq_abs_bias_pct_median:.1f}% (raw {SI.loc[('pr','raw'),'wetday_freq_abs_bias_pct_median']:.1f}%), "
               f"|P95 bias| {qi.p95_abs_bias_pct_median:.1f}% -> {'PASS' if passed_i else 'FAIL'} (tolerance 15%).")
        R.note(f"Chronological split is dominated by a shift in CHIRPS itself: 2000-14 vs 1985-99 wet days {shift_wd:+.0f}%, "
               f"annual rain {shift_p:+.0f}% (district medians), which free-running GCMs cannot reproduce.")
        q = S.loc[("pr", "qdm")]
        passed = bool(q.annual_abs_bias_pct_median <= tol["annual_abs_bias_pct_median"] and
                      q.wetday_freq_abs_bias_pct_median <= tol["wetday_freq_abs_bias_pct_median"])
        k["QDM_split_sample_pass"] = passed
        update_key_numbers(k)
        R.note(f"Split-sample (cal 1985-1999 -> val 2000-2014), median over models of district-median |bias|: annual P "
               f"{q.annual_abs_bias_pct_median:.1f}% (raw {S.loc[('pr','raw'),'annual_abs_bias_pct_median']:.1f}%), wet-day "
               f"frequency {q.wetday_freq_abs_bias_pct_median:.1f}% (raw {S.loc[('pr','raw'),'wetday_freq_abs_bias_pct_median']:.1f}%). "
               f"Tolerance 15% -> {'PASS' if passed else 'FAIL'}. Residual errors include real 1985-99 vs 2000-14 variability.")
        R.note("ET0 is bias-corrected directly (multiplicative QDM of Hargreaves ET0) so the model's relative ET0 change "
               "in every quantile is preserved; temperatures are not separately corrected.")
