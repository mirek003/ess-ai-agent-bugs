"""Step 1: fetch repository metadata for discovered repos and apply repo-level filters.

Input:  data/raw/discovery.csv
Output: data/processed/repos_metadata.csv (all candidates, with pass flags)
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
BATCH = 25


def fetch_metadata(repos):
    rows = []
    for i in range(0, len(repos), BATCH):
        chunk = repos[i:i + BATCH]
        parts = []
        for j, full in enumerate(chunk):
            owner, name = full.split("/", 1)
            parts.append(f"r{j}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{{FIELDS}}}")
        data = graphql("query {" + "\n".join(parts) + "}")
        for j, full in enumerate(chunk):
            r = data.get(f"r{j}")
            if r is None:
                rows.append({"repo": full, "found": False})
                continue
            rows.append({
                "repo": full,
                "found": True,
                "name_with_owner": r["nameWithOwner"],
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
        print(f"  metadata {min(i + BATCH, len(repos))}/{len(repos)}")
    return pd.DataFrame(rows)


def main():
    cfg = selection()
    disc = pd.read_csv(RAW / "discovery.csv")
    agent_counts = disc.groupby("repo").size().rename("agent_prs_search")
    repos = agent_counts.index.tolist()

    meta = fetch_metadata(repos).merge(agent_counts, left_on="repo", right_index=True)

    funnel = {"01_candidate_repos": len(meta)}
    keep = meta["found"].fillna(False).astype(bool)
    funnel["01_accessible"] = int(keep.sum())
    if cfg["exclude_forks"]:
        keep &= ~meta["is_fork"].fillna(True).astype(bool)
        funnel["01_not_fork"] = int(keep.sum())
    if cfg["exclude_archived"]:
        keep &= ~meta["is_archived"].fillna(True).astype(bool)
        funnel["01_not_archived"] = int(keep.sum())
    keep &= meta["stars"].fillna(0) >= cfg["min_stars"]
    funnel[f"01_stars>={cfg['min_stars']}"] = int(keep.sum())
    keep &= meta["language"].isin(cfg["languages"])
    funnel["01_language"] = int(keep.sum())
    keep &= meta["has_issues"].fillna(False).astype(bool)
    funnel["01_issues_enabled"] = int(keep.sum())
    if cfg["require_releases"]:
        keep &= (meta["releases"].fillna(0) + meta["tags"].fillna(0)) > 0
        funnel["01_has_release_or_tag"] = int(keep.sum())
    keep &= meta["agent_prs_search"] >= cfg["min_agent_prs"]
    funnel[f"01_agent_prs_search>={cfg['min_agent_prs']}"] = int(keep.sum())

    meta["passes_repo_filters"] = keep
    out = PROCESSED / "repos_metadata.csv"
    meta.to_csv(out, index=False)
    update_funnel(funnel)
    for k, v in funnel.items():
        print(f"  {k:35s} {v}")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
