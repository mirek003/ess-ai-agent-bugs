"""Study parameters are consistent and every regular expression compiles."""
import re
from datetime import timedelta

from conftest import load

common = load("common")


def test_follow_up_fits_before_cutoff():
    cfg = common.selection()
    assert cfg["window_start"] < cfg["window_end"]
    assert cfg["window_end"] + timedelta(days=cfg["followup_days"]) <= cfg["cutoff_date"]


def test_all_patterns_compile():
    sel = common.load_yaml("selection.yaml")
    for k in ("bug_labels_pattern", "fix_keywords", "fix_exclude", "exclude_path_pattern"):
        re.compile(sel[k])
    agents = common.load_yaml("agents.yaml")
    re.compile(agents["ai_mention_pattern"])
    for spec in agents["agents"].values():
        for p in spec.get("body_patterns", []) + spec.get("commit_patterns", []):
            re.compile(p)
    review = common.load_yaml("review.yaml")
    re.compile(review["defect_pattern"])
    re.compile(review["exclude_pattern"])


def test_aidev_names_map_to_known_agents():
    agents = common.load_yaml("agents.yaml")
    assert set(agents["aidev_agent_names"].values()) <= set(agents["agents"])


def test_seed_is_fixed():
    assert isinstance(common.load_yaml("selection.yaml")["random_seed"], int)
