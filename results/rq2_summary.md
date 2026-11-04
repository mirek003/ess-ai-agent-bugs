# RQ2 results

Bugs (fix commit x inducing PR pairs): agent 18338, human 51958

## Bug types (rule-based, all bugs)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |    1818 |    4802 |         0.099 |         0.092 |        1.081 |     0.008 |    0.017 |
| UI/UX                   |    2016 |    6491 |         0.110 |         0.125 |        0.865 |     0.000 |    0.000 |
| concurrency             |    1613 |    5457 |         0.088 |         0.105 |        0.822 |     0.000 |    0.000 |
| configuration/build     |    3223 |    7686 |         0.176 |         0.148 |        1.228 |     0.000 |    0.000 |
| dependency              |     809 |    2046 |         0.044 |         0.039 |        1.126 |     0.006 |    0.017 |
| edge case / validation  |    1935 |    4895 |         0.106 |         0.094 |        1.134 |     0.000 |    0.000 |
| functional/logic        |    2734 |    9196 |         0.149 |         0.177 |        0.815 |     0.000 |    0.000 |
| memory/resource         |    1930 |    5196 |         0.105 |         0.100 |        1.059 |     0.045 |    0.045 |
| performance             |    1059 |    3472 |         0.058 |         0.067 |        0.856 |     0.000 |    0.000 |
| security                |    1201 |    2717 |         0.065 |         0.052 |        1.270 |     0.000 |    0.000 |

chi2 = 289.43, dof = 9, p = 4.555e-57, Cramer's V = 0.064

## Severity (share per group)

| severity   |   agent |   human |
|:-----------|--------:|--------:|
| S1         |   0.082 |   0.074 |
| S2         |   0.734 |   0.753 |
| S3         |   0.066 |   0.064 |
| S4         |   0.118 |   0.109 |

Mann-Whitney U = 478721974, p = 0.1972, Cliff's delta = 0.005 (S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)
Severity source: {'default': 50396, 'keyword': 15557, 'label': 4343}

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
