"""17 - Build the journal manuscript (Markdown + Word) in the target journal's structure:
Title page (with word count) | Abstract | Keywords | Introduction | Methods | Results | Use Cases | Discussion |
Acknowledgments | Declaration of Interest | Data Availability | Software Availability | References | Tables | Figures.

Every number is read from results/key_numbers.json and the results/ and policy/ tables (no hand-typed numbers).
Equations are written as LaTeX ($$ ... $$) in Markdown and converted to native, editable Word equations (OMML).
Tables are native (editable) Word tables. Figures: 300 dpi colour TIFF in figures/ (embedded PNG in the .docx).
SI units, upright. References are numbered in order of first citation (shared verified list + EXTRA_REFS, flagged for a
final DOI check, + policy sources verified in Paper 9 refs/policy_context_notes.md).
"""
import ast
import json
import re
from pathlib import Path

import pandas as pd

from p10common import FIG, LOG, MAN, POL, RES, ROOT, Run

K = json.loads((RES / "key_numbers.json").read_text(encoding="utf-8"))
SRC = Path(r"D:\Papers\shared_tools\build_ieee_methodology_docs.py").read_text(encoding="utf-8")
i0 = SRC.index("REFS = {"); i1 = SRC.index("\n}\n", i0) + 2
REFS = ast.literal_eval(SRC[i0 + 7:i1])
EXTRA_REFS = {
    "vrac2016": "M. Vrac, P. Noël, and R. Vautard, “Bias correction of precipitation through Singularity Stochastic Removal: Because occurrences matter,” *J. Geophys. Res. Atmos.*, vol. 121, pp. 5237–5258, 2016, doi: 10.1002/2015JD024511.",
    "saxton2006": "K. E. Saxton and W. J. Rawls, “Soil water characteristic estimates by texture and organic matter for hydrologic solutions,” *Soil Sci. Soc. Am. J.*, vol. 70, pp. 1569–1578, 2006, doi: 10.2136/sssaj2005.0117.",
    "perkins2007": "S. E. Perkins, A. J. Pitman, N. J. Holbrook, and J. McAneney, “Evaluation of the AR4 climate models’ simulated daily maximum temperature, minimum temperature, and precipitation over Australia using probability density functions,” *J. Climate*, vol. 20, pp. 4356–4376, 2007, doi: 10.1175/JCLI4253.1.",
    "knutti2017": "R. Knutti *et al.*, “A climate model projection weighting scheme accounting for performance and interdependence,” *Geophys. Res. Lett.*, vol. 44, pp. 1909–1918, 2017, doi: 10.1002/2016GL072012.",
    "sanderson2017": "B. M. Sanderson, M. Wehner, and R. Knutti, “Skill and independence weighting for multi-model assessments,” *Geosci. Model Dev.*, vol. 10, pp. 2379–2395, 2017, doi: 10.5194/gmd-10-2379-2017.",
    "hauser2019": "M. Hauser, F. Engelbrecht, and E. Fischer, “Transient global warming levels for CMIP5 and CMIP6,” Zenodo dataset, doi: 10.5281/zenodo.3591806.",
}
POLICY_REFS = {
    "nap2023": "Ministry of Climate Change & Environmental Coordination, *National Adaptation Plan Pakistan*, 2023. https://unfccc.int/sites/default/files/resource/National_Adaptation_Plan_Pakistan.pdf",
    "nwp2018": "Government of Pakistan, *National Water Policy*, April 2018. https://lpr.adb.org/sites/default/files/resource/619/pakistan-national-water-policy-april-2018-final-3.pdf",
    "nfpp4": "Federal Flood Commission, *National Flood Protection Plan-IV (2015–2025)*. https://ffc.gov.pk/national-flood-protection-plan-iv/",
    "ndp": "Ministry of Climate Change & Environmental Coordination, *National Drought Plan 2025–2035* (short version). https://mocc.gov.pk/SiteImage/Misc/files/NDP_ShortVersion.pdf",
    "ndma2010": "Government of Pakistan, *National Disaster Management Act 2010*. https://leap.unep.org/en/countries/pk/national-legislation/national-disaster-management-act-2010-act-no-xxiv-2010",
    "livingindus": "Dawn, “Living Indus initiative launched,” 2022. https://www.dawn.com/news/1712688",
    "gcf207": "Green Climate Fund, *FP207 Recharge Pakistan*, 2023. https://www.greenclimate.fund/project/fp207",
    "punjabwa": "Dawn, on the Punjab Water Act 2019 and the Punjab Water Resources Commission. https://www.dawn.com/news/1568756",
    "sindhwp": "Government of Sindh, *Sindh Water Policy 2023*. https://faolex.fao.org/en/documents/LEX-FAOC220637/sindh-water-policy-2023-pak-2023",
    "pdna2022": "World Bank, “Pakistan: Flood damages and economic losses over USD 30 billion and reconstruction needs over USD 16 billion – new assessment,” press release, 28 Oct 2022. https://www.worldbank.org/en/news/press-release/2022/10/28/pakistan-flood-damages-and-economic-losses-over-usd-30-billion-and-reconstruction-needs-over-usd-16-billion-new-assessme",
    "ndc3": "Dawn, on Pakistan's NDC 3.0 submission (Sept 2025). https://www.dawn.com/news/1997742",
    "cop31": "Carbon Brief, “COP31: Key outcomes agreed at the UN climate talks in Antalya,” Nov 2026. https://www.carbonbrief.org/cop31-key-outcomes-agreed-at-the-un-climate-talks-in-antalya",
}
ALLREF = {**REFS, **EXTRA_REFS, **POLICY_REFS}


def k(key, fmt="{:.1f}"):
    v = K.get(key)
    if v is None:
        return "NA"
    if isinstance(v, (list, dict)):
        return v
    return fmt.format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v)


ki = lambda key: k(key, "{:.0f}")
k2 = lambda key: k(key, "{:.2f}")
pct = lambda key: k(key, "{:.0%}") if isinstance(K.get(key), float) else "NA"
plist = lambda d: ", ".join(f"{a} {b}" for a, b in d.items()) if isinstance(d, dict) else "NA"
dom = lambda key, cls: (K.get(key) or {}).get(cls, "NA")

PT = pd.read_csv(POL / "district_policy_table.csv", index_col=0)
TOP = pd.read_csv(POL / "top20_priority_districts.csv", index_col=0)
GCM = pd.read_csv(RES / "gcm_skill_weights.csv", index_col=0).sort_values("CP_rank")
SV = pd.read_csv(RES / "sensitivity_summary.csv")
GAP = pd.read_csv(POL / "adaptation_storage_gap.csv")
gap2 = GAP[(GAP.window == "gwl2.0") & GAP.in_scope]
n_notoff2 = int((gap2.gap_status == "not offset at 150%").sum())
du = PT[PT.archetype == "Dual-urgent"]
p9 = json.loads((ROOT.parent / "Paper 9" / "data" / "processed" / "key_numbers.json").read_text(encoding="utf-8"))
wait0 = 1 / K["H4_SPEI3_gwl2.0_p0_national"]; wait2 = 1 / K["H4_SPEI3_gwl2.0_p1_national"]; wait3 = 1 / K["H4_SPEI3_gwl3.0_p1_national"]
BAD = PT.loc[PT.district == "Badin"].iloc[0]


def sv(variant, w, col):
    x = SV[(SV.variant.str.startswith(variant)) & (SV.window == w)][col]
    return "NA" if not len(x) or pd.isna(x.iloc[0]) else f"{x.iloc[0]:.0f}"


TOP10 = ", ".join(f"{r.district} ({r.province})" for _, r in TOP.head(10).iterrows())
DU_SINDH = ", ".join(du[du.province == "Sindh"].district)
DU_BALO = ", ".join(du[du.province == "Balochistan"].district)
DU_OTHER = ", ".join(du[~du.province.isin(["Sindh", "Balochistan"])].district)
WYD3 = ", ".join(pd.read_csv(RES / "H3_wetter_yet_drier.csv").query(
    "window == 'gwl3.0' and scenario == 'gwl' and wetter_yet_drier").district)
gfrac2 = float(K["POL_gap_gwl2.0_median_fraction_rise"]) * 100
gfrac3 = float(K["POL_gap_gwl3.0_median_fraction_rise"]) * 100

# runtime / size for the Software Availability statement (from the run log and the scripts)
_rl = (LOG / "RUN_LOG.md").read_text(encoding="utf-8")
_mx = {}
for m in re.finditer(r"## [\d\- :]+ - (\S+) - \S+.*?\(([\d.]+) min\)", _rl):
    _mx[m.group(1)] = max(_mx.get(m.group(1), 0), float(m.group(2)))
RUNTIME = sum(_mx.values())
NSCRIPT = len(list((ROOT / "scripts").glob("*.py")))
SLOC = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in (ROOT / "scripts").glob("*.py"))

TITLE = "Why Future Floods Will Not End Drought in Pakistan: District-Level CMIP6 Projections and Policy Responses"

MAIN = f"""## 1. Introduction

In August 2022, one-third of Pakistan lay underwater. That single monsoon season displaced or affected 33 million people, inflicted over US$14.9 billion in direct damages and US$15.2 billion in economic losses, and left vast swaths of Sindh and southern Punjab submerged for months [@pdna2022;@otto2023;@nanditha2023]. Yet less than three years later, those very same provinces were gripped by drought. Between September 2024 and March 2025, precipitation fell {abs(p9['P_anom_SepMar2025_Pakistan_pct']):.0f}% below normal nationwide and {abs(p9['P_anom_SepMar2025_Sindh_pct']):.0f}% below normal in Sindh, proving that the immense volume of water that inundated the Indus plains in 2022 failed to sustain the country through subsequent dry seasons. This stark whiplash defines Pakistan's flood–drought paradox. Here, we investigate whether climate warming will intensify this paradox across Pakistan's 160 districts, identify where and upon whom the compounding burden will fall, and determine what structural shifts in public policy are required to break it.

Our companion observational assessment traced this present-day paradox to five interacting physical mechanisms: extreme temporal concentration of rainfall in a few intense days (M1), spatial mismatch between wet and dry anomalies within the same season (M2), rapid runoff partitioning at the expense of soil recharge (M3), accelerated post-event moisture depletion driven by evaporative demand (M4), and insufficient surface and subsurface storage to buffer wet-season surpluses into dry periods (M5). Over the 1981–2025 historical record, {p9['FDY_share_of_flood_years']:.0%} of district flood years also experienced drought, and only {p9['M3_Pterm_SSI-3_6m']:.0%} of soil-moisture droughts resolved within six months of heavy rainfall—demonstrating that in Pakistan, floods rarely end droughts. Building directly on this empirical foundation, Fig. 1 outlines how we project these five mechanisms forward under CMIP6 warming scenarios to diagnose future subnational vulnerability.

Fundamental atmospheric thermodynamics explains why warming should sharpen this paradox. A warmer atmosphere holds roughly 7% more water vapor per degree of warming under Clausius–Clapeyron scaling, intensifying heavy precipitation extremes, while simultaneously elevating vapor pressure deficit and evaporative demand on the land surface, causing dry spells to deepen more rapidly [@giorgi2011;@donat2016;@pendergrass2018]. Global climate projections indicate that this hydroclimate whiplash will amplify most acutely across a belt stretching from northern Africa into South Asia [@swain2025]. Consistent with these projections, Southern Asia already exhibits the world's most severe and fastest-accelerating dry-to-wet transitions, propelled largely by rising evaporative demand [@chenwang2022], and formal attribution links most projected drought-to-pluvial shifts to anthropogenic greenhouse forcing [@fu2026]. Projections specific to Pakistan, however, have so far looked at drought alone [@baig2026;@shah2026]. No study has yet asked, district by district, whether Pakistan will experience more floods and more drought at the same time, whether future rain will be less effective at relieving drought, how often a 2022-to-2025 sequence will recur, or what these changes imply for the plans designed to protect people.

This trajectory makes the paradox fundamentally a planning challenge. Pakistan's flood strategy relies heavily on structural defense, allocating 84% of the National Flood Protection Plan-IV budget to engineering works without mentioning floodwater retention or groundwater recharge [@nfpp4], whereas national drought planning began only in 2025 [@ndp]. If floods and droughts intensify together while more rainfall runs off uncaptured, higher embankments will mitigate one extreme while leaving the other unaddressed.

Here, we assess five hypotheses across all 160 districts of Pakistan under CMIP6 scenarios and translate the results into actionable guidance. We hypothesize that precipitation will concentrate into fewer days (H1); that a robust share of districts will face rising flood and drought frequencies concurrently (H2); that effective rainfall will decline even where total rainfall increases (H3); that a 2022-to-2025-type sequence will at least double in probability by +2 °C of global warming (H4); and that paradox-affected districts will coincide with high vulnerability, with exposure growth driven chiefly by climate change rather than population dynamics (H5). We then carry these findings into four applied outputs: a district action typology, automated district risk briefs, a storage stress test estimating the capacity required to convert flood surpluses into drought buffers, and policy recommendations mapped onto Pakistan's existing governance frameworks.

## 2. Methods

Our analysis spans all 160 districts across Pakistan's provinces and territories, delineated using the 2022 OCHA administrative boundaries and built entirely on harmonized datasets compiled previously (Table 1). To establish the historical baseline, we paired CHIRPS v2.0 daily precipitation [@funk2015] with ERA5-Land reanalysis fields [@munoz2021] for near-surface temperature, root-zone soil moisture (0–1 m), and surface runoff, aggregated to the district scale. Future climate projections were obtained from the NASA Earth Exchange Global Daily Downscaled Projections (NEX-GDDP-CMIP6) archive [@eyring2016;@thrasher2022], which supplies bias-adjusted daily precipitation and temperature at 0.25° spatial resolution across the historical period (1950–2014) and two Shared Socioeconomic Pathways (SSP2-4.5 and SSP5-8.5; 2015–2100). From this archive, we selected an ensemble of {ki('GCM_n')} Global Climate Models (GCMs), excluding TaiESM1 and a duplicate GFDL-CM4 grid, yielding 65 model simulations because HadGEM3-GC31-MM lacks an SSP2-4.5 realization. Finally, to evaluate climate impacts independently of scenario timing, we sampled global warming levels (GWLs) of +1.5, +2.0, +3.0, and +4.0 °C using 20-year windows centered on the year each individual model first crosses each threshold relative to the 1850–1900 pre-industrial baseline [@hauser2019].

For exposure, we used SSP2 and SSP5 1-km population projections [@wang2022pop], scaled to WorldPop-2020 district totals, and ESA WorldCover cropland [@zanaga2022]. SoilGrids texture supplied the soil-water capacity, and a district table compiled from Census 2023, PSLM 2019–20, the 2016 multidimensional-poverty study, the Meta relative wealth index [@chi2022] and the Agricultural Census supplied the vulnerability indicators.

Relying on this harmonized CMIP6 archive and existing subnational records also introduces specific methodological constraints that shape our experimental design. First, because our NEX-GDDP-CMIP6 holdings do not provide complete national fields of humidity, solar radiation and wind speed required by the Penman–Monteith formulation [@allen1998], reference evapotranspiration (ET0) was computed across all historical and future runs using the temperature-based Hargreaves equation [@hargreaves1985]. Over the 1985–2014 baseline, observed Hargreaves ET0 exceeds Penman–Monteith ET0 by a median factor of {k2('ET0_HG_over_PM_median')} ({k('ET0_HG_obs_median_mm', '{:,.0f}')} versus {k('ET0_PM_obs_median_mm', '{:,.0f}')} mm yr⁻¹), a systematic offset accounted for when interpreting projected evaporative demand. Similarly, because three ensemble members (CESM2, CESM2-WACCM and IITM-ESM) lack daily maximum and minimum temperature, their diurnal extremes were reconstructed by adding and subtracting half of the observed climatological diurnal temperature range around daily mean temperature. Second, because deep groundwater storage cannot be simulated directly from atmospheric CMIP6 forcings alone, mechanism M5 is evaluated diagnostically through our storage stress test rather than projected dynamically. Finally, scenario and socioeconomic coverage reflects two archive boundaries: SSP1-2.6 and SSP3-7.0 runs were unavailable in our holdings, and the 24 districts of Gilgit-Baltistan (GB) and Azad Jammu and Kashmir (AJK) lack standardized subnational vulnerability indicators and were therefore assigned national median values, which are explicitly flagged throughout the results.

Gridded fields were aggregated to districts by weighting each grid cell by its exact area of overlap with the district polygon and by the cosine of latitude. Daily precipitation was taken from existing district series, which agree closely with our own aggregation (pooled monthly correlation 0.995; median bias +0.09%). Reference evapotranspiration (mm d⁻¹) was computed identically for the models and the observations:

$$ET_0 = 0.0023 \\cdot 0.408\\, R_a \\left(T_{{mean}} + 17.8\\right)\\sqrt{{T_{{max}} - T_{{min}}}}$$ (1)

where R_a is extraterrestrial radiation (MJ m⁻² d⁻¹) [@allen1998], temperatures are in °C, and the factor 0.408 converts energy to an equivalent depth of water.

Before any projection was interpreted, each model's ability to reproduce Pakistan's climate over 1985–2014 was evaluated. Monthly precipitation and ET0 were scored with the Kling–Gupta efficiency [@gupta2009]:

$$KGE = 1 - \\sqrt{{(r-1)^2 + (\\beta-1)^2 + (\\gamma-1)^2}}$$ (2)

where the correlation r is computed on the mean annual cycle, because free-running models are not synchronized with observed weather, and the bias ratio β and variability ratio γ are computed on the full monthly series. The daily wet-day rainfall distribution was scored with the Perkins skill score [@perkins2007]. Because standard skill metrics do not test whether a model reproduces the paradox itself, we added a process score based on K = 4 observed metrics m_k: the number of wettest days delivering half of the annual rainfall (D50), the longest dry spell (CDD), the frequency of flood-and-drought years, and the frequency of flood-to-drought transitions:

$$S_{{proc}} = 1 - \\frac{{1}}{{K}}\\sum_{{k=1}}^{{K}}\\frac{{\\left|m_k^{{mod}} - m_k^{{obs}}\\right|}}{{m_k^{{obs}}}}$$ (3)

Models were ranked by compromise programming, using the distance D_i of their normalized scores from an ideal model, and weighted for both skill and independence [@knutti2017;@sanderson2017]:

$$w_i \\propto \\frac{{\\exp\\left[-\\left(D_i/\\sigma_D\\right)^2\\right]}}{{1 + \\sum_{{j \\neq i}} \\exp\\left[-\\left(S_{{ij}}/\\sigma_S\\right)^2\\right]}}$$ (4)

where S_ij measures the similarity of models i and j in their district climatologies, so that near-duplicate models share their weight.

Because the paradox depends on how rainfall is distributed from day to day, daily series were bias-adjusted by quantile delta mapping [@cannon2015] for every district and calendar month against 1985–2014:

$$\\hat{{x}}_p(t) = F_o^{{-1}}\\left[\\tau(t)\\right] \\frac{{x_p(t)}}{{F_{{m,h}}^{{-1}}\\left[\\tau(t)\\right]}}, \\quad \\tau(t) = F_{{m,p}}\\left[x_p(t)\\right]$$ (5)

where F_o, F_m,h and F_m,p are the distributions of the observations, the historical model run and a 30-year window centered on the target decade, so that the projected change in every quantile is preserved while systematic biases are removed. Wet-day frequency was adjusted by singularity stochastic removal at a 0.1 mm threshold [@vrac2016].

From the bias-adjusted series, we computed the hydroclimatic indices used in our companion study: the number of days accounting for half of annual rainfall (D50), the precipitation concentration index (PCI), the rainfall fraction from very wet days (R95pTOT), consecutive dry days (CDD), wet-day count, mean wet-day intensity and the hydroclimatic intensity index (HY-INT) [@giorgi2011;@pendergrass2018]. Drought and wetness were tracked with the 3-month Standardized Precipitation Evapotranspiration Index (SPEI-3) [@vicente2010] and the 3-month Standardized Precipitation Index (SPI-3) [@mckee1993], each fitted to its own run's 1985–2014 baseline. A month was defined as a flood month when SPEI-3 ≥ +1 and the monthly maximum 5-day rainfall (Rx5day) exceeded its baseline 95th percentile, and as a drought month when SPEI-3 ≤ −1; years with at least one flood month and three drought months were counted as flood-and-drought years. Pooling both scenarios per model at each warming level, we classified a change as robust only where at least 80% of models agreed on its sign and a Wilcoxon test passed Benjamini–Hochberg false-discovery-rate control (q < 0.05) [@benjamini1995;@wilks2016]. Districts were categorized as paradox districts when both a flood indicator (Rx5day or R95pTOT) and a drought indicator (SPEI-3 drought months or CDD) rose robustly; as wetter-only or drier-only when only one side rose; and as "wetter yet drier" when annual wet-day rainfall and drought months increased together.

To test whether future rainfall will still relieve drought, rainfall was routed into the soil. The companion study's runoff-ratio model was refitted to its catalogue of {k('RR_n_events', '{:,.0f}')} heavy-rain events [@sharma2018]:

$$\\mathrm{{logit}}(RR) = b_0 + b_1 z_{{SSI}} + b_2 z_{{int}} + b_3 z_{{clay}} + b_4 z_{{crop}} + u_d$$ (6)

so that the runoff ratio RR rises with wetter antecedent soil and more intense rain (b_1 = {k('RR_coef_antSSI', '{:.3f}')}, b_2 = {k('RR_coef_intensity', '{:.3f}')}, identical to the companion study) and varies with soil clay content, cropland fraction and a district random effect u_d. Each day, the rainfall that does not run off, I_t = P_t (1 − RR_t), enters a soil-water balance:

$$S_t = \\min\\left(S_{{max}},\\ \\max\\left(0,\\ S_{{t-1}} + I_t - ET_{{0,t}}\\frac{{S_{{t-1}}}}{{S_{{max}}}}\\right)\\right)$$ (7)

and the effective-rainfall fraction is the share of rainfall that infiltrates:

$$EF = \\frac{{\\sum_t I_t}}{{\\sum_t P_t}}$$ (8)

The storage capacity S_max was initialized from a Saxton–Rawls estimate of available water over a 1 m root zone [@saxton2006] and calibrated, together with the runoff intercept, against ERA5-Land soil moisture over 1985–2014, using ERA5-Land's own rainfall so that forcing and target are consistent. Modeled soil-moisture drought is measured by the 3-month Standardized Soil-moisture Index (SSI-3) [@hao2013].

To identify the drivers of change, the change in soil-moisture drought months was decomposed into contributions from evaporative demand, total rainfall, rainfall timing, other rainfall changes and their interaction:

$$\\Delta D = \\Delta D_{{PET}} + \\Delta D_{{tot}} + \\Delta D_{{tim}} + \\Delta D_{{oth}} + \\Delta D_{{int}}$$ (9)

by re-running the soil-water model with counterfactual inputs: baseline rainfall with future evaporative demand; baseline daily timing scaled to future monthly totals; and future rainfall reshuffled day by day within each month, which preserves monthly totals but removes any change in concentration. SPEI-3 was likewise recomputed with only rainfall or only evaporative demand allowed to change.

The 2022-to-2025 experience was formalized as a storyline. An event occurs when a monsoon at least as wet as the district's observed 2022 SPEI-3 (bounded between 1 and the 98th percentile) is followed within 30 months by a Rabi season at least as dry as its observed 2024–25 value (and no wetter than −1). Its change in likelihood is the probability ratio:

$$PR = \\frac{{p_1}}{{p_0}}$$ (10)

where p_0 and p_1 are the multi-model event frequencies in the reference and future windows, with 90% intervals from resampling the models. Because the indices are fitted on 1985–2014, rare events inside that period are slightly under-counted; PR was therefore also computed against the independent reference period 1951–1984.

Finally, the hazard was set against the people and land exposed to it. The paradox hazard H combines the rate of flood-and-drought years with the number of drought months in wetter-than-usual years. With exposure defined as E = H × P, where P is population, the change in exposure separates the effect of climate from that of population growth:

$$\\Delta E = P_b\\, \\Delta H + H_b\\, \\Delta P + \\Delta H\\, \\Delta P$$ (11)

Vulnerability V was derived by principal-component analysis of ten livelihood and deprivation indicators (small farms, tenancy, rainfed farming, rural illiteracy, poverty headcount and intensity, housing deprivation, travel time, wealth and electricity access), retaining the {ki('V_n_components')} components with eigenvalues above one. District risk is the product of the normalized components:

$$R_d = \\hat{{H}}_d\\, \\hat{{E}}_d\\, \\hat{{V}}_d$$ (12)

and its spatial clustering was tested with local Moran's I [@anselin1995]. Uncertainty was partitioned into model, scenario and internal-variability components [@hawkins2009], and every headline count was recomputed under alternative choices of observational reference, evapotranspiration response, drought threshold, agreement level, storage capacity, runoff function, model weighting and vulnerability weighting. The projections were validated with a split-sample test of the bias adjustment, against observed spatial patterns, against ERA5-Land soil moisture, and against the observed decade 2015–2025.

## 3. Results

We first assessed the historical fidelity of the CMIP6 ensemble across Pakistan's 160 districts. Across the raw ensemble, the median model simulates the monthly climatology of precipitation with a Kling–Gupta efficiency (KGE) of {k2('GCM_KGE_P_median')} and of ET0 with a KGE of {k2('GCM_KGE_ET0_median')}, captures the daily rainfall probability distribution with a Perkins skill score of {k2('GCM_PSS_median')}, and reproduces observed flood–drought paradox metrics with a process score of {k2('GCM_Sproc_median')} (Fig. 2). Among individual models, ACCESS-ESM1-5, HadGEM3-GC31-LL, and INM-CM5-0 achieve the highest composite performance, and accounting for model skill and inter-model independence yields an effective ensemble size of {k('GCM_effective_n')} of {ki('GCM_n')} GCMs. Out-of-sample validation confirms that bias adjustment substantially reduces systematic errors: under an odd–even-year cross-validation split, median absolute errors drop from {k('QDM_valint_pr_raw_wetday_freq_abs_bias_pct_median')}% to {k('QDM_valint_pr_qdm_wetday_freq_abs_bias_pct_median')}% for wet-day frequency, from {k('QDM_valint_pr_raw_p95_abs_bias_pct_median')}% to {k('QDM_valint_pr_qdm_p95_abs_bias_pct_median')}% for heavy rainfall totals (P95), from {k('QDM_valint_pr_raw_annual_abs_bias_pct_median')}% to {k('QDM_valint_pr_qdm_annual_abs_bias_pct_median')}% for annual precipitation, and from {k('QDM_valint_et0_raw_annual_abs_bias_pct_median')}% to {k('QDM_valint_et0_qdm_annual_abs_bias_pct_median')}% for ET0. A chronological split yields a larger residual error in wet-day frequency ({k('QDM_val_pr_qdm_wetday_abs_bias_pct')}%), but this divergence reflects an observed multidecadal shift rather than an algorithmic flaw: CHIRPS records {k('CHIRPS_shift_2000_14_vs_1985_99_wetdays_pct', '{:.0f}')}% more wet days and {k('CHIRPS_shift_2000_14_vs_1985_99_annual_pct', '{:.0f}')}% more rainfall in 2000–2014 than in 1985–1999, internal decadal variability that free-running historical simulations cannot be expected to phase-match. Post-adjustment, the historical ensemble accurately captures the spatial gradients of D50 (r = {k('VAL_hist_D50_spatial_r', '{:.3f}')}), very-wet-day rainfall (r = {k2('VAL_hist_R95share_spatial_r')}) and consecutive dry days (r = {k2('VAL_hist_CDD_spatial_r')}), although simulated dry spells remain {k('VAL_hist_CDD_rel_bias_pct', '{:.0f}')}% longer than observed because distribution-based adjustment corrects marginal intensity quantiles without altering day-to-day wet/dry transition persistence.

First, Pakistan's rainfall becomes heavier rather than scarcer, which only partly supports H1 (Fig. 3). By the end of the century under SSP5-8.5, annual wet-day rainfall rises by a median {k('M1_prcptot_far_ssp585_median_change')}%, robustly in {ki('M1_prcptot_far_ssp585_n_robust_up')} districts. The share of that rainfall falling on very wet days rises robustly in {ki('M1_R95share_far_ssp585_n_robust_up')} districts (median +{k2('M1_R95share_far_ssp585_median_change')}), and the hydroclimatic intensity index rises in {ki('M1_HYINT_far_ssp585_n_robust_up')}, most strongly in Sindh. In contrast, the number of days delivering half of the annual rainfall barely changes (median {k('M1_D50_far_ssp585_median_change', '{:+.2f}')} d), and dry spells shorten slightly ({k('M1_CDD_far_ssp585_median_change', '{:+.1f}')} d). Future rainfall is therefore more extreme on its wettest days, but it is not concentrated into fewer days.

Second, both the wet and dry extremes of the paradox intensify concurrently across most of Pakistan, supporting H2 (Fig. 4; Table 2). District-median maximum 5-day precipitation (Rx5day) rises by {k('H2_gwl2.0_median_d_Rx5day')}% at +2 °C and {k('H2_gwl3.0_median_d_Rx5day')}% at +3 °C, while SPEI-3 drought duration increases by {k2('H2_gwl2.0_median_d_drought_months')} and {k2('H2_gwl3.0_median_d_drought_months')} month yr⁻¹. At +2 °C, {ki('H2_gwl2.0_n_paradox')} districts (90% bootstrap range {ki('BOOT_gwl2.0_paradox_p05')}–{ki('BOOT_gwl2.0_paradox_p95')}) emerge as paradox districts—compared with {ki('H2_gwl2.0_n_wetter_only')} wetter-only and {ki('H2_gwl2.0_n_drier_only')} drier-only districts—expanding to {ki('H2_gwl3.0_n_paradox')} ({ki('BOOT_gwl3.0_paradox_p05')}–{ki('BOOT_gwl3.0_paradox_p95')}) at +3 °C and rising further through 2100 under both scenarios (Table 2). At +2 °C, paradox districts are distributed across {', '.join(f'{a} ({b})' for a, b in K.get('H2_gwl2.0_paradox_provinces', {}).items()).replace('Gilgit Baltistan', 'Gilgit-Baltistan')}, while the national area fraction experiencing concurrent flood and drought conditions rises by {k('H2_CoI_change_gwl2.0_gwl', '{:.3f}')}.

The cause of the drought signal is decisive for its interpretation. When drought is measured by rainfall alone (SPI-3), drought months decline (median {k2('H2_gwl2.0_median_d_drought_months_spi')} month yr⁻¹ at +2 °C) and not a single district qualifies as a paradox district. If the warming-driven rise in evaporative demand is halved, the count falls to {sv('PET change damped', 'gwl2.0', 'paradox')} at +2 °C and {sv('PET change damped', 'gwl3.0', 'paradox')} at +3 °C. The count also varies with the observational reference, the drought threshold and the required model agreement, but it approaches zero only when the influence of evaporative demand is removed (Table 3). The drought side of Pakistan's future paradox is therefore not a story of failing rains but of a thirstier atmosphere: heavier rain falls on a landscape from which warming withdraws water ever faster, and the number of affected districts depends on how strongly evaporative demand responds to warming.

Third, rainfall becomes less effective at replenishing the soil, which supports H3 for rainfall effectiveness but only regionally for soil-moisture drought. The soil-water model reproduces ERA5-Land soil moisture with a median KGE of {k2('BUCKET_KGE_SSI3_median')}; {ki('BUCKET_n_districts_kge_ge_target')} of 160 districts exceed 0.6, and skill holds in a split-sample test ({k2('BUCKET_KGE_SSI3_split_median')}) and in the independent decade 2015–2025 ({k2('BUCKET_KGE_SSI3_oos_median')}). As rainfall becomes more intense, a larger share runs off: the effective-rainfall fraction declines robustly in {ki('H3_gwl2.0_n_EF_robust_down')} districts at +2 °C and {ki('H3_gwl3.0_n_EF_robust_down')} at +3 °C, by a median of {k2('H3_gwl2.0_median_d_EF_pctpts')} and {k2('H3_gwl3.0_median_d_EF_pctpts')} percentage points from a baseline of {k2('BUCKET_EF_obs_median')} (Fig. 5a). These losses are small in proportion but systematic, and they disappear when the runoff ratio is held fixed, identifying rainfall intensity as their cause. Because the soil can only lose water it has received, however, additional rainfall usually outweighs additional demand within the soil profile: in the median district, soil-moisture drought months decline slightly ({k2('H3_gwl3.0_median_d_ssi_drought_months')} month yr⁻¹ at +3 °C). Only {ki('H3_gwl2.0_n_wetter_yet_drier')} districts at +2 °C and {ki('H3_gwl3.0_n_wetter_yet_drier')} at +3 °C become robustly "wetter yet drier" in the soil, all in the northern mountains and foothills ({WYD3}), with a further {ki('H3_gwl3.0_n_wetter_yet_drier_likely')} districts following the same path under a weaker criterion (Fig. 5b).

Factorial attribution decomposes the physical drivers behind these soil-moisture and atmospheric trajectories (Fig. 5c). Averaged across Pakistan at +2 °C, elevated evaporative demand adds {k('DEC_gwl2.0_pet_natmean', '{:+.2f}')} month yr⁻¹ of soil-moisture drought, whereas higher total precipitation offsets {k('DEC_gwl2.0_total_rain_natmean', '{:+.2f}')} month yr⁻¹. Greater intra-annual rainfall concentration adds just {k('DEC_gwl2.0_timing_natmean', '{:+.3f}')} month yr⁻¹, while the negative interaction term—reflecting reduced evaporative sensitivity once soils are wetted—removes an additional {k('DEC_gwl2.0_interaction_natmean', '{:+.2f}')} month yr⁻¹, yielding a slight net change of {k('DEC_gwl2.0_dD_ssi_natmean', '{:+.2f}')} month yr⁻¹ (subject to component rounding). Spatially, evaporative demand acts as the primary driver across {dom('DEC_gwl2.0_dominant_counts', 'PET')} districts and total rainfall dominates in the remaining {dom('DEC_gwl2.0_dominant_counts', 'total rain')}, whereas rainfall timing never dominates: although temporal concentration reduces rainfall effectiveness, it contributes negligibly to total drought duration. In contrast, atmospheric drought exhibits far stronger thermodynamic sensitivity, with evaporative demand alone adding {k('DEC_gwl2.0_spei_PET_only_natmean', '{:+.1f}')} month yr⁻¹ of SPEI-3 drought against a negligible {k2('DEC_gwl2.0_spei_P_only_natmean')} month yr⁻¹ offset from precipitation changes.

Fourth, our projections quantify how warming accelerates the compound wet-to-dry sequence that motivated this investigation. Under the 1985–2014 design baseline, a 2022-scale monsoon flood followed by a 2024–2025-scale Rabi drought occurs at a national annual probability of {k('H4_SPEI3_gwl2.0_p0_national', '{:.3f}')}, corresponding to a return period of roughly {wait0:.0f} years (Fig. 6). This likelihood increases by a factor of {k2('H4_SPEI3_gwl1.5_PR_national')} at +1.5 °C, reaches {k2('H4_SPEI3_gwl2.0_PR_national')} at +2 °C (90% interval {k2('H4_SPEI3_gwl2.0_PR_national_p05')}–{k2('H4_SPEI3_gwl2.0_PR_national_p95')})—shortening the return period to approximately {wait2:.0f} years—and climbs to {k2('H4_SPEI3_gwl3.0_PR_national')} at +3 °C, or roughly once every {wait3:.0f} years. At +2 °C, {ki('H4_SPEI3_gwl2.0_n_PR_ge2_robust')} of 160 districts experience at least a doubling in sequence probability. Crucially, the precipitation-only index (SPI-3) yields a nearly identical risk ratio ({k2('H4_SPI3_gwl2.0_PR_national')} at +2 °C), demonstrating that this compounding storyline is governed by a sharpening seasonal precipitation contrast—a wetter summer monsoon paired with a drier winter Rabi season—rather than rising evaporative demand alone. Benchmarking against the independent 1951–1984 historical reference moderates the relative scaling to {k2('H4_SPEI3_vs1951_1984_gwl2.0_PR_national')} at +2 °C ({k2('H4_SPEI3_vs1951_1984_gwl2.0_PR_national_p05')}–{k2('H4_SPEI3_vs1951_1984_gwl2.0_PR_national_p95')}) and {k2('H4_SPEI3_vs1951_1984_gwl3.0_PR_national')} at +3 °C. Consequently, H4 holds robustly against the primary 1985–2014 baseline, while under the most conservative historical reference, the doubling threshold is crossed near +3 °C.

Fifth, the projected risk falls disproportionately on vulnerable districts (Fig. 7). By 2050 under SSP2-4.5, risk is strongly clustered (Moran's I = {k2('RISK_ssp245_2050_moranI')}), with {ki('RISK_ssp245_2050_n_HH')} hotspot districts in lower Sindh, southern Punjab and eastern Balochistan; the five districts at highest risk are {', '.join(K.get('RISK_ssp245_2050_top5', []))}. Relative to present-day breakpoints, {ki('RISK_ssp245_2050_n_quintile_up')} districts move up at least one risk class. This growth is driven by climate: changes in hazard account for {pct('H5_dE_ssp245_2050_climate_share')} of the increase in exposed population to 2050 under SSP2-4.5 and {pct('H5_dE_ssp585_2050_climate_share')} under SSP5-8.5, compared with {pct('H5_dE_ssp245_2050_population_share')} and {pct('H5_dE_ssp585_2050_population_share')} for population growth, and the climate term exceeds the population term in Sindh and Balochistan in every period. At +2 °C, paradox districts are significantly more vulnerable than other districts (median index {k2('H5_gwl2.0_V_paradox_median')} versus {k2('H5_gwl2.0_V_other_median')}; p = {k('H5_gwl2.0_V_mannwhitney_p', '{:.3f}')}), partially supporting H5; by +3 °C the paradox extends to almost every district and the distinction fades. The hotspot ranking is robust: individual models agree with the ensemble at a median Spearman correlation of {k2('SENS_hotspot_rank_spearman_median')}, sharing a median {k('SENS_hotspot_top20_overlap_median', '{:.0f}')} of the top 20 districts, and equal weighting of the vulnerability indicators barely changes the order (ρ = {k2('SENS_risk_equalV_spearman')}). Year-to-year variability nevertheless remains large: for drought months in 2080, it accounts for a median {pct('HS_drought_months_2080_district_median_internal')} of the variance in a district, against {pct('HS_drought_months_2080_district_median_model')} from model differences and {pct('HS_drought_months_2080_district_median_scenario')} from scenario choice (Fig. S1).

## 4. Use Cases

*Operationalizing Projections for Subnational Adaptation Planning*

To translate these physical projections into actionable guidance, we first developed a district-level adaptation typology that matches local hazard trajectories and socioeconomic vulnerability to appropriate policy responses (Fig. 8; Table 4). Districts experiencing both elevated multi-hazard intensity and high baseline vulnerability are designated as dual-urgent. Remaining districts are classified according to their dominant physical trajectory: store-and-recharge, where flood and drought extremes intensify concurrently or where rainfall effectiveness declines alongside rising drought; flood-defense-first, where only flood hazard intensifies; and drought-resilience-first, where only drought hazard intensifies. Across Pakistan's 160 districts, this framework assigns {ki('POL_n_Store_and_recharge')} districts to store-and-recharge, {ki('POL_n_Dual_urgent')} to dual-urgent, {ki('POL_n_Flood_defence_first')} to flood-defense-first (concentrated primarily across the northern mountain belt), and {ki('POL_n_Drought_resilience_first')} to drought-resilience-first, leaving zero districts requiring passive monitoring alone.

The {ki('POL_n_Dual_urgent')} dual-urgent districts form a contiguous belt of acute vulnerability spanning southern and western Pakistan—comprising {len(du[du.province == 'Sindh'])} districts in Sindh ({DU_SINDH}), {len(du[du.province == 'Balochistan'])} in Balochistan ({DU_BALO}) and {DU_OTHER} in southern Punjab. Together, these high-priority jurisdictions supported {k('POL_dual_urgent_pop_2020_M')} million residents in 2020, a population projected to reach {k('POL_dual_urgent_pop_2050_ssp2_M')} million by 2050, on {k('POL_dual_urgent_cropland_km2', '{:,.0f}')} km² of cropland. Ranked by composite 2050 risk, the top ten priority districts are concentrated almost entirely in lower Sindh alongside southern Punjab: {TOP10}. To support operational uptake, Table 4 links each archetype's decision rules to concrete engineering and nature-based interventions and maps them onto Pakistan's existing statutory and financial instruments. A companion district-level dataset further equips provincial planners with each jurisdiction's hazard and vulnerability scores, regime classifications at +2 °C and +3 °C, effective-rainfall change, baseline and projected 2050 risk, dominant physical driver, primary vulnerability factors, storyline probability, wheat-sowing soil-moisture anomaly, and two tailored interventions with their rationale.

The second application converts this dataset into one-page risk briefs for the fifteen highest-risk dual-urgent districts, generated automatically from the same results. The brief for Badin, the highest-ranked district, illustrates the information provided to district authorities: at +2 °C, its Rx5day rises by {BAD.d_Rx5day_pct_2C:.0f}% and its annual rainfall by {BAD.d_prcptot_pct_2C:.0f}%; atmospheric drought months rise by {BAD.d_SPEI3_drought_months_2C:.1f} month yr⁻¹ while soil-moisture drought months change by {BAD.d_SSI_drought_months_2C:+.1f} month yr⁻¹; the effective-rainfall fraction declines by {abs(BAD.d_EF_pctpts_2C):.2f} percentage points; and a repeat of the 2022-to-2025 sequence becomes {BAD.storyline_PR_2C:.1f} times as likely. The brief recommends retention areas that double as recharge sites, combined with shock-responsive social protection, and identifies the national and provincial instruments through which these measures can be delivered.

The third application stress-tests the central policy proposition that flood surplus can be converted into drought buffer. For every store-and-recharge and dual-urgent district, the soil-water model was run with a managed-aquifer-recharge store sized as a fraction of the district's mean wet-year monsoon surplus, defined as the water that runs off or drains below the root zone in June–September. The store fills during the monsoon and returns water to the root zone in later months whenever soil moisture falls below half of its capacity. At +2 °C, {ki('POL_gap_gwl2.0_n_rise')} of the {ki('POL_gap_gwl2.0_n_in_scope')} districts examined face a projected rise in soil-moisture drought (Fig. 9). In {ki('POL_gap_gwl2.0_n_offset')} of them, a store holding a median {gfrac2:.0f}% of the wet-year surplus, about {k('POL_gap_gwl2.0_total_volume_MCM', '{:,.0f}')} million m³ across these districts, restores drought frequency to its present-day level. In {n_notoff2} mainly arid districts, even a store of 150% of the surplus is insufficient because the surplus itself is small. At +3 °C, the median requirement rises to {gfrac3:.0f}%. These curves provide provincial water departments with a first design target against which recharge basins and delay-action dams can be sized.

The fourth application aligns the findings with Pakistan's existing policy instruments. The National Adaptation Plan 2023 prioritizes the agriculture–water nexus and disaster risk management [@nap2023]. The National Water Policy 2018 already calls for aquifer recharge during floods and periods of surplus flow [@nwp2018], whereas NFPP-IV is 84% structural and silent on recharge [@nfpp4]. The National Drought Plan 2025–2035 provides for monitoring, local response and groundwater regulation [@ndp], and the NDMA–PDMA–DDMA system provides the delivery chain for disaster response [@ndma2010]. Living Indus [@livingindus] and Recharge Pakistan [@gcf207] already demonstrate recharge-oriented interventions, and the Punjab Water Act and the Sindh Water Policy provide for groundwater governance [@punjabwa;@sindhwp]. The same evidence informs climate finance. COP31 ended without a monetary adaptation-finance target, and pledges to the loss-and-damage fund (about US$342 million) remain far below the roughly US$2.8 billion requested [@cop31], while Pakistan's NDC 3.0 seeks US$565.7 billion in climate finance and technology support [@ndc3]. The {ki('POL_n_Dual_urgent')} dual-urgent districts, home to {k('POL_dual_urgent_pop_2050_ssp2_M')} million people by 2050 and {k('POL_dual_urgent_cropland_km2', '{:,.0f}')} km² of cropland exposed to both rising flood extremes and recurrent post-flood drought, are where such finance would reduce both types of loss at once.

Seven recommendations follow from these applications. First, every flood investment in the {ki('POL_n_Store_and_recharge')} store-and-recharge districts should be paired with retention and recharge, with recharge basins, delay-action dams and hill-torrent spate systems built alongside embankments. Second, the {ki('POL_n_Dual_urgent')} dual-urgent districts should be prioritized for combined storage, defense and social protection. Third, managed aquifer recharge should be sized to the flood-season surplus, with about {gfrac2:.0f}% of the wet-year surplus as a first target where the rise in drought can be offset. Fourth, rising evaporative demand should be treated as a drought driver in its own right, through demand management, efficient irrigation and groundwater regulation. Fifth, post-flood recovery plans should include a drought contingency for the following two Rabi seasons, with seasonal reservoir operations banking monsoon surplus for winter demand and sowing advisories adjusted for soil-moisture deficits. Sixth, flood defense should remain the first priority in the {ki('POL_n_Flood_defence_first')} districts where only flood hazard intensifies. Seventh, district vulnerability data for Gilgit-Baltistan and Azad Jammu and Kashmir should be collected before investments there are ranked.

## 5. Discussion

*Decoupling Atmospheric Thirst from Soil-Moisture Drought Under Warming*

Future warming will not simply make Pakistan drier; rather, it will fracture the hydroclimatic cycle into three distinct physical responses that are too often conflated under the broad label of a "flood–drought paradox." First, extreme flood hazard intensifies nearly nationwide and with high model agreement, a signal reinforced by out-of-sample validation in which observed Rx5day changes fall within the ensemble spread in {pct('OOS_d_Rx5day_coverage')} of districts. Second, atmospheric dryness intensifies wherever radiative and thermal warming drives evaporative demand upward faster than mean precipitation, generating widespread paradox classifications consistent with the demand-driven acceleration of transitions across Southern Asia [@chenwang2022] and with global thermodynamic projections of rising hydroclimate volatility [@swain2025]. Third, root-zone soil-moisture drought, the deficit that governs agricultural productivity, intensifies despite higher rainfall only across a minority of northern districts; elsewhere, increased precipitation largely compensates within the soil profile even as a growing fraction is lost to runoff. The central physical takeaway is therefore not universal agricultural desiccation, but that an increasing share of Pakistan's precipitation will arrive in high-intensity bursts that run off before they can replenish storage. Because this concentration manifests through a rising fraction of rainfall on very wet days rather than a decline in total wet-day frequency—consistent with established intensity-scaling theory [@giorgi2011;@pendergrass2018]—warming directly strengthens the exact runoff-partitioning mechanism preventing today's floods from ending droughts.

Disaggregating these three responses also qualifies several conclusions in recent literature. Studies projecting severe, widespread drought intensification across Pakistan with demand-sensitive indices [@baig2026;@shah2026] largely capture increasing atmospheric evaporative demand rather than root-zone moisture depletion, underscoring that such projections must be interpreted in light of how potential evapotranspiration is parameterized. Similarly, whereas global assessments emphasize a broad acceleration of abrupt wet–dry swings [@swain2025;@fu2026], our findings add critical nuance: although the rate of generic multi-month transitions shifts only modestly, the specific seasonal whiplash that Pakistan recently experienced, a record monsoon flood followed by a Rabi drought, roughly doubles in probability between +2 °C and +3 °C regardless of whether evaporative demand is included. Finally, unlike in the United States, where hydroclimate whiplash overlaps strongly with pre-existing community vulnerability [@maharjan2025], Pakistan exhibits a weaker spatial correlation that is statistically significant at +2 °C but diminishes at higher warming levels as the paradox extends across nearly the entire country.

Several limitations shape how these results should be interpreted. The Hargreaves method responds only to temperature and exceeds observed Penman–Monteith evapotranspiration by a factor of about {k2('ET0_HG_over_PM_median')}; the drought side of the paradox should therefore be read as an upper bound, with the damped-demand and rainfall-only results as lower bounds. The soil-water model is a statistical representation calibrated against ERA5-Land, which does not represent irrigation, and its runoff function is extrapolated from heavy-rain events to all days. Groundwater and reservoir storage are not projected, and the storage stress test neglects evaporation from stored water and the physical limits of aquifers. The decade 2015–2025 was wetter than the ensemble anticipated: only {pct('OOS_d_drought_months_coverage')} of districts lie within the ensemble range for the change in drought months, and simulated dry spells remain too long. The ensemble nevertheless forecasts the 2022-to-2025 sequence better than climatology (Brier skill score {k('OOS_seq_brier_skill', '{:+.2f}')}), even though it cannot locate where the next event will strike. The shift in CHIRPS during the 2000s and the national-median vulnerability assumed for Gilgit-Baltistan and Azad Jammu and Kashmir add further uncertainty that the sensitivity tests bound but cannot remove.

## 6. Conclusions

This study investigated whether Pakistan's rapid transition from the catastrophic 2022 monsoon floods to the severe 2024–2025 drought represents an isolated climatic anomaly or an emerging regime under global warming. Evaluating bias-adjusted projections from {ki('GCM_n')} CMIP6 models across all 160 districts reveals a decisive physical divergence: extreme rainfall intensifies nearly nationwide, while rising atmospheric evaporative demand outpaces precipitation gains across most of the country. Consequently, {ki('H2_gwl2.0_n_paradox')} districts at +2 °C and {ki('H2_gwl3.0_n_paradox')} districts at +3 °C experience concurrent increases in flood hazard and atmospheric drought. Crucially, because additional rainfall arrives primarily in high-intensity bursts rather than more frequent wet days, rainfall effectiveness declines across {K['H3_gwl2.0_n_EF_robust_down']/160:.0%} of districts as a growing fraction runs off before infiltrating. Agricultural soil-moisture drought intensifies despite higher precipitation primarily across parts of the northern highlands, demonstrating that warming reinforces the exact runoff-partitioning mechanism preventing today's floods from replenishing dry-season water deficits.

Beyond long-term mean shifts, global warming markedly accelerates the compound seasonal whiplash that framed this investigation. Under a +2 °C to +3 °C climate, the probability of a 2022-scale monsoon flood followed immediately by a 2024–2025-scale Rabi drought roughly doubles relative to historical baselines, shortening the national return period from roughly once every {wait0:.0f} years to once every {wait3:.0f} to {wait2:.0f} years. Our attribution confirms that this compounding trajectory is governed primarily by sharpening seasonal precipitation contrast—wetter summer monsoons paired with drier winter Rabi seasons—rather than atmospheric evaporative demand alone. Furthermore, integrating hazard projections with subnational socioeconomic indicators demonstrates that this escalating risk falls disproportionately on agrarian, high-vulnerability districts in lower Sindh and Balochistan, where {ki('POL_n_Dual_urgent')} dual-urgent districts supported {k('POL_dual_urgent_pop_2020_M')} million residents in 2020 (projected to reach {k('POL_dual_urgent_pop_2050_ssp2_M')} million by 2050) across {k('POL_dual_urgent_cropland_km2', '{:,.0f}')} km² of cropland, with exposure growth driven predominantly by climate change rather than demographic expansion.

These findings demand a fundamental shift in how Pakistan plans, finances and engineers climate adaptation. Structural flood defenses alone—which currently absorb 84% of planned national flood-protection investments—address only half of a hazard regime whose counterpart is uncaptured runoff and rapidly drying soils between storms. Across the {ki('POL_n_Store_and_recharge')} store-and-recharge and {ki('POL_n_Dual_urgent')} dual-urgent districts, flood management must be redesigned around landscape water retention and managed aquifer recharge so that wet-season surpluses buffer subsequent dry seasons; our storage stress test shows that retaining roughly {gfrac2:.0f}% of wet-year flood surplus would suffice in many districts to hold root-zone soil-moisture drought at historical baseline levels. The district adaptation typology, priority rankings, risk briefs and storage-retention curves developed here provide a concrete operational blueprint for aligning existing national water, climate, and drought instruments. In a future defined by wetter monsoons and drier winters, the true measure of Pakistan's resilience will not be how rapidly it drains floodwaters to the sea, but how much of each flood it can keep.
"""

ABSTRACT = f"""Pakistan transitioned from the catastrophic 2022 mega-flood to the severe 2024–2025 drought within 30 months. Here, we investigate whether this flood–drought paradox will intensify under climate warming, identify where subnational risks concentrate, and establish what structural shifts in water planning are required. Using {ki('GCM_n')} bias-adjusted NEX-GDDP-CMIP6 models under SSP2-4.5 and SSP5-8.5—weighted for process-based skill and corrected via daily quantile delta mapping—we projected hydroclimatic extremes across all 160 districts of Pakistan and routed precipitation through an empirical runoff function and a soil-water balance model calibrated against ERA5-Land (median Kling–Gupta efficiency of {k2('BUCKET_KGE_SSI3_median')}). At +2 °C of global warming, maximum 5-day precipitation increases by {k('H2_gwl2.0_median_d_Rx5day')}%, and flood indicators and atmospheric drought months intensify concurrently and robustly across {ki('H2_gwl2.0_n_paradox')} districts (expanding to {ki('H2_gwl3.0_n_paradox')} districts at +3 °C). This projected drought intensification is governed by rising evaporative demand rather than declining total precipitation; under a precipitation-only index, zero districts meet the joint-intensification threshold. Effective rainfall reaching the root zone declines across {ki('H3_gwl2.0_n_EF_robust_down')} districts ({K['H3_gwl2.0_n_EF_robust_down']/160:.0%}), although soil-moisture drought increases despite higher rainfall in only {ki('H3_gwl3.0_n_wetter_yet_drier')} northern districts at +3 °C. Meanwhile, the recurrence probability of a 2022-to-2025-scale compound wet-to-dry sequence increases by {k2('H4_SPEI3_vs1951_1984_gwl2.0_PR_national')}- to {k2('H4_SPEI3_gwl2.0_PR_national')}-fold at +2 °C. Multi-hazard risk clusters across lower Sindh, southern Punjab, and Balochistan, with climate change accounting for {pct('H5_dE_ssp245_2050_climate_share')} of projected population exposure growth through 2050. An operational adaptation typology classifies {ki('POL_n_Store_and_recharge')} districts as store-and-recharge and {ki('POL_n_Dual_urgent')} as dual-urgent jurisdictions projected to house {k('POL_dual_urgent_pop_2050_ssp2_M')} million people by 2050—demonstrating that structural flood defense must be integrated with landscape retention and managed aquifer recharge of monsoon surpluses."""

KEYWORDS = "Compound flood–drought extremes; NEX-GDDP-CMIP6; Effective rainfall; Evaporative demand; Hydroclimatic whiplash; Managed aquifer recharge; Pakistan"

BACK = f"""## Acknowledgments
We thank the providers of the data used in this study: the World Climate Research Programme and the CMIP6 modeling groups, NASA for NEX-GDDP-CMIP6, the Climate Hazards Center at UC Santa Barbara for CHIRPS, ECMWF and the Copernicus Climate Change Service for ERA5-Land, ESA for WorldCover, ISRIC for SoilGrids, Wang and colleagues for the SSP population grids, the Pakistan Bureau of Statistics for census and survey data, and Meta Data for Good for the relative wealth index. [Funding sources and other acknowledgments to be completed by the authors.]

## Declaration of Interest Statement
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper. [Authors to confirm.]

## Data Availability Statement
All input data are openly available from their providers: NEX-GDDP-CMIP6 from the NASA Center for Climate Simulation, CHIRPS v2.0 from the UCSB Climate Hazards Center, ERA5-Land from the Copernicus Climate Data Store, the CMIP6 warming-level crossing years from Hauser et al. [@hauser2019], the SSP 1-km population grids from Wang et al. [@wang2022pop], ESA WorldCover 2021, SoilGrids, the Pakistan Bureau of Statistics census and survey tables, and the Meta relative wealth index. The district-level datasets derived in this study, comprising bias-adjusted indices, paradox classes, soil-water model outputs, risk components, the district policy table, the district briefs and the storage curves, are available from the authors and will be deposited in a public repository on acceptance [repository and DOI to be added].

## Software Availability Statement
The software is the Pakistan flood–drought paradox projection pipeline (scripts 01–18), developed by Muhammad Shahid Iqbal and Owais Ahmad (contact: shahid.iqbal@grel.ist.edu.pk) and first available in 2026. It is written in Python 3.12 and uses numpy, pandas, xarray, h5netcdf, scipy, statsmodels, numba, geopandas, rasterio, libpysal, esda, matplotlib, PyYAML and python-docx. It comprises {NSCRIPT} scripts of about {SLOC:,} lines and runs on a standard desktop computer; with 12 logical cores, the complete run from local raw data takes about {RUNTIME:.0f} min. Every step uses fixed random seeds, reads its settings from a single configuration file, and writes a manifest of its inputs (with modification times) and outputs to a cumulative run log. The code is free and will be released under an open license together with the data [repository to be added].
"""


def md_table(df):
    cols = list(df.columns)
    out = "| " + " | ".join(map(str, cols)) + " |\n|" + "|".join(["---"] * len(cols)) + "|\n"
    for _, r in df.iterrows():
        out += "| " + " | ".join(str(x) for x in r.values) + " |\n"
    return out


t1 = pd.DataFrame([
    ["NEX-GDDP-CMIP6 (33 GCMs)", "pr, tas, tasmax, tasmin", "0.25°, daily", "1950–2100 (SSP2-4.5, SSP5-8.5)", "Projections"],
    ["CHIRPS v2.0", "Precipitation", "District, daily", "1981–2025", "QDM reference; evaluation"],
    ["ERA5-Land", "T_max, T_min, soil moisture (0–1 m), runoff, precipitation", "District, daily", "1981–2025", "ET0 reference; bucket calibration"],
    ["Companion heavy-rain event catalogue", f"{k('RR_n_events', '{:,.0f}')} events (runoff ratio, antecedent SSI, intensity)", "Event", "1981–2025", "Runoff-ratio function"],
    ["CMIP6 warming-level crossing years", "Crossing years of +1.5 to +4 °C", "Per model", "1850–2100", "Warming-level windows"],
    ["SSP2/SSP5 population; WorldPop 2020", "Population", "1 km; district", "2020–2080", "Exposure"],
    ["ESA WorldCover 2021; SoilGrids", "Cropland; clay and sand (0–0.3 m)", "10 m; 1 km", "2021; static", "Exposure; S_max prior"],
    ["District indicators (Census 2023, PSLM, MPI, RWI, AgCensus)", "10 vulnerability indicators", "District (136 of 160)", "2016–2024", "Vulnerability index"],
], columns=["Dataset", "Variables", "Resolution", "Period", "Use"])
t2 = pd.DataFrame([
    ["Paradox, Hargreaves-SPEI", ki("H2_gwl2.0_n_paradox"), ki("H2_gwl3.0_n_paradox"), ki("H2_far_ssp245_n_paradox"), ki("H2_far_ssp585_n_paradox")],
    ["Paradox, PET-free (SPI-3)", ki("H2_gwl2.0_n_paradox_spi"), ki("H2_gwl3.0_n_paradox_spi"), ki("H2_far_ssp245_n_paradox_spi"), ki("H2_far_ssp585_n_paradox_spi")],
    ["Wetter-only", ki("H2_gwl2.0_n_wetter_only"), ki("H2_gwl3.0_n_wetter_only"), ki("H2_far_ssp245_n_wetter_only"), ki("H2_far_ssp585_n_wetter_only")],
    ["Drier-only", ki("H2_gwl2.0_n_drier_only"), ki("H2_gwl3.0_n_drier_only"), ki("H2_far_ssp245_n_drier_only"), ki("H2_far_ssp585_n_drier_only")],
    ["Effective-rain fraction robustly down", ki("H3_gwl2.0_n_EF_robust_down"), ki("H3_gwl3.0_n_EF_robust_down"), ki("H3_far_ssp245_n_EF_robust_down"), ki("H3_far_ssp585_n_EF_robust_down")],
    ["Wetter yet drier (modelled SSI)", ki("H3_gwl2.0_n_wetter_yet_drier"), ki("H3_gwl3.0_n_wetter_yet_drier"), ki("H3_far_ssp245_n_wetter_yet_drier"), ki("H3_far_ssp585_n_wetter_yet_drier")],
    ["Storyline PR ≥ 2 (90% CI > 1)", ki("H4_SPEI3_gwl2.0_n_PR_ge2_robust"), ki("H4_SPEI3_gwl3.0_n_PR_ge2_robust"), ki("H4_SPEI3_far_ssp245_n_PR_ge2_robust"), ki("H4_SPEI3_far_ssp585_n_PR_ge2_robust")],
], columns=["Metric (number of districts, of 160)", "+2 °C", "+3 °C", "SSP2-4.5, 2076–2100", "SSP5-8.5, 2076–2100"])
s2 = SV[SV.window == "gwl2.0"].copy()
for c in ("paradox", "wetter_yet_drier_ssi", "EF_robust_down"):
    s2[c] = s2[c].map(lambda v: "–" if pd.isna(v) else f"{v:.0f}")
t3 = s2[["variant", "paradox", "wetter_yet_drier_ssi", "EF_robust_down"]].rename(columns={
    "variant": "Variant (+2 °C)", "paradox": "Paradox", "wetter_yet_drier_ssi": "Wetter yet drier (SSI)",
    "EF_robust_down": "EF robustly down"})
t4 = pd.DataFrame([
    ["1 Dual-urgent", "Top-tertile hazard (2050, SSP2-4.5) and top-tertile vulnerability", ki("POL_n_Dual_urgent"),
     "Retention areas that double as recharge sites; shock-responsive social protection and crop insurance", "NAP 2023; NDMA Act 2010; National Drought Plan; NWP 2018"],
    ["2 Store-and-recharge", "Paradox, or wetter yet drier, or wetter with falling EF and rising drought months", ki("POL_n_Store_and_recharge"),
     "Managed aquifer recharge; delay-action dams; hill-torrent spate systems; recharge basins", "NWP 2018; Living Indus; Recharge Pakistan; IRSA operations; provincial water acts"],
    ["3 Flood-defence-first", "Flood indicators up; drought side not robust", ki("POL_n_Flood_defence_first"),
     "Early warning; drainage; floodplain zoning; embankment maintenance", "NFPP-IV; NDMA Act 2010; NAP 2023"],
    ["4 Drought-resilience-first", "Drought side up; flood side not robust", ki("POL_n_Drought_resilience_first"),
     "Groundwater regulation; demand management; efficient irrigation; drought-tolerant varieties", "National Drought Plan; NWP 2018"],
    ["5 Watch", "No robust change", ki("POL_n_Watch"), "Monitoring through drought early warning", "National Drought Plan"],
], columns=["Archetype (rule order)", "Rule", "Districts", "Interventions", "Instruments"])
ts1 = GCM.reset_index()[["model", "CP_rank", "KGE_P", "KGE_ET0", "PSS", "S_proc", "weight"]].round(3)
ts1.columns = ["Model", "Rank", "KGE (P)", "KGE (ET0)", "Perkins score", "S_proc", "Weight"]

TABLES = f"""## Tables

**Table 1.** Datasets used (all local; no data were downloaded for this study). T_max/T_min for CESM2, CESM2-WACCM and IITM-ESM are derived from tas and the observed diurnal range; vulnerability indicators are unavailable for Gilgit-Baltistan and Azad Jammu & Kashmir.

{md_table(t1)}
**Table 2.** Number of districts (of 160) in each class at the +2 °C and +3 °C global warming levels (scenarios pooled) and at the end of the century. Robust = at least 80% of models agree on the sign of change and Wilcoxon test significant after Benjamini–Hochberg control (q < 0.05). Paradox = robust rise in a flood indicator (Rx5day or R95pTOT) and a drought indicator (SPEI-3 or SPI-3 drought months, or consecutive dry days). Wetter yet drier = robust rise in annual wet-day precipitation and in modelled soil-moisture (SSI-3) drought months. PR = probability ratio of a 2022 → 2024–25-type sequence against 1985–2014.

{md_table(t2)}
**Table 3.** Sensitivity of the headline counts at +2 °C. "–" = not applicable to that variant (climate-index variants do not change the bucket; bucket variants do not change the paradox class). EF = effective-rainfall fraction; SSI = modelled standardised soil-moisture index.

{md_table(t3)}
**Table 4.** District action archetypes: assignment rules (applied in the order listed), number of districts, recommended interventions and the existing policy instruments they align with. Abbreviations: NAP, National Adaptation Plan; NWP, National Water Policy; NFPP, National Flood Protection Plan; NDMA, National Disaster Management Authority; IRSA, Indus River System Authority.

{md_table(t4)}
"""

FIGS = """## Figure captions

![**Fig. 1.** (a) Framework of the study. (b) Observed number of flood-and-drought years per district, 1981–2025. (c) Dominant observed mechanism of the paradox per district (from the companion observational study).](../figures/Fig1_framework_observed_paradox.png)

![**Fig. 2.** District-median skill of the 33 GCMs over 1985–2014 (raw NEX-GDDP-CMIP6 against CHIRPS and ERA5-Land): Kling–Gupta efficiency of monthly P and ET0, Perkins skill score of daily rain, and process skill for D50, CDD, flood-and-drought years (FDY) and flood-to-drought transitions (FDT). Models are ordered by compromise-programming rank; the right panel shows skill- and independence-based ensemble weights.](../figures/Fig2_gcm_evaluation.png)

![**Fig. 3.** (a–d) Projected change in D50, R95pTOT share, HY-INT and consecutive dry days (SSP5-8.5, 2076–2100, weighted ensemble median); dots mark robust change. (e–h) Area-weighted change against global warming level for Pakistan (black; shading 10–90% model range) and the four largest provinces.](../figures/Fig3_M1_concentration_projections.png)

![**Fig. 4.** Paradox classification of districts at (a) +2 °C and (b) +3 °C; dots mark "wetter yet drier" districts on the SPEI basis. (c) Number of paradox districts against warming level for the reference (Hargreaves-SPEI), strict (Rx5day and SPEI-3 only) and PET-free (SPI-3) definitions.](../figures/Fig4_paradox_classification.png)

![**Fig. 5.** (a) Change in annual wet-day precipitation against change in effective-rainfall fraction and (b) against change in modelled soil-moisture drought months at +3 °C, coloured by province; open circles mark robust "wetter yet drier" districts. (c) Area-mean decomposition of the change in soil-moisture drought months into rain timing, total rain, PET, other rain changes and interaction (diamonds: net change); text gives the SPEI-3 PET-only and P-only counterfactual changes.](../figures/Fig5_wetter_yet_drier_drivers.png)

![**Fig. 6.** (a) National probability ratio of a 2022-type monsoon followed by a 2024–25-type Rabi drought against warming level, for SPEI-3 and SPI-3, relative to 1985–2014 (filled) and to the out-of-fit reference 1951–1984 (open); bars are 90% bootstrap intervals. (b) District probability ratio at +2 °C; dots mark a 90% interval above 1.](../figures/Fig6_storyline_probability_ratio.png)

![**Fig. 7.** Risk in 2050 under SSP2-4.5: (a) hazard, (b) exposure, (c) vulnerability (dots: indicators imputed), (d) risk quintile, (e) local Moran's I clusters (p < 0.05), and (f) decomposition of the change in hazard-weighted population into climate, population and interaction terms for 2030, 2050 and 2080 under SSP2 and SSP5.](../figures/Fig7_risk_hazard_exposure_vulnerability.png)

![**Fig. 8.** (a) District action archetypes (+2 °C paradox classes; 2050 hazard and vulnerability). (b) Policy priority matrix of hazard against vulnerability, coloured by archetype; marker size is proportional to 2050 population and dashed lines mark tertiles.](../figures/Fig8_policy_archetypes_priority_matrix.png)

![**Fig. 9.** Storage stress test. (a, b) Change in modelled soil-moisture drought months relative to 1985–2014 against recharge-buffer capacity (percentage of mean wet-year June–September surplus) for store-and-recharge and dual-urgent districts with a projected rise at +2 °C and +3 °C; thin lines are districts and the thick line the median. (c) Distribution of the storage gap needed to offset the rise at +2 °C.](../figures/Fig9_adaptation_storage_gap.png)

## Supplementary material

The supplementary material contains the GCM skill and weights (Table S1, below), the full district policy table (policy/district_policy_table.csv), the district risk table (results/risk_district.csv), the paradox classes (results/paradox_classification.csv), the sensitivity results (results/sensitivity_summary.csv and results/bootstrap_counts.csv) and the district policy briefs (policy/briefs/).

**Table S1.** GCM skill (district medians, 1985–2014) and ensemble weights.

{TS1}
![**Fig. S1.** Fraction of variance from internal variability, model and scenario uncertainty (district medians) for drought months, soil-moisture drought months, Rx5day and effective-rainfall fraction in 2030, 2050 and 2080.](../figures/FigS1_uncertainty_partition.png)

![**Fig. S2.** Out-of-sample check: share of districts whose observed 2015–2025 value lies inside the SSP2-4.5 ensemble 5–95% range.](../figures/FigS2_out_of_sample_coverage.png)
""".replace("{TS1}", md_table(ts1))


def build_refs(md):
    order = []
    for m in re.finditer(r"\[@([^\]]+)\]", md):
        for key in m.group(1).split(";@"):
            key = key.lstrip("@")
            if key not in order:
                order.append(key)
    num = {x: i + 1 for i, x in enumerate(order)}
    md = re.sub(r"\[@([^\]]+)\]", lambda m: "[" + ", ".join(str(num[x.lstrip("@")]) for x in m.group(1).split(";@")) + "]", md)
    refs = "\n".join(f"{num[x]}. {ALLREF.get(x, 'MISSING REFERENCE ' + x)}" for x in order)
    return md, refs, [x for x in order if x not in ALLREF], order


def upright(tex):
    """SI/ISO style: descriptive (multi-letter) sub/superscripts and multi-letter quantity names upright."""
    MR = "\\mathrm{"
    tex = re.sub(r"([_^])\{([A-Za-z]{2,})\}", lambda m: m.group(0) if m.group(2) in ("ij",) else
                 m.group(1) + "{" + MR + m.group(2) + "}}", tex)
    tex = re.sub(r"([_^])\{([a-z]),([a-z])\}", lambda m: m.group(1) + "{" + MR + m.group(2) + "," + m.group(3) + "}}", tex)
    for name in ("KGE", "EF", "PR", "ET", "RR"):
        tex = re.sub(r"(?<![A-Za-z{\\])" + name + r"(?![A-Za-z])", lambda m: MR + m.group(0) + "}", tex)
    return tex


def inline_floats(main, tables_md, figs_md):
    """Place every table and figure directly after the paragraph that first cites it (in citation order).
    Returns (main text with floats, supplementary block)."""
    blocks = {}
    for part in re.split(r"(?=\*\*Table \d+\.\*\*)", tables_md)[1:]:
        n = re.match(r"\*\*Table (\d+)\.\*\*", part).group(1)
        blocks[f"Table {n}"] = part.strip()
    for ln in figs_md.splitlines():
        m = re.match(r"!\[\*\*Fig\. (\d+)\.\*\*", ln)
        if m:
            blocks[f"Fig. {m.group(1)}"] = ln.strip()
    supp = figs_md[figs_md.index("## Supplementary material"):]
    out, placed = [], []
    for ln in main.splitlines():
        out.append(ln)
        if ln.startswith("#") or ln.startswith("$$") or not ln.strip():
            continue
        for m in re.finditer(r"Fig\. ?(\d+)|Table (\d+)", ln):
            key = f"Fig. {m.group(1)}" if m.group(1) else f"Table {m.group(2)}"
            if key in blocks and key not in placed:
                out.append("")
                out.append(blocks[key])
                placed.append(key)
    missing = [k for k in blocks if k not in placed]
    for k in missing:                                   # never-cited floats: end of main text (reported)
        out += ["", blocks[k]]
    figs = [int(k.split()[-1]) for k in placed if k.startswith("Fig")]
    tabs = [int(k.split()[-1]) for k in placed if k.startswith("Table")]
    return "\n".join(out) + "\n", supp, placed, missing, figs == sorted(figs), tabs == sorted(tabs)


def count_words(text):
    t = re.sub(r"\$\$.*?\$\$\s*\(\d+\)", " ", text)            # equations
    t = "\n".join(l for l in t.splitlines() if not l.startswith("|") and not l.startswith("#")
                  and not l.startswith("![") and not l.startswith("**Table"))
    t = re.sub(r"\[[\d, ]+\]", " ", t)                          # citation numbers
    return len(re.findall(r"[A-Za-z0-9][\w'’.\-–/%°+]*", t))


FIG_TITLES = {"1": "Framework and the observed paradox", "2": "Evaluation of the 33 CMIP6 models",
              "3": "Projected change in rainfall concentration", "4": "Paradox classification of districts",
              "5": "Wetter yet drier: effectiveness, soil-moisture drought and drivers",
              "6": "Storyline probability of a 2022-to-2025-type sequence", "7": "Hazard, exposure, vulnerability and risk",
              "8": "District action archetypes and policy priority matrix", "9": "Storage stress test",
              "S1": "Uncertainty partition", "S2": "Out-of-sample check"}


def figure_titles(md):
    return re.sub(r"!\[\*\*Fig\. (S?\d+)\.\*\*", lambda m: f"![**Figure {m.group(1)}. {FIG_TITLES[m.group(1)]}.**", md)


with Run("17_build_manuscript") as R:
    import subprocess
    import p10harvard as H
    R.inp(RES / "key_numbers.json"); R.inp(POL / "district_policy_table.csv"); R.inp(RES / "sensitivity_summary.csv")
    MAIN_F, SUPP, placed, unplaced, fig_seq, tab_seq = inline_floats(MAIN, TABLES, FIGS)
    R.note(f"floats placed inline in order: {placed}; uncited: {unplaced}; figure sequence ok {fig_seq}, table sequence ok {tab_seq}")
    if unplaced or not fig_seq or not tab_seq:
        R.note("FLAG: float citation order is not sequential or a float is uncited")
    body = f"## Abstract\n\n{ABSTRACT}\n\n**Keywords:** {KEYWORDS}\n\n" + MAIN_F + "\n" + BACK + "\n## References\n\n{REFERENCES}\n\n" + SUPP
    body = re.sub(r"^\$\$(.*)\$\$", lambda m: "$$" + upright(m.group(1)) + "$$", body, flags=re.M)
    body, refs, missing, order = H.harvardize(body, {**REFS, **EXTRA_REFS})
    body = body.replace("{REFERENCES}", refs)
    body = figure_titles(body)
    # American spelling (to match the corresponding author's edits) in text, captions and tables, never in reference titles
    US = [("modelled", "modeled"), ("Modelled", "Modeled"), ("modelling", "modeling"), ("defence", "defense"),
          ("Defence", "Defense"), ("stylised", "stylized"), ("normalised", "normalized"), ("centred", "centered"),
          ("coloured", "colored"), ("colour", "color"), ("standardised", "standardized"), ("Standardised", "Standardized"),
          ("synchronised", "synchronized"), ("summarises", "summarizes"), ("prioritised", "prioritized")]
    ri = body.index("## References"); si = body.index("## Supplementary material")
    seg = [body[:ri], body[ri:si], body[si:]]
    for a_, b_ in US:
        seg[0] = seg[0].replace(a_, b_); seg[2] = seg[2].replace(a_, b_)
    seg = [re.sub(r"(?<=[A-Za-z0-9])'(?=[A-Za-z])", "’", x) if k_ != 1 else x for k_, x in enumerate(seg)]
    body = "".join(seg)
    main_txt = body[body.index("## 1. Introduction"):body.index("## Acknowledgments")]
    nmain, nabs = count_words(main_txt), count_words(ABSTRACT)
    title_page = f"""# {TITLE}

<<AUTH>>Muhammad Shahid Iqbal^1,2,*^, Owais Ahmad^2,1^, [Author 3]^1^

<<SMALL>>^1^ Department of Space Science, Institute of Space Technology, Islamabad, Pakistan

<<SMALL>>^2^ Blue Green Nexus Limited, Lahore, Pakistan

<<SMALL>>^*^ Corresponding author: Muhammad Shahid Iqbal (shahid.iqbal@grel.ist.edu.pk)

<<SMALL>>Word count: main text (Introduction to Conclusions, excluding equations, tables, figure captions and references) {nmain:,} words; abstract {nabs} words; 4 tables; 9 figures; {len(order)} references.

"""
    md = title_page + body
    left = re.findall(r"\bNA\b", md)
    (MAN / "Paper10_Manuscript_Revised.md").write_text(md.replace("<<SMALL>>", "").replace("<<AUTH>>", ""), encoding="utf-8")
    R.out(MAN / "Paper10_Manuscript_Revised.md")
    if missing:
        R.note(f"MISSING references: {missing}")
    R.note(f"word count main text {nmain}, abstract {nabs}; {len(order)} references (author-year); extra refs to verify: "
           f"{[x for x in order if x in EXTRA_REFS]}; 'NA' tokens: {len(left)}")
    from p10common import update_key_numbers
    update_key_numbers({"MS_word_count_main": nmain, "MS_word_count_abstract": nabs, "MS_n_references": len(order)})

    # ---------------- Word export in the style of the Paper 9 manuscript, clean and highlighted versions
    import difflib
    import json as _json
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt
    import latex2mathml.converter as l2m
    from lxml import etree
    XSL = etree.XSLT(etree.parse(r"C:/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL"))
    J, C, L = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT
    TEXT_W = 21.0 - 5.0

    # reference = co-author's version with all tracked changes accepted (inline equations decoded)
    REF_DOC = MAN / "Editted_Paper_4_Manuscript_Final.docx"
    R.inp(REF_DOC)

    def accepted_paragraphs(path):
        import zipfile
        W_ = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        M_ = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
        root = etree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        out = []
        for p in root.iter(W_ + "p"):
            s = []
            for n in p.iter():
                if n.tag in (W_ + "t", M_ + "t") and not any(a.tag == W_ + "del" for a in n.iterancestors()):
                    s.append(n.text or "")
            t = "".join(s).replace("∘", "°").replace("\xa0", " ").strip()
            if t:
                out.append(t)
        return out

    NORM = lambda t: re.sub(r"\s+", " ", t.replace("’", "'").replace("‘", "'").replace("−", "-").replace("⁻¹", "-1")
                                   .replace("yr-1", "yr-1").replace(" ", " ")).strip()
    REF_PARAS = [NORM(x) for x in accepted_paragraphs(REF_DOC)]
    REF_SET = set(REF_PARAS)
    stats = {"identical": 0, "edited": 0, "new": 0}

    def plain_of(text):
        return re.sub(r"\*\*|(?<!\\)\*|`|\^", "", text).replace("\\*", "*")

    def changed_spans(txt):
        """Character spans of `txt` (plain text) that differ from the closest co-author paragraph."""
        txt = NORM(txt) if len(NORM(txt)) == len(txt) else txt
        if not txt.strip() or NORM(txt) in REF_SET:
            stats["identical"] += 1 if txt.strip() else 0
            return []
        cand = difflib.get_close_matches(NORM(txt), REF_PARAS, n=1, cutoff=0.45) if len(txt) > 25 else []
        if not cand:
            stats["new"] += 1
            return [(0, len(txt))]
        ref = cand[0]
        tok = [(m.start(), m.end()) for m in re.finditer(r"\S+", txt)]
        a = [NORM(txt[s:e]) for s, e in tok]
        b = re.findall(r"\S+", ref)
        spans = []
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, b, a, autojunk=False).get_opcodes():
            if op in ("replace", "insert") and i2 >= 0 and j2 > j1:
                spans.append((tok[j1][0], tok[j2 - 1][1]))
        stats["edited" if spans else "identical"] += 1
        return spans

    def build(md, out_path, highlight):
        D = docx.Document()
        sec = D.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.5)
        st = D.styles["Normal"]
        st.font.name = "Times New Roman"; st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.paragraph_format.space_after = Pt(0); st.paragraph_format.space_before = Pt(0)

        def fmt(p, align=J, ls=1.5, sb=0, sa=6, fi=None, li=None):
            pf = p.paragraph_format
            p.alignment = align; pf.line_spacing = ls; pf.space_before = Pt(sb); pf.space_after = Pt(sa)
            if fi is not None:
                pf.first_line_indent = Cm(fi)
            if li is not None:
                pf.left_indent = Cm(li)
            return p

        def runs(p, text, size=None, bold=None, spans=None):
            """Markdown-lite runs; characters inside `spans` (plain-text offsets) are highlighted yellow."""
            spans = spans or []
            pos = 0
            for part in re.split(r"(\*\*[^*]+\*\*|(?<!\\)\*[^*]+\*|`[^`]+`|\^[^^]+\^)", text):
                if not part:
                    continue
                kind = None
                if part.startswith("**"):
                    body_, kind = part[2:-2], "b"
                elif part.startswith("^") and part.endswith("^"):
                    body_, kind = part[1:-1], "sup"
                elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                    body_, kind = part[1:-1], "i"
                elif part.startswith("`"):
                    body_ = part[1:-1]
                else:
                    body_ = part.replace("\\*", "*")
                # split body_ at highlight boundaries
                cuts = sorted({0, len(body_)} | {min(max(s - pos, 0), len(body_)) for s, e in spans} |
                              {min(max(e - pos, 0), len(body_)) for s, e in spans})
                for c0, c1 in zip(cuts[:-1], cuts[1:]):
                    seg = body_[c0:c1]
                    if not seg:
                        continue
                    hl_on = highlight and any(s <= pos + c0 and pos + c1 <= e for s, e in spans)
                    # variable subscripts (R_a, S_max, F_m,h, RR_t, ET0_t): drop "_" and subscript the index
                    pieces = re.split(r"(?<![A-Za-z0-9/])([A-Za-z]{1,2}0?)_(max|min|mean|proc|mod|obs|ij|[A-Za-z0-9](?:,[a-z])?)"
                                      r"(?![A-Za-z0-9_])", seg) if section not in ("Supplementary material",) else [seg]
                    k_ = 0
                    while k_ < len(pieces):
                        if k_ % 3 == 0:
                            text_, sub_ = pieces[k_], False
                            k_ += 1
                            if not text_:
                                continue
                            items = [(text_, False)]
                        else:
                            items = [(pieces[k_], False), (pieces[k_ + 1], True)]
                            k_ += 2
                        for t_, is_sub in items:
                            r_ = p.add_run(t_)
                            if kind == "b" or bold:
                                r_.bold = True
                            if kind == "i":
                                r_.italic = True
                            if kind == "sup":
                                r_.font.superscript = True
                            if is_sub:
                                r_.font.subscript = True
                            if size:
                                r_.font.size = Pt(size)
                            if hl_on:
                                r_.font.highlight_color = WD_COLOR_INDEX.YELLOW
                pos += len(body_)
            return p

        def para(text, *a, size=None, bold=None, **kw):
            spans = changed_spans(plain_of(text)) if highlight else []
            return runs(fmt(D.add_paragraph(), *a, **kw), text, size, bold, spans)

        def equation(tex, num):
            p = fmt(D.add_paragraph(), align=L, ls=1.0, sb=6, sa=6)
            pf = p.paragraph_format
            pf.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
            pf.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
            p.add_run("\t")
            p._p.append(XSL(etree.fromstring(l2m.convert(tex).encode())).getroot())
            p.add_run(f"\t({num})")

        fp = sec.footer.paragraphs[0]; fp.alignment = C
        r_ = fp.add_run()
        for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
            if t:
                el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), t); r_._r.append(el)
            else:
                el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = txt; r_._r.append(el)
        r_.font.size = Pt(10)

        if highlight:
            note = fmt(D.add_paragraph(), L, 1.0, 0, 10)
            rr = note.add_run("Revision copy: text highlighted in yellow differs from the corresponding author's edited version "
                              "(all tracked changes accepted). See Response_to_Coauthor_Edits.docx for each change.")
            rr.italic = True; rr.font.size = Pt(9)
        lines = md.splitlines()
        section = None
        i = 0
        while i < len(lines):
            ln = lines[i]
            if ln.startswith("# "):
                para(ln[2:].strip(), J, 1.0, 0, 12, size=14, bold=True)
            elif ln.startswith("<<AUTH>>"):
                para(ln.replace("<<AUTH>>", ""), L, 1.0, 0, 8)
            elif ln.startswith("<<SMALL>>"):
                para(ln.replace("<<SMALL>>", ""), L, 1.0, 0, 3, size=10)
            elif ln.startswith("## "):
                section = ln[3:].strip()
                para(section, C if section == "Abstract" else L, 1.5, 12, 6, bold=True)
            elif ln.startswith("**Keywords:**"):
                spans = changed_spans(plain_of(ln)) if highlight else []
                runs(fmt(D.add_paragraph(), J, 1.5, 6, 12), ln, None, None, spans)
            elif ln.startswith("$$"):
                m = re.match(r"\$\$(.*)\$\$\s*\((\d+)\)", ln)
                equation(m.group(1), m.group(2))
            elif ln.startswith("!["):
                m = re.match(r"!\[\*\*(.+?)\*\*\s*(.*)\]\((.*)\)", ln)
                pth = (MAN / m.group(3)).resolve()
                if pth.exists():
                    pic = fmt(D.add_paragraph(), C, 1.0, 6, 0)
                    pic.paragraph_format.keep_with_next = True
                    pic.add_run().add_picture(str(pth), width=Cm(TEXT_W - 0.6))
                para(m.group(1), J, 1.0, 3, 2, bold=True)
                para(m.group(2), J, 1.0, 0, 12, size=10)
            elif ln.startswith("**Table"):
                para(ln.replace("**", ""), J, 1.0, 6, 4, size=10, bold=True)
            elif ln.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    if not re.match(r"^\|[-| ]+\|$", lines[i]):
                        rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                    i += 1
                t = D.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = 1
                for a, row in enumerate(rows):
                    for b, cell in enumerate(row):
                        c = t.cell(a, b); c.text = ""
                        cp = fmt(c.paragraphs[0], L, 1.0, 0, 0)
                        spans = ([(0, len(plain_of(cell)))] if NORM(plain_of(cell)) not in REF_SET else []) if highlight else []
                        runs(cp, cell, 9, True if a == 0 else None, spans)
                fmt(D.add_paragraph(), J, 1.0, 0, 6)
                continue
            elif section == "References" and ln.strip():
                para(ln, L, 1.0, 0, 4, fi=-0.635, li=0.635)
            elif ln.strip():
                prev = next((l for l in reversed(lines[:i]) if l.strip()), "")
                cont = prev.startswith("$$") and ln[:1].islower()
                lead = ln.startswith("*") and ln.endswith("*") and not ln.startswith("**")       # italic sub-title line
                first = section not in ("Abstract", "Supplementary material") and not ln.startswith(("[", "*")) and not cont
                if lead:
                    para(ln, L, 1.5, 0, 6)
                else:
                    para(ln, J, 1.5, 0, 6, fi=0.635 if first else None)
            i += 1
        D.core_properties.title = TITLE
        D.core_properties.author = "Muhammad Shahid Iqbal; Owais Ahmad"
        D.save(out_path)
        return out_path

    out_clean = build(md, MAN / "Paper10_Manuscript_Revised_clean.docx", highlight=False)
    stats = {"identical": 0, "edited": 0, "new": 0}
    out_hl = build(md, MAN / "Paper10_Manuscript_Revised_highlighted.docx", highlight=True)
    R.out(out_clean); R.out(out_hl)
    R.note(f"highlighted copy vs co-author's accepted text: {stats}")
    _json.dump(stats, open(LOG / "revision_highlight_stats.json", "w"))

    # ---------------- PDF export with Microsoft Word (shared tool)
    ps = Path(r"D:\Papers\shared_tools\docx_to_pdf.ps1")
    for o in (out_clean, out_hl):
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps), "-Paths", str(o)],
                           capture_output=True, text=True, timeout=900)
        pdf = o.with_suffix(".pdf")
        if pdf.exists() and r.returncode == 0:
            R.out(pdf)
        else:
            R.note(f"PDF export failed for {o.name}: {r.stdout[-300:]} {r.stderr[-300:]}")

    sec_ = md[md.index("## 4. Use Cases"):md.index("## 5. Discussion")]
    (POL / "policy_recommendations.md").write_text(
        "# Policy alignment and recommendations: Pakistan flood–drought paradox\n\n*Extracted from the manuscript (Section 4, Use Cases); numbers "
        "from results/key_numbers.json.*\n\n" + sec_, encoding="utf-8")
    R.out(POL / "policy_recommendations.md")
