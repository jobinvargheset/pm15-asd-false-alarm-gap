# PM-15: how to run on Kaggle (CPU sessions, no GPU quota used)

**Status 12 Dec 2026: pushes, downloads and the ToyADMOS2 licence reading approved by the author. QUICK (`jobinvarghese1/pm15-quick-check`, folder `push_quick\`) PASSED at 07:57: self-test ok, 6 of 6 jobs, all tables and figures. Full run session 1 (`jobinvarghese1/pm15-clips-to-reliable-alarm`, 08:01) stopped after 2.0 h on the clip-count check (9 instead of 10 target training clips in bearing section 01; `../DEVIATIONS.md` D1), before any detector was scored. Restarted 10:13 as `jobinvarghese1/pm15-clips-to-reliable-alarm-s2` (folder `push_s2\`), from zero; ended cleanly after 11.1 h with 109 of 231 jobs, no failures. Session 3 (`jobinvarghese1/pm15-clips-to-reliable-alarm-s3`, folder `push_s3\`) resumed from that output and finished all 231 jobs in 6.4 h. ALL RUNS DONE; results in `../results/` and `../RESULTS_SUMMARY.md`.** AE at full size: about 13.3 min per job with 4 jobs at a time. Since QUICK, the script changed only for D1, and the notebook now saves its output if a stage fails. Measured in session 1: 48–50 min of feature extraction plus 5–8 min of download per machine type, so about 6.5 h for all seven. Measured there: fan zip 5.8 min, PANNs at most 0.6 s per clip (about 4 h for all), CLAP 0.27 s per clip (about 2 h). The text after the clip number does hold a condition code (fan: `m-n_W`, `m-n_X`, `f-n_A`, `f-n_B`).

Notebook: `pm15_kaggle.ipynb`, built from `../code/pm15.py` by `make_notebook.py` (rebuild after every edit). Design: `../PREREGISTRATION.md`. Changes: `../DEVIATIONS.md`. Data: `../data/SOURCES.md`.

## What the notebook downloads (to Kaggle, never to this PC)
- MIMII DG, five zips, 4.4 GB, CC BY 4.0 (Zenodo 6529888), MD5 checked
- ToyCar and ToyTrain from the DCASE 2022 development set, 1.8 GB, CC BY 4.0 (Zenodo 6355122), MD5 checked
- PANNs CNN14-16k weights, 359 MB (Zenodo 3987831), MD5 checked; CLAP weights from Hugging Face, about 0.6 GB (size not checked)

## Settings (every session)
**Accelerator: None (CPU)**, **Internet: On**, private. Before a push, list the existing kernels first, because several sessions push PM runs. `kernel-metadata.json` is ready; push from this folder with the Kaggle CLI, or import the notebook by hand and choose Save Version → Save & Run All.

## Step 1: QUICK check (do this first)
```powershell
python make_notebook.py --quick
```
It uses the fan zip only (0.9 GB), 2 sections, 8/16/32 clips, 2 seeds and 30 AE steps, and writes `results_quick/`, which is **never a result**. Expected time 15–25 min. Check that:
1. `selftest ok` is printed;
2. the condition groups look like machine settings (the file-name pattern was tested in PM-05, the text after the clip number was not);
3. `FAILED jobs: none` and 6 of 6 jobs finish;
4. the `panns` and `clap` log lines give the seconds per clip. Multiply by 25,200 clips for the full run.

## Step 2: full run
```powershell
python make_notebook.py
```
| Stage | What | Wall time (**estimate, not measured**) |
|---|---|---|
| Download + MD5 | 6.2 GB | 10–20 min |
| Log-mel, STAT | 25,200 clips | 5–10 min |
| PANNs | 25,200 clips, 4 CPU cores | about 3.5 h |
| CLAP | 25,200 clips, 4 CPU cores | about 3 h |
| kNN jobs | 21 | well under 1 h |
| AE jobs | 210 jobs, 2,940 fits of 2,000 steps, 4 processes | 6–9 h |
| Analysis | tables, tests, figures | 5–10 min |

**Total about 13–18 h = 2 CPU sessions, 0 GPU hours.** No new job starts after 11 h. Features come first, then kNN, then the AE on the primary sections, then the AE on the toy sections.

## Resume (next session)
Kaggle does not accept a run that ended in ERROR as an input (tried 12 Dec 2026), so the notebook now reports a failed stage (`STAGES:` line) and ends normally. Read that line: a run marked COMPLETE may still contain a failed stage.

1. Add the output of the last session (`...-s2`) as an input (Add Input → Your Work), or push a new kernel with it in `kernel_sources`.
2. Save & Run All again. `--prepare` copies the finished features (about 2 GB) and jobs; only missing ones run.
3. Repeat until `finished 231 of 231 jobs`. A job that fails twice is reported as missing.

Until all 15 primary sections are finished for all four detectors, `SUMMARY.md` says INCOMPLETE and gives no verdict for H1 or H2.

## What to send back
`results_pm15.zip` from the last session (everything except the feature cache).

| File | What |
|---|---|
| `SUMMARY.md` | H1, H2, S1–S6, sensitivity list, compute |
| `runs/<job>.csv.gz`, `runs/<job>.json` | one row per detector × arm × budget × seed × draw × threshold rule; job info |
| `analysis/requirements.csv` | n_alarm, n_rank and n\* per section and detector |
| `analysis/h1.csv`, `h2.csv`, `sensitivity.csv`, `s1_*` … `s4_*`, `curves_*.csv` | tables |
| `figures/fig1…fig3` | learning curves; deployment vs same-pool false alarms; required clips per section |
| `data_manifest.json`, `versions.json`, `jobs.json`, `run_log.txt`, `stdout_w*.txt` | provenance and logs |

## Checked so far, and not checked
**Checked without running (12 Dec 2026):** the script parses, has no undefined names, the notebook is valid, its script cell equals `pm15.py`, and the constants match the plan.

**Checked by QUICK on Kaggle (12 Dec 2026):** self-test, download and MD5, both encoders on CPU, all job types, analysis and figures, condition codes for fan.

The resume path worked in session 3 (253 files taken over). Memory, AE time and the audio of all seven zips passed in session 2. The file indexes of all seven zips were read: all clip counts are right except D1. One clip is identical in fan sections 01 and 02 (both source training); no duplicate lies within a section.

## Details the plan leaves open, fixed in the code before any run
- S3 uses only operating conditions with at least 64 clips, so every budget up to 64 can be filled. Sections with one condition are skipped.
- For STAT-kNN the leave-one-out rule z-scores on all n clips, including the left-out one, so it is only approximately conformal. It is a sensitivity check, not the primary rule.
- The gamma rule fixes the location at 0 (the DCASE baselines fit it freely).
- Section-level false-alarm means count an unusable alarm as 0, because it never fires. Figure 2 leaves those budgets out.
