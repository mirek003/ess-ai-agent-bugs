"""Step 4: clone (or update) the selected repositories into data/repos/.

Full clones are needed because SZZ runs `git blame` on historical revisions.
"""
import subprocess

import pandas as pd

from common import PROCESSED, REPOS, repo_slug


def main():
    sel = pd.read_csv(PROCESSED / "repos_selected.csv")
    repos = sel.loc[sel["selected"], "repo"].tolist()
    for i, full in enumerate(repos, 1):
        target = REPOS / repo_slug(full)
        if target.exists():
            print(f"[{i}/{len(repos)}] {full}: fetching")
            subprocess.run(["git", "-C", str(target), "fetch", "--quiet", "origin"], check=True)
        else:
            print(f"[{i}/{len(repos)}] {full}: cloning")
            subprocess.run(["git", "clone", "--quiet", "--no-checkout",
                            f"https://github.com/{full}.git", str(target)], check=True)


if __name__ == "__main__":
    main()
