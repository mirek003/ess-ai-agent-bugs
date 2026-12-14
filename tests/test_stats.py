"""Effect sizes and agreement (stats_utils)."""
import numpy as np
import pytest

from conftest import load

su = load("stats_utils")


def naive_delta(a, b):
    return (sum(int(x > y) - int(x < y) for x in a for y in b)) / (len(a) * len(b))


@pytest.mark.parametrize("seed", range(5))
def test_cliffs_delta_matches_bruteforce(seed):
    rng = np.random.default_rng(seed)
    a, b = rng.integers(0, 6, 40), rng.integers(0, 6, 55)   # many ties
    assert su.cliffs_delta(a, b) == pytest.approx(naive_delta(a, b))


def test_cliffs_delta_extremes():
    assert su.cliffs_delta([5, 6], [1, 2]) == 1
    assert su.cliffs_delta([1, 2], [5, 6]) == -1
    assert np.isnan(su.cliffs_delta([], [1]))


def test_kappa_perfect_and_chance():
    assert su.cohen_kappa(list("aabbc"), list("aabbc")) == pytest.approx(1)
    # classic textbook example: po = 0.7, pe = 0.5 -> kappa = 0.4
    r1 = ["y"] * 25 + ["n"] * 25
    r2 = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    assert su.cohen_kappa(r1, r2) == pytest.approx(0.4)


def test_weighted_kappa_penalises_far_disagreement_more():
    truth = ["S1", "S2", "S3", "S4"] * 10
    near = ["S2", "S2", "S3", "S4"] * 10
    far = ["S4", "S2", "S3", "S4"] * 10
    w = ["S1", "S2", "S3", "S4"]
    assert su.cohen_kappa(truth, near, weights=w) > su.cohen_kappa(truth, far, weights=w)


def test_kappa_rejects_bad_input():
    with pytest.raises(ValueError):
        su.cohen_kappa([], [])
