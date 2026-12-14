"""Step 4: clone (or update) the selected repositories into data/repos/.

Full clones are needed because SZZ runs `git blame` on historical revisions.

  python scripts/04_clone_repos.py --jobs 8      # clone in parallel
  python scripts/04_clone_repos.py --no-fetch    # do not update existing clones
"""
import argparse
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from common import PROCESSED, REPOS, repo_slug


def clone_or_fetch(full, fetch):
    target = REPOS / repo_slug(full)
    if target.exists():
        ok = subprocess.run(["git", "-C", str(target), "rev-parse", "--verify", "-q", "origin/HEAD"],
                            capture_output=True).returncode == 0
        if ok and not fetch:
            return f"{full}: exists"
        if ok:
            subprocess.run(["git", "-C", str(target), "fetch", "--quiet", "origin"], check=True)
            return f"{full}: fetched"
        shutil.rmtree(target, ignore_errors=True)  # incomplete clone from an interrupted run
    subprocess.run(["git", "clone", "--quiet", "--no-checkout", f"https://github.com/{full}.git", str(target)],
                   check=True)
    return f"{full}: cloned"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--no-fetch", action="store_true")
    args = parser.parse_args()
    sel = pd.read_csv(PROCESSED / "repos_selected.csv")
    repos = sel.loc[sel["selected"], "repo"].tolist()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for i, msg in enumerate(pool.map(lambda r: clone_or_fetch(r, not args.no_fetch), repos), 1):
            print(f"[{i}/{len(repos)}] {msg}", flush=True)


if __name__ == "__main__":
    main()
