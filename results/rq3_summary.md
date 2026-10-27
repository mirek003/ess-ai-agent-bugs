# RQ3 results

## Review intensity and outcomes (agent vs. human)

| metric                          |   agent_median |   human_median |   agent_mean |   human_mean |   p_value |   cliffs_delta |   odds_ratio |
|:--------------------------------|---------------:|---------------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Reviewer comments per PR        |          0.000 |          1.000 |        2.003 |        2.951 |     0.000 |         -0.180 |      nan     |
| Human reviewer comments per PR  |          0.000 |          0.000 |        0.683 |        0.923 |     0.000 |         -0.101 |      nan     |
| AI review-bot comments per PR   |          0.000 |          0.000 |        1.321 |        2.029 |     0.000 |         -0.112 |      nan     |
| Distinct human reviewers        |          0.000 |          0.000 |        0.395 |        0.624 |     0.000 |         -0.191 |      nan     |
| Hours from opening to merge     |          0.136 |          1.259 |       28.280 |       70.678 |     0.000 |         -0.314 |      nan     |
| Merged without any review       |        nan     |        nan     |        0.546 |        0.297 |     0.000 |        nan     |        2.853 |
| PRs with a review-caught defect |        nan     |        nan     |        0.124 |        0.179 |     0.000 |        nan     |        0.651 |
| ... caught by a human reviewer  |        nan     |        nan     |        0.047 |        0.051 |     0.074 |        nan     |        0.907 |
| PRs with an escaped bug         |        nan     |        nan     |        0.148 |        0.194 |     0.000 |        nan     |        0.721 |
| PRs with a post-release bug     |        nan     |        nan     |        0.087 |        0.140 |     0.000 |        nan     |        0.584 |

## Caught vs. escaped

| group       |   prs |   caught_defects |   escaped_bugs |   escape_ratio |   post_release_prs |   post_release_share_of_escaped |
|:------------|------:|-----------------:|---------------:|---------------:|-------------------:|--------------------------------:|
| agent       | 21675 |             7786 |           6509 |          0.455 |               1880 |                           0.586 |
| human       | 10904 |             6156 |           4346 |          0.414 |               1526 |                           0.722 |
| claude_code |  4515 |             3843 |           3073 |          0.444 |                956 |                           0.792 |
| codex       | 12009 |             1151 |           2251 |          0.662 |                414 |                           0.325 |
| copilot     |  3545 |             2130 |            860 |          0.288 |                379 |                           0.745 |
| cursor      |   625 |              299 |            167 |          0.358 |                 46 |                           0.434 |
| devin       |   950 |              339 |            157 |          0.317 |                 85 |                           0.766 |
| jules       |    31 |               24 |              1 |          0.040 |                  0 |                           0.000 |

## Logistic GEE (clustered by repository), odds ratio of is_agent

|                          |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-------------------------|-------------:|---------:|----------:|----------:|
| caught ~ agent           |        1.125 |    0.974 |     1.299 |     0.109 |
| escaped ~ agent + review |        0.908 |    0.794 |     1.038 |     0.156 |
| escaped | defect found   |        0.791 |    0.649 |     0.965 |     0.021 |
| post_release | escaped   |        0.895 |    0.785 |     1.021 |     0.100 |

## Validation of the defect-comment rule

n = 80, precision = 0.47, recall = 0.75 (population-weighted), kappa = 0.42
