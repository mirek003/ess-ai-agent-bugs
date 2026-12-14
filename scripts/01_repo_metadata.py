"""Step 1: apply repository-level filters to the discovered repositories.

Cheap filters (fork, language, number of agent PRs) are applied first using the
AIDev repository table; the GitHub API is then queried only for the remaining
repositories (archived, issues enabled, releases/tags, current stars, default branch).

Input:  data/raw/discovery.csv, data/raw/aidev/repository.parquet (optional)
Output: data/processed/repos_metadata.csv (with pass flags)
        data/processed/funnel.json (selection funnel counts)
"""
import json

import pandas as pd

from common import PROCESSED, RAW, graphql, selection, update_funnel

FIELDS = """
  nameWithOwner stargazerCount isFork isArchived hasIssuesEnabled createdAt
  primaryLanguage { name }
  defaultBranchRef { name }
  releases { totalCount }
  refs(refPrefix: "refs/tags/", first: 1) { totalCount }
"""
BATCH = 10
CACHE = RAW / "repo_metadata.jsonl"


def fetch_metadata(repos):
    """GraphQL metadata per repo; results are cached so an interrupted run can resume."""
    cached = {}
    if CACHE.exists():
        for line in CACHE.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            cached[row["repo"]] = row
    todo = [r for r in repos if r not in cached]
    with open(CACHE, "a", encoding="utf-8") as f:
        for i in range(0, len(todo), BATCH):
            chunk = todo[i:i + BATCH]
            parts = []
            for j, full in enumerate(chunk):
                owner, name = full.split("/", 1)
                parts.append(f"r{j}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{{FIELDS}}}")
            data = graphql("query {" + "\n".join(parts) + "}")
            for j, full in enumerate(chunk):
                r = data.get(f"r{j}")
                row = {"repo": full, "found": r is not None}
                if r is not None:
                    row.update({
                        "stars": r["stargazerCount"],
                        "is_fork": r["isFork"],
                        "is_archived": r["isArchived"],
                        "has_issues": r["hasIssuesEnabled"],
                        "created_at": r["createdAt"],
                        "language": (r["primaryLanguage"] or {}).get("name", ""),
                        "default_branch": (r["defaultBranchRef"] or {}).get("name", ""),
                        "releases": r["releases"]["totalCount"],
                        "tags": r["refs"]["totalCount"] if r["refs"] else 0,
                    })
                cached[full] = row
                f.write(json.dumps(row) + "\n")
            f.flush()
            print(f"  metadata {min(i + BATCH, len(todo))}/{len(todo)}")
    return pd.DataFrame([cached[r] for r in repos])


def main():
    cfg = selection()
    disc = pd.read_csv(RAW / "discovery.csv")
    cand = disc.groupby("repo").size().rename("agent_prs_discovery").reset_index()
    funnel = {"01_candidate_repos": len(cand)}

    aidev_path = RAW / "aidev" / "repository.parquet"
    if aidev_path.exists():  # cheap pre-filter on dataset metadata
        a = pd.read_parquet(aidev_path)[["full_name", "is_forked", "language"]]
        cand = cand.merge(a, left_on="repo", right_on="full_name", how="left")
        if cfg["exclude_forks"]:
            cand = cand[~cand["is_forked"].fillna(False).astype(bool)]
            funnel["01_pre_not_fork"] = len(cand)
        cand = cand[cand["language"].isin(cfg["languages"])]
        funnel["01_pre_language"] = len(cand)
    cand = cand[cand["agent_prs_discovery"] >= cfg["min_agent_prs"]]
    funnel[f"01_pre_agent_prs>={cfg['min_agent_prs']}"] = len(cand)
    cand = cand[["repo", "agent_prs_discovery"]]

    meta = fetch_metadata(cand["repo"].tolist()).merge(cand, on="repo")

    keep = meta["found"].eq(True)
    funnel["01_accessible"] = int(keep.sum())
    if cfg["exclude_forks"]:
        keep &= ~meta["is_fork"].eq(True)
        funnel["01_not_fork"] = int(keep.sum())
    if cfg["exclude_archived"]:
        keep &= ~meta["is_archived"].eq(True)
        funnel["01_not_archived"] = int(keep.sum())
    keep &= meta["stars"].fillna(0) >= cfg["min_stars"]
    funnel[f"01_stars>={cfg['min_stars']}"] = int(keep.sum())
    keep &= meta["language"].isin(cfg["languages"])
    funnel["01_language"] = int(keep.sum())
    keep &= meta["has_issues"].eq(True)
    funnel["01_issues_enabled"] = int(keep.sum())
    if cfg["require_releases"]:
        keep &= (meta["releases"].fillna(0) + meta["tags"].fillna(0)) > 0
        funnel["01_has_release_or_tag"] = int(keep.sum())

    meta["passes_repo_filters"] = keep
    out = PROCESSED / "repos_metadata.csv"
    meta.to_csv(out, index=False)
    update_funnel(funnel)
    for k, v in funnel.items():
        print(f"  {k:35s} {v}")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
