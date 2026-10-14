"""Step 7: RQ1 analysis - are agent PRs more often bug-inducing than human PRs?

  - descriptive statistics per group and per agent
  - Fisher's exact test on the 2x2 table (agent/human x inducing/not)
  - logistic GEE clustered by repository (within-repo comparison) with size and
    author-experience controls; odds ratios with 95% CI
  - fixes per KLOC: Mann-Whitney U + Cliff's delta

Input:  data/processed/rq1_prs.csv
Output: results/rq1_descriptive.csv, results/rq1_models.csv, results/rq1_summary.md
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from common import PROCESSED, RESULTS

CONTROLS = "np.log1p(additions) + np.log1p(changed_files) + np.log1p(author_prior_prs)"


def cliffs_delta(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if len(a) == 0 or len(b) == 0:
        return float("nan")
    greater = sum((x > b).sum() for x in a)
    less = sum((x < b).sum() for x in a)
    return (greater - less) / (len(a) * len(b))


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


def main():
    df = pd.read_csv(PROCESSED / "rq1_prs.csv")
    df["agent_group"] = np.where(df["is_agent"] == 1, df["agent"], "human")
    lines = ["# RQ1 results", "", f"PRs: {len(df)} in {df['repo'].nunique()} repositories", ""]

    desc = df.groupby("agent_group").agg(
        prs=("number", "size"),
        repos=("repo", "nunique"),
        bug_inducing=("bug_inducing", "sum"),
        bug_inducing_rate=("bug_inducing", "mean"),
        median_additions=("additions", "median"),
        mean_fixes_per_kloc=("fixes_per_kloc", "mean"),
        median_days_to_first_fix=("days_to_first_fix", "median"),
    ).reset_index()
    desc.to_csv(RESULTS / "rq1_descriptive.csv", index=False)
    lines += ["## Descriptive", "", desc.to_markdown(index=False, floatfmt=".3f"), ""]

    table = pd.crosstab(df["is_agent"], df["bug_inducing"]).reindex(index=[1, 0], columns=[1, 0], fill_value=0)
    odds, p = stats.fisher_exact(table.values)
    lines += ["## Fisher's exact test (agent vs. human)", "",
              f"odds ratio = {odds:.3f}, p = {p:.4g}", ""]

    models = []
    try:
        overall = fit_gee(f"bug_inducing ~ is_agent + {CONTROLS}", df).assign(model="overall")
        models.append(overall)
        per_agent = fit_gee(f"bug_inducing ~ C(agent_group, Treatment('human')) + {CONTROLS}", df).assign(model="per_agent")
        models.append(per_agent)
    except Exception as exc:  # too little data / no variation in the pilot
        lines += [f"GEE model could not be fitted: {exc}", ""]
    if models:
        res = pd.concat(models)
        res.to_csv(RESULTS / "rq1_models.csv", index=False)
        lines += ["## Logistic GEE (clustered by repository)", "",
                  res.to_markdown(index=False, floatfmt=".3f"), ""]

    a = df.loc[df["is_agent"] == 1, "fixes_per_kloc"]
    h = df.loc[df["is_agent"] == 0, "fixes_per_kloc"]
    if len(a) and len(h):
        u, p_u = stats.mannwhitneyu(a, h, alternative="two-sided")
        lines += ["## Fixes per KLOC added", "",
                  f"Mann-Whitney U = {u:.0f}, p = {p_u:.4g}, Cliff's delta = {cliffs_delta(a, h):.3f}", ""]

    out = RESULTS / "rq1_summary.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"-> {out}")


if __name__ == "__main__":
    main()
