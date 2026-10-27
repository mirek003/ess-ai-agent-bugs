"""Step 12: dataset overview, SZZ validation result and the pipeline figure for the paper.

Input:  data/processed/*.csv, funnel.json, data/coding/szz_validation_sample.csv
Output: results/dataset_key.json, results/szz_validation_key.json,
        results/figures/pipeline.png
"""
import json

import pandas as pd

from common import DATA, PROCESSED, RESULTS, selection


def dataset_key(cfg):
    prs = pd.read_csv(PROCESSED / "prs.csv")
    sel = pd.read_csv(PROCESSED / "repos_selected.csv")
    fixes = pd.read_csv(PROCESSED / "fix_commits.csv")
    links = pd.read_csv(PROCESSED / "szz_links.csv")
    rq1_links = pd.read_csv(PROCESSED / "rq1_links.csv")
    selected = set(sel.loc[sel["selected"], "repo"])
    win = prs[prs["in_window"] & prs["repo"].isin(selected)]
    fixes = fixes[fixes["repo"].isin(selected)]
    lang = sel[sel["selected"]]["language"].value_counts().to_dict()
    return {
        "window_start": str(cfg["window_start"]), "window_end": str(cfg["window_end"]),
        "cutoff_date": str(cfg["cutoff_date"]), "followup_days": cfg["followup_days"],
        "repos_collected": int(len(sel)), "repos_selected": int(len(selected)),
        "languages": lang,
        "prs_by_group": win["group"].value_counts().to_dict(),
        "agent_prs_by_agent": win[win["group"] == "agent"]["agent"].value_counts().to_dict(),
        "agent_signals": win[win["group"] == "agent"]["signal"].value_counts().to_dict(),
        "excluded_share_of_human": float((win["group"] == "excluded").sum()
                                         / win["group"].isin(["human", "excluded"]).sum()),
        "fix_commits": int(len(fixes)),
        "fix_by_source": fixes["fix_source"].value_counts().to_dict(),
        "fix_by_status": fixes["status"].value_counts().to_dict(),
        "szz_line_links": int(len(links[links["repo"].isin(selected)])),
        "valid_links": int(len(rq1_links)),
        "valid_pairs": int(len(rq1_links.drop_duplicates(["repo", "fix_sha", "number"]))),
        "stars_median": float(sel[sel["selected"]]["stars"].median()),
    }


def szz_validation():
    path = DATA / "coding" / "szz_validation_sample.csv"
    if not path.exists():
        return {}
    s = pd.read_csv(path).fillna({"verdict": ""})
    s = s[s["verdict"].isin(["TP", "FP", "unclear"])]
    out = {"n": int(len(s))}
    for g, d in s.groupby("group"):
        decided = d[d["verdict"] != "unclear"]
        out[g] = {"n": int(len(d)), "tp": int((d["verdict"] == "TP").sum()), "fp": int((d["verdict"] == "FP").sum()),
                  "unclear": int((d["verdict"] == "unclear").sum()),
                  "precision": float((decided["verdict"] == "TP").mean()) if len(decided) else None}
    if {"agent", "human"} <= set(s["group"]):
        from scipy.stats import fisher_exact
        a, h = out["agent"], out["human"]
        out["p_difference"] = float(fisher_exact([[a["tp"], a["fp"]], [h["tp"], h["fp"]]])[1])
    return out


def pipeline_figure():
    from matplotlib.patches import FancyBboxPatch

    from plotstyle import AGENT, INK, MUTED, plt, save
    steps = [("AIDev v4\nagent PRs", "47k PRs,\n4,033 repos"),
             ("Repository\nfilters", "funnel to\n287 repos"),
             ("Seeded sample\n+ PR mining", "GitHub\nGraphQL API"),
             ("PR\nclassification", "agent / human /\nbot / AI-mention"),
             ("Bug fixes +\nB-SZZ", "git blame on\nfixed lines"),
             ("RQ1", "bug-inducing PRs\n(180-day window)"),
             ("RQ2", "bug type + severity"),
             ("RQ3", "review comments,\nreleases")]
    fig, ax = plt.subplots(figsize=(6.4, 1.9))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 2)
    ax.axis("off")
    for i, (head, sub) in enumerate(steps[:5]):
        x = i * 1.6
        ax.add_patch(FancyBboxPatch((x + 0.06, 1.0), 1.36, 0.85, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc="#eaf1fb", ec=AGENT, lw=1))
        ax.text(x + 0.74, 1.6, head, ha="center", va="center", fontsize=6.5, color=INK, weight="bold")
        ax.text(x + 0.74, 1.2, sub, ha="center", va="center", fontsize=5.5, color=MUTED)
        if i < 4:
            ax.annotate("", (x + 1.62, 1.42), (x + 1.44, 1.42), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.8))
    for j, (head, sub) in enumerate(steps[5:]):
        x = 2.2 + j * 1.9
        ax.add_patch(FancyBboxPatch((x, 0.05), 1.6, 0.7, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=AGENT, ec=AGENT, lw=1))
        ax.text(x + 0.8, 0.52, head, ha="center", va="center", fontsize=7.5, color="white", weight="bold")
        ax.text(x + 0.8, 0.25, sub, ha="center", va="center", fontsize=5.8, color="white")
        ax.plot([x + 0.8, x + 0.8], [0.88, 0.78], color=MUTED, lw=0.8)
        ax.annotate("", (x + 0.8, 0.77), (x + 0.8, 0.86), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.8))
    # bus line from the SZZ step down to the three research questions
    ax.plot([7.14, 7.14], [0.98, 0.88], color=MUTED, lw=0.8)
    ax.plot([3.0, 7.14], [0.88, 0.88], color=MUTED, lw=0.8)
    save(fig, "pipeline")


def main():
    cfg = selection()
    key = dataset_key(cfg)
    (RESULTS / "dataset_key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    v = szz_validation()
    (RESULTS / "szz_validation_key.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
    pipeline_figure()
    print(json.dumps(key, indent=2))
    print(json.dumps(v, indent=2))


if __name__ == "__main__":
    main()
