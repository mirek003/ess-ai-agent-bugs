# AI Coding Agents and Bugs – MSR study (ESS)

**Topic:** Impact of AI code generation tools on bug density and severity in open-source repositories.

- **RQ1:** Are merged PRs authored by AI coding agents more often bug-inducing than human PRs in the same
  repositories? Do repositories with a higher share of agent PRs have a higher bug-fix density?
- **RQ2:** Do bugs introduced by agent PRs differ in type and severity from bugs introduced by human PRs?
- **RQ3:** Are defects in agent PRs caught during code review, or do they escape past the merge / into a release?

Research protocol: `ESS.txt`. Every study parameter lives in `config/`. The paper (English and Slovak,
ACM sigconf / MSR template: .tex + PDF, plus a Word version) is in `paper/`.

## Setup (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GITHUB_TOKEN = "<token>"   # fine-grained token, public repositories, read-only (or put it in .env)
```

Requirements: Python 3.11+, git 2.30+. Building the PDF needs a LaTeX distribution with LuaLaTeX and the `acmart` class (TeX Live 2025;
the path is `TEX_BIN` in `paper/latex_paper.py`). `--no-pdf` builds only .tex and .docx, `--word-pdf` exports
the PDF from Microsoft Word instead.

## Pipeline

| Step | Script | Output |
|---|---|---|
| 0 | `scripts/00_discover_aidev.py` | `data/raw/discovery.csv` – agent PRs from the AIDev dataset (v4) |
| 1 | `scripts/01_repo_metadata.py` | `data/processed/repos_metadata.csv` – repository filters |
| 1b | `scripts/01b_sample_repos.py` | `data/processed/study_repos.csv` – seeded sample of repositories |
| 2 | `scripts/02_collect_prs.py --study` | `data/raw/prs/*.jsonl` – all merged PRs per repository |
| 3 | `scripts/03_build_pr_table.py` | `prs.csv`, `pr_commits.csv`, `repos_selected.csv` |
| 4 | `scripts/04_clone_repos.py` | `data/repos/` (git-ignored) |
| 5 | `scripts/05_szz.py` | `fix_commits.csv`, `szz_links.csv` |
| 6 | `scripts/06_build_rq1_dataset.py` | `rq1_prs.csv`, `rq1_links.csv` |
| 7 | `scripts/07_analysis_rq1.py` | `results/rq1_*` – RQ1 (PR level + repository level, robustness) |
| 8 | `scripts/08_sample_szz_validation.py` | `data/coding/szz_validation_sample.csv` (manual TP/FP labels) |
| 9 | `scripts/09_rq2_bug_types.py` | `results/rq2_*` – bug types and severity, manual coding sample |
| 10 | `scripts/10_collect_reviews.py` | `data/raw/reviews/*.jsonl` – review comments |
| 11 | `scripts/11_rq3_detection.py` | `results/rq3_*` – caught vs. escaped vs. post-release |
| 12 | `scripts/12_overview.py` | `results/dataset_key.json`, `results/repo_table.csv` (per repository), SZZ precision, pipeline figure |
| – | `paper/build_paper.py` | `paper/ESS_paper_EN.tex/.pdf/.docx`, `paper/ESS_clanok_SK.tex/.pdf/.docx` |

Rules that are not code: `config/agents.yaml` (agent signals), `config/selection.yaml` (time window,
filters, fix keywords, SZZ settings), `config/bug_taxonomy.yaml` (RQ2 types and severity),
`config/review.yaml` (RQ3 defect-reporting comments). The selection funnel is in `data/processed/funnel.json`.

Manual coding files in `data/coding/` are never overwritten by the scripts; delete a file explicitly to
draw a new sample.

## Tests

```powershell
python -m pytest tests
```

The tests cover the PR classifier, B-SZZ on a synthetic git repository, the 180-day link rules, the
statistical models (recovery of a simulated effect), the RQ2 and RQ3 classifiers, release detection with git
tags, effect sizes/kappa and the consistency of the configuration.

## Reproducing the results

The study can be reproduced at three levels (GitHub data change over time, so levels 1 and 2 use the archived
snapshot collected for the paper; data collected until 2026-10-01).

**Level 1 – analyses and paper from the archived processed data (minutes, no GitHub token).**

```powershell
python scripts/restore_data.py             # unpack data/processed/*.csv.gz
python scripts/07_analysis_rq1.py          # RQ1 -> results/rq1_*
python scripts/09_rq2_bug_types.py --reuse # RQ2 -> results/rq2_*
python -m pytest tests
python paper/build_paper.py --no-pdf       # paper .tex/.docx from results/*.json (PDF needs LuaLaTeX)
```

The manual coding files (`data/coding/`) are included, so the agreement statistics (SZZ precision, κ) are
recomputed from the same labels.

**Level 2 – everything from the archived raw API responses.** `python scripts/restore_data.py --raw`
downloads `data/raw/prs`, `data/raw/reviews` and `data/raw/issues.jsonl` from the release
[`data-v1`](https://github.com/mirek003/ess-ai-agent-bugs/releases/tag/data-v1). Then clone the study
repositories (`04_clone_repos.py`, ~45 GB) and run steps 3, 5, 6, 7, 9, 11 and 12.

**Level 3 – replication on new data.** Run the whole pipeline from step 0 with a GITHUB_TOKEN; change the time
window, languages or filters in `config/selection.yaml`, or the agent signals in `config/agents.yaml`.

Notes:
- Random sampling uses `random_seed` from `config/selection.yaml`.
- Repositories renamed after discovery are resolved through the GitHub API; the responses are cached in
  `data/raw/renamed_repo_metadata.json`.
- The token is read only from the environment / `.env` and is never stored in the repository.
