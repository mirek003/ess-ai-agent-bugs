"""B-SZZ on a synthetic git history (05_szz.py)."""
import re

import pytest

from conftest import load

szz = load("05_szz")
common = load("common")


@pytest.fixture(scope="module")
def cfg():
    return common.selection()


@pytest.fixture(scope="module")
def excl(cfg):
    return re.compile(cfg["exclude_path_pattern"])


def test_to_ranges():
    assert szz.to_ranges([5, 1, 2, 3, 7, 8]) == [(1, 3), (5, 5), (7, 8)]
    assert szz.to_ranges([4]) == [(4, 4)]


@pytest.mark.parametrize("line, useless", [
    ("", True), ("   ", True), ("# comment", True), ("// comment", True), (" * doc", True),
    ("x = 1", False), ("return a + b", False),
])
def test_is_useless(line, useless):
    assert szz.is_useless(line) is useless


@pytest.mark.parametrize("path, source", [
    ("src/app.py", True), ("lib/index.ts", True), ("src/App.tsx", True),
    ("tests/test_app.py", False), ("src/app.test.ts", False), ("docs/conf.py", False),
    ("README.md", False), ("node_modules/x/index.js", False), ("pkg/server_test.go", False),
])
def test_is_source(cfg, excl, path, source):
    assert szz.is_source(path, cfg, excl) is source


def test_fix_is_traced_to_inducing_commit(repo, cfg, excl):
    base = repo.commit({"src/calc.py": "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a + b\n"},
                       "initial", "2025-05-02T10:00:00")
    inducing = repo.commit({"src/calc.py": "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n"
                                           "    # subtract\n    return a + b + 0\n"},
                           "change sub", "2025-05-10T10:00:00")
    fix = repo.commit({"src/calc.py": "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n"
                                      "    # subtract two numbers\n    return a - b\n"},
                      "fix wrong subtraction", "2025-06-01T10:00:00")
    lines = szz.deleted_lines(repo.path, f"{fix}^", fix, cfg, excl)
    # the comment change is ignored, only the meaningful line is used
    assert lines == {"src/calc.py": [7]}
    blamed = szz.blame(repo.path, f"{fix}^", "src/calc.py", lines["src/calc.py"])
    assert blamed == {7: inducing}
    assert base not in blamed.values()


def test_whitespace_only_change_is_not_blamed(repo, cfg, excl):
    repo.commit({"src/a.py": "x = 1\ny = 2\n"}, "initial")
    fix = repo.commit({"src/a.py": "x = 1\ny =  2\n"}, "fix spacing")
    assert szz.deleted_lines(repo.path, f"{fix}^", fix, cfg, excl) == {}


def test_test_files_are_ignored(repo, cfg, excl):
    repo.commit({"tests/test_a.py": "assert 1\n", "src/a.py": "x = 1\n"}, "initial")
    fix = repo.commit({"tests/test_a.py": "assert 2\n", "src/a.py": "x = 1\n"}, "fix test")
    assert szz.deleted_lines(repo.path, f"{fix}^", fix, cfg, excl) == {}


@pytest.mark.parametrize("text, is_fix", [
    ("Fix crash when list is empty", True),
    ("fix: handle null user", True),
    ("Bug in date parsing", True),
    ("Fix typo in README", False),
    ("fix lint", False),
    ("fix the tests", False),
    ("Add dark mode", False),
])
def test_fix_keywords(cfg, text, is_fix):
    fix_re, excl_re = re.compile(cfg["fix_keywords"]), re.compile(cfg["fix_exclude"])
    assert (bool(fix_re.search(text)) and not excl_re.search(text)) is is_fix


@pytest.mark.parametrize("label, bug", [("bug", True), ("type: bug", True), ("Regression", True),
                                        ("crash", True), ("debug-tools", False), ("enhancement", False)])
def test_bug_label_pattern(cfg, label, bug):
    assert bool(re.search(cfg["bug_labels_pattern"], label)) is bug
