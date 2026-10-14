# Progress report – week 4 (variant B: MSR study)

**Topic:** Impact of AI Code Generation Tools on Bug Density and Severity in Open-Source Repositories

## Research questions (refined)

- **RQ1:** Are merged PRs authored by AI coding agents more often bug-inducing than human-authored PRs *in the same repositories*?
- **RQ2:** Do bugs introduced by agent PRs differ in type and severity from bugs introduced by human PRs?
- **RQ3:** Are defects in agent PRs caught during code review, or do they escape past the merge / into a release?

Change from the original proposal: the comparison is **within repositories** (agent vs. human PRs in the same project) instead of "AI repositories vs. traditional repositories", to control for project size, age, domain and test culture.

## Done so far

1. **Study protocol** (`ESS.txt`): operationalized RQs, metrics, related work (≈20 papers), statistical methods, threats to validity, timeline.
2. **Data source:** the AIDev dataset (Li, Zhang & Hassan, 2025), version pinned to `v4`, subset *AIDev-pop* (repositories with more than 100 stars). It identifies PRs authored by Codex, Copilot, Devin, Cursor, Claude Code and Jules.
3. **Pipeline (Python, versioned in git):**
   - `00_discover_aidev.py` – candidate repositories and agent PRs from AIDev
   - `01_repo_metadata.py` – repository filters (GitHub GraphQL API)
   - `02_collect_prs.py` – all merged PRs per repository (agent + human)
   - `03_build_pr_table.py` – classification as agent / human / bot / AI-mention, using our own signals; agreement with the AIDev labels is reported
   - `04_clone_repos.py`, `05_szz.py` – bug-fix identification and B-SZZ tracing to the bug-introducing changes
   - `06_build_rq1_dataset.py`, `07_analysis_rq1.py` – RQ1 dataset, Fisher's exact test, logistic GEE clustered by repository, Cliff's delta
   - `08_sample_szz_validation.py` – sample for manual validation of SZZ precision
   - All thresholds are in `config/selection.yaml`, and the SZZ step and the PR classifier are unit-tested.

## First data: selection funnel (real numbers)

Time window: PRs merged 2025-05-01 to 2026-03-31, with fixes observed up to 2026-10-01 (180-day follow-up per PR).

Merged agent PRs in the window (from AIDev v4):

| Agent | PRs | Repositories |
|---|---:|---:|
| Codex | 29,435 | 1,283 |
| Copilot | 11,935 | 2,111 |
| Devin | 2,190 | 163 |
| Cursor | 2,125 | 380 |
| Claude Code | 1,245 | 435 |
| Jules | 283 | 81 |
| **Total** | **47,213** | **4,033** |

| Filter | Repositories |
|---|---:|
| Candidate repositories | 4,033 |
| Not a fork | 3,992 |
| Language is Python, TS, JS, Java or Go | 2,304 |
| At least 10 merged agent PRs | 348 |
| Still accessible | 343 |
| Not archived | 331 |
| At least 100 stars (current) | 330 |
| Issue tracker enabled | 314 |
| Has a release or tag | **287** |

## Pilot: 5 random repositories (PR collection and classification)

Repositories: Azure/azure-sdk-for-js, nrwl/nx, gridaco/grida, pwa-builder/PWABuilder, swingerman/ha-dual-smart-thermostat.

| Group (PRs merged in the window) | PRs |
|---|---:|
| Agent – Copilot | 154 |
| Agent – Claude Code | 135 |
| Agent – Codex | 25 |
| Agent – Cursor | 4 |
| Human | 3,823 |
| Human, mentions AI (excluded from the control group) | 340 |
| Other bots (Dependabot, …) | 42 |

- **Agreement with AIDev:** 2,450 PRs fall within the AIDev time coverage. Our signals found every PR that AIDev labels as agent-authored (90 of 90). They also found 62 more agent PRs that AIDev does not contain. These 62 must be checked manually before treating them as correct.
- About 8% of the "human" PRs mention an AI tool. This supports the threat that the control group is not AI-free, so those PRs are excluded.
- All 5 repositories meet the "≥ 10 agent and ≥ 10 human PRs" criterion.

## Next steps (weeks 5–6)

- Finish the pilot: clone the 5 repositories, run SZZ, manually check a sample of the agent signals.
- Full PR collection, then the filter "≥ 10 agent and ≥ 10 human PRs".
- SZZ for all selected repositories plus manual validation (50 links per group), then the first RQ1 results.

## Questions for the consultation

1. Is the within-repository PR-level design acceptable instead of the original repo-vs-repo comparison?
2. Is AIDev as the source of agent PRs acceptable, given that its v4 coverage ends in autumn 2025?
3. Can an LLM serve as the second rater for manual coding (RQ2 bug types and severity, RQ3 review comments), reported transparently with Cohen's kappa?
