# AI Coding Agents and Bugs – MSR study (ESS)

Research protocol: see `ESS.txt`. Every study parameter lives in `config/`.

## Setup (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GITHUB_TOKEN = "<token>"   # fine-grained token, public repositories, read-only
```

Requirements: Python 3.11+, git 2.30+.

## Pipeline

| Step | Script | Output |
|---|---|---|
| 0 | `scripts/00_discover.py` | `data/raw/discovery.csv` – agent PRs found via GitHub search |
| 1 | `scripts/01_repo_metadata.py` | `data/processed/repos_metadata.csv` – repo-level filters |
| 2 | `scripts/02_collect_prs.py` | `data/raw/prs/*.jsonl` – all merged PRs per repo |
| 3 | `scripts/03_build_pr_table.py` | `prs.csv`, `pr_commits.csv`, `repos_selected.csv` |
| 4 | `scripts/04_clone_repos.py` | `data/repos/` (git-ignored) |
| 5 | `scripts/05_szz.py` | `fix_commits.csv`, `szz_links.csv` |
| 6 | `scripts/06_build_rq1_dataset.py` | `rq1_prs.csv`, `rq1_links.csv` |
| 7 | `scripts/07_analysis_rq1.py` | `results/rq1_*` |
| 8 | `scripts/08_sample_szz_validation.py` | `data/coding/szz_validation_sample.csv` (manual labelling) |

The selection funnel (how many repositories survived each filter) is written to
`data/processed/funnel.json`.

### Pilot (a few repositories, short time range)

```powershell
python scripts/00_discover.py --start 2025-09-01 --end 2025-09-30
python scripts/01_repo_metadata.py
python scripts/02_collect_prs.py --limit 5 --sample
python scripts/03_build_pr_table.py
python scripts/04_clone_repos.py
python scripts/05_szz.py
python scripts/06_build_rq1_dataset.py
python scripts/07_analysis_rq1.py
```

## Reproducibility notes

- Random sampling uses `random_seed` from `config/selection.yaml`.
- GitHub data changes over time; the collection date and the raw API responses
  (`data/raw/`) are archived with the final dataset.
- The token is read only from the environment and is never stored in the repository.
