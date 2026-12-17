# PM-15 pre-specified analysis plan: how many normal clips does a new machine need before its sound alarm is reliable?
Fixed 12 Dec 2026, **before any PM-15 run, smoke test or data download**. Only Zenodo file metadata, the dataset paper and prior papers had been read. Changes after this date go in `DEVIATIONS.md` with date and reason.
**Wording for the paper:** this plan is *not* publicly registered. Write "pre-specified analysis plan", never "pre-registered".
Author: Jobin Varghese (sole).

## 1. Overlap check (go/no-go gate): GO, with a narrowed claim
**The question as first listed ("few-shot learning curve: normal clips needed per new machine") is NO-GO as a claim.** AUC against the number of normal clips is already published:

| Prior work | What it already does | What it does not do |
|---|---|---|
| GenRep (saengthong2025genrep, ICASSP 2025) | 4, 16, 50, 100, 200 shots, half and full data; 5 seeds; DCASE 2020 | AUC/pAUC only; averages over machine types; no interval or test; no alarm threshold |
| Wu et al. (wu2025fewshot, Interspeech 2025) | 1, 5, 10 normal shots on MIMII and DCASE 2024; 3 trials; AUC said to saturate beyond 10 shots (two machine types shown) | AUC only; one fixed score quantile; no achieved false-alarm rate |
| Buck et al. (buck2025targetsize, DSP 2025) | 2, 5, 10 target-domain clips, four detectors, DCASE 2023; AUC up to 16 % higher | AUC only (**abstract read, full text not accessible**) |
| Wilkinghoff & Fritz (wilkinghoff2023limited) | pre-trained embeddings with few samples | no clip-count curve with an alarm threshold |
| DCASE 2022–2026 Task 2 (dohi2022dcase, dohi2023dcase, nishida2024dcase, nishida2025dcase, nishida2026dcase) | always 990 source + 10 target normal clips | the number of clips is a constant, not a factor |
| DACO (mkrtchian2026daco, preprint) | calibrates thresholds from 990 + 10 clips; reports a realised false-positive rate of about 0.21 at nominal 0.10 | clip count not varied; aim is model selection |
| Thai & Nguyen (thai2026categories, preprint) | few-shot thresholds and achieved false-alarm rate, 1–8 **images** (MVTec, VisA) | vision; no sound; no comparison with ranking saturation |
| Wilkinghoff & Cornaggia-Urrigshardt (wilkinghoff2022thresholds); F1-EV (wilkinghoff2024f1ev) | compare threshold rules for sound | no clip-count factor found (**first one: abstract only**) |

**What survives.** In sound-based monitoring nobody has asked whether the clips that are enough for a good *ranking* (AUC) are also enough for a usable *alarm*, when the detector and its threshold must both come from the same few clips. This is the PM-15 claim. A search finds no such study; that is evidence, not proof, so write "to our knowledge".

**Not PM-05.** PM-05 asks how much AUC is lost when a detector is moved to another corpus or machine type; its training size is fixed at 300 clips and it sets no threshold. PM-15 stays within one machine, varies the number of clips and judges the alarm. No shared question, table or experiment. PM-05 left few-shot use of the target clips to PM-15. **Also avoid:** PM-22 (thresholds across SNR) and PM-27 (threshold rules for process streams) keep their own factors; PM-15 fixes one primary rule and does not rank rules.

## 2. Primary question
**For a new machine, which needs more normal clips: learning to rank abnormal sounds (AUC), or setting an alarm whose false-alarm rate can be trusted?** The practical output is the number of clips per machine, n\*, with the share of machines that never get there.

## 3. Data
| | Corpus | Source | Licence | Role |
|---|---|---|---|---|
| **Primary** | MIMII DG (dohi2022mimiidg): fan, gearbox, bearing, slider, valve × sections 00–02 = **15 sections** | Zenodo 10.5281/zenodo.6529888 | CC BY 4.0 | all confirmatory tests |
| **Replication** | ToyCar, ToyTrain × sections 00–02 = 6 sections (harada2021toyadmos2) | DCASE 2022 Task 2 dev set, Zenodo 10.5281/zenodo.6355122 | CC BY 4.0 (this record) | reported apart; type-level sensitivity test |

Each section has 990 source-domain normal training clips, 10 target-domain normal training clips, and a test set of 50 normal + 50 anomalous clips per domain; all 10 s, 16 kHz, mono. Whole zips are downloaded and checked against Zenodo's MD5. If any section's counts differ, the run stops.

**Unit of inference: the section.** It stands for one monitored installation. In MIMII DG a section is a domain-shift scenario of a machine type and **not always a single physical machine** (gearbox section 02 mixes machine IDs), so the paper must say "machine section". Seeds, draws and clips are never treated as independent units.

## 4. Splits and clip budgets (leakage-safe)
- **Every section is handled on its own.** No clip, statistic or threshold from any other section or type is used. Frozen encoders were trained on AudioSet, not on these corpora.
- **Budgets: n ∈ {8, 16, 32, 64, 128, 256, 512} normal clips** (80 s to 85 min of sound).
- **Draw.** For seed s ∈ 0–9 and draw j, the 990 source training clips are permuted. The first 512 are the enrolment pool, and budget n uses its first n clips (nested). The other 478 are never used for enrolment in that draw.
- **n counts everything.** The n clips are split alternately: n/2 fit the detector ("bank") and n/2 set the threshold ("calibration"). Nothing is used twice.
- **Draws:** 10 seeds × 20 draws = 200 for the detectors without training, 10 seeds × 2 draws = 20 for the autoencoder.

Three normal test sets, scored by the same fitted detector:
| Set | Clips | Meaning |
|---|---|---|
| **Deployment (primary)** | the official 50 source-domain test normals | same operating domain, separately released test clips |
| **Same-pool control** | 50 random clips of the 478 unused training clips (all 478 also, detectors without training) | exchangeable with the enrolment clips by construction |
| **Shifted** | the official 50 target-domain test normals | changed conditions (secondary) |

Detection is measured on the 50 anomalous source-domain clips (target-domain ones: secondary). Test clips and all anomalies are never used to fit, calibrate or choose anything.

## 5. Detectors (one per class required by the series protocol, plus one)
| Detector | Type | Score |
|---|---|---|
| **STAT-kNN** | classical: mean and SD of 128 log-mel bands, z-scored on the bank | cosine distance to the nearest bank clip |
| **AE** | standard deep learning: the DCASE dense autoencoder (640-128×4-8-128×4-640; koizumi2020dcase), trained from scratch on the bank | mean reconstruction error |
| **PANNs-kNN** | frozen pre-trained CNN14-16k (kong2020panns) | as STAT-kNN |
| **CLAP-kNN** | frozen pre-trained HTSAT (wu2023clap) | as STAT-kNN |

**Equal tuning budget: zero for everyone.** There are no anomalies to tune on. Settings are fixed here and are identical at every n: k = 1; AE 2,000 steps, batch 256 five-frame vectors, Adam 1e-3, last step used. BEATs, the encoder behind GenRep, is not used because PM-05 found no official scriptable checkpoint; AST is left out because it is too slow on CPU. Both are stated as limitations. The AE budget is smaller than PM-05's (CPU), so its absolute AUC may be lower.

## 6. The alarm, and the definition of "reliable" (fixed in advance)
- **Target false-alarm rate α = 0.10**, the operating point of the DCASE baselines (90th percentile).
- **Primary threshold rule: split conformal** (vovk2013conditional, bates2023outliers): with m = n/2 calibration scores, the ⌈0.9(m+1)⌉-th smallest. If that rank exceeds m no finite threshold exists and the alarm is **unusable** at this n; this is the case at n = 8 and 16.

For a section and detector, over draws:
1. **Alarm-reliable at n:** the threshold is finite and the deployment false-alarm rate is **≤ 0.20** (twice the target, i.e. at most 10 of 50 clips) in **at least 90 % of draws**. An operator gets one enrolment, not the average of many, so the share of draws is judged, not the mean.
2. **Ranking-ready at n:** mean AUC is **within 0.02 of its value at n = 512 and at least 0.60**.
3. **Fully reliable at n:** alarm-reliable **and** mean detection rate at that threshold ≥ 0.50.

Each must hold at n *and at every larger budget*. The smallest such n gives n_alarm, n_rank and **n\***. A section that never qualifies is coded as one step beyond the grid (">512"), never dropped.

## 7. Hypotheses and decisions
- **H1 (primary, two-sided): which is the bottleneck?** D = log2 n_alarm − log2 n_rank per section, in grid steps. Exact Wilcoxon signed-rank test over the 15 sections (zeros dropped, exact null with ties), one test per detector, **Holm over 4 detectors**, α = 0.05. *Alarm-setting is the bottleneck* if D > 0 is significant for ≥ 3 of 4 detectors; *ranking is the bottleneck* if D < 0 is, for ≥ 3 of 4; otherwise "depends on the detector" or "no difference shown". All outcomes are publishable and are reported the same way.
- **H2 (key secondary, one-sided): clips from one recording period do not buy a trustworthy alarm.** ΔFAR = mean deployment FAR − mean same-pool FAR at n = 512, per section. H2: ΔFAR > 0. Same test, its own Holm family of 4; supported if ≥ 3 of 4 are significant.

Estimates are always given with the test: mean D and ΔFAR with 95 % bootstrap CIs over sections (10,000 resamples), and the full distribution of n\*.

**Secondary (descriptive, 95 % CIs, no confirmatory wording):**
- S1: share of sections fully reliable at each n, per detector (the practical table).
- S2: n\* by the iid prediction. With exchangeable clips the conformal false-alarm rate is Beta-distributed (vovk2013conditional), so a required n follows from arithmetic alone. Observed curves are set against this benchmark, including a Monte-Carlo version with the same 50 test clips and number of draws.
- S3: **one operating condition vs all.** For detectors without training, n ∈ {8, …, 64} clips are drawn from a single value of the condition coded in the file name instead of from all values.
- S4: the 10 target-domain clips as the only enrolment (leave-one-out threshold), tested on the shifted set; AUC for 2 and 5 clips.
- S5: Friedman test with Nemenyi critical difference over the 4 detectors on AUC at n = 32 and 512 (demsar2006stats).
- S6: the replication sections, with every table above.

**Sensitivity of H1 (fixed list):** AUC tolerance 0.01 and 0.05; FAR limit 0.15 and 0.25; sections with AUC(512) < 0.60 removed; leave-one-out conformal threshold (kNN only, full bank; floor n = 16); gamma 90th-percentile and empirical-quantile rules, which are finite at every n and so remove the arithmetic floor of the conformal rule; α = 0.05 with limit 0.10; all 21 sections; type-level sign-flip test over 7 types. **If H1's direction is "alarm" under the conformal rule but disappears under the gamma rule, the paper must say that the bottleneck is the conformal rank requirement, not the sound.**

## 8. Can the planned tests reach significance? (computed 12 Dec 2026, before any run)
| Test | Smallest possible p | After Holm × 4 | Reachable? |
|---|---|---|---|
| H1, 15 untied sections, two-sided | 6.1e-5 | 2.4e-4 | yes |
| H1, 8 untied sections | 0.0078 | 0.031 | yes |
| H1, 7 untied sections | 0.0156 | 0.0625 | **no**: needs ≥ 8 sections with D ≠ 0 at the first Holm step |
| H2, 15 sections, one-sided | 3.1e-5 | 1.2e-4 | yes |
| Type-level sign flip, 7 types, two-sided | 0.0156 | 0.0625 | **no**: therefore a sensitivity check reported uncorrected, never a confirmatory test |

Seeds and draws do not enter these numbers, because the section is the unit: more seeds sharpen each section's estimate but cannot create significance. Approximate 80 % power at the first Holm step needs a standardised mean difference of about 1.0 (H1) and 0.9 (H2) with 15 sections, so **only large effects are detectable**. A non-significant result is written as "not shown", with its interval, not as "no difference".

**Benchmark for the reliability rule** (exchangeable clips, no real data): the probability that the false-alarm rate is ≤ 0.20 is 0.97 / 0.97 / 0.99 / ≥ 0.999 / ≥ 0.999 at n = 32 / 64 / 128 / 256 / 512, and 0.97 / 0.95 / 0.97 / 0.98 / 0.99 when it is measured on 50 test clips. The 90 % rule is therefore attainable from n = 32 on, and not trivially passed. A floor follows: **n_alarm cannot be below 32 under the primary rule**, which favours "alarm is the bottleneck" when ranking settles early. This is a real cost of setting a threshold, but also an arithmetic one; hence the gamma-rule check above.

## 9. Controls and failure handling
- Same draws for all detectors (the AE uses draws 0 and 1 of each seed). The same-pool control uses 50 clips to match the deployment set's test noise.
- A failed job is retried once in the next session and then reported as missing. H1 and H2 are only interpreted when all 15 primary sections are complete for a detector.
- `QUICK` mode output goes to a separate folder and is never used as a result.

## 10. Compute
Kaggle **CPU** sessions, no GPU quota, 4 processes. 231 jobs (21 kNN + 210 AE) after feature extraction. Resumable. Estimates in `kaggle/HOW_TO_RUN.md` (not measured).

## 11. Limitations known in advance
- 15 sections from 5 machine types: sections of a type are correlated and only large effects are detectable.
- MIMII DG sounds were recorded in a sound-proof or anechoic room and mixed with factory noise. Recording times are not documented, so a gap between deployment and same-pool false alarms shows a difference between the released train and test clips, **not a proven time effect**.
- Draws within a section overlap (512 of 990 clips); they describe enrolment luck, not independent evidence.
- Each section has only 50 deployment normals: one false alarm is 2 points.
- The numbers hold for 10-s clips, α = 0.10 and these four detectors.

## 12. Outputs
`results/`: rows per draw, per-section n_alarm / n_rank / n\*, H1 / H2 tables, secondary and sensitivity tables, three figures, `SUMMARY.md`. Then `RESULTS_SUMMARY.md` here. Code: GitHub `jobinvargheset/pm15-clips-to-reliable-alarm` + Zenodo DOI after the author's approval (no audio). Target journals to check at that step: Applied Acoustics, MSSP, EAAI.
