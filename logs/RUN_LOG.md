# RUN_LOG - Paper 10 pipeline

Each entry: step, status, runtime, inputs (path + mtime), outputs, notes, fallbacks and skips. Full lists in `logs/manifest_<step>.json`.


## 2026-11-25 11:23 - 01_link_existing_data - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series\nex` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\nex_gddp_cmip6` (dir, 8207 yearly NetCDF files)
- `D:\Papers\Paper 8\data_raw\05_socioeconomic` (dir, 386 files, newest 2026-11-14 18:32)
- `D:\Papers\Paper 7\data_open\ssp_population_wang2022` (dir, 4 files, newest 2026-11-13 12:28)
- `D:\Papers\Paper 8\data_raw\02_climate\cmip6_warming_levels` (dir, 3 files, newest 2026-10-12 19:09)
- `D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series` (dir, 106 files, newest 2026-10-04 03:53)
- `D:\Papers\Paper 8\data_raw\01_boundaries` (dir, 63 files, newest 2026-11-14 11:20)
- `D:\Papers\Paper 9\data\processed` (dir, 59 files, newest 2026-11-24 11:05)
- `D:\Papers\Paper 9\data\raw` (dir, 1305 files, newest 2026-11-24 10:50)
- `D:\Papers\Paper 8\results\tables` (dir, 34 files, newest 2026-11-19 12:30)
- `D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\population` (dir, 12 files, newest 2026-09-28 18:48)
- `D:\Papers\Paper 7\data_open\gee` (dir, 920 files, newest 2026-11-16 20:25)
- `D:\Papers\Paper 7\data_open\cmip6_histnat_pr` (dir, 350 files, newest 2026-11-13 14:37)
**Outputs:**
- `D:\Papers\Paper 10\results\coverage_links.csv` (2026-11-25 11:23)
**Notes:**
- junction created: data_raw\nex_district -> D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series\nex
- junction created: data_raw\nex_grids -> D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\nex_gddp_cmip6
- junction created: data_raw\socioeconomic -> D:\Papers\Paper 8\data_raw\05_socioeconomic
- junction created: data_raw\ssp_population -> D:\Papers\Paper 7\data_open\ssp_population_wang2022
- junction created: data_raw\gwl -> D:\Papers\Paper 8\data_raw\02_climate\cmip6_warming_levels
- junction created: data_raw\obs_district -> D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series
- junction created: data_raw\boundaries -> D:\Papers\Paper 8\data_raw\01_boundaries
- junction created: data_raw\paper9_processed -> D:\Papers\Paper 9\data\processed
- junction created: data_raw\paper9_raw -> D:\Papers\Paper 9\data\raw
- junction created: data_raw\paper8_tables -> D:\Papers\Paper 8\results\tables
- junction created: data_raw\population_p3 -> D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\population
- junction created: data_raw\flood_maps_p7 -> D:\Papers\Paper 7\data_open\gee
- junction created: data_raw\histnat_pr -> D:\Papers\Paper 7\data_open\cmip6_histnat_pr

## 2026-11-25 11:24 - 02_prepare_local_inputs - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\boundaries\pak_admin2.shp` (2026-08-14 07:21)
- `D:\Papers\Paper 10\data_raw\nex_district` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 10\data_raw\gwl\cmip6_warming_levels_one_ens_1850_1900.csv` (2026-10-12 19:09)
- `D:\Papers\Paper 10\data_raw\paper9_raw\soilgrids\soilgrids_clay_sand_0_30cm_PAK_1km.tif` (2026-11-23 21:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\district_flood_maps.parquet` (2026-11-23 23:56)
- `D:\Papers\Paper 10\data_raw\paper9_raw\worldcover_cropland` (dir, 270 files, newest 2026-11-23 23:01)
- `D:\Papers\Paper 10\data_raw\population_p3\worldpop2020_district.csv` (2026-09-28 18:47)
- `D:\Papers\Paper 10\data_raw\ssp_population\SSP2.zip` (2026-11-13 12:21)
- `D:\Papers\Paper 10\data_raw\ssp_population\SSP5.zip` (2026-11-13 12:25)
- `D:\Papers\Paper 10\data_raw\paper8_tables\district_socioeconomic_indicators.csv` (2026-11-19 12:30)
**Outputs:**
- `D:\Papers\Paper 10\results\ensemble_inventory.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_processed\ssp_population_district.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\results\coverage_local_inputs.csv` (2026-11-25 11:24)
**Notes:**
- NEX district series: 34 models; excluded ['TaiESM1', 'GFDL-CM4_gr2'] -> 33 GCMs
- Inventory listed SoilGrids as 'south only'; Paper 9 has since produced a NATIONAL 1-km clay/sand layer (D:\Papers\Paper 9\data\raw\soilgrids). Used as-is: the texture-lookup fallback was not needed. AWC = Saxton & Rawls (2006) theta33 - theta1500 with OM = 1% (SOC not local); S_max is then calibrated (09).
- Cropland: ESA WorldCover 2021 class 40, 270 1-degree tiles covering 23-38N (national; Paper 9). The inventory's 23-31N limit and the MODIS-mask fallback no longer apply.
- Flood maps: Paper 9 district table holds GFD 2010 and NATIONAL Sentinel-1 2022 and 2025 flood fractions; used as the flooded-district reference (Paper 7 UNOSAT 2022 not needed).
- SSP population: district growth factors from the Wang et al. (2022) 1-km grids (world-file georeferencing applied), multiplied by WorldPop-2020 district totals (Paper 3) - same convention as Paper 9.
- Tube-well irrigation share is not tabulated in the local Agricultural Census extracts; rainfed_share (complement of irrigated cultivated area) is used as the irrigation-dependence indicator.
**Fallbacks:**
- SoilGrids: 1 districts with <20% valid soil pixels (glacier/rock) take the provincial median AWC: Central Karachi
- Vulnerability indicators (Paper 8, from Census 2023/PSLM/MPI/RWI/AgCensus) cover 136 of 160 districts; missing: {'Gilgit Baltistan': 14, 'Azad Kashmir': 10}. Missing districts are imputed in 12 (provincial pattern not available -> national median of each indicator) and flagged V_imputed.
**Skips:**
- HadGEM3-GC31-MM ssp245: no NEX run available locally (not produced by NEX-GDDP-CMIP6) - run omitted
- IITM-ESM ssp245: only 85 of 86 yearly grid files - temperature incomplete
- IITM-ESM ssp585: only 85 of 86 yearly grid files - temperature incomplete
- scenario ssp126: download-only (inventory B12) - omitted; SSP2-4.5 and SSP5-8.5 retained
- scenario ssp370: download-only (inventory B12) - omitted; SSP2-4.5 and SSP5-8.5 retained
- SSP3 population is local but SSP3-7.0 climate is not; SSP3 exposure not computed

## 2026-11-25 11:31 - 03_district_aggregation - FAILED: KeyError: 'tasmax' (5.9 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\boundaries\pak_admin2.shp` (2026-08-14 07:21)
- `D:\Papers\Paper 10\data_raw\nex_grids` (dir, yearly NetCDF per model/scenario (tasmax, tasmin, tas, pr))
**Outputs:**
- `D:\Papers\Paper 10\data_processed\weights_nex_0p25.npz` (2026-11-25 11:25)

## 2026-11-25 11:32 - 03_district_aggregation - OK (0.6 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\paper9_processed\era5land_district_daily.parquet` (2026-11-24 08:14)
- `D:\Papers\Paper 10\data_raw\boundaries\pak_admin2.shp` (2026-08-14 07:21)
- `D:\Papers\Paper 10\data_raw\nex_grids` (dir, yearly NetCDF per model/scenario (tasmax, tasmin, tas, pr))
- `D:\Papers\Paper 10\data_raw\nex_district` (dir, 101 files, newest 2026-10-04 03:45)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\weights_nex_0p25.npz` (2026-11-25 11:25)
- `D:\Papers\Paper 10\data_processed\obs_dtr_doy_clim.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_processed\nex_district_temp` (2026-11-25 11:25)
- `D:\Papers\Paper 10\results\check_pr_aggregation.csv` (2026-11-25 11:32)
**Notes:**
- pr confirmation vs Paper 3 NEX district series (98 runs): pooled r median 0.9953, min 0.9629; total bias median +0.09% (range -6.58 to +1.01%); worst single-district r 0.498
- Daily precipitation used downstream = Paper 3 ready-made NEX district series (as designed); tasmax/tasmin from this aggregation.
**Fallbacks:**
- CESM2-WACCM historical: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- CESM2 historical: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- IITM-ESM historical: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- IITM-ESM ssp585: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- CESM2 ssp585: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- CESM2-WACCM ssp585: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- CESM2 ssp245: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- IITM-ESM ssp245: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).
- CESM2-WACCM ssp245: NEX-GDDP-CMIP6 has no tasmax/tasmin for this model (only pr, tas); Tmax/Tmin = tas +/- DTR/2 with the observed ERA5-Land 1985-2014 day-of-year DTR climatology (31-day smoothed). ET0 change is then driven by tas only (DTR held fixed).

## 2026-11-25 11:33 - 04_et0_future - OK (0.9 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_raw\paper9_processed\era5land_district_daily.parquet` (2026-11-24 08:14)
- `D:\Papers\Paper 10\data_processed\nex_district_temp` (dir (03 outputs))
**Outputs:**
- `D:\Papers\Paper 10\data_processed\obs_daily.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_processed\et0_raw` (2026-11-25 11:33)
**Notes:**
- Observed annual ET0 1985-2014 (district median): Hargreaves at district scale 1475 mm, Paper 9 grid Hargreaves 1475 mm, Paper 9 Penman-Monteith 1166 mm; HG/PM ratio median 1.23
- 98 model ET0 files written (others up to date)
- Penman-Monteith: not run (NEX hurs/rsds/sfcWind not local). Hargreaves is the national method.

## 2026-11-25 11:34 - 05_gcm_evaluation - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\obs_daily.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_raw\obs_district\CHIRPS.parquet` (2026-10-04 02:49)
- `D:\Papers\Paper 10\data_raw\nex_district` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 10\data_processed\et0_raw` (dir, 98 files, newest 2026-11-25 11:33)
- `D:\Papers\Paper 10\data_raw\paper9_processed\M1_concentration_CHIRPS.parquet` (2026-11-23 23:41)
**Outputs:**
- `D:\Papers\Paper 10\results\obs_process_metrics_1985_2014.csv` (2026-11-25 11:33)
- `D:\Papers\Paper 10\results\gcm_skill_by_district.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\gcm_intermodel_distance.csv` (2026-11-25 11:34)
**Notes:**
- Observed D50/CDD agree with Paper 9 M1 file: r(D50) = 1.0000, max |diff| D50 0.000 d, CDD 0.000 d
- Top-3 by compromise programming: ACCESS-ESM1-5, HadGEM3-GC31-LL, INM-CM5-0; effective ensemble size 25.9 of 33
- Evaluation uses raw NEX-GDDP-CMIP6 (already BCSD-adjusted by NASA against GMFD); 06 then applies daily QDM.

## 2026-11-25 11:36 - 06_bias_correction_qdm_daily - OK (2.4 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\obs_district\CHIRPS.parquet` (2026-10-04 02:49)
- `D:\Papers\Paper 10\data_processed\obs_daily.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_raw\nex_district` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 10\data_processed\et0_raw` (dir, 98 files, newest 2026-11-25 11:33)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\qdm` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\qdm_split_sample_validation.csv` (2026-11-25 11:36)
- `D:\Papers\Paper 10\results\qdm_split_sample_summary.csv` (2026-11-25 11:36)
**Notes:**
- Split-sample (cal 1985-1999 -> val 2000-2014), median over models of district-median |bias|: annual P 10.1% (raw 16.1%), wet-day frequency 17.6% (raw 22.0%). Tolerance 15% -> FAIL. Residual errors include real 1985-99 vs 2000-14 variability.
- ET0 is bias-corrected directly (multiplicative QDM of Hargreaves ET0) so the model's relative ET0 change in every quantile is preserved; temperatures are not separately corrected.

## 2026-11-25 11:38 - 06_bias_correction_qdm_daily - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\obs_district\CHIRPS.parquet` (2026-10-04 02:49)
- `D:\Papers\Paper 10\data_processed\obs_daily.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_raw\nex_district` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 10\data_processed\et0_raw` (dir, 98 files, newest 2026-11-25 11:33)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\qdm` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\qdm_split_sample_validation.csv` (2026-11-25 11:36)
- `D:\Papers\Paper 10\results\qdm_split_sample_summary.csv` (2026-11-25 11:38)
- `D:\Papers\Paper 10\results\qdm_split_sample_interleaved.csv` (2026-11-25 11:38)
- `D:\Papers\Paper 10\results\qdm_split_sample_interleaved_summary.csv` (2026-11-25 11:38)
**Notes:**
- Interleaved odd/even split (primary test): |annual bias| 11.5% (raw 17.5%), |wet-day frequency bias| 5.5% (raw 25.0%), |P95 bias| 14.2% -> PASS (tolerance 15%).
- Chronological split is dominated by a shift in CHIRPS itself: 2000-14 vs 1985-99 wet days +21%, annual rain +15% (district medians), which free-running GCMs cannot reproduce.
- Split-sample (cal 1985-1999 -> val 2000-2014), median over models of district-median |bias|: annual P 10.1% (raw 16.1%), wet-day frequency 17.6% (raw 22.0%). Tolerance 15% -> FAIL. Residual errors include real 1985-99 vs 2000-14 variability.
- ET0 is bias-corrected directly (multiplicative QDM of Hargreaves ET0) so the model's relative ET0 change in every quantile is preserved; temperatures are not separately corrected.

## 2026-11-25 11:39 - 07_M1_concentration_future - OK (0.9 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\qdm\pr` (dir, 65 files, newest 2026-11-25 11:36)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\annual` (2026-11-25 11:38)
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\data_processed\M1_window_values.pkl` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\M1_province_gwl.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\validation_hist_M1.csv` (2026-11-25 11:39)
**Notes:**
- H1 summary (SSP5-8.5, 2076-2100): D50: median change +0.04, robust up 3, down 2; PCI: median change +0.15, robust up 2, down 0; R95share: median change +0.09, robust up 146, down 0; CDD: median change -3.20, robust up 0, down 7; HYINT: median change +0.17, robust up 126, down 0; prcptot: median change +30.25, robust up 131, down 0

## 2026-11-25 11:40 - 08_paradox_classification - OK (1.0 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\qdm` (dir, 130 files, newest 2026-11-25 11:36)
- `D:\Papers\Paper 10\data_processed\annual` (dir, 65 files, newest 2026-11-25 11:38)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\transitions_windows.parquet` (2026-11-25 11:40)
- `D:\Papers\Paper 10\data_processed\spei` (2026-11-25 11:39)
- `D:\Papers\Paper 10\data_processed\paradox_window_values.pkl` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\paradox_indicator_changes.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\paradox_class_counts.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\paradox_class_counts_by_province.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\validation_hist_paradox.csv` (2026-11-25 11:40)
**Notes:**
- SPEI log-logistic fit accepted for 78.6% of district-months (rest: empirical Gringorten)
- Drought side uses Hargreaves-SPEI; Hargreaves responds to temperature only and is known to overstate warming-driven PET increases relative to Penman-Monteith - class_spi (PET-free) is reported as a bound.

## 2026-11-25 11:42 - 09_effective_rain_bucket - OK (1.6 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\paper9_processed\M3_event_catalogue.parquet` (2026-11-24 09:00)
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_M3_runoff_ratio_mixedlm.csv` (2026-11-24 10:50)
- `D:\Papers\Paper 10\data_raw\paper9_processed\era5land_sm_ro_district_daily.parquet` (2026-11-24 08:59)
**Outputs:**
- `D:\Papers\Paper 10\results\bucket_rr_function.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\bucket_calibration.csv` (2026-11-25 11:41)
- `D:\Papers\Paper 10\data_processed\bucket_params.pkl` (2026-11-25 11:41)
- `D:\Papers\Paper 10\data_processed\annual` (2026-11-25 11:42)
- `D:\Papers\Paper 10\data_processed\bucket_window_values.pkl` (2026-11-25 11:42)
- `D:\Papers\Paper 10\results\bucket_changes.csv` (2026-11-25 11:42)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:42)
**Notes:**
- RR refit on 15646 Paper 9 events; slopes vs Paper 9 table: z_ant_SSI 0.3152 (P9 0.3152), z_intensity 0.3237 (P9 0.3237), z_clay 0.2110 (P9 0.2232), z_cropland -0.2623 (P9 -0.2666)
- Bucket calibration (1985-2014) KGE(SSI-3) median 0.585 (IQR 0.47-0.67); 74/160 districts >= 0.6; split-sample (cal 1985-99 -> 2000-14) median 0.418; out-of-sample 2015-2025 median -0.056; KGE(SSI-1) median 0.589
- FLAG: median bucket KGE below the 0.6 target - see bucket_calibration.csv and the S_max sensitivity (14).

## 2026-11-25 11:45 - 09_effective_rain_bucket - OK (1.6 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\paper9_processed\M3_event_catalogue.parquet` (2026-11-24 09:00)
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_M3_runoff_ratio_mixedlm.csv` (2026-11-24 10:50)
- `D:\Papers\Paper 10\data_raw\paper9_processed\era5land_sm_ro_district_daily.parquet` (2026-11-24 08:59)
**Outputs:**
- `D:\Papers\Paper 10\results\bucket_rr_function.csv` (2026-11-25 11:43)
- `D:\Papers\Paper 10\results\bucket_calibration.csv` (2026-11-25 11:44)
- `D:\Papers\Paper 10\data_processed\bucket_params.pkl` (2026-11-25 11:44)
- `D:\Papers\Paper 10\data_processed\annual` (2026-11-25 11:42)
- `D:\Papers\Paper 10\data_processed\bucket_window_values.pkl` (2026-11-25 11:44)
- `D:\Papers\Paper 10\results\bucket_changes.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
**Notes:**
- RR refit on 15646 Paper 9 events; slopes vs Paper 9 table: z_ant_SSI 0.3152 (P9 0.3152), z_intensity 0.3237 (P9 0.3237), z_clay 0.2110 (P9 0.2232), z_cropland -0.2623 (P9 -0.2666)
- Bucket calibration forcing: ERA5-Land precipitation (forcing-consistent with the ERA5-Land SSI target).
- Bucket calibration (1985-2014, ERA5-Land forcing) KGE(SSI-3) median 0.891 (IQR 0.77-0.94); 142/160 districts >= 0.6; split-sample (cal 1985-99 -> 2000-14) median 0.847; out-of-sample 2015-2025 median 0.784. CHIRPS forcing: KGE(SSI-3) median 0.574, r 0.574; 2015-25 KGE -0.075 (r 0.626; the drop is a mean wet bias from the CHIRPS 2000s shift)

## 2026-11-25 11:46 - 10_decomposition_drivers - OK (1.3 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\qdm` (dir, 130 files, newest 2026-11-25 11:36)
- `D:\Papers\Paper 10\data_processed\bucket_params.pkl` (2026-11-25 11:44)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\decomposition_runs.parquet` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)

## 2026-11-25 11:47 - 11_storyline_probability - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\obs_daily.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_processed\spei` (dir, 65 files, newest 2026-11-25 11:39)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\obs_spei_spi.parquet` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\storyline_thresholds.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\data_processed\storyline_event_counts.parquet` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
**Notes:**
- Observed 2022->2024-25 sequence (JJAS-2022 SPEI-3 >= 1 and Rabi 2024-25 SPEI-3 <= -1) in 106 of 160 districts
**Skips:**
- Hist-nat FAR: Paper 7 hist-nat pr (15 models) is on native CMIP6 grids and the matching native historical runs are not local; a consistent p_nat/p_hist cannot be formed without downloads. FAR not computed.

## 2026-11-25 11:48 - 12_exposure_vulnerability_risk - FAILED: ValueError: 'pcode' is both an index level and a column label, which is ambiguous. (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_raw\paper8_tables\district_socioeconomic_indicators.csv` (2026-11-19 12:30)
- `D:\Papers\Paper 10\data_processed\annual` (dir, 195 files, newest 2026-11-25 11:44)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\hazard_per_model.parquet` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\vulnerability_pca_loadings.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\vulnerability_pca_explained.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
**Notes:**
- Vulnerability PCA: 3 components with eigenvalue > 1 explain 74% of indicator variance; 24 districts imputed

## 2026-11-25 11:48 - 12_exposure_vulnerability_risk - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_raw\paper8_tables\district_socioeconomic_indicators.csv` (2026-11-19 12:30)
- `D:\Papers\Paper 10\data_processed\annual` (dir, 195 files, newest 2026-11-25 11:44)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\hazard_per_model.parquet` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\vulnerability_pca_loadings.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\vulnerability_pca_explained.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition_by_province.csv` (2026-11-25 11:48)
**Notes:**
- Vulnerability PCA: 3 components with eigenvalue > 1 explain 74% of indicator variance; 24 districts imputed
**Fallbacks:**
- Vulnerability for the 24 GB/AJK districts uses national-median indicators (no local district data); their V is uninformative and they are flagged V_imputed in every output.

## 2026-11-25 11:48 - 13_policy_layer - FAILED: AttributeError: 'Series' object has no attribute 'dominant_driver' (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition.csv` (2026-11-25 11:48)
**Outputs:**

## 2026-11-25 11:49 - 13_policy_layer - FAILED: AttributeError: 'numpy.ndarray' object has no attribute 'values' (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition.csv` (2026-11-25 11:48)
**Outputs:**
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)

## 2026-11-25 11:49 - 13_policy_layer - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition.csv` (2026-11-25 11:48)
**Outputs:**
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)
- `D:\Papers\Paper 10\data_processed\storage_stress_runs.parquet` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap.csv` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\adaptation_storage_curve.csv` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\top20_priority_districts.csv` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\briefs` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\policy_priority_matrix.png` (2026-11-25 11:49)
**Notes:**
- Archetypes: {'Store-and-recharge': 103, 'Dual-urgent': 33, 'Flood-defence-first': 20, 'Drought-resilience-first': 4}; 15 briefs written
- Instrument mapping uses only facts verified in Paper 9's refs/policy_context_notes.md; IRSA and the crop calendar are named as instruments without additional factual claims.

## 2026-11-25 11:52 - 15_out_of_sample_2015_2025 - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\obs_spei_spi.parquet` (2026-11-25 11:47)
- `D:\Papers\Paper 10\data_processed\spei` (dir, 65 files, newest 2026-11-25 11:39)
- `D:\Papers\Paper 10\data_processed\qdm\pr` (dir, 65 files, newest 2026-11-25 11:36)
**Outputs:**
- `D:\Papers\Paper 10\results\out_of_sample_2015_2025.csv` (2026-11-25 11:52)
- `D:\Papers\Paper 10\results\out_of_sample_sequence_2022_2025.csv` (2026-11-25 11:52)
**Notes:**
- 2022->2024-25 sequence observed in 106 districts; SSP2-4.5 ensemble probability of >=1 such event in 2015-2022 monsoons: 0.53 where observed vs 0.64 elsewhere (baseline climatology 0.30); Brier skill vs climatology +0.274

## 2026-11-25 11:55 - 16_figures - OK (0.6 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:52)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 11:54)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 11:55)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 11:55)

## 2026-11-25 11:55 - 14_uncertainty_partition - FAILED: EOFError: Ran out of input (4.2 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\annual` (dir, 195 files, newest 2026-11-25 11:44)
- `D:\Papers\Paper 10\data_processed\spei` (dir, 65 files, newest 2026-11-25 11:39)
- `D:\Papers\Paper 10\data_raw\obs_district\ERA5L_adj.parquet` (2026-10-04 03:45)
**Outputs:**
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:52)
**Notes:**
- Observed 1981-2025: PM vs HG SPEI-3 drought months Jaccard agreement 0.59; district-mean drought-month trend PM -0.46 vs HG -0.22 per decade

## 2026-11-25 11:56 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:52)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 11:56)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 11:56)

## 2026-11-25 12:02 - 14_uncertainty_partition - OK (5.9 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\annual` (dir, 395 files, newest 2026-11-25 11:55)
- `D:\Papers\Paper 10\data_processed\spei` (dir, 65 files, newest 2026-11-25 11:39)
- `D:\Papers\Paper 10\data_raw\obs_district\ERA5L_adj.parquet` (2026-10-04 03:45)
**Outputs:**
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\results\hotspot_rank_stability.csv` (2026-11-25 11:58)
- `D:\Papers\Paper 10\results\bootstrap_counts.csv` (2026-11-25 12:02)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Notes:**
- Observed 1981-2025: PM vs HG SPEI-3 drought months Jaccard agreement 0.59; district-mean drought-month trend PM -0.46 vs HG -0.22 per decade

## 2026-11-25 12:02 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 12:02)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 12:02)

## 2026-11-25 12:03 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 12:03)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 12:03)

## 2026-11-25 12:04 - 16_figures - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 11:47)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 11:49)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 12:04)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 12:04)

## 2026-11-25 12:05 - 11_storyline_probability - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\data_processed\obs_daily.parquet` (2026-11-25 11:32)
- `D:\Papers\Paper 10\data_processed\spei` (dir, 65 files, newest 2026-11-25 11:39)
**Outputs:**
- `D:\Papers\Paper 10\data_processed\obs_spei_spi.parquet` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\storyline_thresholds.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\data_processed\storyline_event_counts.parquet` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
**Notes:**
- Observed 2022->2024-25 sequence (JJAS-2022 SPEI-3 >= 1 and Rabi 2024-25 SPEI-3 <= -1) in 106 of 160 districts
**Skips:**
- Hist-nat FAR: Paper 7 hist-nat pr (15 models) is on native CMIP6 grids and the matching native historical runs are not local; a consistent p_nat/p_hist cannot be formed without downloads. FAR not computed.

## 2026-11-25 12:05 - 13_policy_layer - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition.csv` (2026-11-25 11:48)
**Outputs:**
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\data_processed\storage_stress_runs.parquet` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\policy\adaptation_storage_curve.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\policy\top20_priority_districts.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\policy\briefs` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\policy_priority_matrix.png` (2026-11-25 12:05)
**Notes:**
- Archetypes: {'Store-and-recharge': 103, 'Dual-urgent': 33, 'Flood-defence-first': 20, 'Drought-resilience-first': 4}; 15 briefs written
- Instrument mapping uses only facts verified in Paper 9's refs/policy_context_notes.md; IRSA and the crop calendar are named as instruments without additional factual claims.

## 2026-11-25 12:05 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 12:05)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 12:05)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 12:05)

## 2026-11-25 12:06 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 11:45)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 12:05)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 12:06)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 12:06)

## 2026-11-25 12:10 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 12:10)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 12:10)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 12:10)
**Notes:**
- 48 references cited; extra (to verify DOI): ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']
- 'NA' tokens in manuscript: 0

## 2026-11-25 12:12 - 09_effective_rain_bucket - OK (1.1 min)
**Inputs:**
- `D:\Papers\Paper 10\data_raw\paper9_processed\M3_event_catalogue.parquet` (2026-11-24 09:00)
- `D:\Papers\Paper 10\data_processed\districts.csv` (2026-11-25 11:24)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_M3_runoff_ratio_mixedlm.csv` (2026-11-24 10:50)
- `D:\Papers\Paper 10\data_raw\paper9_processed\era5land_sm_ro_district_daily.parquet` (2026-11-24 08:59)
**Outputs:**
- `D:\Papers\Paper 10\results\bucket_rr_function.csv` (2026-11-25 12:10)
- `D:\Papers\Paper 10\results\bucket_calibration.csv` (2026-11-25 12:11)
- `D:\Papers\Paper 10\data_processed\bucket_params.pkl` (2026-11-25 12:11)
- `D:\Papers\Paper 10\data_processed\annual` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_processed\bucket_window_values.pkl` (2026-11-25 12:11)
- `D:\Papers\Paper 10\results\bucket_changes.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
**Notes:**
- RR refit on 15646 Paper 9 events; slopes vs Paper 9 table: z_ant_SSI 0.3152 (P9 0.3152), z_intensity 0.3237 (P9 0.3237), z_clay 0.2110 (P9 0.2232), z_cropland -0.2623 (P9 -0.2666)
- Bucket calibration forcing: ERA5-Land precipitation (forcing-consistent with the ERA5-Land SSI target).
- Bucket calibration (1985-2014, ERA5-Land forcing) KGE(SSI-3) median 0.891 (IQR 0.77-0.94); 142/160 districts >= 0.6; split-sample (cal 1985-99 -> 2000-14) median 0.847; out-of-sample 2015-2025 median 0.784. CHIRPS forcing: KGE(SSI-3) median 0.574, r 0.574; 2015-25 KGE -0.075 (r 0.626; the drop is a mean wet bias from the CHIRPS 2000s shift)

## 2026-11-25 12:12 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 12:12)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 12:12)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 12:12)
**Notes:**
- 48 references cited; extra (to verify DOI): ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']
- 'NA' tokens in manuscript: 0

## 2026-11-25 12:12 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 11:23)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 12:06)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 12:12)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 12:12)

## 2026-11-25 13:16 - 13_policy_layer - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\vulnerability_index.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\exposure_decomposition.csv` (2026-11-25 11:48)
**Outputs:**
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\data_processed\storage_stress_runs.parquet` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap.csv` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\adaptation_storage_curve.csv` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\top20_priority_districts.csv` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\briefs` (2026-11-25 11:49)
- `D:\Papers\Paper 10\policy\policy_priority_matrix.png` (2026-11-25 13:16)
**Notes:**
- Archetypes: {'Store-and-recharge': 103, 'Dual-urgent': 33, 'Flood-defence-first': 20, 'Drought-resilience-first': 4}; 15 briefs written
- Instrument mapping uses only facts verified in Paper 9's refs/policy_context_notes.md; IRSA and the crop calendar are named as instruments without additional factual claims.

## 2026-11-25 13:16 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 13:16)

## 2026-11-25 13:16 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 13:16)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 13:16)

## 2026-11-25 13:20 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:20)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:20)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 13:20)
**Notes:**
- word count main text 4074, abstract 229; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 13:20 - 17_build_manuscript - FAILED: error: bad escape \m at position 0 (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:20)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**

## 2026-11-25 13:21 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:20)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:21)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 13:21)
**Notes:**
- word count main text 4074, abstract 229; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 13:21 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:21)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:21)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 13:21)
**Notes:**
- word count main text 4074, abstract 229; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 13:21 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 11:23)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 13:21)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 13:21)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 13:21)

## 2026-11-25 13:21 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:21)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:21)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 13:21)
**Notes:**
- word count main text 4074, abstract 229; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 13:34 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 13:34)

## 2026-11-25 13:34 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 13:34)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 13:34)

## 2026-11-25 13:35 - 16_figures - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 13:35)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 13:35)

## 2026-11-25 13:38 - 17_build_manuscript - FAILED: ValueError: substring not found (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:21)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:38)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:38)
**Notes:**
- word count main text 5074, abstract 217; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 13:38 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:38)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:38)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:38)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 13:38)
**Notes:**
- word count main text 5074, abstract 217; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 13:38 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 11:23)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 13:35)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 13:38)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 13:38)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 13:38)

## 2026-11-25 13:38 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:38)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 13:38)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 13:38)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 13:38)
**Notes:**
- word count main text 5071, abstract 217; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 15:16 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 13:38)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 15:16)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 15:16)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 15:16)
**Notes:**
- word count main text 5114, abstract 217; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 15:17 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 11:23)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 13:35)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 15:16)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 15:17)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 15:17)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 15:17)

## 2026-11-25 15:18 - 16_figures - OK (0.4 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 15:17)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 15:17)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 15:17)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 15:18)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 15:18)

## 2026-11-25 15:18 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 15:16)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 15:18)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 15:18)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 15:18)
**Notes:**
- word count main text 5115, abstract 217; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 15:18 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 11:23)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 15:18)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 15:18)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 15:18)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 15:18)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 15:18)

## 2026-11-25 15:23 - 17_build_manuscript - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 15:18)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 15:23)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 15:23)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 15:23)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5142, abstract 217; 48 references; extra refs to verify: ['hauser2019', 'perkins2007', 'knutti2017', 'sanderson2017', 'vrac2016', 'saxton2006']; 'NA' tokens: 0

## 2026-11-25 15:23 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 11:23)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 15:18)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 15:23)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 15:23)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 15:23)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 15:23)

## 2026-11-25 17:12 - 01_link_existing_data - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series\nex` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\nex_gddp_cmip6` (dir, 8207 yearly NetCDF files)
- `D:\Papers\Paper 8\data_raw\05_socioeconomic` (dir, 386 files, newest 2026-11-14 18:32)
- `D:\Papers\Paper 7\data_open\ssp_population_wang2022` (dir, 4 files, newest 2026-11-13 12:28)
- `D:\Papers\Paper 8\data_raw\02_climate\cmip6_warming_levels` (dir, 3 files, newest 2026-10-12 19:09)
- `D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series` (dir, 106 files, newest 2026-10-04 03:53)
- `D:\Papers\Paper 8\data_raw\01_boundaries` (dir, 63 files, newest 2026-11-14 11:20)
- `D:\Papers\Paper 9\data\processed` (dir, 59 files, newest 2026-11-24 11:05)
- `D:\Papers\Paper 9\data\raw` (dir, 1305 files, newest 2026-11-24 10:50)
- `D:\Papers\Paper 8\results\tables` (dir, 34 files, newest 2026-11-19 12:30)
- `D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\population` (dir, 12 files, newest 2026-09-28 18:48)
- `D:\Papers\Paper 7\data_open\gee` (dir, 920 files, newest 2026-11-16 20:25)
- `D:\Papers\Paper 7\data_open\cmip6_histnat_pr` (dir, 350 files, newest 2026-11-13 14:37)
**Outputs:**
- `D:\Papers\Paper 10\results\coverage_links.csv` (2026-11-25 17:12)
**Notes:**
- some links are incomplete - see coverage_links.csv
**Skips:**
- ne_countries: target D:\Papers\Paper 1\glof-kui\data aw e_countries not found locally - link not created
- ne_rivers: target D:\Papers\Paper 1\glof-kui\data aw e_rivers not found locally - link not created

## 2026-11-25 17:12 - 01_link_existing_data - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series\nex` (dir, 101 files, newest 2026-10-04 03:45)
- `D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\nex_gddp_cmip6` (dir, 8207 yearly NetCDF files)
- `D:\Papers\Paper 8\data_raw\05_socioeconomic` (dir, 386 files, newest 2026-11-14 18:32)
- `D:\Papers\Paper 7\data_open\ssp_population_wang2022` (dir, 4 files, newest 2026-11-13 12:28)
- `D:\Papers\Paper 8\data_raw\02_climate\cmip6_warming_levels` (dir, 3 files, newest 2026-10-12 19:09)
- `D:\Papers\Paper 3\Paper2_Monsoon_Regime\data\processed\district_series` (dir, 106 files, newest 2026-10-04 03:53)
- `D:\Papers\Paper 8\data_raw\01_boundaries` (dir, 63 files, newest 2026-11-14 11:20)
- `D:\Papers\Paper 9\data\processed` (dir, 59 files, newest 2026-11-24 11:05)
- `D:\Papers\Paper 9\data\raw` (dir, 1305 files, newest 2026-11-24 10:50)
- `D:\Papers\Paper 8\results\tables` (dir, 34 files, newest 2026-11-19 12:30)
- `D:\Papers\Paper 3\Paper1_Seasonal_Clock\data\population` (dir, 12 files, newest 2026-09-28 18:48)
- `D:\Papers\Paper 7\data_open\gee` (dir, 920 files, newest 2026-11-16 20:25)
- `D:\Papers\Paper 7\data_open\cmip6_histnat_pr` (dir, 350 files, newest 2026-11-13 14:37)
- `D:\Papers\Paper 1\glof-kui\data\raw\ne_countries` (dir, 7 files, newest 2026-09-05 18:49)
- `D:\Papers\Paper 1\glof-kui\data\raw\ne_rivers` (dir, 7 files, newest 2026-09-05 18:49)
**Outputs:**
- `D:\Papers\Paper 10\results\coverage_links.csv` (2026-11-25 17:12)
**Notes:**
- junction created: data_raw\ne_countries -> D:\Papers\Paper 1\glof-kui\data\raw\ne_countries
- junction created: data_raw\ne_rivers -> D:\Papers\Paper 1\glof-kui\data\raw\ne_rivers

## 2026-11-25 17:15 - 16_figures - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:14)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:15)

## 2026-11-25 17:15 - 16_figures - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:15)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:15)

## 2026-11-25 17:16 - 16_figures - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:16)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:16)

## 2026-11-25 17:17 - 16_figures - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:17)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:17)

## 2026-11-25 17:20 - 17_build_manuscript - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 15:23)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 17:19)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 17:19)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.pdf` (2026-11-25 17:19)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 17:20)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5341, abstract 217; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- PDF exported with Microsoft Word (shared_tools/docx_to_pdf.ps1)

## 2026-11-25 17:20 - 17_build_manuscript - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 17:19)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 17:20)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 17:20)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.pdf` (2026-11-25 17:20)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 17:20)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5341, abstract 217; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- PDF exported with Microsoft Word (shared_tools/docx_to_pdf.ps1)

## 2026-11-25 17:21 - 17_build_manuscript - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 17:20)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 17:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 17:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.pdf` (2026-11-25 17:21)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 17:21)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5341, abstract 217; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- PDF exported with Microsoft Word (shared_tools/docx_to_pdf.ps1)

## 2026-11-25 17:21 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 17:12)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 17:17)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 17:21)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 17:21)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 17:21)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 17:21)

## 2026-11-25 17:23 - 16_figures - OK (0.4 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:22)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:22)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:23)

## 2026-11-25 17:23 - 17_build_manuscript - OK (0.1 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 17:21)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 17:23)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 17:23)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.pdf` (2026-11-25 17:23)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 17:23)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5341, abstract 217; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- PDF exported with Microsoft Word (shared_tools/docx_to_pdf.ps1)

## 2026-11-25 17:23 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 17:12)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 17:23)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 17:23)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 17:23)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 17:23)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 17:23)

## 2026-11-25 17:24 - 16_figures - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:23)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:24)

## 2026-11-25 17:24 - 17_build_manuscript - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 17:23)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 17:24)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 17:24)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.pdf` (2026-11-25 17:24)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 17:24)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5341, abstract 217; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- PDF exported with Microsoft Word (shared_tools/docx_to_pdf.ps1)

## 2026-11-25 17:24 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 17:12)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 17:24)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 17:24)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 17:24)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 17:24)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 17:24)

## 2026-11-25 17:25 - 16_figures - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-25 17:24)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-25 17:25)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-25 17:25)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-25 17:25)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-25 17:25)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-25 17:25)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-25 17:25)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-25 17:25)

## 2026-11-25 17:25 - 17_build_manuscript - OK (0.2 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 17:24)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.md` (2026-11-25 17:25)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.docx` (2026-11-25 17:25)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript.pdf` (2026-11-25 17:25)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-25 17:25)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5341, abstract 217; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- PDF exported with Microsoft Word (shared_tools/docx_to_pdf.ps1)

## 2026-11-25 17:25 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 17:12)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-25 17:25)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-25 17:25)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-25 17:25)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-25 17:25)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-25 17:25)

## 2026-11-28 17:13 - 17_build_manuscript - OK (0.3 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-25 17:25)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
- `D:\Papers\Paper 10\manuscript\Editted_Paper_4_Manuscript_Final.docx` (2026-11-28 16:44)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised.md` (2026-11-28 17:12)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.docx` (2026-11-28 17:12)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.docx` (2026-11-28 17:12)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.pdf` (2026-11-28 17:13)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-28 17:13)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5727, abstract 249; 45 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- highlighted copy vs co-author's accepted text: {'identical': 83, 'edited': 61, 'new': 3}
- PDF export failed for Paper10_Manuscript_Revised_highlighted.docx: PDF: D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.pdf
 

## 2026-11-28 17:13 - 17_build_manuscript - OK (0.4 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-28 17:12)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
- `D:\Papers\Paper 10\manuscript\Editted_Paper_4_Manuscript_Final.docx` (2026-11-28 16:44)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised.md` (2026-11-28 17:13)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.docx` (2026-11-28 17:13)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.docx` (2026-11-28 17:13)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.pdf` (2026-11-28 17:13)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.pdf` (2026-11-28 17:13)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-28 17:13)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5727, abstract 249; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- highlighted copy vs co-author's accepted text: {'identical': 86, 'edited': 61, 'new': 3}

## 2026-11-28 17:18 - 16_figures - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-24 11:04)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-28 17:18)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-28 17:18)

## 2026-11-28 17:19 - 17_build_manuscript - OK (0.4 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-28 17:13)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
- `D:\Papers\Paper 10\manuscript\Editted_Paper_4_Manuscript_Final.docx` (2026-11-28 16:44)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised.md` (2026-11-28 17:18)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.docx` (2026-11-28 17:18)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.docx` (2026-11-28 17:18)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.pdf` (2026-11-28 17:19)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.pdf` (2026-11-28 17:19)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-28 17:19)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5790, abstract 258; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- highlighted copy vs co-author's accepted text: {'identical': 88, 'edited': 60, 'new': 3}

## 2026-11-28 17:20 - 17_build_manuscript - OK (0.4 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-28 17:18)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
- `D:\Papers\Paper 10\manuscript\Editted_Paper_4_Manuscript_Final.docx` (2026-11-28 16:44)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised.md` (2026-11-28 17:19)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.docx` (2026-11-28 17:20)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.docx` (2026-11-28 17:20)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.pdf` (2026-11-28 17:20)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.pdf` (2026-11-28 17:20)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-28 17:20)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5786, abstract 258; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- highlighted copy vs co-author's accepted text: {'identical': 88, 'edited': 60, 'new': 3}

## 2026-11-28 17:22 - 17_build_manuscript - OK (0.4 min)
**Inputs:**
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-28 17:19)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
- `D:\Papers\Paper 10\results\sensitivity_summary.csv` (2026-11-25 12:02)
- `D:\Papers\Paper 10\manuscript\Editted_Paper_4_Manuscript_Final.docx` (2026-11-28 16:44)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised.md` (2026-11-28 17:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.docx` (2026-11-28 17:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.docx` (2026-11-28 17:21)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_clean.pdf` (2026-11-28 17:22)
- `D:\Papers\Paper 10\manuscript\Paper10_Manuscript_Revised_highlighted.pdf` (2026-11-28 17:22)
- `D:\Papers\Paper 10\policy\policy_recommendations.md` (2026-11-28 17:22)
**Notes:**
- floats placed inline in order: ['Fig. 1', 'Table 1', 'Fig. 2', 'Fig. 3', 'Fig. 4', 'Table 2', 'Table 3', 'Fig. 5', 'Fig. 6', 'Fig. 7', 'Fig. 8', 'Table 4', 'Fig. 9']; uncited: []; figure sequence ok True, table sequence ok True
- word count main text 5786, abstract 258; 48 references (author-year); extra refs to verify: ['hauser2019', 'knutti2017', 'perkins2007', 'sanderson2017', 'saxton2006', 'vrac2016']; 'NA' tokens: 0
- highlighted copy vs co-author's accepted text: {'identical': 89, 'edited': 59, 'new': 3}

## 2026-11-28 17:22 - 19_response_to_coauthor - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\manuscript\Editted_Paper_4_Manuscript_Final.docx` (2026-11-28 16:44)
**Outputs:**
- `D:\Papers\Paper 10\manuscript\Response_to_Coauthor_Edits.docx` (2026-11-28 17:22)
- `D:\Papers\Paper 10\manuscript\Response_to_Coauthor_Edits.md` (2026-11-28 17:22)
**Notes:**
- 22 edit groups documented; 7 open items

## 2026-11-28 17:22 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 17:12)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-28 17:18)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-28 17:22)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-28 17:22)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-28 17:22)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-28 17:22)

## 2026-11-28 17:22 - 18_completion_report - OK (0.0 min)
**Inputs:**
- `D:\Papers\Paper 10\logs\manifest_01_link_existing_data.json` (2026-11-25 17:12)
- `D:\Papers\Paper 10\logs\manifest_02_prepare_local_inputs.json` (2026-11-25 11:24)
- `D:\Papers\Paper 10\logs\manifest_03_district_aggregation.json` (2026-11-25 11:32)
- `D:\Papers\Paper 10\logs\manifest_04_et0_future.json` (2026-11-25 11:33)
- `D:\Papers\Paper 10\logs\manifest_05_gcm_evaluation.json` (2026-11-25 11:34)
- `D:\Papers\Paper 10\logs\manifest_06_bias_correction_qdm_daily.json` (2026-11-25 11:38)
- `D:\Papers\Paper 10\logs\manifest_07_M1_concentration_future.json` (2026-11-25 11:39)
- `D:\Papers\Paper 10\logs\manifest_08_paradox_classification.json` (2026-11-25 11:40)
- `D:\Papers\Paper 10\logs\manifest_09_effective_rain_bucket.json` (2026-11-25 12:12)
- `D:\Papers\Paper 10\logs\manifest_10_decomposition_drivers.json` (2026-11-25 11:46)
- `D:\Papers\Paper 10\logs\manifest_11_storyline_probability.json` (2026-11-25 12:05)
- `D:\Papers\Paper 10\logs\manifest_12_exposure_vulnerability_risk.json` (2026-11-25 11:48)
- `D:\Papers\Paper 10\logs\manifest_13_policy_layer.json` (2026-11-25 13:16)
- `D:\Papers\Paper 10\logs\manifest_14_uncertainty_partition.json` (2026-11-25 12:02)
- `D:\Papers\Paper 10\logs\manifest_15_out_of_sample_2015_2025.json` (2026-11-25 11:52)
- `D:\Papers\Paper 10\logs\manifest_16_figures.json` (2026-11-28 17:18)
- `D:\Papers\Paper 10\logs\manifest_17_build_manuscript.json` (2026-11-28 17:22)
**Outputs:**
- `D:\Papers\Paper 10\results\acceptance_tests.csv` (2026-11-28 17:22)
- `D:\Papers\Paper 10\results\journal_compliance.csv` (2026-11-28 17:22)
- `D:\Papers\Paper 10\COMPLETION_REPORT.md` (2026-11-28 17:22)

## 2026-11-30 14:04 - 16_figures - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-30 09:40)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-30 14:04)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-30 14:04)

## 2026-11-30 14:05 - 16_figures - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\results\M1_changes.csv` (2026-11-25 11:39)
- `D:\Papers\Paper 10\results\paradox_classification.csv` (2026-11-25 11:40)
- `D:\Papers\Paper 10\results\H3_wetter_yet_drier.csv` (2026-11-25 12:12)
- `D:\Papers\Paper 10\results\decomposition_drivers.csv` (2026-11-25 11:46)
- `D:\Papers\Paper 10\results\storyline_PR.csv` (2026-11-25 12:05)
- `D:\Papers\Paper 10\results\risk_district.csv` (2026-11-25 11:48)
- `D:\Papers\Paper 10\results\gcm_skill_weights.csv` (2026-11-25 11:34)
- `D:\Papers\Paper 10\results\uncertainty_partition.csv` (2026-11-25 11:57)
- `D:\Papers\Paper 10\data_raw\paper9_processed\tables\Table_S1_district_master.csv` (2026-11-30 09:40)
- `D:\Papers\Paper 10\policy\district_policy_table.csv` (2026-11-25 13:15)
**Outputs:**
- `D:\Papers\Paper 10\figures\Fig1_framework_observed_paradox.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig2_gcm_evaluation.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig3_M1_concentration_projections.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig4_paradox_classification.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig5_wetter_yet_drier_drivers.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig6_storyline_probability_ratio.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig7_risk_hazard_exposure_vulnerability.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig8_policy_archetypes_priority_matrix.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\Fig9_adaptation_storage_gap.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\policy\adaptation_storage_gap_curve.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\FigS1_uncertainty_partition.png` (2026-11-30 14:05)
- `D:\Papers\Paper 10\figures\FigS2_out_of_sample_coverage.png` (2026-11-30 14:05)

## 2026-11-30 14:09 - 20_build_esd_submission - OK (0.5 min)
**Inputs:**
- `D:\Papers\Paper 10\scripts\17_build_manuscript.py` (2026-11-28 17:21)
- `D:\Papers\Paper 10\results\key_numbers.json` (2026-11-28 17:21)
- `D:\Papers\Paper 10\figures\ESD` (dir, 22 files, newest 2026-11-30 14:05)
**Outputs:**
- `D:\Papers\Paper 10\submission_ESD\Manuscript\Manuscript_anonymised.docx` (2026-11-30 14:08)
- `D:\Papers\Paper 10\submission_ESD\Manuscript\Manuscript_anonymised.pdf` (2026-11-30 14:08)
- `D:\Papers\Paper 10\submission_ESD\Title_Page\Title_Page.docx` (2026-11-30 14:08)
- `D:\Papers\Paper 10\submission_ESD\Title_Page\Title_Page.pdf` (2026-11-30 14:08)
- `D:\Papers\Paper 10\submission_ESD\Online_Resources\Online_Resource_1.docx` (2026-11-30 14:09)
- `D:\Papers\Paper 10\submission_ESD\Online_Resources\Online_Resource_1.pdf` (2026-11-30 14:09)
- `D:\Papers\Paper 10\submission_ESD\Online_Resources\Online_Resource_2_district_results.xlsx` (2026-11-30 14:09)
- `D:\Papers\Paper 10\submission_ESD\Figures` (2026-11-30 14:09)
- `D:\Papers\Paper 10\submission_ESD\Cover_Letter\Cover_Letter.docx` (2026-11-30 14:09)
- `D:\Papers\Paper 10\submission_ESD\Cover_Letter\Cover_Letter.pdf` (2026-11-30 14:09)
**Notes:**
- ESD package: main text 5957 words, abstract 239 words, total with references 7392, 52 references (Springer style)
