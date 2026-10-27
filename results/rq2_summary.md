# RQ2 results

Bugs (fix commit x inducing PR pairs): agent 3055, human 8424

## Bug types (rule-based, all bugs)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |     353 |     978 |         0.116 |         0.116 |        0.995 |     0.947 |    1.000 |
| UI/UX                   |     413 |     825 |         0.135 |         0.098 |        1.440 |     0.000 |    0.000 |
| concurrency             |     311 |     599 |         0.102 |         0.071 |        1.481 |     0.000 |    0.000 |
| configuration/build     |     420 |    1194 |         0.137 |         0.142 |        0.965 |     0.585 |    1.000 |
| dependency              |      95 |     440 |         0.031 |         0.052 |        0.582 |     0.000 |    0.000 |
| edge case / validation  |     327 |     813 |         0.107 |         0.097 |        1.122 |     0.097 |    0.485 |
| functional/logic        |     414 |    1821 |         0.136 |         0.216 |        0.568 |     0.000 |    0.000 |
| memory/resource         |     346 |     897 |         0.113 |         0.106 |        1.072 |     0.308 |    1.000 |
| performance             |     232 |     449 |         0.076 |         0.053 |        1.460 |     0.000 |    0.000 |
| security                |     144 |     408 |         0.047 |         0.048 |        0.972 |     0.805 |    1.000 |

chi2 = 175.08, dof = 9, p = 5.387e-33, Cramer's V = 0.123

## Severity (share per group)

| severity   |   agent |   human |
|:-----------|--------:|--------:|
| S1         |   0.086 |   0.076 |
| S2         |   0.742 |   0.774 |
| S3         |   0.053 |   0.058 |
| S4         |   0.119 |   0.092 |

Mann-Whitney U = 13037758, p = 0.144, Cliff's delta = 0.013 (S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)
Severity source: {'default': 8668, 'keyword': 2544, 'label': 267}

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
