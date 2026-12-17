# PM-15 data and model sources (metadata checked 12 Dec 2026 via the Zenodo API; nothing downloaded)

**No audio is stored on this PC or in the repository.** The Kaggle notebook downloads whole zips from Zenodo, one at a time, checks the MD5 published by Zenodo, extracts features and deletes the zip. `results/data_manifest.json` then holds the MD5, the clip count, a SHA-256 of the decoded audio and the operating conditions found in the file names.

**Status: downloads on Kaggle approved by the author on 12 Dec 2026** ("Yes, approve PM-12 and PM-15 Kaggle pushes").

## Audio corpora
| Corpus | Zenodo record | Licence (record metadata) | File | Size (bytes) | MD5 (Zenodo) |
|---|---|---|---|---|---|
| MIMII DG (dohi2022mimiidg), **primary** | 10.5281/zenodo.6529888 | CC BY 4.0 | `bearing.zip` | 772,253,369 | 6381a00f9efc0ced779c8ad847e4ff59 |
| | | | `fan.zip` | 928,511,244 | a1a9b488934a82426bacc933d87aacde |
| | | | `gearbox.zip` | 946,394,433 | c165dfef8c404256bd719c6fe1f7036f |
| | | | `slider.zip` | 913,701,334 | 8c3a5466cf53e54872fd94998a67bfac |
| | | | `valve.zip` | 825,381,222 | 1da37b2e82942dfba720984541e2ef60 |
| DCASE 2022 Task 2 development set, ToyADMOS2 part (harada2021toyadmos2), **replication** | 10.5281/zenodo.6355122 | CC BY 4.0 | `dev_ToyCar.zip` | 981,981,341 | 1ccca43751353e516ee7d6d55457c705 |
| | | | `dev_ToyTrain.zip` | 826,939,129 | 17e5b8cae15ccb630a5c533551bc93b5 |

Total: 4.39 GB (primary) + 1.81 GB (replication) = 6.20 GB.

Notes:
- Per section (dataset paper): 990 source-domain and 10 target-domain normal training clips; test set of 50 normal + 50 anomalous clips per domain. 10 s, 16 kHz, mono. The script stops if a count differs.
- The **full ToyADMOS2** record (10.5281/zenodo.4580270) has a non-commercial licence and is **not used**. Only its clips re-released in the CC BY 4.0 DCASE 2022 record are. **Decision 12 Dec 2026: Jobin accepted this reading of the licences for PM-15** ("Yes, accept the ToyADMOS2 licence for PM-15"), as for PM-05 the day before.
- CC BY needs attribution: cite the dataset papers and both Zenodo DOIs.

## Pretrained models (frozen; embeddings only)
| Model | Source | Licence | Check |
|---|---|---|---|
| PANNs CNN14 16 kHz (kong2020panns) | Zenodo 10.5281/zenodo.3987831, `Cnn14_16k_mAP=0.438.pth` (359 MB) | weights CC BY 4.0; code MIT | MD5 362fc5ff18f1d6ad2f6d464b45893f2c, checked by the script |
| CLAP HTSAT-unfused (wu2023clap) | Hugging Face `laion/clap-htsat-unfused` | Apache-2.0 | latest revision at run time, **not pinned** |

Both were pretrained on AudioSet, neither on the corpora above. Licences as recorded in PM-05's `data/SOURCES.md` (11 Dec 2026).

## Why PM-05's Kaggle output is not reused
`jobinvarghese1/pm05-asd-data-prep-cpu` keeps a fixed subset of 300 of the 990 source-domain training clips per section and none of the 10 target-domain training clips. PM-15 needs up to 512 enrolment clips plus unused clips of the same pool, so that cache is too small, and embeddings made from it have the same gap. Only PM-05's feature and encoder functions are copied. That kernel was not touched.

## Published baseline AUC (added 13 Dec 2026)
`dcase2022_baseline_auc.csv`: source-domain AUC (%) of the two DCASE 2022 Task 2 baselines, development set, read from https://dcase.community/challenge2022/task-unsupervised-anomalous-sound-detection-for-machine-condition-monitoring . Table 1 of arXiv 2206.05876v2 prints other bearing values for the autoencoder, identical to the MobileNetV2 row of Table 2; this looks like a copy error there, so the task page is used. By the task formula the source AUC uses the anomalies of both domains; PM-15 uses source-domain anomalies only.
