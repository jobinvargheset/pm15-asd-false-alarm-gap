# PM-15: deviations from PREREGISTRATION.md
D1 (12 Dec 2026) was made before any full-run result existed. The notes N1 to N3 were added after the results. Any change after the plan's date is recorded here with its date and reason, before results are seen where possible.

| ID | Date | Change | Reason | Expected effect on the claim |
|---|---|---|---|---|
| D1 | 12 Dec 2026 | Plan section 3 says the run stops if any section's clip counts differ from 990 + 10 + 4 × 50. The run did stop, at bearing section 01: 9 target-domain training clips instead of 10. The run now continues with those 9 clips. The check stays strict for every other count. | The published `bearing.zip` (MD5 correct) does not contain target training clip 0000 of section 01. The file indexes of all seven zips were then read: every other count is as stated. Decided after the stop and before any detector had been scored on the full data. | None on H1 or H2, which use no target-domain training clips. Only S4 (descriptive): for bearing section 01 the "10 clips" row uses 9, and the 2- and 5-clip draws come from 9. |

## Notes added after the results were known (13 Dec 2026)
| ID | Note |
|---|---|
| N1 | **Emphasis.** The plan's primary question is H1. The author chose, after seeing the results, to organise the paper around H2 (key secondary, with its decision rule fixed in the plan). H1 stays labelled primary and is reported in full. No hypothesis, test or criterion changed. |
| N2 | **Wording of plan section 5.** "As STAT-kNN" for PANNs and CLAP means the same score (cosine distance to the nearest bank clip). The embeddings were not z-scored; only the STAT features were. This is what the code did from the first run. |
| N3 | **Additional post-hoc analysis** A1 to A6, planned in `ADDENDUM_PLAN.md` after the review of Draft 1 and before its numbers were computed. |
| N4 | **Correction of the addendum code (13 Dec 2026).** Version 1 of the notebook finished the 15 primary sections and then stopped: in the toy sections ToyCar 00 and ToyTrain 00, 3 of 50 test normals have a condition that does not occur in the training clips. A3 now uses only conditions found in both sets. This changes nothing in the primary sections. Version 2 recomputes everything; the output of version 1 is kept in `results/addendum_v1_incomplete`. The primary results were known when this was changed. |

Further notes (13 Dec 2026), no effect on any analysis:
- **N5. Acknowledgement.** The header of the frozen plan named a person to be acknowledged. The author decided on 13 Dec 2026 to leave this out of the paper; the released copy of the plan omits that line (see README).
- **N6. Buck et al. 2025.** The plan cites it from the abstract. The full text was read on 13 Dec 2026; it reports AUC and pAUC only, so the gap stated in the plan stands.
- **N7. Equations and figures (15 Dec 2026, presentation only).** Draft 3 adds 13 numbered equations and 4 figures drawn from the saved results (detector diagram, every draw at 512 clips, 3D bars of the 60 gaps, band-by-band spectral difference). No new analysis, no new numbers. The Applied Acoustics package is in `submission_AA` (not submitted).
