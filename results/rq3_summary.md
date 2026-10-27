# RQ3 results

## Review intensity and outcomes (agent vs. human)

| metric                          |   agent_median |   human_median |   agent_mean |   human_mean |   p_value |   cliffs_delta |   odds_ratio |
|:--------------------------------|---------------:|---------------:|-------------:|-------------:|----------:|---------------:|-------------:|
| Reviewer comments per PR        |          0.000 |          1.000 |        1.893 |        2.990 |     0.000 |         -0.193 |      nan     |
| Human reviewer comments per PR  |          0.000 |          0.000 |        0.582 |        0.890 |     0.000 |         -0.106 |      nan     |
| AI review-bot comments per PR   |          0.000 |          0.000 |        1.312 |        2.100 |     0.000 |         -0.123 |      nan     |
| Distinct human reviewers        |          0.000 |          0.000 |        0.344 |        0.571 |     0.000 |         -0.195 |      nan     |
| Hours from opening to merge     |          0.104 |          1.105 |       24.315 |       66.923 |     0.000 |         -0.326 |      nan     |
| Merged without any review       |        nan     |        nan     |        0.567 |        0.312 |     0.000 |        nan     |        2.885 |
| PRs with a review-caught defect |        nan     |        nan     |        0.117 |        0.183 |     0.000 |        nan     |        0.595 |
| ... caught by a human reviewer  |        nan     |        nan     |        0.040 |        0.050 |     0.000 |        nan     |        0.800 |
| PRs with an escaped bug         |        nan     |        nan     |        0.147 |        0.199 |     0.000 |        nan     |        0.694 |
| PRs with a post-release bug     |        nan     |        nan     |        0.085 |        0.144 |     0.000 |        nan     |        0.553 |

## Caught vs. escaped

| group       |   prs |   caught_defects |   escaped_bugs |   escape_ratio |   post_release_prs |   post_release_share_of_escaped |
|:------------|------:|-----------------:|---------------:|---------------:|-------------------:|--------------------------------:|
| agent       | 20662 |             7096 |           6165 |          0.465 |               1753 |                           0.578 |
| human       |  9891 |             5774 |           4105 |          0.416 |               1421 |                           0.724 |
| claude_code |  4461 |             3817 |           3050 |          0.444 |                944 |                           0.791 |
| codex       | 11775 |              913 |           2055 |          0.692 |                361 |                           0.298 |
| copilot     |  2896 |             1801 |            743 |          0.292 |                322 |                           0.770 |
| cursor      |   624 |              299 |            167 |          0.358 |                 46 |                           0.434 |
| devin       |   888 |              262 |            149 |          0.363 |                 80 |                           0.769 |
| jules       |    18 |                4 |              1 |          0.200 |                  0 |                           0.000 |

## Logistic GEE (clustered by repository), odds ratio of is_agent

|                          |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-------------------------|-------------:|---------:|----------:|----------:|
| caught ~ agent           |        1.072 |    0.931 |     1.233 |     0.335 |
| escaped ~ agent + review |        0.909 |    0.789 |     1.048 |     0.189 |
| escaped | defect found   |        0.824 |    0.675 |     1.005 |     0.056 |
| post_release | escaped   |        0.866 |    0.757 |     0.991 |     0.037 |

## Validation of the defect-comment rule

n = 80, precision = 0.47, recall = 0.75 (population-weighted), kappa = 0.42
