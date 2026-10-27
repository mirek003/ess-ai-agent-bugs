# RQ3 results

## Review intensity and outcomes (agent vs. human)

| metric                          |   agent_median |   human_median |   agent_mean |   human_mean |   p_value |   cliffs_delta |   odds_ratio |
|:--------------------------------|---------------:|---------------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Reviewer comments per PR        |          1.000 |          1.000 |        3.270 |        3.438 |     0.754 |          0.004 |      nan     |
| Human reviewer comments per PR  |          0.000 |          0.000 |        1.353 |        1.148 |     0.000 |          0.080 |      nan     |
| AI review-bot comments per PR   |          0.000 |          0.000 |        1.917 |        2.291 |     0.170 |         -0.015 |      nan     |
| Distinct human reviewers        |          1.000 |          1.000 |        0.798 |        0.711 |     0.001 |          0.037 |      nan     |
| Hours from opening to merge     |          1.698 |          2.105 |       47.374 |       91.740 |     0.000 |         -0.048 |      nan     |
| Merged without any review       |        nan     |        nan     |        0.319 |        0.271 |     0.000 |        nan     |        1.260 |
| PRs with a review-caught defect |        nan     |        nan     |        0.192 |        0.202 |     0.282 |        nan     |        0.944 |
| ... caught by a human reviewer  |        nan     |        nan     |        0.090 |        0.064 |     0.000 |        nan     |        1.438 |
| PRs with an escaped bug         |        nan     |        nan     |        0.155 |        0.188 |     0.000 |        nan     |        0.791 |
| PRs with a post-release bug     |        nan     |        nan     |        0.109 |        0.132 |     0.001 |        nan     |        0.807 |

## Caught vs. escaped

| group       |   prs |   caught_defects |   escaped_bugs |   escape_ratio |   post_release_prs |   post_release_share_of_escaped |
|:------------|------:|-----------------:|---------------:|---------------:|-------------------:|--------------------------------:|
| agent       |  5263 |             2773 |           1529 |          0.355 |                574 |                           0.704 |
| human       |  4094 |             2694 |           1392 |          0.341 |                539 |                           0.700 |
| claude_code |  1138 |             1118 |            796 |          0.416 |                254 |                           0.730 |
| codex       |  1649 |              331 |            166 |          0.334 |                 85 |                           0.752 |
| copilot     |  1503 |              971 |            356 |          0.268 |                149 |                           0.716 |
| cursor      |   342 |              189 |             89 |          0.320 |                 17 |                           0.270 |
| devin       |   631 |              164 |            122 |          0.427 |                 69 |                           0.831 |

## Logistic GEE (clustered by repository), odds ratio of is_agent

|                          |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-------------------------|-------------:|---------:|----------:|----------:|
| caught ~ agent           |        1.198 |    0.927 |     1.547 |     0.167 |
| escaped ~ agent + review |        0.919 |    0.744 |     1.135 |     0.431 |
| escaped | defect found   |        0.786 |    0.588 |     1.050 |     0.103 |
| post_release | escaped   |        0.991 |    0.802 |     1.223 |     0.930 |

## Validation of the defect-comment rule

n = 80, precision = 0.47, recall = 0.73 (population-weighted), kappa = 0.42
