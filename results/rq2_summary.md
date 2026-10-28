# RQ2 results

Bugs (fix commit x inducing PR pairs): agent 11784, human 31245

## Bug types (rule-based, all bugs)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |    1301 |    3166 |         0.110 |         0.101 |        1.101 |     0.006 |    0.051 |
| UI/UX                   |    1297 |    3606 |         0.110 |         0.115 |        0.948 |     0.122 |    0.243 |
| concurrency             |     902 |    2595 |         0.077 |         0.083 |        0.915 |     0.028 |    0.169 |
| configuration/build     |    1946 |    4924 |         0.165 |         0.158 |        1.057 |     0.057 |    0.228 |
| dependency              |     549 |    1294 |         0.047 |         0.041 |        1.131 |     0.019 |    0.132 |
| edge case / validation  |    1253 |    3021 |         0.106 |         0.097 |        1.112 |     0.003 |    0.027 |
| functional/logic        |    1901 |    6003 |         0.161 |         0.192 |        0.809 |     0.000 |    0.000 |
| memory/resource         |    1299 |    3248 |         0.110 |         0.104 |        1.068 |     0.060 |    0.228 |
| performance             |     648 |    1724 |         0.055 |         0.055 |        0.996 |     0.962 |    0.962 |
| security                |     688 |    1664 |         0.058 |         0.053 |        1.102 |     0.039 |    0.193 |

chi2 = 81.33, dof = 9, p = 8.786e-14, Cramer's V = 0.043

## Severity (share per group)

| severity   |   agent |   human |
|:-----------|--------:|--------:|
| S1         |   0.083 |   0.079 |
| S2         |   0.739 |   0.751 |
| S3         |   0.055 |   0.059 |
| S4         |   0.122 |   0.111 |

Mann-Whitney U = 184945034, p = 0.3315, Cliff's delta = 0.005 (S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)
Severity source: {'default': 31810, 'keyword': 10352, 'label': 867}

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
