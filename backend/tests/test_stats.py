import pytest

from explorer.stats import wilson


def test_empty_sample_has_no_interval():
    assert wilson(0, 0) is None


def test_matches_published_study_interval():
    low, high = wilson(19, 40)
    assert round(low, 2) == 0.33
    assert round(high, 2) == 0.63


def test_zero_hits_starts_at_zero():
    low, high = wilson(0, 40)
    assert low == 0.0
    assert high == pytest.approx(0.0876, abs=1e-3)


def test_interval_contains_point_estimate():
    for hits in range(0, 11):
        low, high = wilson(hits, 10)
        assert low <= hits / 10 <= high
