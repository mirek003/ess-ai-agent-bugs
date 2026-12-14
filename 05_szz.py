"""Step 5: identify bug-fixing commits and trace bug-introducing commits (B-SZZ).

Fix identification (per first-parent commit on the default branch):
  label   - the PR that merged the commit has a bug label or closes a bug-labelled issue
  keyword - commit subject or PR title matches fix_keywords and not fix_exclude

SZZ variant: B-SZZ (Sliwerski et al. 2005) on plain git, with
  - whitespace-insensitive diff and blame (-w)
  - blank and comment-only deleted lines ignored
  - only source files (source_extensions), test/doc/vendor paths excluded
  - fix commits touching more than szz_max_files source files skipped
Merge commits are diffed against their first parent, so PRs merged with merge
commits are handled as one change.

Input:  data/repos/*, data/processed/prs.csv, data/processed/repos_selected.csv
Output: data/processed/fix_commits.csv, data/processed/szz_links.csv
"""
import argparse
import re
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from common import PROCESSED, REPOS, git, repo_slug, selection

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@")
BLAME_HEADER = re.compile(r"^([0-9a-f]{40}) \d+ (\d+)")
PR_IN_SUBJECT = re.compile(r"(?:Merge pull request #(\d+)|\(#(\d+)\)\s*$)")
COMMENT_PREFIXES = ("#", "//", "/*", "*", "*/", "'''", '"""', "<!--")


def is_source(path, cfg, exclude_re):
    return path.lower().endswith(tuple(cfg["source_extensions"])) and not exclude_re.search(path)


def is_useless(line):
    s = line.strip()
    return not s or s.startswith(COMMENT_PREFIXES)


def deleted_lines(repo_dir, parent, sha, cfg, exclude_re):
    """Return {old_path: [line numbers in parent]} of deleted/modified meaningful lines."""
    out = git(repo_dir, "diff", "-U0", "-w", "--no-color", "--no-ext-diff", "-M", parent, sha)
    result, old_path, line_no, in_header = {}, None, None, False
    for line in out.splitlines():
        if line.startswith("diff --git "):
            in_header, old_path, line_no = True, None, None
            continue
        if in_header:
            if line.startswith("--- "):
                p = line[4:].strip('"')
                old_path = None if p == "/dev/null" else (p[2:] if p.startswith("a/") else p)
                continue
            if not line.startswith("@@"):
                continue
        m = HUNK.match(line)
        if m:
            in_header = False
            line_no = int(m.group(1))
            continue
        if line.startswith("-") and old_path and line_no is not None:
            if is_source(old_path, cfg, exclude_re) and not is_useless(line[1:]):
                result.setdefault(old_path, []).append(line_no)
            line_no += 1
    return result


def to_ranges(numbers):
    numbers = sorted(set(numbers))
    ranges, start, prev = [], numbers[0], numbers[0]
    for n in numbers[1:]:
        if n != prev + 1:
            ranges.append((start, prev))
            start = n
        prev = n
    ranges.append((start, prev))
    return ranges


def blame(repo_dir, parent, path, lines, max_ranges=500):
    # Windows limits a command line to 32k characters, so many -L ranges are blamed in chunks
    ranges = to_ranges(lines)
    result = {}
    for i in range(0, len(ranges), max_ranges):
        args = ["blame", "-w", "--porcelain"]
        for a, b in ranges[i:i + max_ranges]:
            args += ["-L", f"{a},{b}"]
        out = git(repo_dir, *args, parent, "--", path)
        for line in out.splitlines():
            m = BLAME_HEADER.match(line)
            if m:
                result[int(m.group(2))] = m.group(1)
    return result


def process_repo(full, prs, cfg, fix_re, excl_re, bug_exclude_re):
    repo_dir = REPOS / repo_slug(full)
    rp = prs[prs["repo"] == full]
    by_merge_commit = dict(zip(rp["merge_commit"], rp["number"]))
    pr_info = rp.set_index("number")

    log = git(repo_dir, "log", "--first-parent", "origin/HEAD",
              f"--since={cfg['window_start']} 00:00:00", f"--until={cfg['cutoff_date']} 23:59:59",
              "--format=%H%x1f%P%x1f%cI%x1f%s")
    fixes, links = [], []
    for entry in log.splitlines():
        sha, parents, cdate, subject = entry.split("\x1f", 3)
        parents = parents.split()
        if not parents:
            continue
        pr_no = by_merge_commit.get(sha)
        if pr_no is None:
            m = PR_IN_SUBJECT.search(subject)
            if m:
                cand = int(m.group(1) or m.group(2))
                pr_no = cand if cand in pr_info.index else None
        pr = pr_info.loc[pr_no] if pr_no is not None else None

        source = None
        if pr is not None and (pr["bug_label_pr"] or pr["bug_issue_linked"]):
            source = "label"
        else:
            text = subject + ("\n" + str(pr["title"]) if pr is not None else "")
            if fix_re.search(text) and not bug_exclude_re.search(text):
                source = "keyword"
        if source is None:
            continue

        lines = deleted_lines(repo_dir, parents[0], sha, cfg, excl_re)
        status = "ok"
        if not lines:
            status = "no_deleted_source_lines"
        elif len(lines) > cfg["szz_max_files"]:
            status = "too_many_files"
        n_links = 0
        if status == "ok":
            for path, nums in lines.items():
                try:
                    blamed = blame(repo_dir, parents[0], path, nums)
                except RuntimeError:
                    continue
                for line_no, inducing in blamed.items():
                    links.append({
                        "repo": full, "fix_sha": sha, "fix_date": cdate, "fix_source": source,
                        "fix_pr": pr_no, "inducing_sha": inducing, "file": path, "line": line_no,
                        "bug_issue_created_at": pr["bug_issue_created_at"] if pr is not None else None,
                    })
                    n_links += 1
        fixes.append({"repo": full, "sha": sha, "date": cdate, "subject": subject, "pr": pr_no,
                      "fix_source": source, "status": status,
                      "n_files": len(lines), "n_links": n_links})
    return fixes, links


def main():
    cfg = selection()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repos", nargs="*")
    parser.add_argument("--jobs", type=int, default=1, help="repositories processed in parallel")
    parser.add_argument("--only-new", action="store_true",
                        help="keep existing results and process only repositories not yet in szz_links.csv")
    args = parser.parse_args()

    prs = pd.read_csv(PROCESSED / "prs.csv")
    sel = pd.read_csv(PROCESSED / "repos_selected.csv")
    repos = args.repos or sel.loc[sel["selected"], "repo"].tolist()
    fix_re, excl_re = re.compile(cfg["fix_keywords"]), re.compile(cfg["exclude_path_pattern"])
    bug_exclude_re = re.compile(cfg["fix_exclude"])

    repos = [r for r in repos if (REPOS / repo_slug(r)).exists()]
    all_fixes, all_links = [], []
    if args.only_new and (PROCESSED / "fix_commits.csv").exists():
        old_fixes = pd.read_csv(PROCESSED / "fix_commits.csv")
        old_links = pd.read_csv(PROCESSED / "szz_links.csv")
        done = set(old_fixes["repo"]) & set(repos)
        all_fixes = old_fixes[old_fixes["repo"].isin(done)].to_dict("records")
        all_links = old_links[old_links["repo"].isin(done)].to_dict("records")
        repos = [r for r in repos if r not in done]
        print(f"keeping results of {len(done)} repositories, processing {len(repos)} new ones")
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(process_repo, full, prs[prs["repo"] == full], cfg, fix_re, excl_re, bug_exclude_re)
                   for full in repos]
        for i, (full, fut) in enumerate(zip(repos, futures), 1):
            fixes, links = fut.result()
            print(f"[{i}/{len(repos)}] {full}: {len(fixes)} fix commits, {len(links)} SZZ line links", flush=True)
            all_fixes += fixes
            all_links += links

    pd.DataFrame(all_fixes).to_csv(PROCESSED / "fix_commits.csv", index=False)
    pd.DataFrame(all_links, columns=["repo", "fix_sha", "fix_date", "fix_source", "fix_pr", "inducing_sha",
                                     "file", "line", "bug_issue_created_at"]).to_csv(
        PROCESSED / "szz_links.csv", index=False)
    print("-> data/processed/fix_commits.csv, data/processed/szz_links.csv")


if __name__ == "__main__":
    main()
