# RQ2 results

Bugs (fix commit x inducing PR pairs): agent 9723, human 21935

## Bug types (rule-based, all bugs)

| type                    |   agent |   human |   agent_share |   human_share |   odds_ratio |   p_value |   p_holm |
|:------------------------|--------:|--------:|--------------:|--------------:|-------------:|----------:|---------:|
| API misuse / type error |    1078 |    2162 |         0.111 |         0.099 |        1.140 |     0.001 |    0.006 |
| UI/UX                   |     945 |    2117 |         0.097 |         0.097 |        1.008 |     0.853 |    1.000 |
| concurrency             |     729 |    1951 |         0.075 |         0.089 |        0.830 |     0.000 |    0.000 |
| configuration/build     |    1618 |    3164 |         0.166 |         0.144 |        1.184 |     0.000 |    0.000 |
| dependency              |     457 |     923 |         0.047 |         0.042 |        1.123 |     0.049 |    0.294 |
| edge case / validation  |     916 |    2010 |         0.094 |         0.092 |        1.031 |     0.475 |    1.000 |
| functional/logic        |    1745 |    4808 |         0.179 |         0.219 |        0.779 |     0.000 |    0.000 |
| memory/resource         |    1137 |    2418 |         0.117 |         0.110 |        1.069 |     0.082 |    0.412 |
| performance             |     525 |    1168 |         0.054 |         0.053 |        1.015 |     0.787 |    1.000 |
| security                |     573 |    1214 |         0.059 |         0.055 |        1.069 |     0.205 |    0.821 |

chi2 = 107.32, dof = 9, p = 5.152e-19, Cramer's V = 0.058

## Severity (share per group)

| severity   |   agent |   human |
|:-----------|--------:|--------:|
| S1         |   0.088 |   0.085 |
| S2         |   0.760 |   0.773 |
| S3         |   0.055 |   0.056 |
| S4         |   0.098 |   0.086 |

Mann-Whitney U = 107436962, p = 0.1481, Cliff's delta = 0.008 (S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)
Severity source: {'default': 24160, 'keyword': 6953, 'label': 545}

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
