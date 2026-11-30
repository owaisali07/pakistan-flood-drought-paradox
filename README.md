# Why future floods will not end drought in Pakistan

Code, configuration, run logs and derived district-level results for:

> Ali O, Iqbal MS. *Why future floods will not end drought in Pakistan: district-level CMIP6 projections and policy responses.* Submitted to *Environment Systems and Decisions* (Springer Nature).

The study asks whether Pakistan's flood–drought paradox (the 2022 mega-flood followed by the 2024–2025 drought) intensifies under warming, where the risk concentrates across all 160 districts, and how water planning should respond.

## Method in brief
| Step | Script | What it does |
|---|---|---|
| 1–2 | `01_link_existing_data.py`, `02_prepare_local_inputs.py` | Links local input data (directory junctions; nothing is downloaded or copied) and prepares district masks and static layers |
| 3–4 | `03_district_aggregation.py`, `04_et0_future.py` | Aggregates NEX-GDDP-CMIP6 (33 GCMs, SSP2-4.5 / SSP5-8.5) to districts; Hargreaves ET0 |
| 5 | `05_gcm_evaluation.py` | Process-based skill (KGE, Perkins score) and skill × independence weights |
| 6 | `06_bias_correction_qdm_daily.py` | Daily quantile delta mapping with singularity stochastic removal; split-sample tests |
| 7–8 | `07_M1_concentration_future.py`, `08_paradox_classification.py` | Rainfall concentration and flood/drought indicators; paradox classes (≥80 % agreement + Wilcoxon, BH-FDR q < 0.05) |
| 9 | `09_effective_rain_bucket.py` | Empirical runoff-ratio function + soil-water bucket calibrated against ERA5-Land SSI-3 |
| 10–11 | `10_decomposition_drivers.py`, `11_storyline_probability.py` | Driver decomposition; probability ratio of a 2022→2025-type wet-to-dry sequence |
| 12–13 | `12_exposure_vulnerability_risk.py`, `13_policy_layer.py` | Risk = hazard × exposure × vulnerability (PCA, LISA); policy typology, district briefs, storage stress test |
| 14–15 | `14_uncertainty_partition.py`, `15_out_of_sample_2015_2025.py` | Hawkins–Sutton partition; out-of-sample checks |
| 16–20 | `16_figures.py` … `20_build_esd_submission.py` | Figures, manuscript assembly from `results/key_numbers.json`, acceptance tests, journal package |

`p10common.py` holds the shared functions (indices, bucket model, robust-change test) and the provenance class that writes `logs/manifest_<step>.json` and `logs/RUN_LOG.md`.

## Reproducing
```bash
conda create -n p10 python=3.12 && conda activate p10
pip install -r requirements.txt
# edit the data paths in config.yaml (section `links`) to your local copies of the inputs listed below
cd scripts
python 01_link_existing_data.py   # then 02 ... 18 in numerical order
```
All steps are idempotent and resumable, and random seeds are fixed in `config.yaml`. Every number quoted in the manuscript is read from `results/key_numbers.json`.

## Input data (not redistributed; openly available from the providers)
NEX-GDDP-CMIP6 (NASA NCCS) · CHIRPS v2.0 (UCSB CHC) · ERA5-Land (Copernicus CDS) · CMIP6 warming-level crossing years (Hauser et al. 2019, Zenodo) · SSP 1-km population grids (Wang et al. 2022) · ESA WorldCover 2021 · SoilGrids · OCHA COD-AB district boundaries · Pakistan Bureau of Statistics census/PSLM tables · Meta relative wealth index · Natural Earth.

## Contents
- `scripts/`: the full pipeline
- `config.yaml`: periods, warming levels, thresholds, model settings and data paths
- `results/`: district-level CSV outputs, `key_numbers.json`, `Online_Resource_1_supplementary.pdf` (Tables S1–S5, Figs. S1–S2) and `district_results_workbook.xlsx` (Online Resource 2)
- `policy/`: district typology, priority matrix, storage-gap curves, recommendations and automated district briefs
- `figures/`: figure previews (PNG)
- `logs/`: `RUN_LOG.md` and per-step manifests (inputs, outputs, hashes, timings)

## License
Code: MIT (see `LICENSE`). Derived data in `results/` and `policy/`: CC BY 4.0.

## Contact
Muhammad Shahid Iqbal (corresponding author), Department of Space Science, Institute of Space Technology, Islamabad, Pakistan. shahid.iqbal@grel.ist.edu.pk
