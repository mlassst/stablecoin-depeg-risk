import numpy as np
from scipy.optimize import minimize


def fit_lognormal(sizes):
    logs = np.log(sizes)
    return {"mu": logs.mean(), "sigma": logs.std(ddof=0)}


def hill_estimator(sizes, k):
    # Tail index from the k largest observations; small values mean heavy tails.
    ordered = np.sort(sizes)[::-1]
    return 1.0 / np.mean(np.log(ordered[:k] / ordered[k]))


def hawkes_log_likelihood(times, mu, alpha, beta, horizon):
    # Recursive form for the exponential kernel: O(n) instead of O(n^2).
    log_lik = 0.0
    recursion = 0.0
    for i, t in enumerate(times):
        if i > 0:
            recursion = np.exp(-beta * (t - times[i - 1])) * (1.0 + recursion)
        log_lik += np.log(mu + alpha * recursion)
    compensator = mu * horizon + alpha / beta * np.sum(1.0 - np.exp(-beta * (horizon - times)))
    return log_lik - compensator


def fit_hawkes(times, horizon, start=(1.0, 0.5, 1.0)):
    def negative_log_lik(log_params):
        mu, alpha, beta = np.exp(log_params)
        return -hawkes_log_likelihood(times, mu, alpha, beta, horizon)

    # Optimise on the log scale so the parameters stay positive.
    result = minimize(negative_log_lik, np.log(start), method="Nelder-Mead",
                      options={"maxiter": 5000, "xatol": 1e-6, "fatol": 1e-6})
    mu, alpha, beta = np.exp(result.x)
    return {"mu": mu, "alpha": alpha, "beta": beta, "branching_ratio": alpha / beta}


def poisson_rate_from_active_days(share_active):
    # P(no event in a day) = exp(-lambda). Treats each daily net redemption as
    # one event, the finest resolution the public data allows.
    return -np.log(1.0 - share_active)


def implied_branching_ratio(target_ratio, beta, horizon):
    """Branching ratio n such that E[N_T] under Hawkes is target_ratio times the Poisson mean."""
    from scipy.optimize import brentq
    from src.withdrawals import hawkes_expected_count_finite

    def gap(n):
        return hawkes_expected_count_finite(1.0, n * beta, beta, horizon) / horizon - target_ratio

    return brentq(gap, 0.0, 0.999) if gap(0.999) > 0 else brentq(gap, 1.001, 5.0)
