"""Step 2: collect ALL merged PRs (agent, human, bot) of the selected repositories.

PRs are collected from window_start until cutoff_date, because PRs merged after
the window can still be bug fixes (needed by SZZ in step 5).

Input:  data/processed/repos_metadata.csv (passes_repo_filters == True)
Output: data/raw/prs/<owner>__<name>.jsonl (raw GraphQL nodes, one PR per line)

Examples:
  python scripts/02_collect_prs.py --limit 5 --sample     # pilot: 5 random repos
  python scripts/02_collect_prs.py --repos owner/name     # specific repository
  python scripts/02_collect_prs.py --study                # repos from 01b_sample_repos.py
  python scripts/02_collect_prs.py                        # all passing repos
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pandas as pd

from common import PROCESSED, RAW, graphql, parse_ts, repo_slug, selection

QUERY = """
query($owner: String!, $name: String!, $cursor: String, $size: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: MERGED, first: $size, after: $cursor,
                 orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number title body url createdAt mergedAt
        additions deletions changedFiles
        headRefName baseRefName
        author { login __typename }
        mergedBy { login }
        mergeCommit { oid }
        labels(first: 20) { nodes { name } }
        closingIssuesReferences(first: 10) {
          nodes { number createdAt labels(first: 20) { nodes { name } } }
        }
        commits(first: 100) {
          totalCount
          nodes { commit { oid message authoredDate
                           author { name email user { login } } } }
        }
        reviews { totalCount }
        reviewThreads { totalCount }
        comments { totalCount }
      }
    }
  }
}
"""

# Merged PRs created long before the window are rare; stop paging after this margin.
CREATED_MARGIN_DAYS = 90


def collect_repo(full_name, cfg, page_size=25):
    owner, name = full_name.split("/", 1)
    stop_created = cfg["window_start"] - timedelta(days=CREATED_MARGIN_DAYS)
    cursor, prs = None, []
    while True:
        try:
            data = graphql(QUERY, {"owner": owner, "name": name, "cursor": cursor, "size": page_size})
        except RuntimeError:
            if page_size > 5:  # large pages can time out on big PRs
                page_size //= 2
                print(f"    retrying with page size {page_size}")
                continue
            raise
        conn = data["repository"]["pullRequests"]
        oldest = None
        for pr in conn["nodes"]:
            created = parse_ts(pr["createdAt"]).date()
            merged = parse_ts(pr["mergedAt"]).date()
            oldest = created
            if cfg["window_start"] <= merged <= cfg["cutoff_date"]:
                prs.append(pr)
        if not conn["pageInfo"]["hasNextPage"] or (oldest and oldest < stop_created):
            return prs
        cursor = conn["pageInfo"]["endCursor"]


def main():
    cfg = selection()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repos", nargs="*", help="explicit owner/name list")
    parser.add_argument("--limit", type=int, help="max number of repos")
    parser.add_argument("--sample", action="store_true", help="random sample (seeded) instead of top by agent PRs")
    parser.add_argument("--study", action="store_true", help="repos from data/processed/study_repos.csv")
    parser.add_argument("--jobs", type=int, default=1, help="repositories collected in parallel")
    parser.add_argument("--force", action="store_true", help="re-download existing files")
    args = parser.parse_args()

    if args.repos:
        repos = args.repos
    elif args.study:
        repos = pd.read_csv(PROCESSED / "study_repos.csv")["repo"].tolist()
    else:
        meta = pd.read_csv(PROCESSED / "repos_metadata.csv")
        meta = meta[meta["passes_repo_filters"]]
        if args.sample and args.limit:
            meta = meta.sample(n=min(args.limit, len(meta)), random_state=cfg["random_seed"])
        else:
            meta = meta.sort_values("agent_prs_discovery", ascending=False)
        repos = meta["repo"].tolist()[: args.limit] if args.limit else meta["repo"].tolist()

    out_dir = RAW / "prs"
    out_dir.mkdir(exist_ok=True)

    def one(item):
        i, full = item
        out = out_dir / f"{repo_slug(full)}.jsonl"
        if out.exists() and not args.force:
            return f"[{i}/{len(repos)}] {full}: already collected, skipping"
        try:
            prs = collect_repo(full, cfg)
        except RuntimeError as exc:  # repository the API cannot serve (e.g. huge PR bodies); reported, not fatal
            return f"[{i}/{len(repos)}] {full}: FAILED ({str(exc)[:120]})"
        tmp = out.with_suffix(".part")
        with open(tmp, "w", encoding="utf-8") as f:
            for pr in prs:
                f.write(json.dumps(pr, ensure_ascii=False) + "\n")
        tmp.replace(out)
        return f"[{i}/{len(repos)}] {full}: {len(prs)} PRs"

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for msg in pool.map(one, enumerate(repos, 1)):
            print(msg, flush=True)


if __name__ == "__main__":
    main()
