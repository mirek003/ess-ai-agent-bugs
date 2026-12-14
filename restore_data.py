"""Restore the archived datasets after cloning the repository.

  python scripts/restore_data.py          # unpack data/processed/*.csv.gz (enough for steps 07 and 09 --reuse)
  python scripts/restore_data.py --raw    # also download and unpack the raw GitHub API responses
                                          # (data/raw/prs, data/raw/reviews, data/raw/issues.jsonl) from the release

The large intermediate CSV files exceed the GitHub file size limit, so they are stored gzip-compressed.
"""
import argparse
import gzip
import shutil
import tarfile
import urllib.request

from common import DATA, PROCESSED, RAW

RELEASE = "https://github.com/mirek003/ess-ai-agent-bugs/releases/download/data-v1/"
RAW_ARCHIVES = ["raw_prs.tar.gz", "raw_reviews.tar.gz", "raw_issues.tar.gz"]


def unpack_processed():
    for gz in sorted(PROCESSED.glob("*.csv.gz")):
        target = gz.with_suffix("")
        if target.exists():
            print(f"exists: {target.name}")
            continue
        with gzip.open(gz, "rb") as src, open(target, "wb") as dst:
            shutil.copyfileobj(src, dst)
        print(f"unpacked: {target.name}")


def download_raw():
    RAW.mkdir(parents=True, exist_ok=True)
    for name in RAW_ARCHIVES:
        path = DATA / name
        if not path.exists():
            print(f"downloading {name} ...")
            urllib.request.urlretrieve(RELEASE + name, path)
        with tarfile.open(path) as tar:
            tar.extractall(DATA.parent, filter="data")
        print(f"unpacked: {name}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", action="store_true", help="also download the raw API responses from the release")
    args = ap.parse_args()
    unpack_processed()
    if args.raw:
        download_raw()
