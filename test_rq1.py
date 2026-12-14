"""RQ1: link validation (06) and the statistical models (07)."""
import numpy as np
import pandas as pd
import pytest

from conftest import load

rq1_data = load("06_build_rq1_dataset")
rq1 = load("07_analysis_rq1")

T = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731


def frames():
    prs = pd.DataFrame({
        "repo": ["o/r"] * 3, "number": [1, 2, 3],
        "merge_commit": ["m1", "m2", "m3"],
        "merged_at": [T("2025-06-01"), T("2025-06-01"), T("2025-06-01")],
        "group": ["agent", "human", "human"], "agent": ["copilot", "", ""],
    })
    commits = pd.DataFrame({"repo": ["o/r"], "number": [3], "oid": ["c3"]})
    links = pd.DataFrame({
        "repo": ["o/r"] * 5,
        "fix_sha": ["f1", "f2", "f3", "f4", "f5"],
        "inducing_sha": ["m1", "m2", "c3", "m1", "unknown"],
        "fix_date": [T("2025-07-01"), T("2026-03-01"), T("2025-06-10"), T("2025-06-20"), T("2025-07-01")],
        "fix_source": ["keyword", "label", "keyword", "label", "keyword"],
        "bug_issue_created_at": [pd.NaT, pd.NaT, pd.NaT, T("2025-05-15"), pd.NaT],
        "line": [1, 2, 3, 4, 5],
    })
    return prs, commits, links


def test_valid_links_rules():
    prs, commits, links = frames()
    valid, counts = rq1_data.valid_links(prs, commits, links, followup_days=180)
    assert counts["links"] == 5 and counts["mapped"] == 4          # 'unknown' SHA is not a PR
    assert counts["outside_window"] == 1                            # f2 is 273 days after merge
    assert counts["reported_before_merge"] == 1                     # f4: issue opened before merge
    assert sorted(valid["fix_sha"]) == ["f1", "f3"]
    assert set(valid.loc[valid["fix_sha"] == "f3", "number"]) == {3}  # mapped through a PR commit
    assert valid.loc[valid["fix_sha"] == "f1", "days_to_fix"].iloc[0] == pytest.approx(30)


def test_fix_before_merge_is_rejected():
    prs, commits, links = frames()
    links.loc[0, "fix_date"] = T("2025-05-01")
    valid, _ = rq1_data.valid_links(prs, commits, links, followup_days=180)
    assert "f1" not in set(valid["fix_sha"])


def synthetic(or_true=2.0, n_repos=12, n=300, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for r in range(n_repos):
        base = rng.normal(-2, 0.5)
        for i in range(n):
            agent = int(rng.random() < 0.3)
            add = int(rng.lognormal(4, 1))
            logit = base + np.log(or_true) * agent + 0.2 * np.log1p(add)
            rows.append({"repo": f"r{r}", "number": i, "is_agent": agent, "additions": add,
                         "changed_files": max(1, add // 40), "author_prior_prs": int(rng.integers(0, 50)),
                         "bug_inducing": int(rng.random() < 1 / (1 + np.exp(-logit)))})
    return pd.DataFrame(rows)


def test_gee_recovers_simulated_effect():
    row = rq1.agent_or(synthetic(or_true=2.0))
    assert 1.5 < row["odds_ratio"] < 2.7
    assert row["p_value"] < 0.001


def test_gee_no_effect():
    row = rq1.agent_or(synthetic(or_true=1.0, seed=3))
    assert row["ci_low"] < 1 < row["ci_high"]


def test_cmh_agrees_with_gee():
    df = synthetic(or_true=2.0, seed=5)
    assert rq1.cmh(df)["odds_ratio"] == pytest.approx(rq1.agent_or(df)["odds_ratio"], rel=0.25)


def test_pure_agent_prs():
    df = pd.DataFrame({"repo": ["o/r"] * 3, "number": [1, 2, 3], "signal": ["author", "author", "branch"]})
    commits = pd.DataFrame({"repo": ["o/r"] * 4, "number": [1, 2, 2, 3],
                            "author_login": ["Copilot", "Copilot", "alice", "bob"]})
    assert list(rq1.pure_agent_prs(df, commits)) == [True, False, False]
