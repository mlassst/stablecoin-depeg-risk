import numpy as np


def simulate_poisson_times(rate, horizon, rng):
    n = rng.poisson(rate * horizon)
    return np.sort(rng.uniform(0.0, horizon, n))


def simulate_hawkes_times(mu, alpha, beta, horizon, rng):
    # Ogata thinning. With an exponential kernel the intensity only decays
    # between events, so its current value is a valid upper bound.
    times = []
    t = 0.0
    excitation = 0.0
    while True:
        bound = mu + excitation
        wait = rng.exponential(1.0 / bound)
        t += wait
        if t > horizon:
            break
        excitation *= np.exp(-beta * wait)
        if rng.uniform() * bound <= mu + excitation:
            times.append(t)
            excitation += alpha
    return np.array(times)


def simulate_arrival_times(arrival, horizon, rng):
    if arrival["model"] == "poisson":
        return simulate_poisson_times(arrival["rate"], horizon, rng)
    if arrival["model"] == "hawkes":
        return simulate_hawkes_times(arrival["mu"], arrival["alpha"], arrival["beta"], horizon, rng)
    raise ValueError(f"unknown arrival model: {arrival['model']}")


def simulate_sizes(n, size_params, rng):
    return rng.lognormal(size_params["mu"], size_params["sigma"], n)


def hawkes_expected_count(mu, alpha, beta, horizon):
    # Stationary approximation: each event triggers alpha/beta children on average.
    return mu * horizon / (1.0 - alpha / beta)


def daily_totals(times, sizes, horizon_days):
    days = np.floor(times).astype(int)
    return np.bincount(days, weights=sizes, minlength=horizon_days)[:horizon_days]


def hawkes_expected_count_finite(mu, alpha, beta, horizon):
    # E[lambda_t] solves m' = beta*mu - (beta - alpha) m with m(0) = mu;
    # integrating gives the mean count. Also valid when alpha > beta.
    n = alpha / beta
    decay = beta * (1.0 - n)
    return mu * horizon / (1.0 - n) - mu * n * (1.0 - np.exp(-decay * horizon)) / (beta * (1.0 - n) ** 2)
