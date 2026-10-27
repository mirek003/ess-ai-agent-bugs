# RQ1 results

PRs: 33327 in 88 repositories

## Descriptive

| agent_group   |   prs |   repos |   bug_inducing |   bug_inducing_rate |   median_additions |   mean_fixes_per_kloc |   median_days_to_first_fix |
|:--------------|------:|--------:|---------------:|--------------------:|-------------------:|----------------------:|---------------------------:|
| claude_code   |  1570 |      39 |            499 |               0.318 |            110.000 |                 7.352 |                     12.089 |
| codex         |  6057 |      50 |            526 |               0.087 |             23.000 |                 4.344 |                      9.951 |
| copilot       |  1844 |      46 |            267 |               0.145 |             57.500 |                 5.553 |                     11.825 |
| cursor        |   411 |      17 |             78 |               0.190 |             44.000 |                10.726 |                     22.557 |
| devin         |   641 |      10 |             86 |               0.134 |             20.000 |                 7.104 |                     19.397 |
| human         | 22804 |      88 |           3726 |               0.163 |             43.000 |                 8.134 |                     20.124 |
| ALL AGENTS    | 10523 |      88 |           1456 |               0.138 |             31.000 |                 5.422 |                     12.220 |

## Fisher's exact test (agent vs. human)

odds ratio = 0.822, p = 3.528e-09

## Logistic GEE (clustered by repository)

Per-agent model includes agents with >= 20 PRs (claude_code, codex, copilot, cursor, devin); p_holm = Holm-adjusted over the agent terms.

| term                                              |   odds_ratio |   ci_low |   ci_high |   p_value | model     |   p_holm |
|:--------------------------------------------------|-------------:|---------:|----------:|----------:|:----------|---------:|
| Intercept                                         |        0.129 |    0.059 |     0.282 |     0.000 | overall   |  nan     |
| is_agent                                          |        0.972 |    0.875 |     1.079 |     0.589 | overall   |  nan     |
| np.log1p(additions)                               |        1.245 |    1.188 |     1.306 |     0.000 | overall   |  nan     |
| np.log1p(changed_files)                           |        1.201 |    1.065 |     1.353 |     0.003 | overall   |  nan     |
| np.log1p(author_prior_prs)                        |        1.002 |    0.977 |     1.028 |     0.864 | overall   |  nan     |
| Intercept                                         |        0.111 |    0.053 |     0.232 |     0.000 | per_agent |  nan     |
| C(agent_group, Treatment('human'))[T.claude_code] |        1.278 |    1.089 |     1.501 |     0.003 | per_agent |    0.013 |
| C(agent_group, Treatment('human'))[T.codex]       |        1.038 |    0.876 |     1.229 |     0.669 | per_agent |    0.669 |
| C(agent_group, Treatment('human'))[T.copilot]     |        0.831 |    0.697 |     0.990 |     0.038 | per_agent |    0.114 |
| C(agent_group, Treatment('human'))[T.cursor]      |        0.770 |    0.496 |     1.196 |     0.244 | per_agent |    0.488 |
| C(agent_group, Treatment('human'))[T.devin]       |        0.801 |    0.675 |     0.950 |     0.011 | per_agent |    0.043 |
| np.log1p(additions)                               |        1.257 |    1.198 |     1.318 |     0.000 | per_agent |  nan     |
| np.log1p(changed_files)                           |        1.203 |    1.066 |     1.358 |     0.003 | per_agent |  nan     |
| np.log1p(author_prior_prs)                        |        1.001 |    0.976 |     1.027 |     0.939 | per_agent |  nan     |

## Fixes per KLOC added

mean agent = 5.422, mean human = 8.134; Mann-Whitney U = 117186744, p = 5.577e-08, Cliff's delta = -0.023

## Robustness

| analysis                                 |   agent_prs |   odds_ratio |   ci_low |   ci_high |   p_value |
|:-----------------------------------------|------------:|-------------:|---------:|----------:|----------:|
| Main model (GEE, all fixes)              |       10523 |        0.972 |    0.875 |     1.079 |     0.589 |
| Only label-based bug fixes               |       10523 |        1.012 |    0.783 |     1.310 |     0.925 |
| Only pure agent PRs (no human commits)   |        1528 |        0.691 |    0.577 |     0.828 |     0.000 |
| Without Claude Code PRs                  |        8953 |        0.882 |    0.787 |     0.990 |     0.033 |
| CMH, repo x size-quartile strata (n=346) |       10523 |        0.855 |    0.777 |     0.941 |     0.001 |

Leave-one-repository-out OR range: 0.949 - 1.002 (p < .05 in 0% of fits)

## Repository level

Spearman(agent share, fixes/KLOC) rho = 0.030, p = 0.7823 (n = 88)
Spearman(agent share, bug-inducing rate) rho = -0.202, p = 0.05869
Median fixes/KLOC: high-share repos 1.080, low-share 0.817; Mann-Whitney p = 0.2835
Repos (>= 10 agent and human PRs) where agent PRs have a higher rate: 30 / 88

| repo                                         |   prs |   agent_share |   kloc_added |   fix_commits |   bug_inducing_rate |   agent_rate |   human_rate |   agent_prs |   human_prs |   fixes_per_kloc |
|:---------------------------------------------|------:|--------------:|-------------:|--------------:|--------------------:|-------------:|-------------:|------------:|------------:|-----------------:|
| MontrealAI/AGI-Alpha-Agent-v0                |  4174 |         0.977 |      289.179 |           630 |               0.088 |        0.089 |        0.062 |        4078 |          96 |            2.179 |
| charlesvestal/extending-move                 |   336 |         0.970 |       96.398 |            42 |               0.000 |        0.000 |        0.000 |         326 |          10 |            0.436 |
| basicmachines-co/basic-memory                |   215 |         0.888 |      178.361 |           256 |               0.540 |        0.539 |        0.542 |         191 |          24 |            1.435 |
| featureform/enrichmcp                        |    94 |         0.862 |       13.078 |            19 |               0.074 |        0.062 |        0.154 |          81 |          13 |            1.453 |
| OpenHFT/Chronicle-Threads                    |    65 |         0.800 |        3.322 |             0 |               0.000 |        0.000 |        0.000 |          52 |          13 |            0.000 |
| asynkron/protoactor-go                       |    81 |         0.778 |       11.885 |            16 |               0.049 |        0.048 |        0.056 |          63 |          18 |            1.346 |
| NewFuture/DDNS                               |    94 |         0.734 |       57.304 |            48 |               0.085 |        0.087 |        0.080 |          69 |          25 |            0.838 |
| marin-community/haliax                       |    68 |         0.706 |       15.036 |             4 |               0.015 |        0.000 |        0.050 |          48 |          20 |            0.266 |
| Fission-AI/OpenSpec                          |   272 |         0.699 |      114.569 |            83 |               0.202 |        0.211 |        0.183 |         190 |          82 |            0.724 |
| liam-hq/liam                                 |  1243 |         0.687 |      313.616 |           483 |               0.252 |        0.248 |        0.260 |         854 |         389 |            1.540 |
| OpenHFT/Chronicle-Core                       |   101 |         0.673 |       15.059 |             1 |               0.000 |        0.000 |        0.000 |          68 |          33 |            0.066 |
| OpenHFT/Chronicle-Wire                       |   229 |         0.668 |       79.221 |             6 |               0.009 |        0.000 |        0.026 |         153 |          76 |            0.076 |
| OpenHFT/Java-Thread-Affinity                 |    48 |         0.667 |        3.746 |             2 |               0.000 |        0.000 |        0.000 |          32 |          16 |            0.534 |
| DannyMac180/meta-agent                       |   188 |         0.638 |     1561.755 |             7 |               0.021 |        0.017 |        0.029 |         120 |          68 |            0.004 |
| seasonedcc/remix-forms                       |    99 |         0.606 |       21.265 |            17 |               0.051 |        0.000 |        0.128 |          60 |          39 |            0.799 |
| estruyf/vscode-demo-time                     |    49 |         0.592 |      358.352 |             4 |               0.020 |        0.000 |        0.050 |          29 |          20 |            0.011 |
| manusa/electronim                            |   155 |         0.574 |       13.206 |            87 |               0.135 |        0.135 |        0.136 |          89 |          66 |            6.588 |
| altmenorg/HAsmartirrigation                  |    53 |         0.566 |       88.263 |            57 |               0.509 |        0.600 |        0.391 |          30 |          23 |            0.646 |
| 567-labs/instructor                          |   174 |         0.546 |       92.689 |           106 |               0.322 |        0.347 |        0.291 |          95 |          79 |            1.144 |
| jcputney/scorm-again                         |    35 |         0.543 |       23.920 |            87 |               0.029 |        0.000 |        0.062 |          19 |          16 |            3.637 |
| deepnoodle-ai/risor                          |    44 |         0.523 |       93.728 |             7 |               0.023 |        0.000 |        0.048 |          23 |          21 |            0.075 |
| effekseer/EffekseerForWebGL                  |    23 |         0.522 |        0.365 |             3 |               0.000 |        0.000 |        0.000 |          12 |          11 |            8.219 |
| inboundemail/inbound                         |    92 |         0.522 |      160.765 |            54 |               0.293 |        0.250 |        0.341 |          48 |          44 |            0.336 |
| swingerman/ha-dual-smart-thermostat          |    69 |         0.507 |      110.505 |            38 |               0.217 |        0.343 |        0.088 |          35 |          34 |            0.344 |
| sunbeam-labs/sunbeam                         |    22 |         0.500 |        7.388 |            10 |               0.091 |        0.091 |        0.091 |          11 |          11 |            1.354 |
| OpenHFT/Chronicle-Bytes                      |    51 |         0.451 |       13.420 |             0 |               0.000 |        0.000 |        0.000 |          23 |          28 |            0.000 |
| PaloAltoNetworks/docusaurus-openapi-docs     |    99 |         0.444 |       22.139 |            46 |               0.232 |        0.136 |        0.309 |          44 |          55 |            2.078 |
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
| TFMV/porter                                  |   178 |         0.309 |       77.660 |            21 |               0.118 |        0.236 |        0.065 |          55 |         123 |            0.270 |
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
| operaton/operaton                            |   595 |         0.229 |      337.414 |           176 |               0.040 |        0.044 |        0.039 |         136 |         459 |            0.522 |
| lingodotdev/lingo.dev                        |   342 |         0.213 |      202.744 |           194 |               0.000 |        0.000 |        0.000 |          73 |         269 |            0.957 |
| yytypescript/book                            |    57 |         0.211 |       11.480 |             1 |               0.000 |        0.000 |        0.000 |          12 |          45 |            0.087 |
| giselles-ai/giselle                          |  1464 |         0.210 |      528.668 |           332 |               0.227 |        0.256 |        0.220 |         308 |        1156 |            0.628 |
| KarinJS/Karin                                |    93 |         0.204 |       57.714 |           137 |               0.183 |        0.105 |        0.203 |          19 |          74 |            2.374 |
| microsoft/ApplicationInsights-Java           |    93 |         0.204 |        9.297 |            26 |               0.022 |        0.053 |        0.014 |          19 |          74 |            2.797 |
| microsoft/vscode-pull-request-github         |   759 |         0.200 |       70.288 |           288 |               0.177 |        0.217 |        0.166 |         152 |         607 |            4.097 |
| worknenjoy/gitpay                            |   192 |         0.198 |      221.485 |            64 |               0.167 |        0.132 |        0.175 |          38 |         154 |            0.289 |
| vitejs/vite-plugin-react                     |   334 |         0.189 |       60.028 |           161 |               0.141 |        0.175 |        0.133 |          63 |         271 |            2.682 |
| polkadot-cloud/polkadot-cloud-apps           |   139 |         0.158 |      147.995 |            95 |               0.245 |        0.182 |        0.256 |          22 |         117 |            0.642 |
| rqlite/rqlite                                |   311 |         0.151 |       50.948 |            32 |               0.029 |        0.043 |        0.027 |          47 |         264 |            0.628 |
| Azure/azqr                                   |    73 |         0.151 |       43.668 |            60 |               0.151 |        0.000 |        0.177 |          11 |          62 |            1.374 |
| parse-community/parse-dashboard              |   248 |         0.141 |      147.647 |             0 |               0.004 |        0.000 |        0.005 |          35 |         213 |            0.000 |
| firecrawl/firecrawl                          |   806 |         0.135 |      243.498 |           575 |               0.315 |        0.248 |        0.326 |         109 |         697 |            2.361 |
| samanhappy/mcphub                            |   267 |         0.131 |      132.016 |           108 |               0.348 |        0.343 |        0.349 |          35 |         232 |            0.818 |
| jxxghp/MoviePilot                            |   332 |         0.130 |       28.376 |           602 |               0.373 |        0.395 |        0.370 |          43 |         289 |           21.215 |
| helmfile/helmfile                            |   101 |         0.129 |       32.975 |            51 |               0.198 |        0.231 |        0.193 |          13 |          88 |            1.547 |
| gridaco/grida                                |   242 |         0.128 |      894.441 |            37 |               0.149 |        0.097 |        0.156 |          31 |         211 |            0.041 |
| microsoft/lisa                               |   449 |         0.125 |      112.313 |           121 |               0.138 |        0.071 |        0.148 |          56 |         393 |            1.077 |
| pyth-network/pyth-crosschain                 |   747 |         0.123 |      344.895 |           330 |               0.123 |        0.011 |        0.139 |          92 |         655 |            0.957 |
| hey-api/hey-api                              |   556 |         0.122 |     1804.548 |           310 |               0.000 |        0.000 |        0.000 |          68 |         488 |            0.172 |
| mabel-dev/opteryx                            |   212 |         0.090 |      580.958 |            42 |               0.406 |        0.474 |        0.399 |          19 |         193 |            0.072 |
| browser-use/browser-use                      |  1199 |         0.088 |      257.066 |           368 |               0.171 |        0.124 |        0.176 |         105 |        1094 |            1.432 |
| openai/openai-agents-python                  |   644 |         0.084 |      278.443 |           281 |               0.238 |        0.204 |        0.241 |          54 |         590 |            1.009 |
| liveblocks/liveblocks                        |   471 |         0.081 |      657.296 |            67 |               0.028 |        0.000 |        0.030 |          38 |         433 |            0.102 |
| rainbow-me/browser-extension                 |   250 |         0.080 |       89.130 |            97 |               0.164 |        0.200 |        0.161 |          20 |         230 |            1.088 |
| jabrena/plinth                               |   288 |         0.080 |      828.191 |             6 |               0.003 |        0.000 |        0.004 |          23 |         265 |            0.007 |
| PriorLabs/TabPFN                             |   278 |         0.079 |      138.228 |            58 |               0.126 |        0.045 |        0.133 |          22 |         256 |            0.420 |
| crestalnetwork/intentkit                     |   370 |         0.076 |      109.822 |           310 |               0.446 |        0.571 |        0.436 |          28 |         342 |            2.823 |
| zapier/zapier-platform                       |   178 |         0.073 |       78.517 |            64 |               0.090 |        0.077 |        0.091 |          13 |         165 |            0.815 |
| Azure/azure-sdk-for-js                       |  1506 |         0.068 |     3527.017 |           173 |               0.039 |        0.010 |        0.041 |         103 |        1403 |            0.049 |
| microsoft/onnxscript                         |   285 |         0.063 |       37.863 |            62 |               0.133 |        0.111 |        0.135 |          18 |         267 |            1.637 |
| nrwl/nx                                      |  2253 |         0.058 |      831.277 |          1138 |               0.217 |        0.269 |        0.214 |         130 |        2123 |            1.369 |
| invoke-ai/InvokeAI                           |   566 |         0.041 |      302.891 |           481 |               0.094 |        0.043 |        0.096 |          23 |         543 |            1.588 |
| colinhacks/zod                               |   369 |         0.035 |      139.751 |           148 |               0.089 |        0.154 |        0.087 |          13 |         356 |            1.059 |
| crewAIInc/crewAI                             |   773 |         0.025 |      998.609 |           249 |               0.263 |        0.421 |        0.259 |          19 |         754 |            0.249 |
| BEDOLAGA-DEV/remnawave-bedolaga-telegram-bot |  2346 |         0.017 |     1331.518 |            42 |               0.049 |        0.000 |        0.049 |          39 |        2307 |            0.032 |
