"""Step 3: classify PRs (agent / human / bot / excluded) and select repositories.

Input:  data/raw/prs/*.jsonl, data/processed/repos_metadata.csv
Output: data/processed/prs.csv           one row per merged PR (until cutoff)
        data/processed/pr_commits.csv    PR commit SHAs (to map SZZ commits to PRs)
        data/processed/repos_selected.csv
"""
import json
import re

import pandas as pd

from common import PROCESSED, RAW, Classifier, parse_ts, rest_get, selection, update_funnel

RENAMED_CACHE = RAW / "renamed_repo_metadata.json"


def fill_renamed_metadata(sel):
    """Repositories renamed after discovery (e.g. calcom/cal.com -> calcom/cal.diy) are stored under the new
    name in data/raw/prs, so the join with repos_metadata.csv (old names) leaves language/stars empty.
    Fill them from the GitHub API (which follows renames); responses are cached for reproducibility."""
    cache = json.loads(RENAMED_CACHE.read_text(encoding="utf-8")) if RENAMED_CACHE.exists() else {}
    missing = sel["language"].isna() & sel["stars"].isna()
    for i in sel.index[missing]:
        repo = sel.at[i, "repo"]
        if repo not in cache:
            r = rest_get(f"/repos/{repo}")
            cache[repo] = {"full_name": r["full_name"], "language": r["language"],
                           "stars": r["stargazers_count"], "default_branch": r["default_branch"]}
        for col in ("language", "stars", "default_branch"):
            sel.at[i, col] = cache[repo][col]
    if cache:
        RENAMED_CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf-8")
    return sel


def main():
    cfg = selection()
    clf = Classifier()
    bug_re = re.compile(cfg["bug_labels_pattern"])

    # agent labels from the discovery source (AIDev); also used to measure agreement
    disc = pd.read_csv(RAW / "discovery.csv")
    reference = {(r, int(n)): a for r, n, a in zip(disc["repo"], disc["number"], disc["agent"])}

    pr_rows, commit_rows = [], []
    files = sorted((RAW / "prs").glob("*.jsonl"))
    if not files:
        raise SystemExit("No data in data/raw/prs - run 02_collect_prs.py first.")
    for path in files:
        repo = path.stem.replace("__", "/", 1)
        with open(path, encoding="utf-8") as f:
            for line in f:
                pr = json.loads(line)
                group, agent, signal = clf.classify(pr)
                ref_agent = reference.get((repo, pr["number"]), "")
                if ref_agent and group != "agent":
                    group, agent, signal = "agent", ref_agent, "reference_only"
                labels = [n["name"] for n in pr["labels"]["nodes"]]
                issues = pr["closingIssuesReferences"]["nodes"]
                bug_issues = [i for i in issues if any(bug_re.search(l["name"]) for l in i["labels"]["nodes"])]
                merged_at = parse_ts(pr["mergedAt"])
                pr_rows.append({
                    "repo": repo,
                    "number": pr["number"],
                    "url": pr["url"],
                    "title": pr["title"],
                    "group": group,
                    "agent": agent,
                    "signal": signal,
                    "reference_agent": ref_agent,
                    "author": (pr.get("author") or {}).get("login", ""),
                    "created_at": parse_ts(pr["createdAt"]),
                    "merged_at": merged_at,
                    "in_window": cfg["window_start"] <= merged_at.date() <= cfg["window_end"],
                    "additions": pr["additions"],
                    "deletions": pr["deletions"],
                    "changed_files": pr["changedFiles"],
                    "n_commits": pr["commits"]["totalCount"],
                    "head_ref": pr["headRefName"],
                    "labels": "|".join(labels),
                    "bug_label_pr": any(bug_re.search(l) for l in labels),
                    "bug_issue_linked": bool(bug_issues),
                    "bug_issue_created_at": min((parse_ts(i["createdAt"]) for i in bug_issues), default=None),
                    "merge_commit": (pr.get("mergeCommit") or {}).get("oid", ""),
                    "n_reviews": pr["reviews"]["totalCount"],
                    "n_review_threads": pr["reviewThreads"]["totalCount"],
                    "n_comments": pr["comments"]["totalCount"],
                })
                for n in pr["commits"]["nodes"]:
                    c = n["commit"]
                    commit_rows.append({
                        "repo": repo,
                        "number": pr["number"],
                        "oid": c["oid"],
                        "author_login": ((c.get("author") or {}).get("user") or {}).get("login", ""),
                        "author_email": (c.get("author") or {}).get("email", ""),
                    })

    prs = pd.DataFrame(pr_rows).sort_values(["repo", "merged_at"])
    # author experience control: earlier merged PRs by the same author in the same repo
    prs["author_prior_prs"] = prs.groupby(["repo", "author"]).cumcount()
    prs.to_csv(PROCESSED / "prs.csv", index=False)
    pd.DataFrame(commit_rows).to_csv(PROCESSED / "pr_commits.csv", index=False)

    win = prs[prs["in_window"]]
    counts = win.pivot_table(index="repo", columns="group", values="number", aggfunc="count", fill_value=0)
    for g in ("agent", "human", "bot", "excluded"):
        if g not in counts:
            counts[g] = 0
    counts["selected"] = (counts["agent"] >= cfg["min_agent_prs"]) & (counts["human"] >= cfg["min_human_prs"])
    meta = pd.read_csv(PROCESSED / "repos_metadata.csv")[["repo", "default_branch", "language", "stars"]]
    sel = counts.reset_index().merge(meta, on="repo", how="left")
    sel = fill_renamed_metadata(sel)
    sel.to_csv(PROCESSED / "repos_selected.csv", index=False)

    update_funnel({
        "03_repos_collected": len(counts),
        f"03_agent>={cfg['min_agent_prs']}_and_human>={cfg['min_human_prs']}": int(counts["selected"].sum()),
    })
    print("PRs merged in window by group:")
    print(win.groupby(["group", "agent"]).size().to_string())
    print("\nSignals used for agent PRs:")
    print(win[win["group"] == "agent"].groupby(["agent", "signal"]).size().to_string())
    # agreement of our signals with the reference labels (only PRs the reference covers)
    covered = win[pd.to_datetime(win["merged_at"], utc=True) <= pd.to_datetime(disc["merged_at"], utc=True).max()]
    ours = covered["signal"].ne("reference_only") & covered["group"].eq("agent")
    ref = covered["reference_agent"].fillna("").ne("")
    print(f"\nAgreement with reference labels (PRs up to the reference cutoff, n={len(covered)}):")
    print(f"  both agent: {(ours & ref).sum()}, only ours: {(ours & ~ref).sum()}, only reference: {(~ours & ref).sum()}")
    print(f"\nSelected repositories: {int(counts['selected'].sum())} / {len(counts)}")


if __name__ == "__main__":
    main()
