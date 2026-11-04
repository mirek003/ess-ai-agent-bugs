# RQ3 results

## Review intensity and outcomes (agent vs. human)

| metric                          |   agent_median |   human_median |   agent_mean |   human_mean |   p_value |   cliffs_delta |   odds_ratio |
|:--------------------------------|---------------:|---------------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Reviewer comments per PR        |          0.000 |          1.000 |        2.407 |        2.968 |     0.000 |         -0.132 |      nan     |
| Human reviewer comments per PR  |          0.000 |          0.000 |        0.852 |        1.025 |     0.000 |         -0.074 |      nan     |
| AI review-bot comments per PR   |          0.000 |          0.000 |        1.555 |        1.943 |     0.000 |         -0.075 |      nan     |
| Distinct human reviewers        |          0.000 |          1.000 |        0.519 |        0.740 |     0.000 |         -0.179 |      nan     |
| Hours from opening to merge     |          0.417 |          1.851 |       41.841 |       75.338 |     0.000 |         -0.244 |      nan     |
| Merged without any review       |        nan     |        nan     |        0.455 |        0.234 |     0.000 |        nan     |        2.727 |
| PRs with a review-caught defect |        nan     |        nan     |        0.150 |        0.177 |     0.000 |        nan     |        0.823 |
| ... caught by a human reviewer  |        nan     |        nan     |        0.055 |        0.053 |     0.535 |        nan     |        1.028 |
| PRs with an escaped bug         |        nan     |        nan     |        0.173 |        0.204 |     0.000 |        nan     |        0.814 |
| PRs with a post-release bug     |        nan     |        nan     |        0.113 |        0.156 |     0.000 |        nan     |        0.692 |

## Caught vs. escaped

| group       |   prs |   caught_defects |   escaped_bugs |   escape_ratio |   post_release_prs |   post_release_share_of_escaped |
|:------------|------:|-----------------:|---------------:|---------------:|-------------------:|--------------------------------:|
| agent       | 28030 |            12085 |          10357 |          0.462 |               3171 |                           0.654 |
| human       | 17235 |             8953 |           7958 |          0.471 |               2682 |                           0.761 |
| claude_code |  8012 |             6883 |           5993 |          0.465 |               1824 |                           0.791 |
| codex       | 12645 |             1368 |           2403 |          0.637 |                491 |                           0.359 |
| copilot     |  4180 |             2480 |            954 |          0.278 |                425 |                           0.755 |
| cursor      |  1259 |              522 |            425 |          0.449 |                162 |                           0.621 |
| devin       |  1903 |              808 |            581 |          0.418 |                269 |                           0.775 |
| jules       |    31 |               24 |              1 |          0.040 |                  0 |                           0.000 |

## Logistic GEE (clustered by repository), odds ratio of is_agent

|                          |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-------------------------|-------------:|---------:|----------:|----------:|
| caught ~ agent           |        1.172 |    1.060 |     1.297 |     0.002 |
| escaped ~ agent + review |        0.940 |    0.825 |     1.071 |     0.352 |
| escaped | defect found   |        0.837 |    0.726 |     0.966 |     0.015 |
| post_release | escaped   |        0.895 |    0.805 |     0.995 |     0.040 |

## Validation of the defect-comment rule

n = 80, precision = 0.48, recall = 0.74 (population-weighted), kappa = 0.42
