# RQ2 results

Bugs (fix commit x inducing PR pairs): agent 10395, human 25820

## Bug types (rule-based, all bugs)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |    1148 |    2437 |         0.110 |         0.094 |        1.191 |     0.000 |    0.000 |
| UI/UX                   |    1025 |    2764 |         0.099 |         0.107 |        0.912 |     0.018 |    0.106 |
| concurrency             |     801 |    2216 |         0.077 |         0.086 |        0.889 |     0.006 |    0.044 |
| configuration/build     |    1760 |    4061 |         0.169 |         0.157 |        1.092 |     0.005 |    0.041 |
| dependency              |     489 |    1079 |         0.047 |         0.042 |        1.132 |     0.028 |    0.140 |
| edge case / validation  |     990 |    2356 |         0.095 |         0.091 |        1.048 |     0.237 |    0.473 |
| functional/logic        |    1809 |    5320 |         0.174 |         0.206 |        0.812 |     0.000 |    0.000 |
| memory/resource         |    1211 |    2822 |         0.116 |         0.109 |        1.075 |     0.050 |    0.201 |
| performance             |     552 |    1362 |         0.053 |         0.053 |        1.007 |     0.897 |    0.897 |
| security                |     610 |    1403 |         0.059 |         0.054 |        1.085 |     0.105 |    0.314 |

chi2 = 88.44, dof = 9, p = 3.35e-15, Cramer's V = 0.049

## Severity (share per group)

| severity   |   agent |   human |
|:-----------|--------:|--------:|
| S1         |   0.085 |   0.081 |
| S2         |   0.759 |   0.771 |
| S3         |   0.056 |   0.059 |
| S4         |   0.100 |   0.089 |

Mann-Whitney U = 134752669, p = 0.4056, Cliff's delta = 0.004 (S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)
Severity source: {'default': 27478, 'keyword': 7948, 'label': 789}

## Manual coding sample

n = 80; agreement rules vs. manual: type 41% (kappa 0.32), severity 60% (weighted kappa 0.26)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |       3 |       3 |         0.075 |         0.075 |        1.000 |     1.000 |    1.000 |
| UI/UX                   |       8 |       7 |         0.200 |         0.175 |        1.179 |     1.000 |    1.000 |
| concurrency             |       1 |       1 |         0.025 |         0.025 |        1.000 |     1.000 |    1.000 |
| configuration/build     |       2 |       7 |         0.050 |         0.175 |        0.248 |     0.154 |    1.000 |
| dependency              |       0 |       1 |         0.000 |         0.025 |        0.000 |     1.000 |    1.000 |
| edge case / validation  |       4 |       3 |         0.100 |         0.075 |        1.370 |     1.000 |    1.000 |
| functional/logic        |      17 |      12 |         0.425 |         0.300 |        1.725 |     0.352 |    1.000 |
| performance             |       4 |       3 |         0.100 |         0.075 |        1.370 |     1.000 |    1.000 |
| security                |       1 |       3 |         0.025 |         0.075 |        0.316 |     0.615 |    1.000 |

chi2 p = 0.6481, Cramer's V = 0.274; severity Mann-Whitney p = 0.5909, Cliff's delta = 0.062

| manual_severity   |   agent |   human |
|:------------------|--------:|--------:|
| S1                |   0.000 |   0.100 |
| S2                |   0.650 |   0.525 |
| S3                |   0.150 |   0.225 |
| S4                |   0.200 |   0.150 |
