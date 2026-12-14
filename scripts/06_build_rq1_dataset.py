"""Step 6: map SZZ bug-introducing commits to PRs and build the RQ1 dataset.

A PR is bug-inducing if at least one of its lines is blamed by a bug-fixing
commit made after the merge and within followup_days. Links are discarded if
the linked bug issue was reported before the inducing PR was merged.

Input:  data/processed/prs.csv, pr_commits.csv, szz_links.csv, repos_selected.csv
Output: data/processed/rq1_links.csv  valid links (inducing PR -> fix)
        data/processed/rq1_prs.csv    one row per in-window agent/human PR
"""
import numpy as np
import pandas as pd

from common import PROCESSED, selection, update_funnel


def valid_links(prs, commits, links, followup_days):
    """Map SZZ links to the PRs that introduced the blamed lines and keep valid ones.

    A link is valid if the fix came after the merge, within followup_days, and the
    linked bug issue (if any) was not reported before the PR was merged.
    Returns (valid links, counts dict for reporting).
    """
    # SHA -> PR: merge/squash commits first, then the PR's own commits
    sha_map = pd.concat([
        prs[["repo", "number", "merge_commit"]].rename(columns={"merge_commit": "sha"}),
        commits[["repo", "number", "oid"]].rename(columns={"oid": "sha"}),
    ]).dropna().drop_duplicates(["repo", "sha"])

    m = links.merge(sha_map, left_on=["repo", "inducing_sha"], right_on=["repo", "sha"], how="left")
    counts = {"links": len(m), "mapped": int(m["number"].notna().sum())}
    m = m.dropna(subset=["number"]).astype({"number": int})
    m = m.merge(prs[["repo", "number", "merged_at", "group", "agent"]], on=["repo", "number"])

    delay = (m["fix_date"] - m["merged_at"]).dt.total_seconds() / 86400
    valid = (delay > 0) & (delay <= followup_days)
    reported_before = m["bug_issue_created_at"].notna() & (m["bug_issue_created_at"] < m["merged_at"])
    counts["outside_window"] = int((~valid).sum())
    counts["reported_before_merge"] = int((valid & reported_before).sum())
    keep = valid & ~reported_before
    return m[keep].assign(days_to_fix=delay[keep]), counts


def main():
    cfg = selection()
    prs = pd.read_csv(PROCESSED / "prs.csv")
    commits = pd.read_csv(PROCESSED / "pr_commits.csv")
    links = pd.read_csv(PROCESSED / "szz_links.csv")
    for df, cols in ((prs, ["created_at", "merged_at"]), (links, ["fix_date", "bug_issue_created_at"])):
        for c in cols:
            df[c] = pd.to_datetime(df[c], utc=True)
    sel = pd.read_csv(PROCESSED / "repos_selected.csv")
    selected = set(sel.loc[sel["selected"], "repo"])

    m, counts = valid_links(prs, commits, links, cfg["followup_days"])
    print(f"SZZ line links: {counts['links']}, mapped to a collected PR: {counts['mapped']}")
    print(f"  outside follow-up window: {counts['outside_window']}, "
          f"bug reported before merge: {counts['reported_before_merge']}")
    m.to_csv(PROCESSED / "rq1_links.csv", index=False)

    per_pr = m.groupby(["repo", "number"]).agg(
        n_fix_commits=("fix_sha", "nunique"),
        n_blamed_lines=("line", "size"),
        days_to_first_fix=("days_to_fix", "min"),
        fixed_by_label=("fix_source", lambda s: (s == "label").any()),
    ).reset_index()

    base = prs[prs["in_window"] & prs["group"].isin(["agent", "human"]) & prs["repo"].isin(selected)]
    rq1 = base.merge(per_pr, on=["repo", "number"], how="left")
    rq1["n_fix_commits"] = rq1["n_fix_commits"].fillna(0).astype(int)
    rq1["n_blamed_lines"] = rq1["n_blamed_lines"].fillna(0).astype(int)
    rq1["fixed_by_label"] = rq1["fixed_by_label"].fillna(False).astype(bool)
    rq1["bug_inducing"] = (rq1["n_fix_commits"] > 0).astype(int)
    rq1["is_agent"] = (rq1["group"] == "agent").astype(int)
    rq1["fixes_per_kloc"] = np.where(rq1["additions"] > 0, rq1["n_fix_commits"] / (rq1["additions"] / 1000), 0.0)
    rq1.to_csv(PROCESSED / "rq1_prs.csv", index=False)

    update_funnel({"06_rq1_prs": len(rq1), "06_rq1_agent_prs": int(rq1["is_agent"].sum())})
    print(rq1.groupby("group")["bug_inducing"].agg(["count", "sum", "mean"]).to_string())
    print("-> data/processed/rq1_prs.csv")


if __name__ == "__main__":
    main()
