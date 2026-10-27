# RQ2 results

Bugs (fix commit x inducing PR pairs): agent 5020, human 9990

## Bug types (rule-based, all bugs)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |     563 |    1080 |         0.112 |         0.108 |        1.042 |     0.455 |    0.778 |
| UI/UX                   |     472 |     986 |         0.094 |         0.099 |        0.948 |     0.365 |    0.778 |
| concurrency             |     408 |     652 |         0.081 |         0.065 |        1.267 |     0.000 |    0.003 |
| configuration/build     |     778 |    1391 |         0.155 |         0.139 |        1.134 |     0.010 |    0.073 |
| dependency              |     223 |     491 |         0.044 |         0.049 |        0.899 |     0.208 |    0.778 |
| edge case / validation  |     511 |     927 |         0.102 |         0.093 |        1.108 |     0.078 |    0.389 |
| functional/logic        |     817 |    2391 |         0.163 |         0.239 |        0.618 |     0.000 |    0.000 |
| memory/resource         |     658 |    1033 |         0.131 |         0.103 |        1.308 |     0.000 |    0.000 |
| performance             |     326 |     595 |         0.065 |         0.060 |        1.097 |     0.195 |    0.778 |
| security                |     264 |     444 |         0.053 |         0.044 |        1.193 |     0.028 |    0.165 |

chi2 = 144.19, dof = 9, p = 1.407e-26, Cramer's V = 0.098

## Severity (share per group)

| severity   |   agent |   human |
|:-----------|--------:|--------:|
| S1         |   0.089 |   0.073 |
| S2         |   0.765 |   0.778 |
| S3         |   0.052 |   0.054 |
| S4         |   0.094 |   0.094 |

Mann-Whitney U = 24686454, p = 0.03405, Cliff's delta = -0.015 (S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)
Severity source: {'default': 11491, 'keyword': 3227, 'label': 292}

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
