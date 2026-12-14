"""Step 11: RQ3 - are defects in agent PRs caught in code review or do they escape?

Per PR (in-window agent/human PRs of the selected repositories):
  review intensity - reviews, inline review threads, reviewer comments, time to
                     merge, merged without any reviewer comment
  caught           - at least one defect-reporting reviewer comment (rule in
                     config/review.yaml) followed by a new commit in the same PR;
                     reported for human reviewers and AI review bots separately
  escaped          - the PR is bug-inducing (SZZ fix after merge, from RQ1)
  post-release     - an escaped bug was shipped in a release: some tag contains
                     the inducing PR and is an ancestor of the fix commit's parent
                     (a tag on the first-parent history of the default branch
                     lies between the merge and the fix)
Escape ratio = escaped bugs / (caught defects + escaped bugs), per group.

Input:  data/processed/rq1_prs.csv, rq3_sample.csv, rq1_links.csv, data/raw/reviews/*.jsonl, data/repos/*
Output: data/processed/rq3_prs.csv, data/coding/rq3_comment_sample.csv,
        results/rq3_*.csv, results/rq3_summary.md, results/rq3_key.json, figures
"""
import argparse
import bisect
import json
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from common import DATA, PROCESSED, RAW, REPOS, RESULTS, git, load_yaml, norm_login, parse_ts, repo_slug, selection
from stats_utils import cliffs_delta, cohen_kappa

CONTROLS = "np.log1p(additions) + np.log1p(changed_files) + np.log1p(author_prior_prs)"


class ReviewClassifier:
    def __init__(self, cfg=None):
        cfg = cfg or load_yaml("review.yaml")
        self.defect = re.compile(cfg["defect_pattern"])
        self.exclude = re.compile(cfg["exclude_pattern"])
        self.ci_bots = {norm_login(x) for x in cfg["ci_bots"]}
        self.ai_bots = {norm_login(x) for x in cfg["ai_review_bots"]}

    def is_defect(self, body):
        body = body or ""
        # quoted text and code suggestions are not the reviewer's own words
        own = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith(">"))
        own = re.sub(r"```.*?```", " ", own, flags=re.S)
        return bool(self.defect.search(own)) and not self.exclude.search(own)

    def reviewer_kind(self, author, pr_author):
        login = norm_login((author or {}).get("login"))
        if not login or login == norm_login(pr_author):
            return None
        if login in self.ai_bots:
            return "ai_bot"
        if login in self.ci_bots or (author or {}).get("__typename") == "Bot":
            return None
        return "human"


def review_comments(pr):
    """All reviewer-visible comments of a PR: (author, body, created_at, kind of comment)."""
    out = []
    for r in pr["reviews"]["nodes"]:
        if r.get("body"):
            out.append((r.get("author"), r["body"], r.get("submittedAt"), "review"))
    for t in pr["reviewThreads"]["nodes"]:
        for c in t["comments"]["nodes"]:
            out.append((c.get("author"), c.get("body"), c.get("createdAt"), "inline"))
    for c in pr["comments"]["nodes"]:
        out.append((c.get("author"), c.get("body"), c.get("createdAt"), "conversation"))
    return out


def pr_review_features(pr, clf):
    pr_author = (pr.get("author") or {}).get("login")
    commit_times = sorted(parse_ts(n["commit"]["committedDate"]) for n in pr["commits"]["nodes"]
                          if n["commit"].get("committedDate"))
    feats = {"reviewer_comments": 0, "human_reviewer_comments": 0, "ai_bot_comments": 0,
             "defect_comments": 0, "caught_human": 0, "caught_ai_bot": 0, "approvals": 0,
             "human_reviewers": set()}
    for r in pr["reviews"]["nodes"]:
        if r.get("state") == "APPROVED":
            feats["approvals"] += 1
            if clf.reviewer_kind(r.get("author"), pr_author) == "human":
                feats["human_reviewers"].add(norm_login(r["author"]["login"]))
    rows = []
    for author, body, created, where in review_comments(pr):
        kind = clf.reviewer_kind(author, pr_author)
        if kind is None:
            continue
        feats["reviewer_comments"] += 1
        feats["human_reviewer_comments" if kind == "human" else "ai_bot_comments"] += 1
        if kind == "human":
            feats["human_reviewers"].add(norm_login(author["login"]))
        defect = clf.is_defect(body)
        t = parse_ts(created)
        followed = bool(t and any(c > t for c in commit_times))
        if defect:
            feats["defect_comments"] += 1
            if followed:
                feats["caught_human" if kind == "human" else "caught_ai_bot"] += 1
        rows.append({"kind": kind, "where": where, "body": (body or "")[:1000], "rule_defect": defect,
                     "followed_by_commit": followed})
    feats["human_reviewers"] = len(feats["human_reviewers"])
    return feats, rows


def mainline_releases(repo_dir):
    """First-parent history of the default branch (sha -> position) and sorted positions of tagged commits."""
    head = "origin/HEAD" if git(repo_dir, "rev-parse", "-q", "--verify", "origin/HEAD", check=False).strip() else "HEAD"
    order = git(repo_dir, "rev-list", "--first-parent", "--reverse", head).split()
    pos = {sha: i for i, sha in enumerate(order)}
    tagged = set()
    for line in git(repo_dir, "for-each-ref", "refs/tags", "--format=%(objectname) %(*objectname)").splitlines():
        parts = line.split()
        sha = parts[-1] if parts else ""   # annotated tags: the dereferenced commit
        if sha in pos:
            tagged.add(pos[sha])
    return pos, sorted(tagged)


def released_before_fix(repo, inducing_sha, fix_sha, cache):
    """True if a release tag on the default branch lies between the inducing PR merge and the fix.

    Tags that are not on the first-parent history of the default branch (e.g. on
    release branches) are ignored, so the measure is conservative.
    """
    if repo not in cache:
        cache[repo] = mainline_releases(REPOS / repo_slug(repo))
    pos, tags = cache[repo]
    if inducing_sha not in pos or fix_sha not in pos:
        return False
    i = bisect.bisect_left(tags, pos[inducing_sha])
    return i < len(tags) and tags[i] < pos[fix_sha]


def fit_gee(formula, df):
    res = smf.gee(formula, groups="repo", data=df, family=sm.families.Binomial(),
                  cov_struct=sm.cov_struct.Exchangeable()).fit()
    ci = res.conf_int()
    row = "is_agent"
    return {"odds_ratio": float(np.exp(res.params[row])), "ci_low": float(np.exp(ci.loc[row, 0])),
            "ci_high": float(np.exp(ci.loc[row, 1])), "p_value": float(res.pvalues[row])}


def main():
    cfg = selection()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sample", type=int, default=150, help="comments in the manual coding sample")
    args = parser.parse_args()
    clf = ReviewClassifier()

    df = pd.read_csv(PROCESSED / "rq1_prs.csv")
    frame = pd.read_csv(PROCESSED / "rq3_sample.csv")  # agent PRs + seeded sample of human PRs (step 10)
    df = df.merge(frame, on=["repo", "number"])
    df["agent_group"] = np.where(df["is_agent"] == 1, df["agent"], "human")
    reviews, comment_rows = {}, []
    for path in sorted((RAW / "reviews").glob("*.jsonl")):
        repo = path.stem.replace("__", "/", 1)
        for line in filter(None, path.read_text(encoding="utf-8").split("\n")):
            pr = json.loads(line)
            feats, rows = pr_review_features(pr, clf)
            reviews[(repo, pr["number"])] = feats
            comment_rows += [{"repo": repo, "number": pr["number"], **r} for r in rows]
    empty = {"reviewer_comments": 0, "human_reviewer_comments": 0, "ai_bot_comments": 0, "defect_comments": 0,
             "caught_human": 0, "caught_ai_bot": 0, "approvals": 0, "human_reviewers": 0}
    feats = pd.DataFrame([reviews.get((r, n), empty) for r, n in zip(df["repo"], df["number"])])
    df = pd.concat([df.reset_index(drop=True), feats], axis=1)
    df["hours_to_merge"] = (pd.to_datetime(df["merged_at"], utc=True)
                            - pd.to_datetime(df["created_at"], utc=True)).dt.total_seconds() / 3600
    df["no_review"] = (df["reviewer_comments"] == 0) & (df["approvals"] == 0)
    df["caught"] = ((df["caught_human"] + df["caught_ai_bot"]) > 0).astype(int)
    df["caught_by_human"] = (df["caught_human"] > 0).astype(int)
    df["escaped"] = df["bug_inducing"]

    # post-release: escaped bugs that were shipped in a tagged release before being fixed
    links = pd.read_csv(PROCESSED / "rq1_links.csv")
    links = links[links["group"].isin(["agent", "human"])]
    prs_all = pd.read_csv(PROCESSED / "prs.csv")[["repo", "number", "merge_commit"]]
    pairs = links.drop_duplicates(["repo", "fix_sha", "number"]).merge(prs_all, on=["repo", "number"], how="left")
    pairs = pairs.merge(frame, on=["repo", "number"])
    cache = {}
    pairs["post_release"] = [
        released_before_fix(r, m, f, cache) if isinstance(m, str) and m else False
        for r, m, f in zip(pairs["repo"], pairs["merge_commit"], pairs["fix_sha"])]
    pr_post = pairs.groupby(["repo", "number"])["post_release"].any().reset_index()
    df = df.merge(pr_post, on=["repo", "number"], how="left")
    df["post_release"] = df["post_release"].fillna(False).astype(int)
    df.to_csv(PROCESSED / "rq3_prs.csv", index=False)

    key = {"prs": len(df), "prs_with_review_data": len(reviews)}
    lines = ["# RQ3 results", ""]

    # ---------------------------------------------------------------- review intensity
    intensity = []
    for col, label in [("reviewer_comments", "Reviewer comments per PR"),
                       ("human_reviewer_comments", "Human reviewer comments per PR"),
                       ("ai_bot_comments", "AI review-bot comments per PR"),
                       ("human_reviewers", "Distinct human reviewers"),
                       ("hours_to_merge", "Hours from opening to merge")]:
        a, h = df.loc[df["is_agent"] == 1, col], df.loc[df["is_agent"] == 0, col]
        u, p = stats.mannwhitneyu(a, h, alternative="two-sided")
        intensity.append({"metric": label, "agent_median": a.median(), "human_median": h.median(),
                          "agent_mean": a.mean(), "human_mean": h.mean(), "p_value": p,
                          "cliffs_delta": cliffs_delta(a, h)})
    for col, label in [("no_review", "Merged without any review"), ("caught", "PRs with a review-caught defect"),
                       ("caught_by_human", "... caught by a human reviewer"), ("escaped", "PRs with an escaped bug"),
                       ("post_release", "PRs with a post-release bug")]:
        a, h = df.loc[df["is_agent"] == 1, col].astype(int), df.loc[df["is_agent"] == 0, col].astype(int)
        odds, p = stats.fisher_exact([[a.sum(), len(a) - a.sum()], [h.sum(), len(h) - h.sum()]])
        intensity.append({"metric": label, "agent_mean": a.mean(), "human_mean": h.mean(), "p_value": p,
                          "odds_ratio": odds})
    inten = pd.DataFrame(intensity)
    inten.to_csv(RESULTS / "rq3_review_intensity.csv", index=False)
    key["intensity"] = inten.to_dict(orient="records")
    lines += ["## Review intensity and outcomes (agent vs. human)", "", inten.to_markdown(index=False, floatfmt=".3f"), ""]

    # ---------------------------------------------------------------- escape ratio
    groups = []
    for name, g in [("agent", df[df["is_agent"] == 1]), ("human", df[df["is_agent"] == 0])] + \
            [(a, df[df["agent_group"] == a]) for a in sorted(df.loc[df["is_agent"] == 1, "agent_group"].unique())]:
        caught = int((g["caught_human"] + g["caught_ai_bot"]).sum())
        escaped = int(g["n_fix_commits"].sum())
        groups.append({"group": name, "prs": len(g), "caught_defects": caught, "escaped_bugs": escaped,
                       "escape_ratio": escaped / (caught + escaped) if caught + escaped else np.nan,
                       "post_release_prs": int(g["post_release"].sum()),
                       "post_release_share_of_escaped": g.loc[g["escaped"] == 1, "post_release"].mean()})
    esc = pd.DataFrame(groups)
    esc.to_csv(RESULTS / "rq3_escape.csv", index=False)
    key["escape"] = esc.to_dict(orient="records")
    lines += ["## Caught vs. escaped", "", esc.to_markdown(index=False, floatfmt=".3f"), ""]

    # ---------------------------------------------------------------- models
    models = {}
    for label, formula, data in [
        ("caught ~ agent", f"caught ~ is_agent + {CONTROLS}", df),
        ("escaped ~ agent + review", f"escaped ~ is_agent + np.log1p(reviewer_comments) + {CONTROLS}", df),
        ("escaped | defect found", f"escaped ~ is_agent + {CONTROLS}", df[(df["caught"] == 1) | (df["escaped"] == 1)]),
        ("post_release | escaped", f"post_release ~ is_agent + {CONTROLS}", df[df["escaped"] == 1]),
    ]:
        try:
            models[label] = fit_gee(formula, data)
        except Exception as exc:
            models[label] = {"error": str(exc)[:200]}
    key["models"] = models
    lines += ["## Logistic GEE (clustered by repository), odds ratio of is_agent", "",
              pd.DataFrame(models).T.to_markdown(floatfmt=".3f"), ""]

    # ---------------------------------------------------------------- manual validation sample of the rule
    comments = pd.DataFrame(comment_rows)
    coding = DATA / "coding" / "rq3_comment_sample.csv"
    if not coding.exists() and len(comments):
        pos = comments[comments["rule_defect"]].sample(n=min(args.sample // 2, comments["rule_defect"].sum()),
                                                       random_state=cfg["random_seed"])
        neg = comments[~comments["rule_defect"]].sample(n=min(args.sample // 2, (~comments["rule_defect"]).sum()),
                                                        random_state=cfg["random_seed"])
        s = pd.concat([pos, neg]).sample(frac=1, random_state=cfg["random_seed"])
        s.assign(manual_defect="")[["repo", "number", "kind", "where", "body", "rule_defect",
                                    "manual_defect"]].to_csv(coding, index=False)
        print(f"-> {coding} (fill manual_defect with 1/0)")
    if coding.exists():
        m = pd.read_csv(coding)
        m = m[m["manual_defect"].astype(str).isin(["0", "1", "0.0", "1.0"])]
        if len(m):
            y, r = m["manual_defect"].astype(float).astype(int), m["rule_defect"].astype(bool).astype(int)
            # the sample is stratified 50/50 on the rule; re-weight to the population rule rate
            rate = comments["rule_defect"].mean()
            w = np.where(r == 1, rate / r.mean(), (1 - rate) / (1 - r.mean()))
            tp, fp = (w * ((r == 1) & (y == 1))).sum(), (w * ((r == 1) & (y == 0))).sum()
            fn = (w * ((r == 0) & (y == 1))).sum()
            prec, rec = tp / (tp + fp), tp / (tp + fn)
            key["comment_rule"] = {"n": len(m), "precision": float(prec), "recall": float(rec),
                                   "f1": float(2 * prec * rec / (prec + rec)), "kappa": cohen_kappa(r, y)}
            lines += ["## Validation of the defect-comment rule", "",
                      f"n = {len(m)}, precision = {prec:.2f}, recall = {rec:.2f} (population-weighted), "
                      f"kappa = {key['comment_rule']['kappa']:.2f}", ""]

    figure(esc, inten)
    (RESULTS / "rq3_key.json").write_text(json.dumps(key, indent=2, default=str), encoding="utf-8")
    (RESULTS / "rq3_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def figure(esc, inten):
    from plotstyle import AGENT, HUMAN, INK, plt, save
    metrics = ["Merged without any review", "PRs with a review-caught defect", "PRs with an escaped bug",
               "PRs with a post-release bug"]
    sub = inten.set_index("metric").loc[metrics]
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    y = np.arange(len(metrics))[::-1]
    ax.barh(y + 0.2, sub["agent_mean"] * 100, height=0.38, color=AGENT, label="Agent PRs")
    ax.barh(y - 0.2, sub["human_mean"] * 100, height=0.38, color=HUMAN, label="Human PRs")
    for yy, a, h in zip(y, sub["agent_mean"], sub["human_mean"]):
        ax.text(a * 100 + 0.8, yy + 0.2, f"{a:.0%}", va="center", fontsize=8, color=INK)
        ax.text(h * 100 + 0.8, yy - 0.2, f"{h:.0%}", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, metrics)
    ax.set_xlabel("Share of PRs (%)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")
    save(fig, "rq3_detection")


if __name__ == "__main__":
    main()
