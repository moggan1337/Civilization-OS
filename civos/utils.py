"""Small numerical helpers shared across the engine.

Kept dependency-free on purpose: Civilization-OS runs on a stock Python
install, so we implement the handful of statistics we need rather than
pulling in numpy.
"""

from __future__ import annotations

from typing import Iterable, Sequence


def clamp(value: float, low: float, high: float) -> float:
    """Constrain ``value`` to the inclusive ``[low, high]`` range."""
    if value < low:
        return low
    if value > high:
        return high
    return value


def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation between ``a`` and ``b`` by fraction ``t``."""
    return a + (b - a) * t


def mean(values: Sequence[float]) -> float:
    """Arithmetic mean, returning 0.0 for an empty sequence."""
    if not values:
        return 0.0
    return sum(values) / len(values)


def weighted_mean(values: Sequence[float], weights: Sequence[float]) -> float:
    """Weighted mean of ``values``; falls back to 0.0 if weights sum to 0."""
    total_w = sum(weights)
    if total_w <= 0:
        return 0.0
    return sum(v * w for v, w in zip(values, weights)) / total_w


def gini(values: Iterable[float]) -> float:
    """Gini coefficient of a distribution (0 = equal, 1 = maximally unequal).

    Negative values are floored at 0 (you cannot owe "negative wealth"
    in this model). Returns 0.0 for an empty or all-zero distribution.
    """
    xs = sorted(max(0.0, v) for v in values)
    n = len(xs)
    total = sum(xs)
    if n == 0 or total == 0:
        return 0.0
    # Using the relative-mean-absolute-difference formulation.
    cumulative = 0.0
    for i, x in enumerate(xs, start=1):
        cumulative += i * x
    return (2.0 * cumulative) / (n * total) - (n + 1.0) / n


def percentile(values: Sequence[float], q: float) -> float:
    """Return the ``q``-th percentile (0..100) using linear interpolation."""
    if not values:
        return 0.0
    xs = sorted(values)
    if q <= 0:
        return xs[0]
    if q >= 100:
        return xs[-1]
    rank = (q / 100.0) * (len(xs) - 1)
    lo = int(rank)
    hi = min(lo + 1, len(xs) - 1)
    frac = rank - lo
    return lerp(xs[lo], xs[hi], frac)


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Divide, returning ``default`` when the denominator is ~zero."""
    if abs(denominator) < 1e-12:
        return default
    return numerator / denominator


def growth_rate(current: float, previous: float) -> float:
    """Fractional growth from ``previous`` to ``current`` (0.0 if undefined)."""
    if abs(previous) < 1e-12:
        return 0.0
    return (current - previous) / previous
