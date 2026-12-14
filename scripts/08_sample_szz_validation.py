"""Step 8: draw a random sample of SZZ links for manual validation (precision per group).

For each sampled link open the fix commit and the inducing PR, decide whether
the blamed line really contributed to the fixed bug, and fill the `verdict`
column with TP / FP / unclear. Report precision separately for agent and human
PRs in the paper - SZZ errors must not differ between the groups.

Input:  data/processed/rq1_links.csv
Output: data/coding/szz_validation_sample.csv
"""
import argparse

import pandas as pd

from common import DATA, PROCESSED, selection


def main():
    cfg = selection()
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-group", type=int, default=50)
    args = parser.parse_args()

    links = pd.read_csv(PROCESSED / "rq1_links.csv")
    links = links[links["group"].isin(["agent", "human"])]
    # one link per (fix commit, inducing PR) pair, so large fixes are not over-represented
    pairs = links.drop_duplicates(["repo", "fix_sha", "number"])
    sample = (pairs.groupby("group", group_keys=False)
                   .apply(lambda g: g.sample(n=min(args.per_group, len(g)), random_state=cfg["random_seed"])))
    sample = sample.assign(
        fix_url="https://github.com/" + sample["repo"] + "/commit/" + sample["fix_sha"],
        inducing_pr_url="https://github.com/" + sample["repo"] + "/pull/" + sample["number"].astype(str),
        verdict="", note="",
    )[["group", "agent", "repo", "fix_url", "inducing_pr_url", "file", "line", "fix_source", "verdict", "note"]]

    out_dir = DATA / "coding"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "szz_validation_sample.csv"
    if out.exists():
        raise SystemExit(f"{out} exists - delete it explicitly to avoid overwriting manual labels.")
    sample.to_csv(out, index=False)
    print(sample.groupby("group").size().to_string())
    print(f"-> {out}")


if __name__ == "__main__":
    main()
