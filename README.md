# Alarm thresholds that hold on unused training clips fail on released test clips in some machine sections: false alarms in anomalous sound detection

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25337189.svg)](https://doi.org/10.5281/zenodo.25337189)

Code, analysis plans, per-draw results and result tables. Author: Jobin Varghese (Villa College).

A sound-based alarm for a new machine has to be built from few normal recordings. This study asks how many normal 10-s clips are enough, and whether an alarm that meets its false-alarm target on unused training clips also meets it on separately released test clips. Four detectors (STAT-kNN, the dense autoencoder of the DCASE baseline, PANNs-kNN and CLAP-kNN) were built from 8 to 512 normal clips for each of 15 machine sections of MIMII DG, with split-conformal thresholds for a false-alarm rate of 0.10. False alarms were measured on the released normal test clips of the same domain and, as a same-pool control, on unused clips of the training set. The six toy sections of the DCASE 2022 Task 2 development set were a planned replication.

## Main results
| Question | Result |
|---|---|
| H1 (primary): does the alarm need more clips than the ranking (AUC)? | **No common answer.** The ranking needed more clips than the alarm for STAT-kNN (Holm p = 0.031, fragile in sensitivity checks); no difference was shown for the other three detectors. |
| H2 (key secondary): is the false-alarm rate higher on released test clips than on unused training clips? | **Yes, for all four detectors** at 512 clips: 0.23–0.38 against 0.10 (mean gap 0.13–0.28, Holm p ≤ 0.035). The gap sat in bearing and some fan and gearbox sections (median gap 0.01–0.07) and was near zero for slider and valve; post hoc, it was not significant when any one of the first three machine types was left out. |
| Reliability at 512 clips | 27 of 60 section–detector pairs had no reliable alarm. |
| Post-hoc additional analysis | In the six sections with the largest gaps, the mean spectrum of the released normal test clips differed from that of the training clips by 2–8 times the chance limit. Why is not documented. |

## Contents
| Path | What it is |
|---|---|
| `PREREGISTRATION.md` | Analysis plan, fixed on 12 December 2026 before any run, smoke test or data download. It was **not** filed in a public registry, so it is best called a pre-specified plan. In this copy the author line was shortened (an acknowledgement and two internal references were removed); nothing else was changed. |
| `ADDENDUM_PLAN.md` | Plan of the post-hoc additional analysis of the gap (A1–A6), written on 13 December 2026 before its results were computed |
| `DEVIATIONS.md` | Deviations from the plan (D1: one section has 9 instead of 10 target-domain training clips) and notes added after the results were known |
| `code/pm15.py` | Whole experiment: download with MD5 checks, log-mel/STAT/PANNs/CLAP features, draws, detectors, thresholds, metrics, exact Wilcoxon tests with Holm correction, tables (`--selftest`, `--prepare`, `--worker K`, `--analyse`) |
| `code/pm15b.py` | Additional analysis A1–A6 on the saved features (reversed test, near-copies, spectra, removal of features) |
| `code/recheck_h1_h2.py` | Independent recomputation of H1 and H2 from `results/runs` (shares no code with `pm15.py`) |
| `code/manuscript_numbers.py`, `code/addendum_numbers.py` | Other numbers quoted in the paper, aggregated from the saved results |
| `code/make_figures.py`, `code/make_figures_extra.py` | Figures of the paper (write to `manuscript/figures/`) |
| `kaggle/` | Notebooks used for the runs (Kaggle CPU sessions, no GPU), the scripts that build them, and `HOW_TO_RUN.md` |
| `results/runs/` | One row file (`.csv.gz`) and one log (`.json`) per job: every draw, budget, threshold rule and evaluation set |
| `results/analysis/`, `results/SUMMARY.md` | H1 and H2 tables, curves, requirements per section, secondary and sensitivity tables |
| `results/addendum/` | Output of the additional analysis; `results/addendum_v1_incomplete/` is the first version, which stopped in two toy sections (DEVIATIONS N4) and is kept for comparison |
| `results/data_manifest.json`, `results/versions.json`, logs | MD5 and clip counts of the data used, package versions, run logs |
| `data/` | Data and model sources with licences and checksums; recording-condition counts; DCASE 2022 baseline AUC used for comparison |

Notes on reading the plans and logs:
1. Labels such as PM-05 and PM-15 are the author's project names. PM-05 is a separate study on the same public data whose feature code this one reused.
2. The "referee-style review" mentioned in the addendum plan and the deviations log was an internal, AI-assisted check of the first draft, not journal peer review.
3. The files mention working files that are not part of this release (the manuscript, `RESULTS_SUMMARY.md`, the internal review) and folders on the author's PC.

## Data
No audio is stored here. MIMII DG (https://doi.org/10.5281/zenodo.6529888) and the DCASE 2022 Task 2 development set (https://doi.org/10.5281/zenodo.6355122) are public under CC BY 4.0. The PANNs CNN14 weights come from https://doi.org/10.5281/zenodo.3987831 (CC BY 4.0) and CLAP from Hugging Face `laion/clap-htsat-unfused` (Apache-2.0). `code/pm15.py` downloads them and checks the MD5 sums listed in `data/SOURCES.md`.

## Check the results (no training, no download)
```
pip install -r requirements.txt
python code/pm15.py --selftest
python code/recheck_h1_h2.py results
python code/manuscript_numbers.py
python code/addendum_numbers.py
python code/make_figures.py
python code/make_figures_extra.py
```

## Rerun the experiment
See `kaggle/HOW_TO_RUN.md` (Kaggle CPU sessions; 231 jobs; about 18 h in total for the main run).

## Licence
Code: MIT (`LICENSE`). The result files are derived from CC BY 4.0 recordings; cite the dataset papers and Zenodo records when you use them.

## Versions
- **1.0.0**: first release.
