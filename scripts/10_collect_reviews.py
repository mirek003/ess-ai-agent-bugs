"""Step 10: collect code-review data of the RQ1 PRs (for RQ3).

Sample frame: all in-window agent PRs of the selected repositories and a seeded
random sample of human PRs of the same size (stratified by repository in
proportion to its agent PRs, at least 5 per repository). For every PR in the
frame that has any review, review thread or conversation comment, download the review bodies,
inline review comments (with file path), conversation comments and the commit
timestamps. PRs are queried in batches; already downloaded PRs are skipped,
so the step can be resumed.

Input:  data/processed/rq1_prs.csv
Output: data/processed/rq3_sample.csv (the sample frame)
        data/raw/reviews/<owner>__<name>.jsonl (one PR per line)
"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from common import PROCESSED, RAW, graphql, repo_slug, selection

PR_FIELDS = """
  number
  author { login }
  reviews(first: 30) { nodes { author { login __typename } state body submittedAt } }
  reviewThreads(first: 40) {
    nodes { path isResolved isOutdated
            comments(first: 5) { nodes { author { login __typename } body createdAt } } }
  }
  comments(first: 30) { nodes { author { login __typename } body createdAt } }
  commits(first: 100) { nodes { commit { oid committedDate } } }
"""


def fetch_batch(full, numbers):
    owner, name = full.split("/", 1)
    parts = [f"p{n}: pullRequest(number: {n}) {{ {PR_FIELDS} }}" for n in numbers]
    query = (f"query {{ repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) "
             f"{{ {' '.join(parts)} }} }}")
    data = graphql(query, {})
    repo = data.get("repository") or {}
    return [v for v in repo.values() if v]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--batch", type=int, default=10)
    parser.add_argument("--jobs", type=int, default=4, help="repositories fetched in parallel")
    args = parser.parse_args()

    cfg = selection()
    df = pd.read_csv(PROCESSED / "rq1_prs.csv")
    agent = df[df["is_agent"] == 1]
    parts = [agent]
    for repo, g in df[df["is_agent"] == 0].groupby("repo"):
        n = max(5, int((agent["repo"] == repo).sum()))
        parts.append(g.sample(n=min(n, len(g)), random_state=cfg["random_seed"]))
    df = pd.concat(parts)
    df[["repo", "number"]].to_csv(PROCESSED / "rq3_sample.csv", index=False)
    print(f"Sample frame: {int(df['is_agent'].sum())} agent + {int((df['is_agent'] == 0).sum())} human PRs")
    active = df[(df["n_reviews"] > 0) | (df["n_review_threads"] > 0) | (df["n_comments"] > 0)]
    print(f"PRs with review activity: {len(active)} / {len(df)}")
    out_dir = RAW / "reviews"
    out_dir.mkdir(exist_ok=True)
    groups = list(active.groupby("repo"))
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for msg in pool.map(lambda item: collect_repo(item[0], item[1], out_dir, args.batch), groups):
            print(msg, flush=True)


def collect_repo(full, g, out_dir, batch_size):
    path = out_dir / f"{repo_slug(full)}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(line)["number"] for line in path.read_text(encoding="utf-8").split("\n") if line.strip()}
    todo = sorted(set(g["number"]) - done)
    with open(path, "a", encoding="utf-8") as f:
        for j in range(0, len(todo), batch_size):
            batch = todo[j:j + batch_size]
            try:
                nodes = fetch_batch(full, batch)
            except RuntimeError:  # one huge PR can make the batch time out
                nodes = []
                for n in batch:
                    try:
                        nodes += fetch_batch(full, [n])
                    except RuntimeError as exc:
                        print(f"    {full} PR #{n} skipped: {exc}")
            for node in nodes:
                f.write(json.dumps(node, ensure_ascii=False) + "\n")
    return f"{full}: {len(todo)} PRs fetched"


if __name__ == "__main__":
    main()
