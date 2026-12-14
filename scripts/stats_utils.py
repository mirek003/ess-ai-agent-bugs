"""Effect sizes and agreement measures shared by the analysis scripts."""
import numpy as np


def cliffs_delta(a, b):
    """Cliff's delta: P(a > b) - P(a < b), computed with sorting (O(n log n))."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) == 0 or len(b) == 0:
        return float("nan")
    b_sorted = np.sort(b)
    greater = np.searchsorted(b_sorted, a, side="left").sum()
    less = len(b) * len(a) - np.searchsorted(b_sorted, a, side="right").sum()
    return float((greater - less) / (len(a) * len(b)))


def cohen_kappa(r1, r2, weights=None):
    """Cohen's kappa of two raters. `weights` = ordered category list -> linearly weighted kappa."""
    r1, r2 = list(r1), list(r2)
    if len(r1) != len(r2) or not r1:
        raise ValueError("ratings must be non-empty and of equal length")
    cats = list(weights) if weights else sorted(set(r1) | set(r2))
    idx = {c: i for i, c in enumerate(cats)}
    k = len(cats)
    obs = np.zeros((k, k))
    for x, y in zip(r1, r2):
        obs[idx[x], idx[y]] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0))
    if weights:
        w = np.abs(np.subtract.outer(np.arange(k), np.arange(k))) / max(k - 1, 1)
    else:
        w = 1 - np.eye(k)
    denom = (w * exp).sum()
    return float(1 - (w * obs).sum() / denom) if denom else 1.0
