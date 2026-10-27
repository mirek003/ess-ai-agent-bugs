# RQ1 results

PRs: 25187 in 66 repositories

## Descriptive

| agent_group   |   prs |   repos |   bug_inducing |   bug_inducing_rate |   median_additions |   mean_fixes_per_kloc |   median_days_to_first_fix |
|:--------------|------:|--------:|---------------:|--------------------:|-------------------:|----------------------:|---------------------------:|
| claude_code   |  1138 |      31 |            348 |               0.306 |             94.000 |                 7.797 |                     10.965 |
| codex         |  1649 |      35 |            113 |               0.069 |             44.000 |                 2.613 |                     27.793 |
| copilot       |  1503 |      36 |            208 |               0.138 |             59.000 |                 4.317 |                     14.648 |
| cursor        |   342 |      13 |             63 |               0.184 |             42.000 |                10.282 |                     30.411 |
| devin         |   631 |       9 |             83 |               0.132 |             20.000 |                 7.153 |                     15.266 |
| human         | 19924 |      66 |           3168 |               0.159 |             44.000 |                 7.658 |                     21.011 |
| ALL AGENTS    |  5263 |      66 |            815 |               0.155 |             50.000 |                 5.263 |                     14.373 |

## Fisher's exact test (agent vs. human)

odds ratio = 0.969, p = 0.4703

## Logistic GEE (clustered by repository)

Per-agent model includes agents with >= 20 PRs (claude_code, codex, copilot, cursor, devin); p_holm = Holm-adjusted over the agent terms.

| term                                              |   odds_ratio |   ci_low |   ci_high |   p_value | model     |   p_holm |
|:--------------------------------------------------|-------------:|---------:|----------:|----------:|:----------|---------:|
| Intercept                                         |        0.234 |    0.076 |     0.720 |     0.011 | overall   |  nan     |
| is_agent                                          |        0.945 |    0.851 |     1.050 |     0.291 | overall   |  nan     |
| np.log1p(additions)                               |        1.201 |    1.144 |     1.261 |     0.000 | overall   |  nan     |
| np.log1p(changed_files)                           |        1.175 |    1.034 |     1.336 |     0.014 | overall   |  nan     |
| np.log1p(author_prior_prs)                        |        1.005 |    0.979 |     1.032 |     0.699 | overall   |  nan     |
| Intercept                                         |        0.165 |    0.063 |     0.433 |     0.000 | per_agent |  nan     |
| C(agent_group, Treatment('human'))[T.claude_code] |        1.325 |    1.159 |     1.515 |     0.000 | per_agent |    0.000 |
| C(agent_group, Treatment('human'))[T.codex]       |        0.924 |    0.776 |     1.100 |     0.374 | per_agent |    0.493 |
| C(agent_group, Treatment('human'))[T.copilot]     |        0.810 |    0.670 |     0.980 |     0.030 | per_agent |    0.090 |
| C(agent_group, Treatment('human'))[T.cursor]      |        0.754 |    0.467 |     1.216 |     0.246 | per_agent |    0.493 |
| C(agent_group, Treatment('human'))[T.devin]       |        0.814 |    0.696 |     0.952 |     0.010 | per_agent |    0.040 |
| np.log1p(additions)                               |        1.225 |    1.162 |     1.291 |     0.000 | per_agent |  nan     |
| np.log1p(changed_files)                           |        1.180 |    1.033 |     1.347 |     0.015 | per_agent |  nan     |
| np.log1p(author_prior_prs)                        |        1.005 |    0.977 |     1.033 |     0.742 | per_agent |  nan     |

## Fixes per KLOC added

mean agent = 5.263, mean human = 7.658; Mann-Whitney U = 52223942, p = 0.4892, Cliff's delta = -0.004

## Robustness

| analysis                                 |   agent_prs |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-----------------------------------------|------------:|-------------:|---------:|----------:|----------:|
| Main model (GEE, all fixes)              |        5263 |        0.945 |    0.851 |     1.050 |     0.291 |
| Only label-based bug fixes               |        5263 |        0.997 |    0.800 |     1.242 |     0.980 |
| Only pure agent PRs (no human commits)   |        1251 |        0.683 |    0.568 |     0.822 |     0.000 |
| Without Claude Code PRs                  |        4125 |        0.848 |    0.766 |     0.938 |     0.001 |
| CMH, repo x size-quartile strata (n=263) |        5263 |        0.837 |    0.754 |     0.930 |     0.001 |

Leave-one-repository-out OR range: 0.917 - 0.977 (p < .05 in 0% of fits)

## Repository level

Spearman(agent share, fixes/KLOC) rho = 0.062, p = 0.6233 (n = 66)
Spearman(agent share, bug-inducing rate) rho = -0.173, p = 0.1647
Median fixes/KLOC: high-share repos 0.958, low-share 0.818; Mann-Whitney p = 0.29
Repos (>= 10 agent and human PRs) where agent PRs have a higher rate: 21 / 66

| repo                                         |   prs |   agent_share |   kloc_added |   fix_commits |   bug_inducing_rate |   agent_rate |   human_rate |   agent_prs |   human_prs |   fixes_per_kloc |
|:---------------------------------------------|------:|--------------:|-------------:|--------------:|--------------------:|-------------:|-------------:|------------:|------------:|-----------------:|
| charlesvestal/extending-move                 |   336 |         0.970 |       96.398 |            42 |               0.000 |        0.000 |        0.000 |         326 |          10 |            0.436 |
| featureform/enrichmcp                        |    94 |         0.862 |       13.078 |            19 |               0.074 |        0.062 |        0.154 |          81 |          13 |            1.453 |
| OpenHFT/Chronicle-Threads                    |    65 |         0.800 |        3.322 |             0 |               0.000 |        0.000 |        0.000 |          52 |          13 |            0.000 |
| asynkron/protoactor-go                       |    81 |         0.778 |       11.885 |            16 |               0.049 |        0.048 |        0.056 |          63 |          18 |            1.346 |
| NewFuture/DDNS                               |    94 |         0.734 |       57.304 |            48 |               0.085 |        0.087 |        0.080 |          69 |          25 |            0.838 |
| marin-community/haliax                       |    68 |         0.706 |       15.036 |             4 |               0.015 |        0.000 |        0.050 |          48 |          20 |            0.266 |
| liam-hq/liam                                 |  1243 |         0.687 |      313.616 |           483 |               0.252 |        0.248 |        0.260 |         854 |         389 |            1.540 |
| OpenHFT/Chronicle-Wire                       |   229 |         0.668 |       79.221 |             6 |               0.009 |        0.000 |        0.026 |         153 |          76 |            0.076 |
| DannyMac180/meta-agent                       |   188 |         0.638 |     1561.755 |             7 |               0.021 |        0.017 |        0.029 |         120 |          68 |            0.004 |
| seasonedcc/remix-forms                       |    99 |         0.606 |       21.265 |            17 |               0.051 |        0.000 |        0.128 |          60 |          39 |            0.799 |
| estruyf/vscode-demo-time                     |    49 |         0.592 |      358.352 |             4 |               0.020 |        0.000 |        0.050 |          29 |          20 |            0.011 |
| inboundemail/inbound                         |    92 |         0.522 |      160.765 |            54 |               0.293 |        0.250 |        0.341 |          48 |          44 |            0.336 |
| swingerman/ha-dual-smart-thermostat          |    69 |         0.507 |      110.505 |            38 |               0.217 |        0.343 |        0.088 |          35 |          34 |            0.344 |
| sunbeam-labs/sunbeam                         |    22 |         0.500 |        7.388 |            10 |               0.091 |        0.091 |        0.091 |          11 |          11 |            1.354 |
| cschleiden/go-workflows                      |    45 |         0.444 |        8.202 |            25 |               0.022 |        0.050 |        0.000 |          20 |          25 |            3.048 |
| deepmodeling/dpgen                           |    25 |         0.440 |        3.733 |             8 |               0.000 |        0.000 |        0.000 |          11 |          14 |            2.143 |
| casdoor/casdoor                              |   505 |         0.430 |      126.627 |           252 |               0.139 |        0.051 |        0.205 |         217 |         288 |            1.990 |
| Kanaries/graphic-walker                      |    28 |         0.429 |        3.949 |            11 |               0.107 |        0.000 |        0.188 |          12 |          16 |            2.786 |
| tokens-studio/figma-plugin                   |   131 |         0.420 |       51.187 |            55 |               0.137 |        0.109 |        0.158 |          55 |          76 |            1.074 |
| bootstrap-vue-next/bootstrap-vue-next        |   179 |         0.408 |      106.765 |           116 |               0.140 |        0.123 |        0.151 |          73 |         106 |            1.086 |
| machinewrapped/llm-subtrans                  |    79 |         0.405 |       59.669 |            31 |               0.152 |        0.031 |        0.234 |          32 |          47 |            0.520 |
| Archmonger/django-dbbackup                   |    55 |         0.400 |       10.323 |            22 |               0.109 |        0.045 |        0.152 |          22 |          33 |            2.131 |
| katspaugh/wavesurfer.js                      |    78 |         0.397 |       15.889 |            52 |               0.218 |        0.258 |        0.191 |          31 |          47 |            3.273 |
| getsentry/toolkit                            |   361 |         0.396 |      184.715 |           177 |               0.294 |        0.406 |        0.220 |         143 |         218 |            0.958 |
| marin-community/levanter                     |   209 |         0.364 |       85.349 |            41 |               0.105 |        0.039 |        0.143 |          76 |         133 |            0.480 |
| translate/translate                          |   268 |         0.351 |       34.851 |           100 |               0.134 |        0.191 |        0.103 |          94 |         174 |            2.869 |
| cartography-cncf/cartography                 |   444 |         0.306 |      305.774 |           184 |               0.257 |        0.272 |        0.250 |         136 |         308 |            0.602 |
| the-open-agent/openagent                     |   473 |         0.304 |      103.179 |           436 |               0.288 |        0.299 |        0.283 |         144 |         329 |            4.226 |
| xtekky/gpt4free                              |    77 |         0.299 |       30.517 |           174 |               0.312 |        0.174 |        0.370 |          23 |          54 |            5.702 |
| gofiber/fiber                                |   366 |         0.284 |       68.739 |           151 |               0.183 |        0.115 |        0.210 |         104 |         262 |            2.197 |
| papermark/papermark                          |   407 |         0.283 |      184.736 |           152 |               0.285 |        0.287 |        0.284 |         115 |         292 |            0.823 |
| microsoft/AzureTRE                           |   117 |         0.274 |       65.317 |            41 |               0.060 |        0.094 |        0.047 |          32 |          85 |            0.628 |
| pwa-builder/PWABuilder                       |    71 |         0.268 |      126.708 |            96 |               0.113 |        0.158 |        0.096 |          19 |          52 |            0.758 |
| dcSpark/shinkai-local-ai-agents              |   246 |         0.256 |      195.227 |            96 |               0.280 |        0.222 |        0.301 |          63 |         183 |            0.492 |
| KeepSoftwareSimple/compass-calendar          |   386 |         0.254 |      210.084 |           158 |               0.500 |        0.367 |        0.545 |          98 |         288 |            0.752 |
| janbjorge/pgqueuer                           |   100 |         0.240 |       25.939 |            13 |               0.060 |        0.000 |        0.079 |          24 |          76 |            0.501 |
| usesend/useSend                              |   138 |         0.232 |       81.367 |            70 |               0.145 |        0.062 |        0.170 |          32 |         106 |            0.860 |
| lingodotdev/lingo.dev                        |   342 |         0.213 |      202.744 |           194 |               0.000 |        0.000 |        0.000 |          73 |         269 |            0.957 |
| yytypescript/book                            |    57 |         0.211 |       11.480 |             1 |               0.000 |        0.000 |        0.000 |          12 |          45 |            0.087 |
| giselles-ai/giselle                          |  1464 |         0.210 |      528.668 |           332 |               0.227 |        0.256 |        0.220 |         308 |        1156 |            0.628 |
| KarinJS/Karin                                |    93 |         0.204 |       57.714 |           137 |               0.183 |        0.105 |        0.203 |          19 |          74 |            2.374 |
| microsoft/ApplicationInsights-Java           |    93 |         0.204 |        9.297 |            26 |               0.022 |        0.053 |        0.014 |          19 |          74 |            2.797 |
| microsoft/vscode-pull-request-github         |   759 |         0.200 |       70.288 |           288 |               0.177 |        0.217 |        0.166 |         152 |         607 |            4.097 |
| vitejs/vite-plugin-react                     |   334 |         0.189 |       60.028 |           161 |               0.141 |        0.175 |        0.133 |          63 |         271 |            2.682 |
| polkadot-cloud/polkadot-cloud-apps           |   139 |         0.158 |      147.995 |            95 |               0.245 |        0.182 |        0.256 |          22 |         117 |            0.642 |
| rqlite/rqlite                                |   311 |         0.151 |       50.948 |            32 |               0.029 |        0.043 |        0.027 |          47 |         264 |            0.628 |
| parse-community/parse-dashboard              |   248 |         0.141 |      147.647 |             0 |               0.004 |        0.000 |        0.005 |          35 |         213 |            0.000 |
| firecrawl/firecrawl                          |   806 |         0.135 |      243.498 |           575 |               0.315 |        0.248 |        0.326 |         109 |         697 |            2.361 |
| samanhappy/mcphub                            |   267 |         0.131 |      132.016 |           108 |               0.348 |        0.343 |        0.349 |          35 |         232 |            0.818 |
| helmfile/helmfile                            |   101 |         0.129 |       32.975 |            51 |               0.198 |        0.231 |        0.193 |          13 |          88 |            1.547 |
| gridaco/grida                                |   242 |         0.128 |      894.441 |            37 |               0.149 |        0.097 |        0.156 |          31 |         211 |            0.041 |
| microsoft/lisa                               |   449 |         0.125 |      112.313 |           121 |               0.138 |        0.071 |        0.148 |          56 |         393 |            1.077 |
| pyth-network/pyth-crosschain                 |   747 |         0.123 |      344.895 |           330 |               0.123 |        0.011 |        0.139 |          92 |         655 |            0.957 |
| hey-api/hey-api                              |   556 |         0.122 |     1804.548 |           310 |               0.000 |        0.000 |        0.000 |          68 |         488 |            0.172 |
| browser-use/browser-use                      |  1199 |         0.088 |      257.066 |           368 |               0.171 |        0.124 |        0.176 |         105 |        1094 |            1.432 |
| openai/openai-agents-python                  |   644 |         0.084 |      278.443 |           281 |               0.238 |        0.204 |        0.241 |          54 |         590 |            1.009 |
| liveblocks/liveblocks                        |   471 |         0.081 |      657.296 |            67 |               0.028 |        0.000 |        0.030 |          38 |         433 |            0.102 |
| rainbow-me/browser-extension                 |   250 |         0.080 |       89.130 |            97 |               0.164 |        0.200 |        0.161 |          20 |         230 |            1.088 |
| jabrena/plinth                               |   288 |         0.080 |      828.191 |             6 |               0.003 |        0.000 |        0.004 |          23 |         265 |            0.007 |
| PriorLabs/TabPFN                             |   278 |         0.079 |      138.228 |            58 |               0.126 |        0.045 |        0.133 |          22 |         256 |            0.420 |
| Azure/azure-sdk-for-js                       |  1506 |         0.068 |     3527.017 |           173 |               0.039 |        0.010 |        0.041 |         103 |        1403 |            0.049 |
| microsoft/onnxscript                         |   285 |         0.063 |       37.863 |            62 |               0.133 |        0.111 |        0.135 |          18 |         267 |            1.637 |
| nrwl/nx                                      |  2253 |         0.058 |      831.277 |          1138 |               0.217 |        0.269 |        0.214 |         130 |        2123 |            1.369 |
| colinhacks/zod                               |   369 |         0.035 |      139.751 |           148 |               0.089 |        0.154 |        0.087 |          13 |         356 |            1.059 |
| crewAIInc/crewAI                             |   773 |         0.025 |      998.609 |           249 |               0.263 |        0.421 |        0.259 |          19 |         754 |            0.249 |
| BEDOLAGA-DEV/remnawave-bedolaga-telegram-bot |  2346 |         0.017 |     1331.518 |            42 |               0.049 |        0.000 |        0.049 |          39 |        2307 |            0.032 |
