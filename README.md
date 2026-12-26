# msha-immediate-report-events

Category composition and non-injury share of immediately reportable mine events in the United States, MSHA 2000-2024.

- Target journal: China Safety Science Journal (中国安全科学学报).
- Manuscript version: v4 (stage 3), 307 lines, 52,587 bytes, SHA-256 0b61e4bed95d7e6192b90aefb165f8abd117c26f7997759137de82f27eb019f7.
- Contact: Chengxuan Wang, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China. ORCID 0009-0002-9609-2968.

## What this repository contains

This is a reproducibility archive for a descriptive ecological analysis of 8,377 immediately reportable mine events (IMMED_NOTIFY_CD 01-12) reported to the U.S. Mine Safety and Health Administration (MSHA) in 2013-2024, with 2000-2024 used as background and sensitivity. It contains aggregate derived tables, analysis scripts, results, figures, the Chinese manuscript, and the audit trail (Gate B adversarial review records v1 and v3, numeric reconciliation v4, STROBE checklist, revision notes v4). The record-level filtered event table (`msha_immed_notify_events_2000_2024.csv`, 35,403 rows, 6 MB) and the raw MSHA Accidents.zip / MinesProdYearly.zip files are NOT redistributed here; both are derived from publicly available MSHA Open Government Data and can be rebuilt with `scripts/build_stage2_panel.py`.

| Path | Contents |
|---|---|
| `manuscript/` | Manuscript v4, revision notes v4, numeric traceability (v4), STROBE checklist (Chinese, 30/31 reported, 96.77%), innovation assessment, target-journal selection and scope alignment, journal self-citation verification, quality gate report, Gate B adversarial review records v1 and v3 (three vendors each), and the stage 1 feasibility brief |
| `data/` | Aggregate derived tables: notify year panel 2000-2024 (25 years x 12 categories), category tables 2013-2024 and 2000-2024, annual totals, coal/metal stratification, breakpoint series, annual work-hours, plus stage 2 data dictionary, analysis plan, results narrative, Mensah 2025 literature check, and build metadata |
| `results/` | Stage 2 `results_stage2.json`, independent verification `verify_stage2_result.json` (794 assertions passed, 0 failed), v4 numeric reconciliation `check_numbers_v04.json` (87 assertions passed, 0 failed), and v4 mine-fire rate-model extension `rate_model_extra_v4.json` |
| `figures/` | Figure 1-3 at 600 dpi PNG and RGB LZW TIFF, source CSVs, `figure_sources.json`, `figure_captions.md`, `verify_figures.json` |
| `scripts/` | Stage 1 feasibility check, Stage 2 panel build / analysis / independent verification, figure generation, v4 rate-model extension, v4 manuscript builder, v4 measurement and number reconciliation library and runner, Gate B diagnostic verification and prompt builders |
| `docs/` | `data_manifest.md` with bytes and SHA-256 of every manuscript, data, results, figure and script file in this repository |

## Key results (2013-2024 primary window unless stated)

- Primary window: 8,377 immediately reportable events, annual average 698.1; coal 5,001 (59.70%) and metal/nonmetal 3,376 (40.30%).
- Roof fall 2,648 (31.61%), serious injury 1,816 (21.68%), hoisting 1,678 (20.03%) and mine fire 839 (10.02%) led the 12 categories; the top four totaled 6,981 (83.34%).
- No-injury events were 5,877 (70.16%; 95% CI 69.17%-71.13%). The 12-category association with no injury (chi-square 7,506.763, df=11, Cramér's V=0.9466) was dominated by category definition: three outcome-defined categories (serious injury, death, offsite injury) contributed 5,404.49 of the chi-square (71.99%, reported as 72.0%), and the nine hazard-type categories showed a much weaker association (chi-square 379.955, df=8, p<0.001, Cramér's V=0.2500, n=6,078).
- Total events declined by 4.733% per year in count (95% CI -5.327% to -4.135%) and by 3.561% per year in the work-hour-offset rate (95% CI -4.154% to -2.965%); OLS count -4.352% (R2=0.6629).
- Mine fire: count trend +2.613% per year (p=0.0101) with overdispersion (residual deviance 24.846, df=10, p=0.0056); 8-category Bonferroni-corrected count p=0.0806 (not significant), rate p=0.00221 (significant). The rate model was also overdispersed (residual deviance 20.409, df=10, p=0.0256, phi=2.041); quasi-Poisson p=0.0291 and negative binomial p=0.0056 (3.682%, 95% CI 1.062%-6.371%). Excluding 2019 gives count 2.542% (p=0.0142, corrected p=0.114) and rate 3.593% (corrected p=0.00369); excluding 2024 gives count 2.320% (p=0.0466, corrected p=0.373) and rate 3.715% (corrected p=0.0109); excluding both gives count 1.932% (p=0.1062, corrected p=0.849) and rate 3.358% (corrected p=0.0375). Treated as a monitoring signal only, not as an increasing trend.
- Death was stable (-0.944% per year, p=0.521). Flagged proportion was 9.91% in both 2013 and 2024 (range 9.22%-10.88%).
- Two coding breaks: 2002->2003 (NOT MARKED 13,484 -> 10,051; NO VALUE FOUND 33 -> 2,354) and 2011->2012 (marked events 1,675 -> 1,134; roof fall 804 -> 456); main window restricted to 2013-2024.
- Main-window unmarked records: 84,110 all accidents, 75,733 NO VALUE FOUND, 0 NOT MARKED.

## Reproduce

1. Download the MSHA Open Government Data annual files `Accidents.zip` and `MinesProdYearly.zip` (2000-2024) from https://www.msha.gov/data-and-reports (accessed 2026-12-26).
2. Run `scripts/build_stage2_panel.py` to rebuild the derived tables and event CSV.
3. Run `scripts/analysis_stage2.py` and `scripts/verify_stage2.py` to reproduce `results/results_stage2.json` and the assertion checks.
4. Run `scripts/make_figures_v1.py` for Figure 1-3, `scripts/extend_rate_model_v4.py` for the mine-fire rate-model extension, `scripts/build_manuscript_zh_v4.py` for the v4 manuscript, and `scripts/check_numbers_v04.py` for the 87-assertion numeric reconciliation.

Analysis was performed in Python 3.14 (NumPy, pandas, SciPy, statsmodels, matplotlib, Pillow). All scripts and results are provided as-is for review.

## Limitations

Descriptive ecological analysis of administrative reports. No individual risk estimation and no causal inference. Unmarked records do not mean no emergency event occurred, so under-reporting rates cannot be computed. The event location and the work-hour reporting unit do not fully correspond, so rate results are crude operational approximations. The 2011-2012 coding break has no documented administrative cause; the main window starts in 2013. Small categories (offsite injury 98, outburst 41, explosives 39, impounding dam 20) are described only. 2025-2026 records were excluded as incomplete. Data may be revised retrospectively by MSHA; this archive reflects the 2026-12-26 local cache. The 12-category chi-square is dominated by definitional structure and its Cramér's V should not be read as an empirical association strength.
