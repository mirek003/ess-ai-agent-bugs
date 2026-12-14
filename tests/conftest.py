"""Make the pipeline scripts importable (they live in scripts/ and some start with a digit)."""
import importlib
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))


def load(name):
    return importlib.import_module(name)


class GitRepo:
    """Tiny throw-away git repository for SZZ / release tests."""

    def __init__(self, path):
        self.path = path
        self.run("init", "-q", "-b", "main")
        self.run("config", "user.email", "t@example.com")
        self.run("config", "user.name", "Test")

    def run(self, *args):
        return subprocess.run(["git", "-C", str(self.path), *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, files, message, date="2025-06-01T12:00:00"):
        for name, content in files.items():
            p = self.path / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            self.run("add", name)
        env_date = ["-c", f"user.name=Test"]
        subprocess.run(["git", "-C", str(self.path), *env_date, "commit", "-q", "-m", message,
                        "--date", date], check=True, capture_output=True,
                       env={**__import__("os").environ, "GIT_COMMITTER_DATE": date})
        return self.run("rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path):
    return GitRepo(tmp_path)
