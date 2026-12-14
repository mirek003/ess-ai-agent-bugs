"""RQ2: rule-based bug type and severity coding (09_rq2_bug_types.py)."""
import pandas as pd
import pytest

from conftest import load

common = load("common")
rq2 = load("09_rq2_bug_types")


@pytest.fixture(scope="module")
def clf():
    return rq2.BugClassifier()


@pytest.mark.parametrize("text, expected", [
    ("Fix XSS when rendering user markdown", "security"),
    ("fix: memory leak in event listener cleanup", "memory/resource"),
    ("Fix race condition between save and reload", "concurrency"),
    ("fix slow query causing timeout on dashboard", "performance"),
    ("fix: bump zod to resolve incompatible peer dependency", "dependency"),
    ("Fix tsconfig path so the build passes", "configuration/build"),
    ("fix TypeError: x is not a function", "API misuse / type error"),
    ("Handle empty list when no results are returned", "edge case / validation"),
    ("Fix button alignment in settings modal", "UI/UX"),
    ("Fix wrong total in invoice calculation", "functional/logic"),
])
def test_bug_type(clf, text, expected):
    assert clf.bug_type(text) == expected


def test_type_from_files_when_text_is_generic(clf):
    assert clf.bug_type("fix", ["src/styles/main.css"]) == "UI/UX"
    assert clf.bug_type("fix", ["package.json", "tsconfig.json"]) == "configuration/build"
    assert clf.bug_type("fix", ["src/a.py", "main.css"]) == "functional/logic"


@pytest.mark.parametrize("text, labels, expected", [
    ("Fix crash on startup", [], ("S1", "keyword")),
    ("Fix typo in error tooltip", [], ("S4", "keyword")),
    ("Fix wrong value in edge case", [], ("S3", "keyword")),
    ("Fix wrong total", [], ("S2", "default")),
    ("Fix wrong total", ["priority: high"], ("S2", "label")),
    ("Fix typo", ["P0"], ("S1", "label")),                # labels win over keywords
    ("Fix something", ["severity: minor"], ("S3", "label")),
    ("Fix something", ["highlight"], ("S2", "default")),  # 'high' must be a whole word
])
def test_severity(clf, text, labels, expected):
    assert clf.severity(text, labels) == expected


def test_compare_detects_different_distributions():
    bugs = pd.DataFrame({
        "group": ["agent"] * 100 + ["human"] * 100,
        "t": ["UI/UX"] * 70 + ["functional/logic"] * 30 + ["UI/UX"] * 30 + ["functional/logic"] * 70,
        "s": ["S4"] * 60 + ["S2"] * 40 + ["S4"] * 20 + ["S2"] * 80,
    })
    key, per_type, sev = rq2.compare(bugs, "t", "s")
    assert key["p_chi2"] < 0.001 and key["cramers_v"] > 0.3
    assert key["p_severity"] < 0.001 and key["cliffs_delta"] > 0   # agent bugs less severe
    assert per_type.set_index("type").loc["UI/UX", "agent_share"] == pytest.approx(0.7)
    assert sev.loc["S4", "agent"] == pytest.approx(0.6)


def test_taxonomy_matches_protocol():
    cfg = common.load_yaml("bug_taxonomy.yaml")
    names = {t["name"] for t in cfg["types"]} | {cfg["default_type"]}
    assert len(names) == 10
    assert set(cfg["severity_labels"]) == {"S1", "S2", "S3", "S4"}
