# PM-15: plan for the additional analysis (A1 to A6)
Fixed 13 Dec 2026, **after** the main results and the review of Draft 1 were known, and **before** any of the numbers below were computed. Everything here is **post hoc** and must be called that in the paper. It changes no hypothesis, test or result of `PREREGISTRATION.md`. Approved by the author 13 Dec 2026 ("Text fixes + Kaggle").

**Seen before writing this plan:** all main results, and the clip lists (file names only).

**Question.** The false-alarm rate is higher on the released test normals than on unused training clips. Is that because the test clips lie elsewhere, or because the training clips are unusually alike? And what differs in the sound?

**Why there is no split by file number.** `manuscript/REVIEW_Draft1.md` proposed to split the training pool into blocks of file numbers. The clip lists show that in MIMII DG the coded condition changes almost from clip to clip along the file number (464 to 854 changes in 990 clips). The numbers are shuffled and carry no recording order, so such a split would be uninformative. It is replaced by A1 and A2.

Data: saved features of `jobinvarghese1/pm15-clips-to-reliable-alarm-s3`. Detectors without training only (STAT-kNN, PANNs-kNN, CLAP-kNN). Same seeds and draws as the main run. 15 primary sections; the 6 toy sections apart. **Check first:** the recomputed rates at 512 clips must equal `curves_split.csv`; otherwise the run stops.

## A1. Reversed test (the main one)
Both directions use 40 clips (20 to fit, 20 for the split-conformal threshold, expected rate 0.095), 200 draws.
- **Forward:** enrol on 40 training clips; gap = rate on the 50 test normals − rate on 50 unused training clips.
- **Reversed:** enrol on 40 of the 50 test normals; gap = rate on 50 training clips − rate on the 10 test normals left out.

Reading, per section and detector, only where the forward gap is above 0.10:
| Reversed gap | Reading |
|---|---|
| above 0.10 | the two sets lie in different regions: **mutual shift** |
| 0.05 or less | training clips lie inside the range of the test clips: **training set narrower** |
| between | unclear |

Also reported: median distance between clips of the same condition, within the training and within the test normals. A ratio test/training well above 1 supports "training set narrower".

## A2. Near-copies
Log-mel clips averaged to 16 bands, band means removed. For every pair of source-domain normals (training and test) the highest normalised correlation over all time offsets with at least half a clip of overlap. A pair at 0.95 or more is a **near-copy**; 0.99 and 0.90 are also counted. Reported: near-copies training–training and training–test; the best match of each test clip and of each training clip in the training set. If training clips have near-copies, the gap at 512 clips is recomputed after keeping one clip of each group. Machines with a repeating cycle can correlate strongly without being copies; this limits the reading.

## A3. What differs in the sound
Training against test normals, with the training clips weighted to the same mix of conditions: overall level (dB), long-term spectrum (128 mel bands), and the spectrum's 10th and 90th percentile over time (quiet and loud parts). Size = root mean square difference over bands in dB. Reference: the same numbers for 50 random training clips with the same mix (200 repeats; 95th percentile). The same size is given for test normals against test anomalies, to compare the gap with the fault itself.

## A4. Does removing the difference close the gap? (STAT-kNN, 512 clips)
Gap with (a) all features, (b) overall level removed from each clip, (c) only the band means, (d) only the band standard deviations, (e) without the 32 bands that differ most in A3, (f) without 32 random bands as a control. Variant (e) uses the test clips to choose bands: it explains, it is not a remedy.
Reading, for the sections with a STAT gap above 0.10: a change **explains** the gap if the mean gap falls by at least half, **partly** if by a quarter to a half, otherwise **not**. (e) counts only if it beats (f).

## A5. AUC with unused training clips as normals
AUC at 512 clips with the anomalies against the unused training clips, next to the published AUC against the test normals. Shows how much of the low AUC comes from the test normals.

## A6. Gap by recording condition
False-alarm rate at 512 clips per coded condition. Shows whether the gap sits in one condition.

## Reporting
All sections are reported, whatever the outcome. No significance tests; counts of sections, medians and ranges. If A1 is unclear or the readings disagree between detectors, the paper says so and leaves the cause open. No claim about time, order or drift: the recordings carry no such information.
Compute: one Kaggle CPU session, no GPU, no audio download, no training.
