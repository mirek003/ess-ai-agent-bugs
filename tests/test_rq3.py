"""RQ3: review-comment classification, caught defects and post-release bugs (11_rq3_detection.py)."""
import pytest

from conftest import load

rq3 = load("11_rq3_detection")


@pytest.fixture(scope="module")
def clf():
    return rq3.ReviewClassifier()


@pytest.mark.parametrize("body, defect", [
    ("This will crash when `user` is null.", True),
    ("I think this is wrong: the loop never ends -> infinite loop", True),
    ("Tests are failing on CI after this change", True),
    ("Missing await here, the promise is not handled", True),
    ("nit: rename this variable", False),
    ("LGTM, thanks!", False),
    ("Could you add a docstring?", False),
    ("> this throws an error\nAgreed, I will keep it as is", False),   # only quoted text
    ("Suggestion:\n```suggestion\nthrow new Error('x')\n```", False),  # only a code block
])
def test_is_defect(clf, body, defect):
    assert clf.is_defect(body) is defect


def test_reviewer_kind(clf):
    assert clf.reviewer_kind({"login": "bob", "__typename": "User"}, "alice") == "human"
    assert clf.reviewer_kind({"login": "alice", "__typename": "User"}, "alice") is None   # PR author
    assert clf.reviewer_kind({"login": "coderabbitai[bot]", "__typename": "Bot"}, "alice") == "ai_bot"
    assert clf.reviewer_kind({"login": "vercel[bot]", "__typename": "Bot"}, "alice") is None
    assert clf.reviewer_kind({"login": "unknown-ci", "__typename": "Bot"}, "alice") is None
    assert clf.reviewer_kind(None, "alice") is None


def make_pr(comment_time, commit_times, body="This is wrong, it returns null"):
    return {
        "author": {"login": "Copilot"},
        "reviews": {"nodes": [{"author": {"login": "bob", "__typename": "User"}, "state": "APPROVED",
                               "body": "", "submittedAt": "2025-06-03T00:00:00Z"}]},
        "reviewThreads": {"nodes": [{"path": "a.py", "comments": {"nodes": [
            {"author": {"login": "bob", "__typename": "User"}, "body": body, "createdAt": comment_time}]}}]},
        "comments": {"nodes": [{"author": {"login": "vercel", "__typename": "Bot"}, "body": "Deployed",
                                "createdAt": comment_time}]},
        "commits": {"nodes": [{"commit": {"committedDate": t}} for t in commit_times]},
    }


def test_caught_when_commit_follows_defect_comment(clf):
    feats, rows = rq3.pr_review_features(
        make_pr("2025-06-01T10:00:00Z", ["2025-06-01T09:00:00Z", "2025-06-02T09:00:00Z"]), clf)
    assert feats["caught_human"] == 1 and feats["defect_comments"] == 1
    assert feats["reviewer_comments"] == 1          # the CI bot comment is not counted
    assert feats["human_reviewers"] == 1 and feats["approvals"] == 1


def test_not_caught_without_follow_up_commit(clf):
    feats, _ = rq3.pr_review_features(make_pr("2025-06-01T10:00:00Z", ["2025-06-01T09:00:00Z"]), clf)
    assert feats["defect_comments"] == 1 and feats["caught_human"] == 0


def test_post_release_detection(repo, monkeypatch):
    monkeypatch.setattr(rq3, "REPOS", repo.path.parent)
    monkeypatch.setattr(rq3, "repo_slug", lambda full: repo.path.name)
    repo.commit({"src/a.py": "x = 1\n"}, "initial", "2025-05-01T00:00:00")
    inducing = repo.commit({"src/a.py": "x = 2\n"}, "feature", "2025-05-02T00:00:00")
    repo.run("tag", "v1.0")                                     # released with the bug
    fix1 = repo.commit({"src/a.py": "x = 3\n"}, "fix", "2025-05-03T00:00:00")
    inducing2 = repo.commit({"src/b.py": "y = 2\n"}, "feature 2", "2025-05-04T00:00:00")
    fix2 = repo.commit({"src/b.py": "y = 3\n"}, "fix 2", "2025-05-05T00:00:00")   # fixed before a release
    repo.run("tag", "v1.1")
    cache = {}
    assert rq3.released_before_fix("o/r", inducing, fix1, cache) is True
    assert rq3.released_before_fix("o/r", inducing2, fix2, cache) is False
