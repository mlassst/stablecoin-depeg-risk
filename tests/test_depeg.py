import numpy as np

from src.calibration import fit_hawkes, fit_lognormal, hawkes_log_likelihood
from src.depeg import simulate_path
from src.withdrawals import simulate_hawkes_times

CASH = [{"name": "cash", "amount": 10.0, "haircut": 0.0, "impact": 0.0, "delay": 0, "reflexive": 0.0}]


def test_no_withdrawals_no_depeg():
    ruin_day, min_price = simulate_path(CASH, 10.0, np.zeros(5))
    assert ruin_day is None and min_price == 1.0


def test_fully_backed_cash_never_depegs():
    ruin_day, min_price = simulate_path(CASH, 10.0, np.array([3.0, 3.0, 3.0, 3.0]))
    assert ruin_day is None and np.isclose(min_price, 1.0)


def test_undercollateralised_issuer_is_ruined():
    ruin_day, min_price = simulate_path(CASH, 12.0, np.array([5.0, 5.0, 5.0]))
    assert ruin_day == 2  # day 0 and day 1 are paid in full
    assert min_price == 0.0


def test_hawkes_likelihood_reduces_to_poisson():
    times = np.array([0.5, 1.2, 3.0])
    expected = 3 * np.log(2.0) - 2.0 * 5.0
    assert np.isclose(hawkes_log_likelihood(times, 2.0, 0.0, 1.0, 5.0), expected)


def test_hawkes_fit_recovers_branching_ratio():
    rng = np.random.default_rng(3)
    times = simulate_hawkes_times(1.0, 0.6, 1.0, 2000.0, rng)
    fit = fit_hawkes(times, 2000.0)
    assert abs(fit["branching_ratio"] - 0.6) < 0.1


def test_lognormal_fit_recovers_parameters():
    rng = np.random.default_rng(4)
    fit = fit_lognormal(rng.lognormal(-2.0, 0.8, 20_000))
    assert abs(fit["mu"] + 2.0) < 0.02 and abs(fit["sigma"] - 0.8) < 0.02


def test_implied_branching_ratio_round_trip():
    from src.calibration import implied_branching_ratio
    from src.withdrawals import hawkes_expected_count_finite
    n = implied_branching_ratio(3.0, 1.0, 8.0)
    assert np.isclose(hawkes_expected_count_finite(1.0, n, 1.0, 8.0), 24.0)


def test_mica_tranches_sum_to_supply():
    from src.reserves import mica_tranches
    tbill = {"haircut": 0.0, "impact": 0.0, "delay": 1, "reflexive": 0.0}
    cash = {"haircut": 0.0, "impact": 0.0, "delay": 0, "reflexive": 0.0}
    tranches = mica_tranches(40.0, 0.3, 5, 1, 0.5, tbill, cash)
    assert np.isclose(sum(t["amount"] for t in tranches), 40.0)
    assert tranches[-1]["haircut"] == 0.5
