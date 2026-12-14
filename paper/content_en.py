"""English text of the paper. Numbers come from the results dictionary `k`."""
from fmt import ci, integer, num, pct, pval

L = "en"
AGENT_NAMES = {"claude_code": "Claude Code", "copilot": "Copilot", "codex": "Codex", "cursor": "Cursor",
               "devin": "Devin", "jules": "Jules"}

REFERENCES = [
    "H. Pearce, B. Ahmad, B. Tan, B. Dolan-Gavitt, R. Karri. Asleep at the Keyboard? Assessing the Security of "
    "GitHub Copilot's Code Contributions. *IEEE Symposium on Security and Privacy (S&P)*, 2022.",
    "N. Nguyen, S. Nadi. An Empirical Evaluation of GitHub Copilot's Code Suggestions. *MSR*, 2022.",
    "F. Tambon, A. Moradi Dakhel, A. Nikanjam, F. Khomh, M. C. Desmarais, G. Antoniol. Bugs in Large Language "
    "Models Generated Code: An Empirical Study. *Empirical Software Engineering* 30(3), 2025.",
    "Y. Liu, T. Le-Cong, R. Widyasari, C. Tantithamthavorn, L. Li, X.-B. D. Le, D. Lo. Refining ChatGPT-Generated "
    "Code: Characterizing and Mitigating Code Quality Issues. *ACM TOSEM* 33(5), 2024.",
    "Y. Fu, P. Liang, A. Tahir, Z. Li, M. Shahin, J. Yu, J. Chen. Security Weaknesses of Copilot-Generated Code in "
    "GitHub Projects: An Empirical Study. *ACM TOSEM* 34(8), 2025.",
    "B. Grewal, W. Lu, S. Nadi, C.-P. Bezemer. Analyzing Developer Use of ChatGPT Generated Code in Open Source "
    "GitHub Projects. *MSR Mining Challenge*, 2024.",
    "R. Tufano, A. Mastropaolo, F. Pepe, O. Dabić, M. Di Penta, G. Bavota. Unveiling ChatGPT's Usage in Open Source "
    "Projects: A Mining-based Study. *MSR*, 2024.",
    "H. He, C. Miller, S. Agarwal, C. Kästner, B. Vasilescu. Does AI-Assisted Coding Deliver? A Difference-in-"
    "Differences Study of Cursor's Impact on Software Projects. arXiv:2511.04427, 2025.",
    "H. Li, H. Zhang, A. E. Hassan. The Rise of AI Teammates in Software Engineering (SE) 3.0: How Autonomous "
    "Coding Agents Are Reshaping Software Engineering. arXiv:2507.15003, 2025 (AIDev dataset).",
    "M. Watanabe, H. Li, Y. Kashiwa, B. Reid, H. Iida, A. E. Hassan. On the Use of Agentic Coding: An Empirical "
    "Study of Pull Requests on GitHub. arXiv:2509.14745, 2025.",
    "J. Śliwerski, T. Zimmermann, A. Zeller. When Do Changes Induce Fixes? *MSR*, 2005.",
    "S. Kim, T. Zimmermann, K. Pan, E. J. Whitehead. Automatic Identification of Bug-Introducing Changes. "
    "*ASE*, 2006.",
    "G. Rosa, L. Pascarella, S. Scalabrino, R. Tufano, G. Bavota, M. Lanza, R. Oliveto. Evaluating SZZ "
    "Implementations Through a Developer-informed Oracle. *ICSE*, 2021.",
    "Y. Kamei, E. Shihab, B. Adams, A. E. Hassan, A. Mockus, A. Sinha, N. Ubayashi. A Large-Scale Empirical Study "
    "of Just-in-Time Quality Assurance. *IEEE TSE* 39(6), 2013.",
    "K. Herzig, S. Just, A. Zeller. It's Not a Bug, It's a Feature: How Misclassification Impacts Bug "
    "Prediction. *ICSE*, 2013.",
    "L. Tan, C. Liu, Z. Li, X. Wang, Y. Zhou, C. Zhai. Bug Characteristics in Open Source Software. *Empirical "
    "Software Engineering* 19(6), 2014.",
    "G. Catolino, F. Palomba, A. Zaidman, F. Ferrucci. Not All Bugs Are the Same: Understanding, Characterizing, "
    "and Classifying Bug Types. *Journal of Systems and Software* 152, 2019.",
]


def agent_rows(k):
    d = k["rq1_descriptive"]
    rows = []
    for _, r in d.iterrows():
        name = {"ALL AGENTS": "**All agents**", "human": "**Human**"}.get(r["agent_group"],
                                                                         AGENT_NAMES.get(r["agent_group"], r["agent_group"]))
        rows.append([name, integer(r["prs"]), integer(r["repos"]), integer(r["bug_inducing"]),
                     pct(r["bug_inducing_rate"]), num(r["median_additions"], 0),
                     num(r["median_days_to_first_fix"], 1)])
    order = lambda row: (row[0] == "**Human**", row[0] == "**All agents**")  # noqa: E731
    return sorted(rows, key=order)


def write(P, k):
    r1, r2, r3, ds, sv = k["rq1"], k["rq2"], k["rq3"], k["dataset"], k["szz_validation"]
    f = k["funnel"]
    gee = r1["gee"]
    rl = r1["repo_level"]
    pa = r1["gee_per_agent"]
    rob = {r["analysis"].split(" (n=")[0]: r for r in r1["robustness"]}
    no_cc = rob.get("Without Claude Code PRs")
    label_only = rob.get("Only label-based bug fixes")
    pure = rob.get("Only pure agent PRs (no human commits)")
    cmh = next((v for kk, v in rob.items() if kk.startswith("CMH")), None)
    agent_sig = gee["p_value"] < 0.05
    direction = "higher" if gee["odds_ratio"] > 1 else "lower"
    inten = {r["metric"]: r for r in r3.get("intensity", [])}
    esc = {r["group"]: r for r in r3.get("escape", [])}
    m3 = r3.get("models", {})
    man = r2.get("manual", {})
    n_agent_prs = r1["agent_prs"]
    biggest = max(pa.items(), key=lambda kv: kv[1]["odds_ratio"])

    P.title("Do AI-Authored Pull Requests Break More? Bug Introduction, Severity and Detection of "
            "Agent-Generated Code in Open-Source Repositories",
            "Bc. Miroslav Moravčík", "ESS – Empirical Software Engineering, research study (variant B: MSR)")

    P.abstract("Abstract.",
               f"Autonomous AI coding agents such as GitHub Copilot, OpenAI Codex, Claude Code, Cursor and Devin now "
               f"open pull requests (PRs) in open-source projects under identifiable accounts. We use this as a ground "
               f"truth of AI authorship and study whether agent-authored code introduces more bugs, what kind of bugs, "
               f"and whether they are caught in code review. Starting from {integer(f['01_candidate_repos'])} repositories "
               f"with agent PRs in the AIDev dataset, we mined {integer(r1['prs'])} merged PRs "
               f"({integer(n_agent_prs)} agent, {integer(r1['human_prs'])} human) from {r1['repos']} repositories, traced "
               f"bug-introducing changes with the SZZ algorithm and compared agent and human PRs *within the same "
               f"repositories*. {pct(r1['rate_agent'])} of agent PRs and {pct(r1['rate_human'])} of human PRs were "
               f"bug-inducing within 180 days; after controlling for PR size and author experience the odds ratio was "
               f"{num(gee['odds_ratio'])} ({pval(gee['p_value'])}). "
               + abstract_rq1_tail(r1, rob) +
               f" At repository level, the share of agent PRs was not associated with bug-fix density "
               f"(Spearman ρ = {num(rl['rho_density'])}, {pval(rl['p_density'])}). "
               + abstract_rq23(r2, r3, inten) +
               " Data and scripts are available in the project repository.",
               "Keywords:", "AI coding agents, pull requests, SZZ, bug-inducing changes, code review, mining software "
                            "repositories")

    # ------------------------------------------------------------------ 1
    P.h1("1  Introduction")
    P.p("AI assistants for code generation have moved from autocompletion to *autonomous agents* that take an "
        "issue, write the change, run tests and open a pull request. Since 2025 such agents (GitHub Copilot coding "
        "agent, OpenAI Codex, Devin, Cursor background agents, Claude Code, Google Jules) contribute to thousands of "
        "public repositories. Maintainers must decide whether to accept these contributions and how carefully to "
        "review them, yet the evidence about the quality of AI-generated code comes mostly from benchmarks and "
        "controlled prompts [1–4] or from static-analysis proxies such as warnings and complexity [8]. Much less "
        "is known about *real bugs* that AI-generated changes introduce in production projects.")
    P.p("Earlier mining studies could not tell reliably which code was AI-generated: they relied on self-reported "
        "mentions of ChatGPT or on links to conversations [6, 7]. Agent PRs change this, because they are opened by "
        "bot accounts, from characteristic branches or with machine-readable trailers. Together with the AIDev "
        "dataset of agent-authored PRs [9], this gives, for the first time, a ground truth of AI authorship at the "
        "level of individual changes.")
    P.p("The original assignment asks whether repositories with a high share of AI-assisted PRs have a higher "
        "post-release bug density, how the type and severity of bugs differ and whether bugs in AI-generated code "
        "are found in code review or only after deployment. Comparing whole repositories is, however, confounded by "
        "project size, age, domain and testing culture. We therefore answer the questions primarily *within "
        "repositories* (agent vs. human PRs in the same project) and keep the repository-level comparison as a "
        "secondary analysis:")
    P.bullets([
        "**RQ1 (bug density):** Are merged agent PRs more often bug-inducing than human PRs in the same repositories, "
        "and do repositories with a higher share of agent PRs show a higher bug-fix density?",
        "**RQ2 (type and severity):** Do bugs introduced by agent PRs differ in type and severity from bugs "
        "introduced by human PRs?",
        "**RQ3 (detection):** Are defects in agent PRs caught during code review, or do they escape past the merge "
        "and into a release?",
    ])
    P.p("**Contributions.** (i) A reproducible pipeline that links agent-authored PRs to later bug fixes with SZZ; "
        "(ii) a within-repository comparison of bug introduction with size and experience controls and several "
        "robustness checks; (iii) a type/severity comparison of the introduced bugs; (iv) an analysis of review "
        "intensity, review-caught defects and post-release bugs. All scripts, configuration and tests are versioned "
        "in a git repository.")

    # ------------------------------------------------------------------ 2
    P.h1("2  Background and Related Work")
    P.p("**Quality of AI-generated code.** Pearce et al. [1] showed that about 40% of Copilot completions in "
        "security-relevant scenarios were vulnerable; Nguyen and Nadi [2] evaluated the correctness of Copilot "
        "suggestions on LeetCode problems. Tambon et al. [3] derived a taxonomy of ten bug patterns in "
        "LLM-generated code (e.g. misinterpretation, missing corner case, hallucinated object), and Liu et al. [4] "
        "characterised quality issues of ChatGPT code. These studies use controlled tasks, not maintained projects.")
    P.p("**AI-generated code in real repositories.** Fu et al. [5] found security weaknesses in about a quarter to a "
        "third of Copilot-generated snippets in GitHub projects. Grewal et al. [6] and Tufano et al. [7] mined "
        "ChatGPT usage from links and mentions. He et al. [8] used a difference-in-differences design and found that "
        "Cursor adoption brings a temporary increase in velocity but a lasting increase in static-analysis warnings "
        "and complexity. Li et al. [9] published AIDev, a dataset of hundreds of thousands of agent PRs, and showed "
        "that agent PRs are accepted less often than human PRs; Watanabe et al. [10] studied Claude Code PRs and "
        "reported that a large share needs human revisions before merge. None of these studies traces agent PRs to "
        "the bugs they later cause.")
    P.p("**Bug-introducing changes.** The SZZ algorithm [11, 12] identifies bug-introducing commits by blaming the "
        "lines changed in a bug fix. Its precision depends on the variant and on noise in the fix identification "
        "[13, 15]; we therefore validate a sample manually. Change-level metrics such as size and author experience "
        "are strong predictors of defects [14] and serve as controls. Bug types and root causes follow the "
        "taxonomies of Tan et al. [16] and Catolino et al. [17], adapted with [3].")

    # ------------------------------------------------------------------ 3
    P.h1("3  Study Design")
    P.figure(k["fig"] / "pipeline.png", "Overview of the data pipeline.", "Figure", width=15)
    P.h2("3.1  Agent PRs and repository selection")
    P.p(f"Agent PRs come from the AIDev dataset [9] (version v4, subset AIDev-pop: repositories with more than 100 "
        f"stars). We kept PRs merged between {ds.get('window_start', '2025-05-01')} and "
        f"{ds.get('window_end', '2026-03-31')}; history and fixes were observed until {ds.get('cutoff_date', '2026-10-01')}, "
        f"so that every PR has exactly {ds.get('followup_days', 180)} days of follow-up (no right-censoring). "
        f"Table 1 shows the selection funnel. From the {integer(f['01_has_release_or_tag'])} eligible repositories "
        f"we took the {integer(f['01b_study_sample'] - 5 - f.get('01b_larger_added', 0))} repositories below 500 MB and "
        f"5,000 merged PRs (collecting and cloning all of them was not feasible), added the five pilot repositories"
        + (f" and {f['01b_larger_added']} larger repositories (above the cap, chosen to add many PRs; up to "
           f"{integer(-(-k['larger']['disk_mb'].max() // 1))} MB and {integer(k['larger']['merged_prs'].max())} merged PRs)" if f.get('01b_larger_added') else "")
        + f". Repositories with fewer than 10 agent "
        f"or 10 human PRs in the window were excluded, leaving **{r1['repos']} repositories**.")
    funnel_rows = [
        ["Repositories with merged agent PRs in the window (AIDev v4)", integer(f["01_candidate_repos"])],
        ["Not a fork", integer(f["01_pre_not_fork"])],
        ["Main language Python, TypeScript, JavaScript, Java or Go", integer(f["01_pre_language"])],
        ["≥ 10 merged agent PRs", integer(f["01_pre_agent_prs>=10"])],
        ["Accessible, not archived, ≥ 100 stars, issues enabled", integer(f["01_issues_enabled"])],
        ["Has a release or tag", integer(f["01_has_release_or_tag"])],
        ["Below 500 MB and 5,000 PRs (+ 5 pilot and larger repositories)", integer(f["01b_study_sample"])],
        ["≥ 10 agent and ≥ 10 human PRs in the window (final)", integer(r1["repos"])],
    ]
    P.table(["Selection step", "Repositories"], funnel_rows, "Repository selection funnel.", "Table",
            widths=[12, 3])
    P.p("**Classification of PRs.** Every merged PR of the selected repositories (not only the AIDev ones) was "
        "classified with our own signals stored in `config/agents.yaml`: the author is an agent account (e.g. "
        "*Copilot*, *devin-ai-integration*), the head branch starts with *codex/* or *cursor/*, or the PR body or a "
        "commit contains the tool's signature (e.g. *Generated with Claude Code*, *Co-Authored-By: Claude*). Other "
        "automation (Dependabot, Renovate, …) was excluded. Human PRs that mention an AI tool in the title, body "
        f"or commits ({pct(ds.get('excluded_share_of_human', 0))} of human PRs) were also excluded, because they may "
        "contain AI-generated code. For the PRs within the AIDev coverage, our signals found 3,270 of the 3,279 PRs "
        "labelled by AIDev (99.7%) and 1,097 additional agent PRs; PRs created after the AIDev coverage ends are "
        "identified only by our signals.")
    P.h2("3.2  Bug fixes and bug-introducing PRs (SZZ)")
    P.p(f"A commit on the default branch is a *bug fix* if the PR that merged it has a bug label or closes a "
        f"bug-labelled issue (higher precision), or if the commit subject or PR title contains a fix keyword "
        f"(fix, bug, defect, crash, regression, …) and is not a typo/lint/docs/test fix. We implemented B-SZZ "
        f"[11] on plain git: for every fix, the deleted or modified source lines (whitespace-insensitive, without "
        f"blank and comment lines, without tests, docs and vendored code, at most 50 files) are blamed on the "
        f"parent revision. The blamed commit is mapped to the PR that merged it (merge or squash commit, or one of "
        f"the PR's commits). A link is valid if the fix happened after the merge and within 180 days, and if the "
        f"linked bug issue was not reported before the merge. We found {integer(ds.get('fix_commits', 0))} fix commits "
        f"and {integer(ds.get('valid_pairs', 0))} valid (fix, inducing PR) pairs.")
    if sv.get("agent"):
        P.p(f"**Manual validation.** We inspected a random sample of {sv['n']} links ({sv['agent']['n']} per group) and judged "
            f"whether the blamed line really contributed to the fixed bug. The precision was "
            f"{pct(sv['agent']['precision'], 0)} for agent PRs and {pct(sv['human']['precision'], 0)} for human PRs "
            f"(difference {pval(sv.get('p_difference'))}), i.e. SZZ noise does not differ significantly between the "
            f"groups, which is the property the comparison needs.")
    P.h2("3.3  Analysis")
    P.p("**RQ1.** The unit is a merged PR and the outcome is *bug-inducing* (at least one valid SZZ link). We use "
        "a logistic generalised estimating equation (GEE) model clustered by repository with exchangeable "
        "correlation, i.e. a within-repository comparison, controlling for log lines added, log changed files and "
        "log number of earlier PRs by the same author [14]. We report odds ratios (OR) with 95% confidence intervals, "
        "per-agent models with Holm correction, fixes per KLOC added (Mann-Whitney U, Cliff's δ) and robustness "
        "checks: label-based fixes only, *pure* agent PRs without human commits, PRs without Claude Code, a "
        "Cochran-Mantel-Haenszel (CMH) estimate over repository × size-quartile strata, and leave-one-repository-out. "
        "The repository-level question is answered with Spearman's correlation between the share of agent PRs and "
        "the number of bug-fix commits per KLOC added in the window.")
    P.p("**RQ2.** The unit is a bug, i.e. one (fix commit, inducing PR) pair. The fix commit message, fix PR title "
        "and description and the titles and labels of closed issues are coded with transparent rules "
        "(`config/bug_taxonomy.yaml`) into ten types adapted from [3, 16, 17] and four severity levels: S1 critical "
        "(crash, data loss, security, blocks users), S2 major (wrong behaviour, default), S3 minor (workaround, rare "
        "edge case) and S4 trivial (cosmetic, message text). Priority/severity labels take precedence over keywords. "
        "A blinded stratified sample was coded manually to measure the agreement with the rules (Cohen's κ). We use "
        "χ² with Cramér's V for types and Mann-Whitney U with Cliff's δ for the ordinal severity.")
    P.p("**RQ3.** For PRs with review activity we downloaded reviews, inline review comments and conversation "
        "comments. A comment by someone other than the PR author (CI bots excluded, AI review bots counted "
        "separately) is *defect-reporting* if it matches a defect rule (`config/review.yaml`), validated on a "
        "manually coded sample. A defect is *caught* if such a comment is followed by a new commit in the PR. A bug "
        "*escaped* if the PR is bug-inducing (RQ1), and it is *post-release* if a git tag contains the inducing PR "
        "and is an ancestor of the fix, i.e. the bug was shipped in a release before it was fixed. The escape ratio "
        "is escaped / (caught + escaped).")

    # ------------------------------------------------------------------ 4
    P.h1("4  Results")
    P.p(f"The final dataset contains {integer(r1['prs'])} merged PRs in {r1['repos']} repositories: "
        f"{integer(n_agent_prs)} agent PRs and {integer(r1['human_prs'])} human PRs (Table 2). Agent PRs were "
        f"opened mainly by " + ", ".join(f"{AGENT_NAMES.get(a, a)} ({integer(n)})" for a, n in
                                          sorted(ds.get("agent_prs_by_agent", {}).items(), key=lambda kv: -kv[1])) + ".")
    if ds.get("bug_reports"):
        P.p(f"In the observation window, the repositories had {integer(ds['commits_in_window'])} commits on the "
            f"default branch, {integer(ds['fix_commits'])} bug-fix commits and {integer(ds['bug_reports'])} bug "
            f"reports (bug-labelled issues closed by a merged PR; median time from report to closing "
            f"{num(ds['median_days_to_close_bug'], 1)} days per repository). The per-repository table (name, "
            f"language, commits, PRs, agent PRs, bug reports, time to close) is part of the replication package "
            f"(`results/repo_table.csv`).")
    P.table(["Group", "PRs", "Repos", "Bug-inducing", "Rate", "Median lines added", "Median days to fix"],
            agent_rows(k), "Merged PRs in the observation window and their bug-inducing rate (180-day follow-up).",
            "Table", widths=[3.2, 1.8, 1.6, 2.2, 1.6, 2.6, 2.6])
    rt = k["repo_table"]
    if len(rt):
        by_lang = rt.groupby("language").agg(repos=("repo", "size"), prs=("merged_prs", "sum"),
                                             agent=("agent_prs", "sum"), human=("human_prs", "sum"),
                                             bugs=("bug_reports", "sum")).sort_values("prs", ascending=False)
        P.p(f"Table {P.tab_no + 1} summarises the repositories by primary language.")
        P.table(["Language", "Repositories", "Merged PRs", "Agent PRs", "Human PRs", "Bug reports"],
                [[lang, integer(r["repos"]), integer(r["prs"]), integer(r["agent"]), integer(r["human"]),
                  integer(r["bugs"])] for lang, r in by_lang.iterrows()],
                "Repositories and merged PRs in the observation window by primary language.", "Table")
        top = rt.sort_values("merged_prs", ascending=False).head(12)
        P.p(f"Table {P.tab_no + 1} lists the {len(top)} repositories with the most merged PRs in the window, with "
            f"the per-project data required by the study design (language, commits, PRs, agent PRs, bug reports and "
            f"bug-fix commits).")
        P.table(["Repository", "Language", "Commits", "PRs", "Agent PRs", "Bug reports", "Fix commits"],
                [[r["repo"], r["language"] if isinstance(r["language"], str) else "–", integer(r["commits_in_window"]), integer(r["merged_prs"]),
                  integer(r["agent_prs"]), integer(r["bug_reports"]), integer(r["bug_fix_commits"])]
                 for _, r in top.iterrows()],
                f"The {len(top)} repositories with the most merged PRs in the observation window "
                f"(all {len(rt)} repositories are in `results/repo_table.csv`).", "Table")

    P.h2("4.1  RQ1: Do agent PRs introduce more bugs?")
    P.p(f"Without controls, {pct(r1['rate_agent'])} of agent PRs and {pct(r1['rate_human'])} of human PRs were "
        f"bug-inducing (Fisher's exact test OR = {num(r1['fisher_or'])}, {pval(r1['fisher_p'])}). PR size is the "
        f"strongest predictor of defects [14] and the projects differ, so the size-adjusted within-repository model "
        f"matters: it gives "
        f"{ci(gee)}, {pval(gee['p_value'])} (Figure 2). "
        + ("Agent PRs therefore have " + direction + " odds of introducing a bug than comparable human PRs in the "
           "same repository. " if agent_sig else
           "The difference between agent and human PRs is not statistically significant. ")
        + "The per-agent models show that the agents differ considerably: "
        + "; ".join(f"{AGENT_NAMES.get(a, a)} {ci(v)}, Holm-adjusted {pval(v['p_holm'])}" for a, v in pa.items())
        + ".")
    P.figure(k["fig"] / "rq1_forest.png",
             "Odds ratios of being bug-inducing (agent vs. human PRs in the same repository) with 95% CI: main GEE "
             "model, per agent and robustness checks. Values above 1 mean that agent PRs are more often bug-inducing.",
             "Figure", width=15.5)
    P.p("**Robustness.** "
        + (f"With label-based fixes only, {ci(label_only)} ({pval(label_only['p_value'])}). " if label_only else "")
        + (f"For pure agent PRs without any human commit ({integer(r1.get('pure_agent_prs', 0))} PRs), "
           f"{ci(pure)} ({pval(pure['p_value'])}). " if pure else "")
        + (f"Without Claude Code PRs, {ci(no_cc)} ({pval(no_cc['p_value'])}). " if no_cc else "")
        + (f"The stratified CMH estimate is {ci(cmh)} ({pval(cmh['p_value'])}). " if cmh else "")
        + f"Leaving out one repository at a time gives ORs between {num(r1['loo']['min_or'])} and "
          f"{num(r1['loo']['max_or'])}. Bugs in agent PRs were fixed after a median of "
          f"{num(r1['median_days_agent'], 0)} days, compared with {num(r1['median_days_human'], 0)} days for human "
          f"PRs. Fixes per KLOC added {'differed only negligibly' if abs(r1['kloc']['cliffs_delta']) < 0.147 else 'differed'} (Cliff's δ = {num(r1['kloc']['cliffs_delta'])}, "
          f"{pval(r1['kloc']['p'])}).")
    rb = k["rq1_robustness"]
    if len(rb):
        P.table(["Analysis", "Agent PRs", "OR", "95% CI", "p"],
                [[r["analysis"], integer(r["agent_prs"]), num(r["odds_ratio"]),
                  f"{num(r['ci_low'])}–{num(r['ci_high'])}", pval(r["p_value"]).replace("p = ", "").replace("p ", "")]
                 for _, r in rb.iterrows()],
                "Main model and robustness checks for RQ1 (odds ratio of being bug-inducing, agent vs. human PRs).",
                "Table")
    P.p(f"**Repository level.** Across the {rl['n']} repositories, the share of agent PRs was not significantly "
        f"correlated with the number of bug-fix commits per KLOC added (ρ = {num(rl['rho_density'])}, "
        f"{pval(rl['p_density'])}; Figure 3) nor with the bug-inducing rate of PRs (ρ = {num(rl['rho_rate'])}, "
        f"{pval(rl['p_rate'])}). "
        + (f"Only a median split showed a difference: repositories above the median agent share (median "
           f"{pct(rl['median_share'])}) had a higher fix density ({num(rl['density_high'])} vs. "
           f"{num(rl['density_low'])}, {pval(rl['mw_p'])}, Cliff's δ = {num(rl['cliffs_delta'])}, "
           f"{effect_d(abs(rl['cliffs_delta']))} effect), so the repository-level association is weak at most. "
           if rl['mw_p'] < 0.05 else
           f"Repositories above the median agent share (median {pct(rl['median_share'])}) did "
           f"not have a different fix density ({pval(rl['mw_p'])}). ")
        + f"Within the repositories that have at least 10 agent "
        f"and 10 human PRs, agent PRs had a higher bug-inducing rate in {rl['repos_agent_worse']} of "
        f"{rl['repos_compared']} repositories.")
    P.figure(k["fig"] / "rq1_repo_level.png",
             "Repository level: share of agent PRs vs. bug-fix commits per KLOC added (marker size = number of PRs).",
             "Figure", width=13)
    P.box("**Answer to RQ1.** " + rq1_answer(r1, rob, agent_sig, biggest))

    P.h2("4.2  RQ2: Type and severity of the introduced bugs")
    types = k["rq2_types"].sort_values("agent_share", ascending=False) if len(k["rq2_types"]) else None
    if r2:
        top_a = types.iloc[0]
        top_ag = types.sort_values("agent_share", ascending=False).iloc[0]["type"]
        top_hu = types.sort_values("human_share", ascending=False).iloc[0]["type"]
        sig_types = types[types["p_holm"] < 0.05]
        P.p(f"We analysed {integer(r2['n_agent'])} bugs introduced by agent PRs and {integer(r2['n_human'])} bugs "
            f"introduced by human PRs. The most frequent type was "
            + (f"{top_ag} in both groups" if top_ag == top_hu else f"{top_ag} for agent PRs and {top_hu} for human PRs")
            + f" (Figure 4). The type "
            f"distributions differ "
            + ("significantly" if r2["p_chi2"] < 0.05 else "only slightly and not significantly")
            + f" (χ² = {num(r2['chi2'], 1)}, df = {r2['dof']}, {pval(r2['p_chi2'])}, Cramér's V = "
              f"{num(r2['cramers_v'])}, i.e. a {effect_v(r2['cramers_v'])} effect). "
            + (("After Holm correction, the types that differ are: " + "; ".join(
                f"{t['type']} ({pct(t['agent_share'])} vs. {pct(t['human_share'])})" for _, t in sig_types.iterrows())
                + ".") if len(sig_types) else "No single type differs after Holm correction."))
        P.figure(k["fig"] / "rq2_types.png", "Bug types of bugs introduced by agent and human PRs (rule-based coding "
                                             "of all bugs).", "Figure", width=14)
        P.p(f"Table {P.tab_no + 1} gives the counts of all ten types with the per-type Fisher test and the "
            f"Holm-adjusted p-value.")
        P.table(["Bug type", "Agent", "Human", "Agent share", "Human share", "OR", "p (Holm)"],
                [[t["type"], integer(t["agent"]), integer(t["human"]), pct(t["agent_share"]),
                  pct(t["human_share"]), num(t["odds_ratio"]), pval(t["p_holm"]).replace("p = ", "").replace("p ", "")]
                 for _, t in types.iterrows()],
                "Bug types of the introduced bugs (rule-based coding of all bugs).", "Table")
        P.p(f"Severity: {pct(r2['s1_s2_agent'])} of agent bugs and {pct(r2['s1_s2_human'])} of human bugs were critical "
            f"or major (S1–S2) (Figure 5; Mann-Whitney {pval(r2['p_severity'])}, Cliff's δ = "
            f"{num(r2['cliffs_delta'])}, {effect_d(r2['cliffs_delta'])} effect; a negative δ would mean more severe "
            f"agent bugs). "
            + (f"On the manually coded sample (n = {man['n']}), the rules agreed with the manual coding in "
               f"{pct(man['agree_type'], 0)} of types (κ = {num(man['kappa_type'])}) and {pct(man['agree_severity'], 0)} "
               f"of severities (weighted κ = {num(man['kappa_severity_weighted'])}); on the manual sample, neither "
               f"the types ({pval(man['sample_p_chi2'])}) nor the severity ({pval(man['sample_p_severity'])}) differ "
               f"significantly. Given the only fair agreement, the rule-based type differences are indicative and "
               f"should be confirmed with a larger manually coded sample."
               if man else ""))
        P.figure(k["fig"] / "rq2_severity.png", "Severity of bugs introduced by agent and human PRs.", "Figure",
                 width=14)
        if man:
            P.p(f"Figures {P.fig_no + 1} and {P.fig_no + 2} show the same comparison on the manually coded sample "
                f"(n = {man['n']}).")
            P.figure(k["fig"] / "rq2_types_manual.png", "Bug types on the manually coded sample.", "Figure", width=14)
            P.figure(k["fig"] / "rq2_severity_manual.png", "Severity on the manually coded sample.", "Figure",
                     width=14)
        P.box("**Answer to RQ2.** " + rq2_answer(r2, man, sig_types))

    P.h2("4.3  RQ3: Caught in review or escaped?")
    if r3:
        def row(metric):
            r = inten[metric]
            return [metric] + cell_values(metric, r, lambda x: num(x, 1), pct) + [pval(r["p_value"])]
        rows = [row(m) for m in inten]
        P.table(["Metric (mean, median or share)", "Agent PRs", "Human PRs", "Test"], rows,
                "Review intensity and detection outcomes (Mann-Whitney U for counts, Fisher's exact test for shares).",
                "Table", widths=[7.5, 2.6, 2.6, 2.6])
        nr = inten["Merged without any review"]
        ca = inten["PRs with a review-caught defect"]
        pr_ = inten["PRs with a post-release bug"]
        P.p(f"Agent PRs were merged without any review comment or approval in {pct(nr['agent_mean'])} of cases, "
            f"human PRs in {pct(nr['human_mean'])} ({pval(nr['p_value'])}). A defect was caught in review "
            f"(defect-reporting comment followed by a new commit) in {pct(ca['agent_mean'])} of agent PRs and "
            f"{pct(ca['human_mean'])} of human PRs ({pval(ca['p_value'])}). The escape ratio was "
            f"{pct(esc['agent']['escape_ratio'])} for agent PRs and {pct(esc['human']['escape_ratio'])} for human PRs, "
            f"i.e. in both groups {'most observable defects were caught in review rather than after the merge' if esc['agent']['escape_ratio'] < 0.5 and esc['human']['escape_ratio'] < 0.5 else 'most observable defects were found only after the merge'}; "
            f"note that a large part of the review-caught defects were reported by AI review bots, and only "
            f"{pct(inten['... caught by a human reviewer']['agent_mean'])} of agent PRs and "
            f"{pct(inten['... caught by a human reviewer']['human_mean'])} of human PRs had a defect caught by a human reviewer. "
            f"{pct(pr_['agent_mean'])} of agent PRs and {pct(pr_['human_mean'])} of human PRs introduced a bug "
            f"that was shipped in a release before it was fixed; among bug-inducing PRs this is "
            f"{pct(esc['agent']['post_release_share_of_escaped'])} vs. {pct(esc['human']['post_release_share_of_escaped'])}"
            + (f" (GEE {ci(m3['post_release | escaped'])}, {pval(m3['post_release | escaped']['p_value'])})."
               if "odds_ratio" in m3.get("post_release | escaped", {}) else ".")
            + (f" Controlling for the number of reviewer comments, the odds of an escaped bug for agent PRs were "
               f"{ci(m3['escaped ~ agent + review'])} ({pval(m3['escaped ~ agent + review']['p_value'])})."
               if "odds_ratio" in m3.get("escaped ~ agent + review", {}) else "")
            + (f" The defect-comment rule reached a precision of {pct(r3['comment_rule']['precision'], 0)} and a recall "
               f"of {pct(r3['comment_rule']['recall'], 0)} on {r3['comment_rule']['n']} manually coded comments."
               if r3.get("comment_rule") else ""))
        P.figure(k["fig"] / "rq3_detection.png", "Review and detection outcomes of agent and human PRs.", "Figure",
                 width=14)
        er = k["rq3_escape"]
        if len(er):
            P.p(f"Table {P.tab_no + 1} breaks the detection outcomes down by agent.")
            P.table(["Group", "Caught", "Escaped", "Escape ratio", "Post-release"],
                    [[{"agent": "All agents", "human": "Human"}.get(r["group"], AGENT_NAMES.get(r["group"], r["group"])),
                      integer(r["caught_defects"]), integer(r["escaped_bugs"]), pct(r["escape_ratio"]),
                      pct(r["post_release_share_of_escaped"])] for _, r in er.iterrows()],
                    "Caught and escaped defects by group (post-release share = share of escaped bugs that reached a "
                    "release before the fix).", "Table", wide=False)
        P.box("**Answer to RQ3.** " + rq3_answer(inten, esc, m3))

    # ------------------------------------------------------------------ 5
    P.h1("5  Discussion")
    big = set(k["rq1_descriptive"].query("prs >= 100")["agent_group"])
    P.p("**Agents are not one population.** " + discussion_agents({a: v for a, v in pa.items() if a in big}, no_cc) + " Studies and policies that treat "
        "\"AI-generated code\" as a single category hide these differences; the agent and the way it is used "
        "(autonomous issue-to-PR agents vs. a developer driving an agent locally) matter.")
    P.p("**Implications for maintainers and reviewers.** " + (discussion_review(inten) if inten else "")
        + " Review works when it happens: in both groups most observable defects were caught before the merge, but "
        "escaped bugs usually reached a release before they were fixed. Reviewing agent PRs with the same care as "
        "human PRs instead of merging them quickly, and requiring tests for the changed behaviour, are cheap safeguards.")
    P.p("**Implications for tool builders and researchers.** Agent PRs with machine-readable signatures make "
        "large-scale outcome studies possible; consistent trailers for all tools would also help maintainers. For "
        "research, our results show that size controls and within-repository designs are essential: naive "
        "comparisons are dominated by differences in PR size and in the projects that adopt agents.")

    # ------------------------------------------------------------------ 6
    P.h1("6  Threats to Validity")
    P.p("**Construct validity.** The control group is \"not identifiably agent-authored\", not \"AI-free\": "
        "developers may use autocompletion or chat assistants without leaving a trace; we excluded human PRs that "
        "mention AI tools, and the remaining contamination would bias the comparison towards zero. Agent PRs are "
        "often edited by humans (mixed authorship); the pure-agent robustness check addresses this. SZZ and "
        "keyword-based fix identification are noisy [13, 15]; we validated SZZ manually per group and repeated the "
        "analysis with label-based fixes only. Bug type and severity were coded with rules and checked against "
        "manual coding; the manual coding and the SZZ validation were done by a single author with LLM assistance "
        "(blind to the group in RQ2) and should be repeated by a second independent rater.")
    P.p("**Internal validity.** Agents may receive different (smaller, simpler) tasks; we control for size and "
        "author experience but not for task type. Right-censoring is avoided by the fixed 180-day window. "
        "Unmerged agent PRs are not studied (survivorship), so the results apply to code that maintainers "
        "accepted. The RQ3 caught/escaped measure only covers defects that are visible in review comments or later "
        "fixes; defects fixed silently before review are not observed. The defect-comment rule has moderate "
        "precision, so absolute numbers of review-caught defects are overestimated; because the same rule is applied "
        "to both groups, the comparison between agent and human PRs is less affected. The escape ratio combines two different units (review-caught defect comments and bug-fix commits), so it should be read as a relative comparison between the groups, not as an absolute share of defects.")
    P.p(f"**External and conclusion validity.** We study public GitHub projects in five languages, {r1['repos']} "
        f"repositories selected by size (not a random sample of all projects) and a specific period (2025–2026); agent tools change quickly, so the results "
        "are a snapshot. Some agents have few PRs, so per-agent results are reported with confidence intervals and "
        "Holm correction; the Jules estimate rests on 31 PRs in 4 repositories and is not interpretable. In RQ2 one bug-inducing PR can be linked to several fixes, so the bugs are not fully independent and the χ² p-values are optimistic; we therefore interpret the effect sizes rather than the p-values. The rule-based coding agreed only fairly with the manual coding (κ ≈ 0.3), so the per-type differences are indicative. Repository-level correlations rest on a modest number of repositories.")

    # ------------------------------------------------------------------ 7
    P.h1("7  Conclusion")
    P.p("We linked agent-authored pull requests to later bug fixes in "
        f"{r1['repos']} open-source repositories. " + conclusion(r1, r2, r3, agent_sig, direction, inten, biggest)
        + " Future work should extend the sample to more repositories and the period after AIDev coverage, add a "
          "second independent rater for the manual coding and study unmerged agent PRs and the tasks that agents "
          "receive.")
    P.p("**Data availability.** The scripts, configuration, tests, coding files and aggregated results are in the "
        "project repository https://github.com/mirek003/ess-ai-agent-bugs (`scripts/`, `config/`, `tests/`, `data/coding/`, `results/`), together with the "
        "processed datasets (`data/processed/`) needed to re-run all analyses without the GitHub API; the raw API "
        "responses are attached to the repository release. The pipeline is described step by step in `README.md` "
        "and runs with a fixed random seed.")
    P.references("References", REFERENCES)


# ---------------------------------------------------------------------- generated sentences

def effect_v(v):
    return "negligible" if v < 0.1 else "small" if v < 0.3 else "medium" if v < 0.5 else "large"


def effect_d(d):
    d = abs(d)
    return "negligible" if d < 0.147 else "small" if d < 0.33 else "medium" if d < 0.474 else "large"


def abstract_rq1_tail(r1, rob):
    pa = r1["gee_per_agent"]
    worst = max(pa.items(), key=lambda kv: kv[1]["odds_ratio"])
    no_cc = rob.get("Without Claude Code PRs")
    s = (f"The effect differed strongly by agent: {AGENT_NAMES.get(worst[0], worst[0])} PRs had the highest odds "
         f"(OR = {num(worst[1]['odds_ratio'])})")
    if no_cc:
        s += f", and without Claude Code the difference was OR = {num(no_cc['odds_ratio'])} ({pval(no_cc['p_value'])})"
    return s + "."


def abstract_rq23(r2, r3, inten):
    s = ""
    if r2:
        s += (f"Bug types differed {'' if r2['p_chi2'] < 0.05 else 'only '}with a {effect_v(r2['cramers_v'])} effect "
              f"(Cramér's V = {num(r2['cramers_v'])}) and severity "
              + (f"with a {effect_d(r2['cliffs_delta'])} effect" if r2['p_severity'] < 0.05 else "did not differ significantly")
              + f" (Cliff's δ = {num(r2['cliffs_delta'])}). ")
    if r3 and inten:
        nr = inten["Merged without any review"]
        s += (f"Agent PRs were merged without any review in {pct(nr['agent_mean'])} of cases (human: "
              f"{pct(nr['human_mean'])}); when a defect was observable, it was caught in review in most cases in both groups, "
              f"but escaped bugs usually reached a release.")
    return s


def rq1_answer(r1, rob, agent_sig, biggest):
    gee = r1["gee"]
    no_cc = rob.get("Without Claude Code PRs")
    if agent_sig:
        s = (f"Within the same repositories and after controlling for size and author experience, agent PRs were "
             f"{'more' if gee['odds_ratio'] > 1 else 'less'} often bug-inducing than human PRs "
             f"({ci(gee)}, {pval(gee['p_value'])}). ")
    else:
        s = (f"Within the same repositories and after controlling for size and author experience, agent PRs did not "
             f"differ significantly from human PRs in how often they were bug-inducing "
             f"({ci(gee)}, {pval(gee['p_value'])}). ")
    s += (f"The result depends on the agent: {AGENT_NAMES.get(biggest[0], biggest[0])} has the highest odds "
          f"(OR = {num(biggest[1]['odds_ratio'])})")
    if no_cc:
        s += f", while without Claude Code PRs the OR is {num(no_cc['odds_ratio'])} ({pval(no_cc['p_value'])})"
    sig_lower = [r for k_, r in rob.items() if not k_.startswith("Main") and r["p_value"] < 0.05 and r["odds_ratio"] < 1]
    if sig_lower:
        s += (f"; in {len(sig_lower)} robustness checks (" + ", ".join(
            {"Only pure agent PRs (no human commits)": "pure agent PRs", "Without Claude Code PRs": "without Claude Code",
             "Only label-based bug fixes": "label-based fixes"}.get(r["analysis"], r["analysis"].split(",")[0])
            for r in sig_lower)
            + f") agent PRs were {'even ' if agent_sig else ''}significantly less often bug-inducing")
    rl = r1["repo_level"]
    s += (f". At repository level, a higher share of agent PRs is not associated with a higher bug-fix density "
          f"(ρ = {num(rl['rho_density'])}, {pval(rl['p_density'])}).")
    return s


def rq2_answer(r2, man, sig_types):
    s = (f"The bugs introduced by agent and human PRs are of similar kinds: the type distributions differ with a "
         f"{effect_v(r2['cramers_v'])} effect (V = {num(r2['cramers_v'])}, {pval(r2['p_chi2'])})")
    if len(sig_types):
        s += " (" + ", ".join(f"{t['type']}" for _, t in sig_types.iterrows()) + " differ after Holm correction)"
    s += ((f", and severity differs with a {effect_d(r2['cliffs_delta'])} effect" if r2['p_severity'] < 0.05
           else ", and severity does not differ significantly") + f" (δ = {num(r2['cliffs_delta'])}, "
          f"{pval(r2['p_severity'])}); {pct(r2['s1_s2_agent'])} vs. {pct(r2['s1_s2_human'])} of the bugs are "
          f"critical or major.")
    return s


def cell_values(metric, r, fnum, fpct):
    """Table cells: share metrics in %, hours as median, other counts as mean (medians are mostly 0)."""
    if r.get("odds_ratio") == r.get("odds_ratio") and r.get("odds_ratio") is not None:
        return [fpct(r["agent_mean"]), fpct(r["human_mean"])]
    if metric.startswith("Hours"):
        return [fnum(r["agent_median"]) + " (median)", fnum(r["human_median"]) + " (median)"]
    return [fnum(r["agent_mean"]), fnum(r["human_mean"])]


def rq3_answer(inten, esc, m3):
    nr, ca = inten["Merged without any review"], inten["PRs with a review-caught defect"]
    hc = inten["Human reviewer comments per PR"]
    return (f"Agent PRs are {'more' if nr['agent_mean'] > nr['human_mean'] else 'less'} often merged without any "
            f"review ({pct(nr['agent_mean'])} vs. {pct(nr['human_mean'])}) and merged faster, and they "
            f"receive {'a similar number of' if abs(hc['agent_mean'] / hc['human_mean'] - 1) < 0.1 else ('fewer' if hc['agent_mean'] < hc['human_mean'] else 'more')} human reviewer comments (mean {num(hc['agent_mean'], 1)} vs. "
            f"{num(hc['human_mean'], 1)}). Defects were "
            f"caught in review in {pct(ca['agent_mean'])} of agent PRs vs. {pct(ca['human_mean'])} of human PRs. The "
            f"escape ratio was {'similar' if abs(esc['agent']['escape_ratio'] - esc['human']['escape_ratio']) < 0.05 else ('higher for agent PRs' if esc['agent']['escape_ratio'] > esc['human']['escape_ratio'] else 'lower for agent PRs')} ({pct(esc['agent']['escape_ratio'])} vs. {pct(esc['human']['escape_ratio'])}), "
            f"i.e. most observable defects were caught before the merge, mostly with the help of AI review bots, and about {pct(esc['agent']['post_release_share_of_escaped'], 0)} "
            f"(agent) and {pct(esc['human']['post_release_share_of_escaped'], 0)} (human) of the escaped bugs reached "
            f"a release before they were fixed.")


def discussion_agents(pa, no_cc):
    worst = max(pa.items(), key=lambda kv: kv[1]["odds_ratio"])
    sig = {a: v for a, v in pa.items() if v["p_holm"] < 0.05 and v["odds_ratio"] < 1}
    best = min((sig or pa).items(), key=lambda kv: kv[1]["odds_ratio"])
    w, b = AGENT_NAMES.get(worst[0], worst[0]), AGENT_NAMES.get(best[0], best[0])
    if worst[1]["p_holm"] < 0.05 and worst[1]["odds_ratio"] > 1:
        s = (f"The agents differ: {w} PRs were more often bug-inducing than human PRs (OR = "
             f"{num(worst[1]['odds_ratio'])}, Holm-adjusted {pval(worst[1]['p_holm'])}), while {b} PRs were less often "
             f"bug-inducing (OR = {num(best[1]['odds_ratio'])}, Holm-adjusted {pval(best[1]['p_holm'])}).")
    else:
        s = (f"No agent was significantly more bug-inducing than human developers; {w} had the highest odds "
             f"(OR = {num(worst[1]['odds_ratio'])}, Holm-adjusted {pval(worst[1]['p_holm'])}) and {b} the lowest among agents with at least 100 PRs "
             f"(OR = {num(best[1]['odds_ratio'])}, Holm-adjusted {pval(best[1]['p_holm'])}).")
    if worst[0] == "claude_code":
        s += (" Claude Code PRs are opened by developers who run the agent locally; they are larger and touch more "
              "files than Copilot or Codex PRs, which often solve small, well-specified issues.")
    return s


def discussion_review(inten):
    nr = inten["Merged without any review"]
    hc = inten.get("Human reviewer comments per PR", {})
    return (f"Agent PRs were merged without any review in {pct(nr['agent_mean'])} of cases compared with "
            f"{pct(nr['human_mean'])} for human PRs, and they received a mean of {num(hc.get('agent_mean'), 1)} human "
            f"reviewer comments (human PRs {num(hc.get('human_mean'), 1)}).")


def conclusion(r1, r2, r3, agent_sig, direction, inten, biggest):
    gee = r1["gee"]
    s = ((f"Agent PRs had {direction} odds of being bug-inducing than human PRs in the same repositories ({ci(gee)})"
          if agent_sig else
          f"Agent PRs were not significantly more or less often bug-inducing than human PRs in the same repositories "
          f"({ci(gee)})") + f", with large differences between agents "
         f"({AGENT_NAMES.get(biggest[0], biggest[0])} with the highest odds), and the share of agent PRs in a "
         f"repository was not significantly correlated with its bug-fix density.")
    if r2:
        ev_, ed_ = effect_v(r2["cramers_v"]), effect_d(r2["cliffs_delta"])
        s += (f" The types and severity of the introduced bugs were similar "
              f"({ev_ + ' effects' if ev_ == ed_ else ev_ + ' and ' + ed_ + ' effects'}).")
    if r3 and inten:
        esc = {r["group"]: r for r in r3.get("escape", [])}
        fewer = esc and esc["agent"]["escape_ratio"] > esc["human"]["escape_ratio"] + 0.05
        s += (" Agent PRs were more often merged without any review"
              + (" and fewer of their defects were caught in review" if fewer else
                 ", but a similar share of their observable defects was caught in review")
              + ", and escaped bugs often reached a release before they were fixed.")
    return s
