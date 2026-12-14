"""Step 0: discover candidate repositories containing merged agent-authored PRs.

Uses the GitHub search API with the queries from config/agents.yaml, sliced by
merge date (the search API returns at most 1000 hits per query).

Output: data/raw/discovery.csv (one row per agent PR hit)

Examples:
  python scripts/00_discover.py                              # full window
  python scripts/00_discover.py --start 2025-09-01 --end 2025-09-14   # pilot
"""
import argparse
import csv
import time
from datetime import timedelta

from common import RAW, load_yaml, rest_get, selection, to_date

SEARCH_PAUSE = 2.2  # search API: 30 requests / minute


def search(query, page):
    time.sleep(SEARCH_PAUSE)
    return rest_get("/search/issues", {"q": query, "per_page": 100, "page": page})


def search_slice(agent, q, start, end, rows):
    query = f"is:pr is:merged {q} merged:{start.isoformat()}..{end.isoformat()}"
    first = search(query, 1)
    total = first["total_count"]
    if total > 1000 and end > start:
        mid = start + timedelta(days=(end - start).days // 2)
        search_slice(agent, q, start, mid, rows)
        search_slice(agent, q, mid + timedelta(days=1), end, rows)
        return
    if total > 1000:
        print(f"  WARNING: {total} hits on a single day, only 1000 retrieved: {query}")
    items, page = list(first["items"]), 1
    while len(items) < min(total, 1000) and page < 10:
        page += 1
        batch = search(query, page)["items"]
        if not batch:
            break
        items.extend(batch)
    for it in items:
        rows.append({
            "agent": agent,
            "query": q,
            "repo": it["repository_url"].split("/repos/", 1)[1],
            "number": it["number"],
            "author": (it.get("user") or {}).get("login", ""),
            "merged_at": (it.get("pull_request") or {}).get("merged_at", ""),
        })
    print(f"  {agent:12s} {start}..{end}: {len(items)} PRs")


def main():
    cfg = selection()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--start", default=str(cfg["window_start"]))
    parser.add_argument("--end", default=str(cfg["window_end"]))
    parser.add_argument("--agents", nargs="*", help="subset of agents from agents.yaml")
    args = parser.parse_args()

    agents = load_yaml("agents.yaml")["agents"]
    start, end = to_date(args.start), to_date(args.end)
    step = timedelta(days=cfg["discovery_slice_days"])

    rows = []
    for agent, spec in agents.items():
        if args.agents and agent not in args.agents:
            continue
        for q in spec.get("search_queries", []):
            s = start
            while s <= end:
                e = min(s + step - timedelta(days=1), end)
                search_slice(agent, q, s, e, rows)
                s = e + timedelta(days=1)

    seen, unique = set(), []
    for r in rows:
        key = (r["agent"], r["repo"], r["number"])
        if key not in seen:
            seen.add(key)
            unique.append(r)

    out = RAW / "discovery.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["agent", "query", "repo", "number", "author", "merged_at"])
        w.writeheader()
        w.writerows(unique)

    repos = {}
    for r in unique:
        repos[r["repo"]] = repos.get(r["repo"], 0) + 1
    print(f"\n{len(unique)} agent PRs in {len(repos)} repositories -> {out}")
    for repo, n in sorted(repos.items(), key=lambda x: -x[1])[:15]:
        print(f"  {n:5d}  {repo}")


if __name__ == "__main__":
    main()
