"""Step 7: RQ1 analysis - are agent PRs more often bug-inducing than human PRs?

PR level (main, within-repository design):
  - descriptive statistics per group and per agent
  - Fisher's exact test on the 2x2 table (agent/human x inducing/not)
  - logistic GEE clustered by repository with size and author-experience
    controls; odds ratios with 95% CI, Holm correction for the per-agent terms
  - fixes per KLOC: Mann-Whitney U + Cliff's delta
  - robustness: label-based fixes only, "pure" agent PRs only (no human
    commits), Cochran-Mantel-Haenszel over repository x size strata,
    leave-one-repository-out
Repository level (original formulation of RQ1):
  - Spearman correlation between the share of agent PRs and bug-fix density
  - repositories above vs. below the median agent share (Mann-Whitney U)

Input:  data/processed/rq1_prs.csv, pr_commits.csv, fix_commits.csv, prs.csv
Output: results/rq1_*.csv, results/rq1_summary.md, results/rq1_key.json,
        results/figures/rq1_*.png
"""
import json

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.contingency_tables import StratifiedTable
from statsmodels.stats.multitest import multipletests

from common import PROCESSED, RESULTS, Classifier, norm_login, selection
from stats_utils import cliffs_delta

CONTROLS = "np.log1p(additions) + np.log1p(changed_files) + np.log1p(author_prior_prs)"


def fit_gee(formula, df):
    model = smf.gee(formula, groups="repo", data=df,
                    family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable())
    res = model.fit()
    ci = res.conf_int()
    return pd.DataFrame({
        "term": res.params.index,
        "odds_ratio": np.exp(res.params.values),
        "ci_low": np.exp(ci[0].values),
        "ci_high": np.exp(ci[1].values),
        "p_value": res.pvalues.values,
    })


def agent_or(df, outcome="bug_inducing"):
    """Odds ratio of is_agent from the GEE model (one row) or None if it cannot be fitted."""
    if df["is_agent"].nunique() < 2 or df[outcome].nunique() < 2:
        return None
    try:
        res = fit_gee(f"{outcome} ~ is_agent + {CONTROLS}", df)
    except Exception:  # singular design in small subsets
        res = None
    if res is not None:
        row = res[res["term"] == "is_agent"].iloc[0]
        if np.isfinite(row["odds_ratio"]) and np.isfinite(row["ci_high"]):
            return row
    # GEE did not converge (e.g. small subgroup): fall back to the stratified CMH estimate
    return pd.Series(cmh(df, outcome))


def pure_agent_prs(df, commits):
    """Agent PRs authored by an agent account in which no commit has a human author login."""
    agent_logins = Classifier().agent_logins
    c = commits.assign(login=commits["author_login"].fillna("").map(norm_login))
    human = c[(c["login"] != "") & ~c["login"].isin(agent_logins)]
    has_human = set(zip(human["repo"], human["number"]))
    keys = list(zip(df["repo"], df["number"]))
    return (df["signal"] == "author") & np.array([k not in has_human for k in keys])


def cmh(df, outcome="bug_inducing"):
    """Cochran-Mantel-Haenszel pooled OR over repository x size-quartile strata."""
    d = df.copy()
    d["size_bin"] = d.groupby("repo")["additions"].transform(
        lambda s: pd.qcut(s.rank(method="first"), q=min(4, len(s)), labels=False))
    tables = []
    for _, g in d.groupby(["repo", "size_bin"]):
        t = pd.crosstab(g["is_agent"], g[outcome]).reindex(index=[1, 0], columns=[1, 0], fill_value=0).values
        if (t.sum(axis=1) > 0).all():
            tables.append(t)
    st = StratifiedTable(tables)
    lo, hi = st.oddsratio_pooled_confint()
    return {"odds_ratio": st.oddsratio_pooled, "ci_low": lo, "ci_high": hi,
            "p_value": st.test_null_odds().pvalue, "strata": len(tables)}


def repo_level(df, cfg):
    """Per-repository agent share vs. bug-fix density (all in-window PRs)."""
    prs = pd.read_csv(PROCESSED / "prs.csv")
    prs = prs[prs["in_window"] & prs["repo"].isin(df["repo"].unique())]
    fixes = pd.read_csv(PROCESSED / "fix_commits.csv")
    fixes["date"] = pd.to_datetime(fixes["date"], utc=True).dt.date
    fixes = fixes[(fixes["date"] >= cfg["window_start"]) & (fixes["date"] <= cfg["window_end"])]

    rows = []
    for repo, g in prs.groupby("repo"):
        ah = g[g["group"].isin(["agent", "human"])]
        d = df[df["repo"] == repo]
        rows.append({
            "repo": repo,
            "prs": len(ah),
            "agent_share": (ah["group"] == "agent").mean(),
            "kloc_added": g["additions"].sum() / 1000,
            "fix_commits": int((fixes["repo"] == repo).sum()),
            "bug_inducing_rate": d["bug_inducing"].mean(),
            "agent_rate": d.loc[d["is_agent"] == 1, "bug_inducing"].mean(),
            "human_rate": d.loc[d["is_agent"] == 0, "bug_inducing"].mean(),
            "agent_prs": int(d["is_agent"].sum()),
            "human_prs": int((d["is_agent"] == 0).sum()),
        })
    r = pd.DataFrame(rows)
    r["fixes_per_kloc"] = r["fix_commits"] / r["kloc_added"].where(r["kloc_added"] > 0)
    return r


def forest_plot(rows, path_name):
    from plotstyle import AGENT, INK, MUTED, plt, save
    rows = [r for r in rows if np.isfinite(r["ci_low"]) and np.isfinite(r["ci_high"])][::-1]
    fig, ax = plt.subplots(figsize=(6.2, 0.32 * len(rows) + 0.9))
    y = np.arange(len(rows))
    for i, r in enumerate(rows):
        ax.plot([r["ci_low"], r["ci_high"]], [i, i], color=AGENT, lw=2, solid_capstyle="round")
        ax.plot(r["odds_ratio"], i, "o", color=AGENT, ms=6, mec="white", mew=1.5)
        ax.text(1.02, i, f"{r['odds_ratio']:.2f} [{r['ci_low']:.2f}, {r['ci_high']:.2f}]",
                transform=ax.get_yaxis_transform(), va="center", fontsize=8, color=INK)
    ax.axvline(1, color=MUTED, lw=1, ls="--")
    ax.set_xscale("log")
    ticks = [t for t in (0.125, 0.25, 0.5, 1, 2, 4, 8)
             if min(r["ci_low"] for r in rows) / 1.5 <= t <= max(r["ci_high"] for r in rows) * 1.5]
    ax.set_xticks(ticks, [f"{t:g}" for t in ticks])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_yticks(y, [r["label"] for r in rows])
    ax.set_xlabel("Odds ratio (agent vs. human), log scale; 95% CI")
    ax.grid(axis="y", visible=False)
    return save(fig, path_name)


def repo_scatter(r, rho, p):
    from plotstyle import AGENT, MUTED, plt, save
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    ax.scatter(r["agent_share"] * 100, r["fixes_per_kloc"], s=np.clip(r["prs"] / 8, 12, 160),
               color=AGENT, alpha=0.75, edgecolor="white", linewidth=1)
    ax.set_xlabel("Share of agent-authored PRs in the repository (%)")
    ax.set_ylabel("Bug-fix commits per KLOC added")
    ax.set_yscale("symlog", linthresh=1)
    ax.text(0.98, 0.95, f"Spearman ρ = {rho:.2f}, p = {p:.2f}\nn = {len(r)} repositories",
            transform=ax.transAxes, ha="right", va="top", fontsize=8, color=MUTED)
    return save(fig, "rq1_repo_level")


def main():
    cfg = selection()
    df = pd.read_csv(PROCESSED / "rq1_prs.csv")
    df["agent_group"] = np.where(df["is_agent"] == 1, df["agent"], "human")
    df["bug_inducing_label"] = (df["bug_inducing"].astype(bool) & df["fixed_by_label"]).astype(int)
    key = {"prs": len(df), "repos": int(df["repo"].nunique()),
           "agent_prs": int(df["is_agent"].sum()), "human_prs": int((df["is_agent"] == 0).sum())}
    lines = ["# RQ1 results", "", f"PRs: {len(df)} in {df['repo'].nunique()} repositories", ""]

    # ---------------------------------------------------------------- descriptive
    def describe(by):
        return df.groupby(by).agg(
            prs=("number", "size"),
            repos=("repo", "nunique"),
            bug_inducing=("bug_inducing", "sum"),
            bug_inducing_rate=("bug_inducing", "mean"),
            median_additions=("additions", "median"),
            mean_fixes_per_kloc=("fixes_per_kloc", "mean"),
            median_days_to_first_fix=("days_to_first_fix", "median"),
        ).reset_index()
    desc = pd.concat([describe("agent_group"),
                      describe("group").rename(columns={"group": "agent_group"})
                      .replace({"agent_group": {"agent": "ALL AGENTS", "human": "human (total)"}})
                      .query("agent_group == 'ALL AGENTS'")])
    desc.to_csv(RESULTS / "rq1_descriptive.csv", index=False)
    lines += ["## Descriptive", "", desc.to_markdown(index=False, floatfmt=".3f"), ""]
    key["rate_agent"] = float(df.loc[df["is_agent"] == 1, "bug_inducing"].mean())
    key["rate_human"] = float(df.loc[df["is_agent"] == 0, "bug_inducing"].mean())
    key["median_days_agent"] = float(df.loc[df["is_agent"] == 1, "days_to_first_fix"].median())
    key["median_days_human"] = float(df.loc[df["is_agent"] == 0, "days_to_first_fix"].median())

    table = pd.crosstab(df["is_agent"], df["bug_inducing"]).reindex(index=[1, 0], columns=[1, 0], fill_value=0)
    odds, p = stats.fisher_exact(table.values)
    key["fisher_or"], key["fisher_p"] = float(odds), float(p)
    lines += ["## Fisher's exact test (agent vs. human)", "", f"odds ratio = {odds:.3f}, p = {p:.4g}", ""]

    # ---------------------------------------------------------------- GEE
    overall = fit_gee(f"bug_inducing ~ is_agent + {CONTROLS}", df).assign(model="overall")
    small = df.groupby("agent_group").size()
    keep_agents = [a for a in small.index if a == "human" or small[a] >= 20]
    pa_df = df[df["agent_group"].isin(keep_agents)]
    per_agent = fit_gee(f"bug_inducing ~ C(agent_group, Treatment('human')) + {CONTROLS}", pa_df).assign(model="per_agent")
    agent_terms = per_agent["term"].str.startswith("C(agent_group")
    per_agent["p_holm"] = np.nan
    per_agent.loc[agent_terms, "p_holm"] = multipletests(per_agent.loc[agent_terms, "p_value"], method="holm")[1]
    models = pd.concat([overall, per_agent])
    models.to_csv(RESULTS / "rq1_models.csv", index=False)
    lines += ["## Logistic GEE (clustered by repository)", "",
              f"Per-agent model includes agents with >= 20 PRs ({', '.join(a for a in keep_agents if a != 'human')}); "
              "p_holm = Holm-adjusted over the agent terms.", "",
              models.to_markdown(index=False, floatfmt=".3f"), ""]
    o = overall[overall["term"] == "is_agent"].iloc[0]
    key["gee"] = {k: float(o[k]) for k in ("odds_ratio", "ci_low", "ci_high", "p_value")}
    key["gee_per_agent"] = {
        r["term"].split("T.")[-1].rstrip("]"): {k: float(r[k]) for k in ("odds_ratio", "ci_low", "ci_high", "p_value", "p_holm")}
        for _, r in per_agent[agent_terms].iterrows()}

    # ---------------------------------------------------------------- density
    a = df.loc[df["is_agent"] == 1, "fixes_per_kloc"]
    h = df.loc[df["is_agent"] == 0, "fixes_per_kloc"]
    u, p_u = stats.mannwhitneyu(a, h, alternative="two-sided")
    key["kloc"] = {"mean_agent": float(a.mean()), "mean_human": float(h.mean()),
                   "u": float(u), "p": float(p_u), "cliffs_delta": cliffs_delta(a, h)}
    lines += ["## Fixes per KLOC added", "",
              f"mean agent = {a.mean():.3f}, mean human = {h.mean():.3f}; "
              f"Mann-Whitney U = {u:.0f}, p = {p_u:.4g}, Cliff's delta = {cliffs_delta(a, h):.3f}", ""]

    # ---------------------------------------------------------------- robustness
    commits = pd.read_csv(PROCESSED / "pr_commits.csv")
    robust = []

    def add(label, row, n_agent):
        if row is not None:
            robust.append({"analysis": label, "agent_prs": int(n_agent),
                           **{k: float(row[k]) for k in ("odds_ratio", "ci_low", "ci_high", "p_value")}})

    add("Main model (GEE, all fixes)", o, df["is_agent"].sum())
    add("Only label-based bug fixes", agent_or(df, "bug_inducing_label"), df["is_agent"].sum())
    pure = pure_agent_prs(df, commits)
    pure_df = df[(df["is_agent"] == 0) | pure]
    add("Only pure agent PRs (no human commits)", agent_or(pure_df), pure.sum())
    no_cc = df[df["agent_group"] != "claude_code"]
    add("Without Claude Code PRs", agent_or(no_cc), no_cc["is_agent"].sum())
    c = cmh(df)
    add(f"CMH, repo x size-quartile strata (n={c['strata']})", c, df["is_agent"].sum())
    loo = []
    for repo in df["repo"].unique():
        r = agent_or(df[df["repo"] != repo])
        if r is not None:
            loo.append((repo, float(r["odds_ratio"]), float(r["p_value"])))
    loo_df = pd.DataFrame(loo, columns=["left_out", "odds_ratio", "p_value"])
    robust_df = pd.DataFrame(robust)
    robust_df.to_csv(RESULTS / "rq1_robustness.csv", index=False)
    loo_df.to_csv(RESULTS / "rq1_leave_one_out.csv", index=False)
    key["robustness"] = robust
    key["loo"] = {"min_or": float(loo_df["odds_ratio"].min()), "max_or": float(loo_df["odds_ratio"].max()),
                  "share_p_lt_05": float((loo_df["p_value"] < 0.05).mean()),
                  "min_repo": loo_df.loc[loo_df["odds_ratio"].idxmin(), "left_out"],
                  "max_repo": loo_df.loc[loo_df["odds_ratio"].idxmax(), "left_out"]}
    key["pure_agent_prs"] = int(pure.sum())
    lines += ["## Robustness", "", robust_df.to_markdown(index=False, floatfmt=".3f"), "",
              f"Leave-one-repository-out OR range: {key['loo']['min_or']:.3f} - {key['loo']['max_or']:.3f} "
              f"(p < .05 in {key['loo']['share_p_lt_05']:.0%} of fits)", ""]

    # ---------------------------------------------------------------- repository level
    r = repo_level(df, cfg)
    r.to_csv(RESULTS / "rq1_repo_level.csv", index=False)
    rv = r.dropna(subset=["fixes_per_kloc"])
    rho, p_rho = stats.spearmanr(rv["agent_share"], rv["fixes_per_kloc"])
    rho2, p_rho2 = stats.spearmanr(rv["agent_share"], rv["bug_inducing_rate"])
    med = rv["agent_share"].median()
    hi, lo = rv[rv["agent_share"] > med], rv[rv["agent_share"] <= med]
    u_r, p_r = stats.mannwhitneyu(hi["fixes_per_kloc"], lo["fixes_per_kloc"], alternative="two-sided")
    within = r.dropna(subset=["agent_rate", "human_rate"])
    within = within[(within["agent_prs"] >= 10) & (within["human_prs"] >= 10)]
    key["repo_level"] = {
        "n": len(rv), "rho_density": float(rho), "p_density": float(p_rho),
        "rho_rate": float(rho2), "p_rate": float(p_rho2), "median_share": float(med),
        "density_high": float(hi["fixes_per_kloc"].median()), "density_low": float(lo["fixes_per_kloc"].median()),
        "mw_p": float(p_r), "cliffs_delta": cliffs_delta(hi["fixes_per_kloc"], lo["fixes_per_kloc"]),
        "repos_agent_worse": int((within["agent_rate"] > within["human_rate"]).sum()),
        "repos_compared": len(within),
    }
    lines += ["## Repository level", "",
              f"Spearman(agent share, fixes/KLOC) rho = {rho:.3f}, p = {p_rho:.4g} (n = {len(rv)})",
              f"Spearman(agent share, bug-inducing rate) rho = {rho2:.3f}, p = {p_rho2:.4g}",
              f"Median fixes/KLOC: high-share repos {hi['fixes_per_kloc'].median():.3f}, "
              f"low-share {lo['fixes_per_kloc'].median():.3f}; Mann-Whitney p = {p_r:.4g}",
              f"Repos (>= 10 agent and human PRs) where agent PRs have a higher rate: "
              f"{key['repo_level']['repos_agent_worse']} / {len(within)}", "",
              r.sort_values("agent_share", ascending=False).to_markdown(index=False, floatfmt=".3f"), ""]

    # ---------------------------------------------------------------- figures
    names = {"claude_code": "Claude Code", "copilot": "Copilot", "codex": "Codex", "cursor": "Cursor",
             "devin": "Devin", "jules": "Jules"}
    rows = [dict(label="All agents (GEE)", **key["gee"])]
    for name, v in key["gee_per_agent"].items():
        n = int(small.get(name, 0))
        rows.append(dict(label=f"{names.get(name, name)} (n={n})", **v))
    for rb in robust[1:]:
        rows.append(dict(label=rb["analysis"].split(" (n=")[0], **rb))
    forest_plot(rows, "rq1_forest")
    repo_scatter(rv, rho, p_rho)

    (RESULTS / "rq1_key.json").write_text(json.dumps(key, indent=2, default=str), encoding="utf-8")
    out = RESULTS / "rq1_summary.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:60]))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
