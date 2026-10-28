# RQ3 results

## Review intensity and outcomes (agent vs. human)

| metric                          |   agent_median |   human_median |   agent_mean |   human_mean |   p_value |   cliffs_delta |   odds_ratio |
|:--------------------------------|---------------:|---------------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Reviewer comments per PR        |          0.000 |          1.000 |        2.057 |        2.850 |     0.000 |         -0.161 |      nan     |
| Human reviewer comments per PR  |          0.000 |          0.000 |        0.722 |        0.951 |     0.000 |         -0.096 |      nan     |
| AI review-bot comments per PR   |          0.000 |          0.000 |        1.335 |        1.900 |     0.000 |         -0.092 |      nan     |
| Distinct human reviewers        |          0.000 |          1.000 |        0.432 |        0.668 |     0.000 |         -0.196 |      nan     |
| Hours from opening to merge     |          0.191 |          1.530 |       32.956 |       75.145 |     0.000 |         -0.304 |      nan     |
| Merged without any review       |        nan     |        nan     |        0.525 |        0.283 |     0.000 |        nan     |        2.790 |
| PRs with a review-caught defect |        nan     |        nan     |        0.129 |        0.174 |     0.000 |        nan     |        0.701 |
| ... caught by a human reviewer  |        nan     |        nan     |        0.048 |        0.052 |     0.129 |        nan     |        0.925 |
| PRs with an escaped bug         |        nan     |        nan     |        0.148 |        0.188 |     0.000 |        nan     |        0.750 |
| PRs with a post-release bug     |        nan     |        nan     |        0.087 |        0.136 |     0.000 |        nan     |        0.607 |

## Caught vs. escaped

| group       |   prs |   caught_defects |   escaped_bugs |   escape_ratio |   post_release_prs |   post_release_share_of_escaped |
|:------------|------:|-----------------:|---------------:|---------------:|-------------------:|--------------------------------:|
| agent       | 23060 |             8486 |           6918 |          0.449 |               2008 |                           0.588 |
| human       | 12289 |             6597 |           4801 |          0.421 |               1668 |                           0.721 |
| claude_code |  5214 |             4360 |           3375 |          0.436 |               1015 |                           0.756 |
| codex       | 12285 |             1194 |           2307 |          0.659 |                444 |                           0.340 |
| copilot     |  3753 |             2227 |            872 |          0.281 |                389 |                           0.748 |
| cursor      |   811 |              338 |            206 |          0.379 |                 75 |                           0.551 |
| devin       |   966 |              343 |            157 |          0.314 |                 85 |                           0.766 |
| jules       |    31 |               24 |              1 |          0.040 |                  0 |                           0.000 |

## Logistic GEE (clustered by repository), odds ratio of is_agent

|                          |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-------------------------|-------------:|---------:|----------:|----------:|
| caught ~ agent           |        1.142 |    0.997 |     1.309 |     0.056 |
| escaped ~ agent + review |        0.897 |    0.787 |     1.023 |     0.106 |
| escaped | defect found   |        0.788 |    0.651 |     0.952 |     0.014 |
| post_release | escaped   |        0.894 |    0.790 |     1.012 |     0.077 |

## Validation of the defect-comment rule

n = 80, precision = 0.48, recall = 0.75 (population-weighted), kappa = 0.42
