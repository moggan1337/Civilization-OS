"""Tests for the numerical helpers."""

from civos.utils import clamp, gini, mean, percentile, growth_rate, safe_div


def test_clamp_bounds():
    assert clamp(5, 0, 10) == 5
    assert clamp(-1, 0, 10) == 0
    assert clamp(11, 0, 10) == 10


def test_gini_perfect_equality_is_zero():
    assert gini([1, 1, 1, 1]) == 0.0


def test_gini_extreme_inequality_approaches_one():
    # One person holds everything: Gini -> (n-1)/n.
    g = gini([0, 0, 0, 100])
    assert 0.7 < g < 1.0


def test_gini_handles_empty_and_zero():
    assert gini([]) == 0.0
    assert gini([0, 0, 0]) == 0.0


def test_mean_empty():
    assert mean([]) == 0.0
    assert mean([2, 4]) == 3.0


def test_percentile():
    data = [1, 2, 3, 4, 5]
    assert percentile(data, 0) == 1
    assert percentile(data, 100) == 5
    assert percentile(data, 50) == 3


def test_safe_div_and_growth():
    assert safe_div(1, 0, default=-1) == -1
    assert growth_rate(110, 100) == 0.1
    assert growth_rate(100, 0) == 0.0
