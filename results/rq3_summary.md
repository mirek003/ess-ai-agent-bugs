# RQ3 results

## Review intensity and outcomes (agent vs. human)

| metric                          |   agent_median |   human_median |   agent_mean |   human_mean |   p_value |   cliffs_delta |   odds_ratio |
|:--------------------------------|---------------:|---------------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Reviewer comments per PR        |          0.000 |          1.000 |        1.862 |        3.081 |     0.000 |         -0.194 |      nan     |
| Human reviewer comments per PR  |          0.000 |          0.000 |        0.739 |        1.051 |     0.000 |         -0.096 |      nan     |
| AI review-bot comments per PR   |          0.000 |          0.000 |        1.123 |        2.029 |     0.000 |         -0.135 |      nan     |
| Distinct human reviewers        |          0.000 |          1.000 |        0.438 |        0.649 |     0.000 |         -0.188 |      nan     |
| Hours from opening to merge     |          0.140 |          1.799 |       26.434 |       90.214 |     0.000 |         -0.369 |      nan     |
| Merged without any review       |        nan     |        nan     |        0.575 |        0.308 |     0.000 |        nan     |        3.036 |
| PRs with a review-caught defect |        nan     |        nan     |        0.118 |        0.181 |     0.000 |        nan     |        0.601 |
| ... caught by a human reviewer  |        nan     |        nan     |        0.050 |        0.058 |     0.055 |        nan     |        0.865 |
| PRs with an escaped bug         |        nan     |        nan     |        0.138 |        0.183 |     0.000 |        nan     |        0.717 |
| PRs with a post-release bug     |        nan     |        nan     |        0.076 |        0.131 |     0.000 |        nan     |        0.546 |

## Caught vs. escaped

| group       |   prs |   caught_defects |   escaped_bugs |   escape_ratio |   post_release_prs |   post_release_share_of_escaped |
|:------------|------:|-----------------:|---------------:|---------------:|-------------------:|--------------------------------:|
| agent       | 10523 |             3215 |           2788 |          0.464 |                797 |                           0.547 |
| human       |  4994 |             2840 |           1659 |          0.369 |                652 |                           0.713 |
| claude_code |  1570 |             1306 |           1275 |          0.494 |                385 |                           0.772 |
| codex       |  6057 |              456 |            806 |          0.639 |                118 |                           0.224 |
| copilot     |  1844 |             1091 |            465 |          0.299 |                195 |                           0.730 |
| cursor      |   411 |              197 |            117 |          0.373 |                 27 |                           0.346 |
| devin       |   641 |              165 |            125 |          0.431 |                 72 |                           0.837 |

## Logistic GEE (clustered by repository), odds ratio of is_agent

|                          |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-------------------------|-------------:|---------:|----------:|----------:|
| caught ~ agent           |        1.176 |    0.929 |     1.487 |     0.178 |
| escaped ~ agent + review |        0.997 |    0.832 |     1.194 |     0.972 |
| escaped | defect found   |        0.799 |    0.620 |     1.030 |     0.083 |
| post_release | escaped   |        0.981 |    0.810 |     1.187 |     0.840 |

## Validation of the defect-comment rule

n = 80, precision = 0.47, recall = 0.73 (population-weighted), kappa = 0.42
