# PM-15 results summary (auto-generated; check numbers against analysis/*.csv)

Jobs finished: 231 of 231. Incomplete section x detector cells left out: 0.

## H1 (primary): n_alarm against n_rank, in grid steps (log2); positive = the alarm needs more clips
| detector   |   sections |   non_zero |   mean |   ci_lo |   ci_hi |   positive |   negative |        p |   p_holm |
|:-----------|-----------:|-----------:|-------:|--------:|--------:|-----------:|-----------:|---------:|---------:|
| STAT-kNN   |         15 |          9 | -1.933 |  -3     | -0.8667 |          1 |          8 | 0.007812 |  0.03125 |
| AE         |         15 |         11 | -1     |  -2.667 |  0.7333 |          4 |          7 | 0.2812   |  0.7295  |
| PANNs-kNN  |         15 |         11 | -0.8   |  -2.4   |  0.8    |          5 |          6 | 0.2432   |  0.7295  |
| CLAP-kNN   |         15 |         13 | -0.8   |  -2.2   |  0.8667 |          4 |          9 | 0.2905   |  0.7295  |

Verdict by the fixed rule: **depends on the detector (alarm 0, ranking 1 of 4)**

## H2: deployment minus same-pool false-alarm rate at n = 512 (one-sided)
| detector   |   sections |   non_zero |   mean |   ci_lo |   ci_hi |   positive |   negative |        p |   p_holm |
|:-----------|-----------:|-----------:|-------:|--------:|--------:|-----------:|-----------:|---------:|---------:|
| STAT-kNN   |         15 |         15 | 0.2834 | 0.1083  |  0.4737 |         11 |          4 | 0.01767  |  0.03534 |
| AE         |         15 |         15 | 0.2475 | 0.07606 |  0.4403 |         11 |          4 | 0.02063  |  0.03534 |
| PANNs-kNN  |         15 |         15 | 0.1825 | 0.06912 |  0.3172 |         10 |          5 | 0.007538 |  0.02261 |
| CLAP-kNN   |         15 |         15 | 0.1327 | 0.02692 |  0.2618 |         12 |          3 | 0.003357 |  0.01343 |

Significant for 4/4 detectors; H2 supported if >= 3: **True**

## S1: share of sections that meet each criterion with at most n clips
| role        | criterion      | detector   |   sections |    n<=8 |   n<=16 |   n<=32 |   n<=64 |   n<=128 |   n<=256 |   n<=512 |
|:------------|:---------------|:-----------|-----------:|--------:|--------:|--------:|--------:|---------:|---------:|---------:|
| primary     | alarm-reliable | AE         |         15 | 0       | 0       |  0.4667 | 0.4667  |  0.5333  |  0.5333  |  0.5333  |
| primary     | ranking-ready  | AE         |         15 | 0       | 0.06667 |  0.1333 | 0.1333  |  0.2667  |  0.4     |  0.5333  |
| primary     | fully reliable | AE         |         15 | 0       | 0       |  0      | 0       |  0       |  0       |  0       |
| primary     | alarm-reliable | CLAP-kNN   |         15 | 0       | 0       |  0.6    | 0.6     |  0.6667  |  0.6667  |  0.6667  |
| primary     | ranking-ready  | CLAP-kNN   |         15 | 0.06667 | 0.1333  |  0.1333 | 0.1333  |  0.4667  |  0.7333  |  0.7333  |
| primary     | fully reliable | CLAP-kNN   |         15 | 0       | 0       |  0      | 0.06667 |  0.06667 |  0.06667 |  0.1333  |
| primary     | alarm-reliable | PANNs-kNN  |         15 | 0       | 0       |  0.4    | 0.4     |  0.4667  |  0.4667  |  0.4667  |
| primary     | ranking-ready  | PANNs-kNN  |         15 | 0       | 0       |  0      | 0.2     |  0.2667  |  0.4     |  0.5333  |
| primary     | fully reliable | PANNs-kNN  |         15 | 0       | 0       |  0      | 0       |  0.06667 |  0.06667 |  0.06667 |
| primary     | alarm-reliable | STAT-kNN   |         15 | 0       | 0       |  0.4667 | 0.4667  |  0.5333  |  0.5333  |  0.5333  |
| primary     | ranking-ready  | STAT-kNN   |         15 | 0       | 0       |  0      | 0       |  0.06667 |  0.1333  |  0.4     |
| primary     | fully reliable | STAT-kNN   |         15 | 0       | 0       |  0      | 0       |  0       |  0       |  0       |
| replication | alarm-reliable | AE         |          6 | 0       | 0       |  0.6667 | 0.6667  |  0.6667  |  0.6667  |  0.6667  |
| replication | ranking-ready  | AE         |          6 | 0       | 0       |  0      | 0.1667  |  0.3333  |  0.6667  |  0.8333  |
| replication | fully reliable | AE         |          6 | 0       | 0       |  0      | 0       |  0.1667  |  0.1667  |  0.1667  |
| replication | alarm-reliable | CLAP-kNN   |          6 | 0       | 0       |  0.6667 | 0.6667  |  0.6667  |  0.6667  |  0.6667  |
| replication | ranking-ready  | CLAP-kNN   |          6 | 0       | 0.1667  |  0.1667 | 0.1667  |  0.1667  |  0.3333  |  0.6667  |
| replication | fully reliable | CLAP-kNN   |          6 | 0       | 0       |  0      | 0       |  0       |  0       |  0       |
| replication | alarm-reliable | PANNs-kNN  |          6 | 0       | 0       |  0.8333 | 0.8333  |  0.8333  |  0.8333  |  0.8333  |
| replication | ranking-ready  | PANNs-kNN  |          6 | 0       | 0       |  0      | 0       |  0.1667  |  0.8333  |  0.8333  |
| replication | fully reliable | PANNs-kNN  |          6 | 0       | 0       |  0      | 0       |  0       |  0       |  0       |
| replication | alarm-reliable | STAT-kNN   |          6 | 0       | 0       |  0.6667 | 0.6667  |  0.6667  |  0.6667  |  0.6667  |
| replication | ranking-ready  | STAT-kNN   |          6 | 0       | 0       |  0      | 0       |  0       |  0       |  0.5     |
| replication | fully reliable | STAT-kNN   |          6 | 0       | 0       |  0      | 0       |  0       |  0       |  0       |

## Required clips per section: n_alarm
| section     | AE   | CLAP-kNN   | PANNs-kNN   | STAT-kNN   |
|:------------|:-----|:-----------|:------------|:-----------|
| ToyCar 00   | >512 | 32         | 32          | >512       |
| ToyCar 01   | >512 | >512       | 32          | >512       |
| ToyCar 02   | 32   | >512       | 32          | 32         |
| ToyTrain 00 | 32   | 32         | >512        | 32         |
| ToyTrain 01 | 32   | 32         | 32          | 32         |
| ToyTrain 02 | 32   | 32         | 32          | 32         |
| bearing 00  | >512 | >512       | >512        | >512       |
| bearing 01  | >512 | >512       | >512        | >512       |
| bearing 02  | >512 | >512       | >512        | >512       |
| fan 00      | >512 | >512       | >512        | >512       |
| fan 01      | 32   | 32         | 32          | 32         |
| fan 02      | >512 | >512       | >512        | >512       |
| gearbox 00  | >512 | 32         | >512        | >512       |
| gearbox 01  | 32   | 32         | >512        | 32         |
| gearbox 02  | >512 | 32         | >512        | 128        |
| slider 00   | 32   | 32         | 32          | 32         |
| slider 01   | 32   | 32         | 32          | 32         |
| slider 02   | 128  | 32         | 128         | >512       |
| valve 00    | 32   | 32         | 32          | 32         |
| valve 01    | 32   | 128        | 32          | 32         |
| valve 02    | 32   | 32         | 32          | 32         |

## Required clips per section: n_rank
| section     | AE   | CLAP-kNN   | PANNs-kNN   | STAT-kNN   |
|:------------|:-----|:-----------|:------------|:-----------|
| ToyCar 00   | 256  | 16         | 128         | >512       |
| ToyCar 01   | 64   | >512       | 256         | >512       |
| ToyCar 02   | 256  | 256        | 256         | 512        |
| ToyTrain 00 | >512 | >512       | >512        | >512       |
| ToyTrain 01 | 512  | 512        | 256         | 512        |
| ToyTrain 02 | 128  | 512        | 256         | 512        |
| bearing 00  | >512 | >512       | 64          | >512       |
| bearing 01  | >512 | 128        | >512        | >512       |
| bearing 02  | >512 | >512       | 128         | >512       |
| fan 00      | 512  | 8          | >512        | >512       |
| fan 01      | 512  | >512       | >512        | 128        |
| fan 02      | 16   | 128        | 64          | >512       |
| gearbox 00  | 128  | 128        | >512        | >512       |
| gearbox 01  | 256  | 256        | >512        | 256        |
| gearbox 02  | 128  | 128        | 256         | 512        |
| slider 00   | 32   | 256        | 256         | 512        |
| slider 01   | >512 | 256        | 512         | 512        |
| slider 02   | 256  | 16         | 64          | 512        |
| valve 00    | >512 | 128        | >512        | >512       |
| valve 01    | >512 | >512       | >512        | >512       |
| valve 02    | >512 | 256        | 512         | >512       |

## Required clips per section: n* (fully reliable)
| section     | AE   | CLAP-kNN   | PANNs-kNN   | STAT-kNN   |
|:------------|:-----|:-----------|:------------|:-----------|
| ToyCar 00   | >512 | >512       | >512        | >512       |
| ToyCar 01   | >512 | >512       | >512        | >512       |
| ToyCar 02   | 128  | >512       | >512        | >512       |
| ToyTrain 00 | >512 | >512       | >512        | >512       |
| ToyTrain 01 | >512 | >512       | >512        | >512       |
| ToyTrain 02 | >512 | >512       | >512        | >512       |
| bearing 00  | >512 | >512       | >512        | >512       |
| bearing 01  | >512 | >512       | >512        | >512       |
| bearing 02  | >512 | >512       | >512        | >512       |
| fan 00      | >512 | >512       | >512        | >512       |
| fan 01      | >512 | >512       | >512        | >512       |
| fan 02      | >512 | >512       | >512        | >512       |
| gearbox 00  | >512 | >512       | >512        | >512       |
| gearbox 01  | >512 | >512       | >512        | >512       |
| gearbox 02  | >512 | >512       | >512        | >512       |
| slider 00   | >512 | 512        | >512        | >512       |
| slider 01   | >512 | >512       | >512        | >512       |
| slider 02   | >512 | 64         | 128         | >512       |
| valve 00    | >512 | >512       | >512        | >512       |
| valve 01    | >512 | >512       | >512        | >512       |
| valve 02    | >512 | >512       | >512        | >512       |

## Mean curves over sections (split conformal, alpha = 0.10; false-alarm rates count an unusable alarm as 0)
| role        | det   |   n |   usable |     ok |   ok_pool |   far_dep |   far_pool50 |   far_tgt |   tpr_src |   tpr_tgt |   auc_src |   auc_tgt |
|:------------|:------|----:|---------:|-------:|----------:|----------:|-------------:|----------:|----------:|----------:|----------:|----------:|
| primary     | ae    |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5687 |    0.5151 |
| primary     | ae    |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5864 |    0.5206 |
| primary     | ae    |  32 |        1 | 0.78   |    0.96   |   0.1804  |      0.05833 |    0.2958 |   0.2503  |    0.3148 |    0.5993 |    0.5273 |
| primary     | ae    |  64 |        1 | 0.6967 |    0.9467 |   0.2577  |      0.0886  |    0.3723 |   0.3519  |    0.4017 |    0.6087 |    0.5246 |
| primary     | ae    | 128 |        1 | 0.69   |    0.9867 |   0.295   |      0.0886  |    0.3947 |   0.4048  |    0.4287 |    0.6158 |    0.528  |
| primary     | ae    | 256 |        1 | 0.6933 |    0.98   |   0.3166  |      0.0928  |    0.4154 |   0.4367  |    0.4588 |    0.6176 |    0.5272 |
| primary     | ae    | 512 |        1 | 0.6333 |    0.9867 |   0.3482  |      0.1007  |    0.4739 |   0.4847  |    0.5179 |    0.6246 |    0.5306 |
| primary     | clap  |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.6093 |    0.5492 |
| primary     | clap  |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.628  |    0.5582 |
| primary     | clap  |  32 |        1 | 0.8747 |    0.9617 |   0.09953 |      0.05983 |    0.2113 |   0.2032  |    0.2563 |    0.646  |    0.5658 |
| primary     | clap  |  64 |        1 | 0.7837 |    0.9477 |   0.1658  |      0.09169 |    0.3215 |   0.3183  |    0.3896 |    0.6627 |    0.5713 |
| primary     | clap  | 128 |        1 | 0.7607 |    0.9703 |   0.1855  |      0.09317 |    0.357  |   0.3562  |    0.4406 |    0.6728 |    0.5758 |
| primary     | clap  | 256 |        1 | 0.7583 |    0.9847 |   0.2014  |      0.09308 |    0.3828 |   0.381   |    0.4764 |    0.6805 |    0.5782 |
| primary     | clap  | 512 |        1 | 0.73   |    0.983  |   0.2297  |      0.09694 |    0.4143 |   0.4204  |    0.5238 |    0.6855 |    0.5813 |
| primary     | panns |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5898 |    0.5566 |
| primary     | panns |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.6049 |    0.5647 |
| primary     | panns |  32 |        1 | 0.839  |    0.9647 |   0.1127  |      0.06025 |    0.1853 |   0.2112  |    0.2342 |    0.6186 |    0.5716 |
| primary     | panns |  64 |        1 | 0.6947 |    0.943  |   0.1918  |      0.09169 |    0.2983 |   0.3217  |    0.3534 |    0.6301 |    0.5757 |
| primary     | panns | 128 |        1 | 0.6417 |    0.9677 |   0.2213  |      0.09114 |    0.3469 |   0.3633  |    0.4065 |    0.6369 |    0.5783 |
| primary     | panns | 256 |        1 | 0.5887 |    0.9817 |   0.2488  |      0.09209 |    0.3891 |   0.402   |    0.4557 |    0.6425 |    0.5806 |
| primary     | panns | 512 |        1 | 0.554  |    0.9867 |   0.28    |      0.09752 |    0.4332 |   0.4428  |    0.5062 |    0.6483 |    0.5827 |
| primary     | stat  |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5141 |    0.4846 |
| primary     | stat  |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5254 |    0.4868 |
| primary     | stat  |  32 |        1 | 0.7423 |    0.967  |   0.1667  |      0.05942 |    0.2573 |   0.1704  |    0.2379 |    0.5382 |    0.4889 |
| primary     | stat  |  64 |        1 | 0.6007 |    0.9473 |   0.2879  |      0.09009 |    0.38   |   0.2909  |    0.3492 |    0.5531 |    0.4938 |
| primary     | stat  | 128 |        1 | 0.5803 |    0.9677 |   0.3381  |      0.09299 |    0.4278 |   0.3537  |    0.4039 |    0.5639 |    0.4968 |
| primary     | stat  | 256 |        1 | 0.5773 |    0.9803 |   0.3662  |      0.09331 |    0.4624 |   0.4023  |    0.4519 |    0.5713 |    0.5003 |
| primary     | stat  | 512 |        1 | 0.5897 |    0.984  |   0.3813  |      0.09789 |    0.4966 |   0.4514  |    0.4949 |    0.5775 |    0.5039 |
| replication | ae    |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5872 |    0.4928 |
| replication | ae    |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.6089 |    0.4994 |
| replication | ae    |  32 |        1 | 0.95   |    0.9583 |   0.06233 |      0.067   |    0.6653 |   0.126   |    0.683  |    0.6431 |    0.5064 |
| replication | ae    |  64 |        1 | 0.9083 |    0.95   |   0.1015  |      0.1017  |    0.9083 |   0.2467  |    0.9273 |    0.6654 |    0.5119 |
| replication | ae    | 128 |        1 | 0.875  |    0.9667 |   0.1155  |      0.1     |    0.9847 |   0.3133  |    0.99   |    0.6774 |    0.5204 |
| replication | ae    | 256 |        1 | 0.8    |    0.9667 |   0.124   |      0.1027  |    1      |   0.3535  |    1      |    0.6878 |    0.5234 |
| replication | ae    | 512 |        1 | 0.75   |    0.9917 |   0.128   |      0.1037  |    1      |   0.374   |    1      |    0.689  |    0.5247 |
| replication | clap  |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5314 |    0.4962 |
| replication | clap  |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.538  |    0.5009 |
| replication | clap  |  32 |        1 | 0.9508 |    0.9533 |   0.06023 |      0.05912 |    0.2127 |   0.07682 |    0.2005 |    0.548  |    0.5029 |
| replication | clap  |  64 |        1 | 0.9275 |    0.9533 |   0.09537 |      0.08858 |    0.3337 |   0.1208  |    0.3374 |    0.5622 |    0.5061 |
| replication | clap  | 128 |        1 | 0.9433 |    0.9617 |   0.1032  |      0.09267 |    0.3954 |   0.1358  |    0.4182 |    0.581  |    0.5123 |
| replication | clap  | 256 |        1 | 0.9633 |    0.9858 |   0.1043  |      0.09297 |    0.4386 |   0.1549  |    0.4822 |    0.5996 |    0.5186 |
| replication | clap  | 512 |        1 | 0.935  |    0.9892 |   0.1165  |      0.09678 |    0.4924 |   0.1835  |    0.5634 |    0.6186 |    0.523  |
| replication | panns |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5739 |    0.5044 |
| replication | panns |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5918 |    0.5041 |
| replication | panns |  32 |        1 | 0.9608 |    0.9625 |   0.06118 |      0.0619  |    0.2964 |   0.08965 |    0.3107 |    0.6108 |    0.5023 |
| replication | panns |  64 |        1 | 0.9392 |    0.9483 |   0.09493 |      0.09523 |    0.4018 |   0.1584  |    0.4391 |    0.6285 |    0.5013 |
| replication | panns | 128 |        1 | 0.9658 |    0.965  |   0.0965  |      0.09482 |    0.4519 |   0.1777  |    0.4989 |    0.643  |    0.501  |
| replication | panns | 256 |        1 | 0.9833 |    0.9808 |   0.09875 |      0.09363 |    0.5    |   0.2037  |    0.5592 |    0.6572 |    0.5016 |
| replication | panns | 512 |        1 | 0.9783 |    0.9867 |   0.1111  |      0.09843 |    0.5499 |   0.2303  |    0.6165 |    0.6662 |    0.5023 |
| replication | stat  |   8 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5078 |    0.4965 |
| replication | stat  |  16 |        0 | 0      |    0      |   0       |      0       |    0      |   0       |    0      |    0.5244 |    0.4911 |
| replication | stat  |  32 |        1 | 0.9417 |    0.9642 |   0.07148 |      0.05915 |    0.2116 |   0.0867  |    0.1995 |    0.5481 |    0.4909 |
| replication | stat  |  64 |        1 | 0.885  |    0.9533 |   0.116   |      0.08905 |    0.4397 |   0.1477  |    0.4368 |    0.5705 |    0.4957 |
| replication | stat  | 128 |        1 | 0.875  |    0.975  |   0.1285  |      0.0925  |    0.5734 |   0.1832  |    0.5812 |    0.5941 |    0.4994 |
| replication | stat  | 256 |        1 | 0.8617 |    0.9758 |   0.1376  |      0.09288 |    0.6671 |   0.2193  |    0.6831 |    0.6195 |    0.5003 |
| replication | stat  | 512 |        1 | 0.7417 |    0.9925 |   0.1571  |      0.09695 |    0.7475 |   0.2811  |    0.7613 |    0.6433 |    0.4968 |

## S2: what exchangeable clips would give
|   n |   calibration_clips | usable   |   mean_far |   p_far_ok |
|----:|--------------------:|:---------|-----------:|-----------:|
|   8 |                   4 | False    |  nan       |     0      |
|  16 |                   8 | False    |  nan       |     0      |
|  32 |                  16 | True     |    0.05882 |     0.9719 |
|  64 |                  32 | True     |    0.09091 |     0.9683 |
| 128 |                  64 | True     |    0.09231 |     0.9933 |
| 256 |                 128 | True     |    0.09302 |     0.9996 |
| 512 |                 256 | True     |    0.09728 |     1      |

Share of simulated sections by n_alarm under that null:

|                |   n_alarm=8 |   n_alarm=16 |   n_alarm=32 |   n_alarm=64 |   n_alarm=128 |   n_alarm=256 |   n_alarm=512 |   n_alarm=>512 |
|:---------------|------------:|-------------:|-------------:|-------------:|--------------:|--------------:|--------------:|---------------:|
| kNN, 200 draws |           0 |            0 |       0.852  |       0.0005 |         0.071 |        0.0355 |        0.0105 |         0.0305 |
| AE, 20 draws   |           0 |            0 |       0.8385 |       0.0155 |         0.065 |        0.035  |        0.0125 |         0.0335 |

## S3: one operating condition minus all conditions, same n (below n = 32 the alarm is unusable in both)
| role        | detector   |   n |   sections |    d_far |   far_lo |   far_hi |      d_auc |    auc_lo |     auc_hi |
|:------------|:-----------|----:|-----------:|---------:|---------:|---------:|-----------:|----------:|-----------:|
| primary     | CLAP-kNN   |   8 |         15 |  0       |  0       |  0       | -0.01977   | -0.03266  | -0.008996  |
| primary     | CLAP-kNN   |  16 |         15 |  0       |  0       |  0       | -0.03228   | -0.05105  | -0.01595   |
| primary     | CLAP-kNN   |  32 |         15 |  0.2383  |  0.1609  |  0.3152  | -0.04495   | -0.0678   | -0.02415   |
| primary     | CLAP-kNN   |  64 |         15 |  0.3023  |  0.2104  |  0.3939  | -0.05725   | -0.08245  | -0.03308   |
| primary     | PANNs-kNN  |   8 |         15 |  0       |  0       |  0       | -0.01492   | -0.02802  | -0.001258  |
| primary     | PANNs-kNN  |  16 |         15 |  0       |  0       |  0       | -0.02499   | -0.04351  | -0.007183  |
| primary     | PANNs-kNN  |  32 |         15 |  0.2618  |  0.1673  |  0.3641  | -0.03455   | -0.05836  | -0.0129    |
| primary     | PANNs-kNN  |  64 |         15 |  0.2984  |  0.2103  |  0.3867  | -0.04436   | -0.07055  | -0.02064   |
| primary     | STAT-kNN   |   8 |         15 |  0       |  0       |  0       |  0.002268  | -0.01162  |  0.01411   |
| primary     | STAT-kNN   |  16 |         15 |  0       |  0       |  0       | -0.004475  | -0.02162  |  0.01036   |
| primary     | STAT-kNN   |  32 |         15 | -0.00694 | -0.06841 |  0.04808 | -0.01476   | -0.03654  |  0.00417   |
| primary     | STAT-kNN   |  64 |         15 |  0.01141 | -0.07147 |  0.08471 | -0.02817   | -0.05498  | -0.002628  |
| replication | CLAP-kNN   |   8 |          6 |  0       |  0       |  0       | -0.004859  | -0.009954 | -0.0008345 |
| replication | CLAP-kNN   |  16 |          6 |  0       |  0       |  0       | -0.0095    | -0.01759  | -0.00298   |
| replication | CLAP-kNN   |  32 |          6 |  0.06735 |  0.03652 |  0.09003 | -0.01618   | -0.02567  | -0.008807  |
| replication | CLAP-kNN   |  64 |          6 |  0.1367  |  0.0803  |  0.1838  | -0.02275   | -0.03161  | -0.01223   |
| replication | PANNs-kNN  |   8 |          6 |  0       |  0       |  0       | -0.007537  | -0.01705  |  0.00175   |
| replication | PANNs-kNN  |  16 |          6 |  0       |  0       |  0       | -0.01618   | -0.03256  | -0.0003023 |
| replication | PANNs-kNN  |  32 |          6 |  0.084   |  0.04403 |  0.1333  | -0.02705   | -0.04802  | -0.007586  |
| replication | PANNs-kNN  |  64 |          6 |  0.1493  |  0.08148 |  0.2213  | -0.03687   | -0.06348  | -0.01334   |
| replication | STAT-kNN   |   8 |          6 |  0       |  0       |  0       |  0.0008152 | -0.009815 |  0.01125   |
| replication | STAT-kNN   |  16 |          6 |  0       |  0       |  0       |  0.0002917 | -0.01949  |  0.01712   |
| replication | STAT-kNN   |  32 |          6 |  0.0872  |  0.04932 |  0.1363  | -0.01022   | -0.03534  |  0.01244   |
| replication | STAT-kNN   |  64 |          6 |  0.166   |  0.09935 |  0.2458  | -0.02141   | -0.04978  |  0.005445  |

## S4: only target-domain clips as enrolment, tested on the shifted set (leave-one-out threshold)
| role        | det   |   n |   usable |   far_tgt |   tpr_tgt |   auc_tgt |
|:------------|:------|----:|---------:|----------:|----------:|----------:|
| primary     | clap  |   2 |        0 |   0       |   0       |    0.5616 |
| primary     | clap  |   5 |        0 |   0       |   0       |    0.5927 |
| primary     | clap  |  10 |        1 |   0.176   |   0.2467  |    0.6216 |
| primary     | panns |   2 |        0 |   0       |   0       |    0.575  |
| primary     | panns |   5 |        0 |   0       |   0       |    0.6001 |
| primary     | panns |  10 |        1 |   0.172   |   0.2467  |    0.6244 |
| primary     | stat  |   2 |        0 |   0       |   0       |    0.5111 |
| primary     | stat  |   5 |        0 |   0       |   0       |    0.539  |
| primary     | stat  |  10 |        1 |   0.07733 |   0.09867 |    0.5622 |
| replication | clap  |   2 |        0 |   0       |   0       |    0.5315 |
| replication | clap  |   5 |        0 |   0       |   0       |    0.5346 |
| replication | clap  |  10 |        1 |   0.1667  |   0.1967  |    0.5471 |
| replication | panns |   2 |        0 |   0       |   0       |    0.5391 |
| replication | panns |   5 |        0 |   0       |   0       |    0.5751 |
| replication | panns |  10 |        1 |   0.2433  |   0.3033  |    0.6206 |
| replication | stat  |   2 |        0 |   0       |   0       |    0.5005 |
| replication | stat  |   5 |        0 |   0       |   0       |    0.5112 |
| replication | stat  |  10 |        1 |   0.03667 |   0.05333 |    0.5161 |

n = 10 means all target-domain training clips: 10 per section, but 9 in bearing section 01 (DEVIATIONS.md, D1).

S5, AUC at n = 32: Friedman p = 0.00162; mean ranks (1 = best) {'AE': 2.4, 'CLAP-kNN': 1.73, 'PANNs-kNN': 2.33, 'STAT-kNN': 3.53}; Nemenyi CD = 1.21.

S5, AUC at n = 512: Friedman p = 0.0131; mean ranks (1 = best) {'AE': 2.47, 'CLAP-kNN': 1.8, 'PANNs-kNN': 2.4, 'STAT-kNN': 3.33}; Nemenyi CD = 1.21.

## S6 and H1 sensitivity (fixed list; Holm within each analysis)
| analysis                                   | detector   |   sections |   non_zero |     mean |    ci_lo |    ci_hi |   positive |   negative |         p |   p_holm |
|:-------------------------------------------|:-----------|-----------:|-----------:|---------:|---------:|---------:|-----------:|-----------:|----------:|---------:|
| S6 H1, replication sections (toys)         | STAT-kNN   |          6 |          4 | -2.833   | -4.333   | -1.333   |          0 |          4 | 0.125     | 0.375    |
| S6 H1, replication sections (toys)         | AE         |          6 |          6 | -1.333   | -3.833   |  1.333   |          2 |          4 | 0.4688    | 0.5      |
| S6 H1, replication sections (toys)         | PANNs-kNN  |          6 |          5 | -2.333   | -3       | -1.333   |          0 |          5 | 0.0625    | 0.25     |
| S6 H1, replication sections (toys)         | CLAP-kNN   |          6 |          5 | -1.667   | -3.667   |  0.5     |          2 |          3 | 0.25      | 0.5      |
| S6 H2, replication sections (toys)         | STAT-kNN   |          6 |          6 |  0.06017 |  0.018   |  0.1044  |          5 |          1 | 0.03125   | 0.125    |
| S6 H2, replication sections (toys)         | AE         |          6 |          6 |  0.02433 | -0.03517 |  0.08967 |          3 |          3 | 0.3438    | 0.8438   |
| S6 H2, replication sections (toys)         | PANNs-kNN  |          6 |          6 |  0.01268 | -0.0117  |  0.04    |          3 |          3 | 0.3438    | 0.8438   |
| S6 H2, replication sections (toys)         | CLAP-kNN   |          6 |          6 |  0.01975 | -0.0098  |  0.05362 |          4 |          2 | 0.2812    | 0.8438   |
| H1, all sections                           | STAT-kNN   |         21 |         13 | -2.19    | -3.095   | -1.238   |          1 |         12 | 0.0004883 | 0.001953 |
| H1, all sections                           | AE         |         21 |         17 | -1.095   | -2.476   |  0.381   |          6 |         11 | 0.1386    | 0.2063   |
| H1, all sections                           | PANNs-kNN  |         21 |         16 | -1.238   | -2.429   |  0       |          5 |         11 | 0.06876   | 0.2063   |
| H1, all sections                           | CLAP-kNN   |         21 |         18 | -1.048   | -2.238   |  0.2857  |          6 |         12 | 0.08128   | 0.2063   |
| H1, AUC tolerance 0.01                     | STAT-kNN   |         15 |          9 | -2.067   | -3.2     | -0.9333  |          1 |          8 | 0.007812  | 0.03125  |
| H1, AUC tolerance 0.01                     | AE         |         15 |         12 | -1.733   | -3.067   | -0.4     |          4 |          8 | 0.0293    | 0.08789  |
| H1, AUC tolerance 0.01                     | PANNs-kNN  |         15 |         11 | -1.333   | -2.733   |  0.06667 |          4 |          7 | 0.0918    | 0.1064   |
| H1, AUC tolerance 0.01                     | CLAP-kNN   |         15 |         12 | -1.467   | -2.867   |  0.1333  |          3 |          9 | 0.05322   | 0.1064   |
| H1, AUC tolerance 0.05                     | STAT-kNN   |         15 |          9 | -1.533   | -2.667   | -0.4     |          1 |          8 | 0.03906   | 0.1562   |
| H1, AUC tolerance 0.05                     | AE         |         15 |         11 | -0.3333  | -2.267   |  1.733   |          5 |          6 | 0.6973    | 1        |
| H1, AUC tolerance 0.05                     | PANNs-kNN  |         15 |         11 |  0.4667  | -1.467   |  2.467   |          5 |          6 | 0.6221    | 1        |
| H1, AUC tolerance 0.05                     | CLAP-kNN   |         15 |         13 |  0.1333  | -1.333   |  1.8     |          4 |          9 | 0.8279    | 1        |
| H1, FAR limit 0.15                         | STAT-kNN   |         15 |          9 | -0.5333  | -1.667   |  0.4667  |          5 |          4 | 0.5       | 1        |
| H1, FAR limit 0.15                         | AE         |         15 |         11 |  0.2667  | -1.333   |  1.867   |          7 |          4 | 0.7354    | 1        |
| H1, FAR limit 0.15                         | PANNs-kNN  |         15 |         11 |  0.2667  | -1.2     |  1.667   |          6 |          5 | 0.7559    | 1        |
| H1, FAR limit 0.15                         | CLAP-kNN   |         15 |         12 |  1.133   | -0.2667  |  2.533   |          8 |          4 | 0.1348    | 0.5391   |
| H1, FAR limit 0.25                         | STAT-kNN   |         15 |          9 | -2.267   | -3.267   | -1.267   |          0 |          9 | 0.003906  | 0.01562  |
| H1, FAR limit 0.25                         | AE         |         15 |         11 | -1.467   | -3.067   |  0.2     |          3 |          8 | 0.1357    | 0.4072   |
| H1, FAR limit 0.25                         | PANNs-kNN  |         15 |         11 | -1       | -2.533   |  0.5333  |          4 |          7 | 0.21      | 0.4199   |
| H1, FAR limit 0.25                         | CLAP-kNN   |         15 |         13 | -0.9333  | -2.467   |  0.8     |          4 |          9 | 0.2473    | 0.4199   |
| H1, sections with AUC(max) >= 0.60         | STAT-kNN   |          6 |          6 | -2.333   | -3.5     | -0.8333  |          1 |          5 | 0.0625    | 0.25     |
| H1, sections with AUC(max) >= 0.60         | AE         |          8 |          7 |  0.625   | -1.5     |  2.75    |          4 |          3 | 0.75      | 1        |
| H1, sections with AUC(max) >= 0.60         | PANNs-kNN  |          8 |          8 |  0.375   | -2       |  2.5     |          5 |          3 | 0.9062    | 1        |
| H1, sections with AUC(max) >= 0.60         | CLAP-kNN   |         11 |         11 | -0.3636  | -2.091   |  1.636   |          4 |          7 | 0.627     | 1        |
| H1, threshold rule loo, FAR limit 0.2      | STAT-kNN   |         15 |          8 | -2.6     | -3.933   | -1.333   |          0 |          8 | 0.007812  | 0.02344  |
| H1, threshold rule loo, FAR limit 0.2      | PANNs-kNN  |         15 |         11 | -1.2     | -3       |  0.6667  |          4 |          7 | 0.2285    | 0.457    |
| H1, threshold rule loo, FAR limit 0.2      | CLAP-kNN   |         15 |         12 | -1.067   | -2.8     |  0.8     |          4 |          8 | 0.2729    | 0.457    |
| H1, threshold rule gamma, FAR limit 0.2    | STAT-kNN   |         15 |          8 | -1       | -2       | -0.1333  |          2 |          6 | 0.09375   | 0.375    |
| H1, threshold rule gamma, FAR limit 0.2    | AE         |         15 |          9 | -0.7333  | -2.2     |  0.8     |          3 |          6 | 0.3906    | 1        |
| H1, threshold rule gamma, FAR limit 0.2    | PANNs-kNN  |         15 |         11 | -0.1333  | -1.533   |  1.267   |          6 |          5 | 0.7822    | 1        |
| H1, threshold rule gamma, FAR limit 0.2    | CLAP-kNN   |         15 |         13 | -0.06667 | -1.467   |  1.467   |          6 |          7 | 0.7278    | 1        |
| H1, threshold rule quantile, FAR limit 0.2 | STAT-kNN   |         15 |          8 | -1.067   | -1.933   | -0.3333  |          1 |          7 | 0.03906   | 0.1562   |
| H1, threshold rule quantile, FAR limit 0.2 | AE         |         15 |         10 | -0.7333  | -2.333   |  0.9333  |          4 |          6 | 0.3887    | 1        |
| H1, threshold rule quantile, FAR limit 0.2 | PANNs-kNN  |         15 |         11 | -0.06667 | -1.333   |  1.2     |          5 |          6 | 0.9795    | 1        |
| H1, threshold rule quantile, FAR limit 0.2 | CLAP-kNN   |         15 |         11 |  0.1333  | -1.267   |  1.667   |          5 |          6 | 0.9805    | 1        |
| H1, threshold rule split05, FAR limit 0.1  | STAT-kNN   |         15 |          7 | -1       | -1.933   | -0.1333  |          2 |          5 | 0.07812   | 0.3125   |
| H1, threshold rule split05, FAR limit 0.1  | AE         |         15 |         12 | -0.7333  | -1.8     |  0.3333  |          5 |          7 | 0.2324    | 0.6973   |
| H1, threshold rule split05, FAR limit 0.1  | PANNs-kNN  |         15 |          8 | -0.6     | -1.8     |  0.6     |          3 |          5 | 0.375     | 0.6973   |
| H1, threshold rule split05, FAR limit 0.1  | CLAP-kNN   |         15 |         13 | -0.5333  | -1.8     |  0.9333  |          3 |         10 | 0.2805    | 0.6973   |

Type-level sign flip (cannot reach 0.05 after Holm by design; shown uncorrected)

| detector   |   p_two_sided_uncorrected |   types |
|:-----------|--------------------------:|--------:|
| STAT-kNN   |                   0.03125 |       7 |
| AE         |                   0.375   |       7 |
| PANNs-kNN  |                   0.2656  |       7 |
| CLAP-kNN   |                   0.2969  |       7 |

## Compute (minutes per job)
| kind   |   count |   mean |    max |    sum |
|:-------|--------:|-------:|-------:|-------:|
| ae     |     210 | 12.82  | 13.81  | 2693   |
| knn    |      21 |  1.357 |  1.421 |   28.5 |
