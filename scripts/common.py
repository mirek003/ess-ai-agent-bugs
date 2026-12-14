"""Shared helpers: configuration, paths, GitHub API access, PR classification, git."""
import json
import os
import re
import subprocess
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
REPOS = DATA / "repos"
RESULTS = ROOT / "results"
for _d in (RAW, PROCESSED, REPOS, RESULTS):
    _d.mkdir(parents=True, exist_ok=True)

API = "https://api.github.com"


# --------------------------------------------------------------------------- config

def load_yaml(name):
    with open(CONFIG / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def to_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def selection():
    cfg = load_yaml("selection.yaml")
    for key in ("window_start", "window_end", "cutoff_date"):
        cfg[key] = to_date(cfg[key])
    if (cfg["cutoff_date"] - cfg["window_end"]).days < cfg["followup_days"]:
        sys.exit("selection.yaml: window_end + followup_days must not exceed cutoff_date")
    return cfg


def parse_ts(value):
    """ISO-8601 timestamp from GitHub/git -> aware datetime (UTC)."""
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def repo_slug(full_name):
    return full_name.replace("/", "__")


def update_funnel(steps):
    """Record selection funnel counts (step name -> count) in data/processed/funnel.json."""
    path = PROCESSED / "funnel.json"
    funnel = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    funnel.update(steps)
    path.write_text(json.dumps(funnel, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------- GitHub API

_session = None


def _load_dotenv():
    """Read KEY=VALUE lines from .env (git-ignored) into the environment."""
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"'))


def session():
    global _session
    if _session is None:
        _load_dotenv()
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("Set the GITHUB_TOKEN environment variable first (see README).")
        _session = requests.Session()
        _session.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "ess-msr-study",
        })
    return _session


def _wait_for_reset(resp):
    retry_after = resp.headers.get("Retry-After")
    reset = resp.headers.get("X-RateLimit-Reset")
    if retry_after:
        wait = int(retry_after)
    elif reset:
        wait = max(int(reset) - int(time.time()), 0) + 2
    else:
        wait = 60
    print(f"  rate limited, sleeping {wait}s", file=sys.stderr)
    time.sleep(wait)


def _is_rate_limited(resp):
    return resp.status_code in (403, 429) and (
        resp.headers.get("X-RateLimit-Remaining") == "0"
        or resp.headers.get("Retry-After")
        or "rate limit" in resp.text.lower()
    )


def rest_get(path, params=None, max_retries=8):
    for attempt in range(max_retries):
        resp = session().get(API + path, params=params, timeout=60)
        if resp.status_code == 200:
            return resp.json()
        if _is_rate_limited(resp):
            _wait_for_reset(resp)
            continue
        if resp.status_code in (500, 502, 503, 504):
            time.sleep(5 * (attempt + 1))
            continue
        raise RuntimeError(f"GET {path} {params} -> {resp.status_code}: {resp.text[:300]}")
    raise RuntimeError(f"GET {path} failed after {max_retries} retries")


def graphql(query, variables=None, max_retries=8):
    for attempt in range(max_retries):
        resp = session().post(API + "/graphql",
                              json={"query": query, "variables": variables or {}},
                              timeout=120)
        if _is_rate_limited(resp):
            _wait_for_reset(resp)
            continue
        if resp.status_code in (500, 502, 503, 504):
            time.sleep(5 * (attempt + 1))
            continue
        if resp.status_code != 200:
            raise RuntimeError(f"GraphQL -> {resp.status_code}: {resp.text[:300]}")
        try:
            body = resp.json()
        except ValueError:  # empty/HTML body when GitHub times out the query
            print("  GraphQL returned a non-JSON body, retrying", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
            continue
        errors = body.get("errors")
        if errors:
            if any(e.get("type") in ("RATE_LIMITED", "RATE_LIMIT") for e in errors):
                _wait_for_reset(resp)
                continue
            if body.get("data") is None:
                raise RuntimeError(f"GraphQL errors: {errors}")
            # partial data (e.g. a deleted repository): report and continue
            print(f"  GraphQL warning: {errors[0].get('message')}", file=sys.stderr)
        return body["data"]
    raise RuntimeError(f"GraphQL failed after {max_retries} retries")


# --------------------------------------------------------------------------- classification

def norm_login(login):
    login = (login or "").lower()
    return login[:-5] if login.endswith("[bot]") else login


class Classifier:
    """Assigns each PR to group agent / human / bot / excluded (human PR mentioning AI)."""

    def __init__(self):
        cfg = load_yaml("agents.yaml")
        self.agents = {}
        for name, spec in cfg["agents"].items():
            self.agents[name] = {
                "logins": {norm_login(x) for x in spec.get("author_logins", [])},
                "branches": tuple(spec.get("branch_prefixes", [])),
                "body": [re.compile(p) for p in spec.get("body_patterns", [])],
                "commit": [re.compile(p) for p in spec.get("commit_patterns", [])],
            }
        self.agent_logins = set().union(*(a["logins"] for a in self.agents.values()))
        self.other_bots = {norm_login(x) for x in cfg.get("other_bots", [])}
        self.ai_mention = re.compile(cfg["ai_mention_pattern"])

    def classify(self, pr):
        author = pr.get("author") or {}
        login = norm_login(author.get("login"))
        branch = pr.get("headRefName") or ""
        text = (pr.get("title") or "") + "\n" + (pr.get("body") or "")
        messages = [n["commit"]["message"] or "" for n in (pr.get("commits") or {}).get("nodes", [])]

        for name, a in self.agents.items():
            if login in a["logins"]:
                return "agent", name, "author"
        for name, a in self.agents.items():
            if a["branches"] and branch.startswith(a["branches"]):
                return "agent", name, "branch"
            if any(p.search(text) for p in a["body"]):
                return "agent", name, "body"
            if any(p.search(m) for p in a["commit"] for m in messages):
                return "agent", name, "commit"
        if author.get("__typename") == "Bot" or login in self.other_bots:
            return "bot", "", "bot"
        if self.ai_mention.search(text) or any(self.ai_mention.search(m) for m in messages):
            return "excluded", "", "ai_mention"
        return "human", "", ""


# --------------------------------------------------------------------------- git

def git(repo_dir, *args, check=True):
    proc = subprocess.run(["git", "-C", str(repo_dir), "-c", "core.quotepath=false", *args],
                          capture_output=True, encoding="utf-8", errors="replace")
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])}... failed: {proc.stderr.strip()[:300]}")
    return proc.stdout
