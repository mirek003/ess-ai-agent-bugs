"""PR classification into agent / bot / excluded / human (common.Classifier)."""
import pytest

from conftest import load

common = load("common")


def pr(login="alice", typename="User", branch="feature/x", title="Add feature", body="", messages=()):
    return {"author": {"login": login, "__typename": typename}, "headRefName": branch,
            "title": title, "body": body,
            "commits": {"nodes": [{"commit": {"message": m}} for m in messages]}}


@pytest.fixture(scope="module")
def clf():
    return common.Classifier()


@pytest.mark.parametrize("kwargs, expected", [
    (dict(login="Copilot", typename="Bot"), ("agent", "copilot", "author")),
    (dict(login="copilot-swe-agent[bot]", typename="Bot"), ("agent", "copilot", "author")),
    (dict(login="devin-ai-integration[bot]", typename="Bot"), ("agent", "devin", "author")),
    (dict(branch="codex/fix-login"), ("agent", "codex", "branch")),
    (dict(branch="cursor/refactor-api"), ("agent", "cursor", "branch")),
    (dict(body="Summary\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)"),
     ("agent", "claude_code", "body")),
    (dict(messages=["fix x\n\nCo-Authored-By: Claude <noreply@anthropic.com>"]),
     ("agent", "claude_code", "commit")),
    (dict(body="https://chatgpt.com/codex/tasks/abc"), ("agent", "codex", "body")),
    (dict(login="dependabot[bot]", typename="Bot"), ("bot", "", "bot")),
    (dict(login="renovate", typename="User"), ("bot", "", "bot")),
    (dict(body="I used ChatGPT to draft this"), ("excluded", "", "ai_mention")),
    (dict(messages=["refactor with Copilot help"]), ("excluded", "", "ai_mention")),
    (dict(title="Fix cursor position in editor"), ("human", "", "")),   # 'cursor' alone is not AI
    (dict(), ("human", "", "")),
])
def test_classify(clf, kwargs, expected):
    assert clf.classify(pr(**kwargs)) == expected


def test_author_signal_wins_over_branch(clf):
    assert clf.classify(pr(login="Copilot", typename="Bot", branch="codex/x"))[1] == "copilot"


def test_missing_author_is_human(clf):
    p = pr()
    p["author"] = None
    assert clf.classify(p)[0] == "human"


def test_norm_login():
    assert common.norm_login("Copilot[bot]") == "copilot"
    assert common.norm_login(None) == ""
