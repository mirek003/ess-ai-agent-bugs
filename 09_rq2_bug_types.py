"""Step 9: RQ2 - type and severity of bugs introduced by agent vs. human PRs.

Unit of analysis: a bug = one (fix commit, inducing PR) pair from the valid
RQ1 links. The group of the bug is the group of the PR that introduced it.

For every bug the text of the fix is gathered (full commit message, fix PR
title/body/labels, title and labels of the issues closed by the fix PR) and
classified with the rules in config/bug_taxonomy.yaml:
  - type     - first matching category in the taxonomy order, else "functional/logic"
  - severity - S1..S4 from priority/severity labels when present, otherwise
               from keywords, otherwise S2 (wrong behaviour, the default)

A stratified random sample is written for manual coding (data/coding/); when
the manual labels are filled in, the agreement between the rules and the manual
coding (Cohen's kappa) is reported and the sample is analysed as well.

Tests: chi-square on the type distribution (+ Cramer's V, per-type Fisher with
Holm correction); Mann-Whitney U + Cliff's delta on the ordinal severity.

Input:  data/processed/rq1_links.csv, prs.csv, data/raw/prs/*.jsonl, data/repos/*
Output: data/processed/rq2_bugs.csv, data/coding/rq2_coding_sample.csv,
        results/rq2_*.csv, results/rq2_summary.md, results/rq2_key.json, figures
"""
import argparse
import json
import re

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

from common import DATA, PROCESSED, RAW, REPOS, RESULTS, git, graphql, load_yaml, repo_slug, selection
from stats_utils import cliffs_delta, cohen_kappa

SEVERITIES = ["S1", "S2", "S3", "S4"]


class BugClassifier:
    """Rule-based bug type and severity classifier (rules in config/bug_taxonomy.yaml)."""

    def __init__(self, cfg=None):
        cfg = cfg or load_yaml("bug_taxonomy.yaml")
        self.types = [(t["name"], re.compile(t["pattern"])) for t in cfg["types"]]
        self.default_type = cfg["default_type"]
        self.ui_ext = tuple(cfg["ui_extensions"])
        self.config_files = re.compile(cfg["config_file_pattern"])
        self.sev_labels = [(s, re.compile(p)) for s, p in cfg["severity_labels"].items()]
        self.sev_keywords = [(s, re.compile(p)) for s, p in cfg["severity_keywords"].items()]
        self.default_severity = cfg["default_severity"]

    def bug_type(self, text, files=()):
        for name, pattern in self.types:
            if pattern.search(text):
                return name
        files = [f for f in files if f]
        if files and all(self.config_files.search(f) for f in files):
            return "configuration/build"
        if files and all(f.lower().endswith(self.ui_ext) for f in files):
            return "UI/UX"
        return self.default_type

    def severity(self, text, labels=()):
        for sev, pattern in self.sev_labels:
            if any(pattern.search(lbl) for lbl in labels):
                return sev, "label"
        for sev, pattern in self.sev_keywords:
            if pattern.search(text):
                return sev, "keyword"
        return self.default_severity, "default"


# --------------------------------------------------------------------------- data gathering

def load_fix_prs(needed):
    """(repo, number) -> raw PR node, only for the PRs in `needed`."""
    out = {}
    for path in sorted((RAW / "prs").glob("*.jsonl")):
        repo = path.stem.replace("__", "/", 1)
        numbers = needed.get(repo)
        if not numbers:
            continue
        with open(path, encoding="utf-8") as f:
            for line in f:
                pr = json.loads(line)
                if pr["number"] in numbers:
                    out[(repo, pr["number"])] = pr
    return out


def fetch_issues(keys):
    """Titles and labels of issues closed by the fix PRs (cached in data/raw/issues.jsonl)."""
    cache_path = RAW / "issues.jsonl"
    cache = {}
    if cache_path.exists():
        for line in filter(None, cache_path.read_text(encoding="utf-8").split("\n")):
            d = json.loads(line)
            cache[(d["repo"], d["number"])] = d
    todo = sorted(k for k in keys if k not in cache)
    with open(cache_path, "a", encoding="utf-8") as f:
        for i in range(0, len(todo), 40):
            batch = todo[i:i + 40]
            parts = []
            for j, (repo, number) in enumerate(batch):
                owner, name = repo.split("/", 1)
                parts.append(f"r{j}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) "
                             f"{{ issueOrPullRequest(number: {number}) {{ ... on Issue {{ title "
                             "labels(first: 20) { nodes { name } } } } }")
            try:
                data = graphql("query {" + " ".join(parts) + "}", {})
            except RuntimeError as exc:
                print(f"  issue batch failed: {exc}")
                continue
            for j, (repo, number) in enumerate(batch):
                node = ((data.get(f"r{j}") or {}).get("issueOrPullRequest")) or {}
                d = {"repo": repo, "number": number, "title": node.get("title", ""),
                     "labels": [n["name"] for n in (node.get("labels") or {}).get("nodes", [])]}
                cache[(repo, number)] = d
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
    return cache


def fix_details(repo, sha):
    repo_dir = REPOS / repo_slug(repo)
    message = git(repo_dir, "log", "-1", "--format=%B", sha, check=False).strip()
    files = git(repo_dir, "show", "--format=", "--name-only", "-m", "--first-parent", sha, check=False).split()
    return message, files


def build_bugs(links, prs):
    pairs = links.drop_duplicates(["repo", "fix_sha", "number"])[
        ["repo", "fix_sha", "fix_date", "fix_source", "fix_pr", "number", "group", "agent", "days_to_fix"]]
    pairs = pairs.rename(columns={"number": "inducing_pr"})
    needed = {}
    for repo, fpr in zip(pairs["repo"], pairs["fix_pr"]):
        if pd.notna(fpr):
            needed.setdefault(repo, set()).add(int(fpr))
    raw = load_fix_prs(needed)
    issue_keys = {(repo, n["number"]) for (repo, _), pr in raw.items()
                  for n in pr["closingIssuesReferences"]["nodes"]}
    issues = fetch_issues(issue_keys)

    details = {}
    for repo, sha in pairs[["repo", "fix_sha"]].drop_duplicates().itertuples(index=False):
        details[(repo, sha)] = fix_details(repo, sha)

    rows = []
    for r in pairs.itertuples(index=False):
        message, files = details[(r.repo, r.fix_sha)]
        pr = raw.get((r.repo, int(r.fix_pr))) if pd.notna(r.fix_pr) else None
        pr_title = pr["title"] if pr else ""
        pr_body = (pr.get("body") or "")[:1500] if pr else ""
        labels = [n["name"] for n in pr["labels"]["nodes"]] if pr else []
        issue_titles = []
        if pr:
            for n in pr["closingIssuesReferences"]["nodes"]:
                iss = issues.get((r.repo, n["number"]), {})
                issue_titles.append(iss.get("title", ""))
                labels += iss.get("labels", [])
        rows.append({**r._asdict(), "message": message[:2000], "fix_pr_title": pr_title,
                     "fix_pr_body": pr_body, "issue_titles": " | ".join(t for t in issue_titles if t),
                     "labels": "|".join(dict.fromkeys(labels)), "files": "|".join(files[:30]),
                     "n_files": len(files)})
    return pd.DataFrame(rows)


def classify(bugs, clf):
    texts = (bugs["message"].fillna("") + "\n" + bugs["fix_pr_title"].fillna("") + "\n"
             + bugs["issue_titles"].fillna("") + "\n" + bugs["fix_pr_body"].fillna("").str[:600])
    bugs = bugs.copy()
    bugs["bug_type"] = [clf.bug_type(t, f.split("|") if isinstance(f, str) else [])
                        for t, f in zip(texts, bugs["files"])]
    sev = [clf.severity(t, l.split("|") if isinstance(l, str) else [])
           for t, l in zip(texts, bugs["labels"])]
    bugs["severity"] = [s for s, _ in sev]
    bugs["severity_source"] = [src for _, src in sev]
    return bugs


# --------------------------------------------------------------------------- analysis

def compare(bugs, type_col, sev_col):
    """Chi-square / Cramer's V on types, per-type Fisher (Holm), Mann-Whitney on severity."""
    ct = pd.crosstab(bugs[type_col], bugs["group"]).reindex(columns=["agent", "human"], fill_value=0)
    chi2, p_chi, dof, _ = stats.chi2_contingency(ct.values)
    v = float(np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1))))
    per_type = []
    na, nh = ct["agent"].sum(), ct["human"].sum()
    for t, row in ct.iterrows():
        odds, p = stats.fisher_exact([[row["agent"], na - row["agent"]], [row["human"], nh - row["human"]]])
        per_type.append({"type": t, "agent": int(row["agent"]), "human": int(row["human"]),
                         "agent_share": row["agent"] / na if na else np.nan,
                         "human_share": row["human"] / nh if nh else np.nan,
                         "odds_ratio": odds, "p_value": p})
    per_type = pd.DataFrame(per_type)
    per_type["p_holm"] = multipletests(per_type["p_value"], method="holm")[1]
    sev_num = bugs[sev_col].map({s: i + 1 for i, s in enumerate(SEVERITIES)})
    a, h = sev_num[bugs["group"] == "agent"], sev_num[bugs["group"] == "human"]
    u, p_u = stats.mannwhitneyu(a, h, alternative="two-sided")
    delta = cliffs_delta(a, h)
    sev_ct = pd.crosstab(bugs[sev_col], bugs["group"], normalize="columns").reindex(SEVERITIES, fill_value=0)
    return {"chi2": float(chi2), "dof": int(dof), "p_chi2": float(p_chi), "cramers_v": v,
            "mw_u": float(u), "p_severity": float(p_u), "cliffs_delta": float(delta),
            "n_agent": int(na), "n_human": int(nh),
            "s1_s2_agent": float(a.le(2).mean()), "s1_s2_human": float(h.le(2).mean())}, per_type, sev_ct


def figures(per_type, sev_ct, suffix=""):
    from plotstyle import AGENT, HUMAN, INK, plt, save
    pt = per_type.sort_values("human_share")
    fig, ax = plt.subplots(figsize=(6.2, 0.3 * len(pt) + 1.0))
    y = np.arange(len(pt))
    ax.barh(y + 0.2, pt["agent_share"] * 100, height=0.38, color=AGENT, label="Agent PRs")
    ax.barh(y - 0.2, pt["human_share"] * 100, height=0.38, color=HUMAN, label="Human PRs")
    ax.set_yticks(y, pt["type"])
    ax.set_xlabel("Share of bugs in the group (%)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")
    save(fig, f"rq2_types{suffix}")

    fig, ax = plt.subplots(figsize=(6.2, 1.6))
    labels = {"S1": "S1 critical", "S2": "S2 major", "S3": "S3 minor", "S4": "S4 trivial"}
    shades = ["#0d366b", "#2a78d6", "#86b6ef", "#d4e5fa"]
    for i, grp in enumerate(["agent", "human"]):
        left = 0
        for s, c in zip(SEVERITIES, shades):
            w = sev_ct.loc[s, grp] * 100 if grp in sev_ct else 0
            ax.barh(i, w, left=left, color=c, edgecolor="white", linewidth=2, height=0.6,
                    label=labels[s] if i == 0 else None)
            if w >= 6:
                ax.text(left + w / 2, i, f"{w:.0f}%", ha="center", va="center", fontsize=8,
                        color="white" if s in ("S1", "S2") else INK)
            left += w
    ax.set_yticks([0, 1], ["Agent PRs", "Human PRs"])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of bugs (%)")
    ax.grid(False)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.45), fontsize=8)
    save(fig, f"rq2_severity{suffix}")


def main():
    cfg = selection()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--per-group", type=int, default=60, help="manual coding sample size per group")
    parser.add_argument("--reuse", action="store_true", help="reuse data/processed/rq2_bugs.csv text")
    args = parser.parse_args()

    clf = BugClassifier()
    if args.reuse and (PROCESSED / "rq2_bugs.csv").exists():
        bugs = pd.read_csv(PROCESSED / "rq2_bugs.csv")
    else:
        links = pd.read_csv(PROCESSED / "rq1_links.csv")
        bugs = build_bugs(links[links["group"].isin(["agent", "human"])], pd.read_csv(PROCESSED / "prs.csv"))
    bugs = classify(bugs, clf)
    bugs.to_csv(PROCESSED / "rq2_bugs.csv", index=False)

    key, per_type, sev_ct = compare(bugs, "bug_type", "severity")
    key["severity_sources"] = bugs["severity_source"].value_counts().to_dict()
    per_type.to_csv(RESULTS / "rq2_types.csv", index=False)
    sev_ct.to_csv(RESULTS / "rq2_severity.csv")
    figures(per_type, sev_ct)
    lines = ["# RQ2 results", "",
             f"Bugs (fix commit x inducing PR pairs): agent {key['n_agent']}, human {key['n_human']}", "",
             "## Bug types (rule-based, all bugs)", "", per_type.to_markdown(index=False, floatfmt=".3f"), "",
             f"chi2 = {key['chi2']:.2f}, dof = {key['dof']}, p = {key['p_chi2']:.4g}, Cramer's V = {key['cramers_v']:.3f}", "",
             "## Severity (share per group)", "", sev_ct.to_markdown(floatfmt=".3f"), "",
             f"Mann-Whitney U = {key['mw_u']:.0f}, p = {key['p_severity']:.4g}, Cliff's delta = {key['cliffs_delta']:.3f} "
             "(S1 = 1 ... S4 = 4; negative delta = agent bugs more severe)",
             f"Severity source: {key['severity_sources']}", ""]

    # ---------------------------------------------------------------- manual coding sample
    coding = DATA / "coding" / "rq2_coding_sample.csv"
    if not coding.exists():
        pairs = bugs.drop_duplicates(["repo", "fix_sha"])
        sample = (pairs.groupby("group", group_keys=False)
                  .apply(lambda g: g.sample(n=min(args.per_group, len(g)), random_state=cfg["random_seed"])))
        sample = sample.assign(
            fix_url="https://github.com/" + sample["repo"] + "/commit/" + sample["fix_sha"],
            inducing_pr_url="https://github.com/" + sample["repo"] + "/pull/" + sample["inducing_pr"].astype(str),
            manual_type="", manual_severity="", note="")
        sample = sample.sample(frac=1, random_state=cfg["random_seed"])  # blind: shuffle groups
        sample[["repo", "fix_sha", "inducing_pr", "group", "agent", "fix_url", "inducing_pr_url", "message",
                "fix_pr_title", "issue_titles", "labels", "files", "bug_type", "severity",
                "manual_type", "manual_severity", "note"]].to_csv(coding, index=False)
        print(f"-> {coding} (fill manual_type / manual_severity)")
    manual = pd.read_csv(coding).fillna({"manual_type": "", "manual_severity": ""})
    done = manual[(manual["manual_type"] != "") & (manual["manual_severity"] != "")]
    if len(done):
        k_type = cohen_kappa(done["bug_type"], done["manual_type"])
        k_sev = cohen_kappa(done["severity"], done["manual_severity"], weights=SEVERITIES)
        key["manual"] = {"n": len(done), "kappa_type": k_type, "kappa_severity_weighted": k_sev,
                         "agree_type": float((done["bug_type"] == done["manual_type"]).mean()),
                         "agree_severity": float((done["severity"] == done["manual_severity"]).mean())}
        mk, m_types, m_sev = compare(done, "manual_type", "manual_severity")
        key["manual"].update({f"sample_{k}": v for k, v in mk.items()})
        m_types.to_csv(RESULTS / "rq2_types_manual.csv", index=False)
        m_sev.to_csv(RESULTS / "rq2_severity_manual.csv")
        figures(m_types, m_sev, "_manual")
        lines += ["## Manual coding sample", "",
                  f"n = {len(done)}; agreement rules vs. manual: type {key['manual']['agree_type']:.0%} "
                  f"(kappa {k_type:.2f}), severity {key['manual']['agree_severity']:.0%} (weighted kappa {k_sev:.2f})", "",
                  m_types.to_markdown(index=False, floatfmt=".3f"), "",
                  f"chi2 p = {mk['p_chi2']:.4g}, Cramer's V = {mk['cramers_v']:.3f}; severity Mann-Whitney "
                  f"p = {mk['p_severity']:.4g}, Cliff's delta = {mk['cliffs_delta']:.3f}", "",
                  m_sev.to_markdown(floatfmt=".3f"), ""]

    (RESULTS / "rq2_key.json").write_text(json.dumps(key, indent=2, default=str), encoding="utf-8")
    (RESULTS / "rq2_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
