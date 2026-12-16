import numpy as np

from src.withdrawals import (daily_totals, hawkes_expected_count,
                             simulate_hawkes_times, simulate_poisson_times)


def test_poisson_mean_count():
    rng = np.random.default_rng(0)
    counts = [len(simulate_poisson_times(4.0, 10.0, rng)) for _ in range(2000)]
    assert abs(np.mean(counts) - 40.0) < 1.0


def test_hawkes_mean_count_matches_branching_formula():
    rng = np.random.default_rng(1)
    mu, alpha, beta, horizon = 2.0, 1.0, 2.0, 200.0
    counts = [len(simulate_hawkes_times(mu, alpha, beta, horizon, rng)) for _ in range(300)]
    expected = hawkes_expected_count(mu, alpha, beta, horizon)
    assert abs(np.mean(counts) / expected - 1.0) < 0.05


def test_hawkes_without_excitation_is_poisson():
    rng = np.random.default_rng(2)
    counts = [len(simulate_hawkes_times(3.0, 0.0, 1.0, 10.0, rng)) for _ in range(2000)]
    assert abs(np.mean(counts) - 30.0) < 1.0


def test_daily_totals_bins_by_day():
    totals = daily_totals(np.array([0.2, 0.9, 2.5]), np.array([1.0, 2.0, 5.0]), 4)
    assert np.allclose(totals, [3.0, 0.0, 5.0, 0.0])
