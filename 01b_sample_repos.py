"""Step 1b: draw the study sample from the repositories that pass the filters.

Collecting and cloning all passing repositories is not feasible (some have
>100k PRs or >10 GB of history), so a seeded random sample of repositories
below a size cap is drawn. The pilot repositories are always kept.

Input:  data/processed/repos_metadata.csv (passes_repo_filters == True)
Output: data/processed/study_repos.csv (repo, disk_mb, merged_prs, pilot)
"""
import argparse
import json

import pandas as pd

from common import PROCESSED, graphql, selection, update_funnel

PILOT = ["Azure/azure-sdk-for-js", "nrwl/nx", "gridaco/grida",
         "pwa-builder/PWABuilder", "swingerman/ha-dual-smart-thermostat"]


def fetch_sizes(repos, batch=40):
    rows = []
    for i in range(0, len(repos), batch):
        parts = []
        for j, full in enumerate(repos[i:i + batch]):
            owner, name = full.split("/", 1)
            parts.append(f"r{j}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) "
                         "{ nameWithOwner diskUsage pullRequests(states: MERGED) { totalCount } }")
        data = graphql("query {" + " ".join(parts) + "}", {})
        for node in data.values():
            if node:
                rows.append({"repo": node["nameWithOwner"], "disk_mb": node["diskUsage"] / 1024,
                             "merged_prs": node["pullRequests"]["totalCount"]})
    return pd.DataFrame(rows)


def main():
    cfg = selection()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n", type=int, default=35, help="number of sampled repos (besides the pilot)")
    parser.add_argument("--max-disk-mb", type=float, default=500)
    parser.add_argument("--max-merged-prs", type=int, default=5000)
    args = parser.parse_args()

    meta = pd.read_csv(PROCESSED / "repos_metadata.csv")
    meta = meta[meta["passes_repo_filters"]]
    sizes = fetch_sizes(meta["repo"].tolist())
    eligible = sizes[(sizes["disk_mb"] < args.max_disk_mb) & (sizes["merged_prs"] < args.max_merged_prs)
                     & ~sizes["repo"].isin(PILOT)]
    sample = eligible.sample(n=min(args.n, len(eligible)), random_state=cfg["random_seed"])
    pilot = sizes[sizes["repo"].isin(PILOT)]
    out = pd.concat([pilot.assign(pilot=True), sample.assign(pilot=False)], ignore_index=True)
    out.to_csv(PROCESSED / "study_repos.csv", index=False)
    update_funnel({"01b_size_cap_eligible": int(len(eligible) + len(pilot)),
                   "01b_study_sample": int(len(out))})
    print(f"eligible {len(eligible)} (+{len(pilot)} pilot) -> sample {len(out)}")


if __name__ == "__main__":
    main()
