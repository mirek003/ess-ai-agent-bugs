"""Step 0 (primary): candidate repositories from the AIDev dataset (Li, Zhang & Hassan 2025).

Uses the AIDev-pop subset (repositories with > 100 stars), pinned to a dataset
version. Writes the merged agent PRs in the same format as 00_discover.py, so
the rest of the pipeline does not depend on the discovery source.
00_discover.py (GitHub search) remains available for PRs newer than the dataset.

Output: data/raw/aidev/*.parquet (downloaded once)
        data/raw/discovery.csv
"""
import argparse

import pandas as pd
import requests

from common import RAW, load_yaml, parse_ts, selection

BASE = "https://huggingface.co/datasets/hao-li/AIDev/resolve/{version}/{table}.parquet"


def download(table, version):
    path = RAW / "aidev" / f"{table}.parquet"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        print(f"downloading {table} ({version})")
        with requests.get(BASE.format(version=version, table=table), stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return pd.read_parquet(path)


def main():
    cfg = selection()
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="v4", help="AIDev dataset tag (record it in the paper)")
    args = parser.parse_args()

    names = load_yaml("agents.yaml")["aidev_agent_names"]
    prs = download("pull_request", args.version)
    prs = prs[prs["merged_at"].notna()].copy()
    merged = prs["merged_at"].map(lambda s: parse_ts(s).date())
    prs = prs[(merged >= cfg["window_start"]) & (merged <= cfg["window_end"])]

    out = pd.DataFrame({
        "agent": prs["agent"].map(names).fillna(prs["agent"]),
        "query": f"aidev-{args.version}",
        "repo": prs["repo_url"].str.split("/repos/", n=1).str[1],
        "number": prs["number"],
        "author": prs["user"],
        "merged_at": prs["merged_at"],
    })
    out.to_csv(RAW / "discovery.csv", index=False)
    print(f"{len(out)} merged agent PRs in window, {out['repo'].nunique()} repositories")
    print(out.groupby("agent").agg(prs=("number", "size"), repos=("repo", "nunique")).to_string())
    print(f"-> {RAW / 'discovery.csv'}")


if __name__ == "__main__":
    main()
