import numpy as np
import pandas as pd

from src.reserves import liquidation_value, raise_cash
from src.withdrawals import daily_totals, simulate_arrival_times, simulate_sizes


def simulate_path(tranches, supply, daily_demand):
    """Run one path of daily redemptions. Returns (ruin_day or None, min_price)."""
    holdings = np.array([tr["amount"] for tr in tranches], dtype=float)
    outstanding = supply
    redeemed = 0.0
    ruin_day = None
    min_price = 1.0
    for day, demand in enumerate(daily_demand):
        demand = min(demand, outstanding)
        holdings, shortfall = raise_cash(holdings, tranches, day, demand, redeemed / supply)
        paid = demand - shortfall
        outstanding -= paid
        redeemed += paid
        if shortfall > 0 and ruin_day is None:
            ruin_day = day
        if outstanding > 0:
            # Price proxy: holders can at best expect a pro-rata share of reserves.
            coverage = liquidation_value(holdings, tranches, redeemed / supply) / outstanding
            min_price = min(min_price, coverage)
    return ruin_day, min(min_price, 1.0)


def run_monte_carlo(scenario, arrival, size_params, horizon_days, n_sims, rng):
    rows = []
    for _ in range(n_sims):
        times = simulate_arrival_times(arrival, horizon_days, rng)
        sizes = simulate_sizes(len(times), size_params, rng)
        demand = daily_totals(times, sizes, horizon_days)
        ruin_day, min_price = simulate_path(scenario["tranches"], scenario["supply"], demand)
        rows.append({"ruined": ruin_day is not None, "ruin_day": ruin_day,
                     "min_price": min_price, "total_demand": demand.sum()})
    return pd.DataFrame(rows)


def summarize(results, threshold, level=0.99):
    n = len(results)
    p_ruin = results["ruined"].mean()
    p_depeg = (results["min_price"] < threshold).mean()
    loss = 1.0 - results["min_price"]
    var = loss.quantile(level)
    return {
        "p_ruin": p_ruin,
        "p_ruin_se": np.sqrt(p_ruin * (1 - p_ruin) / n),
        "p_depeg": p_depeg,
        "p_depeg_se": np.sqrt(p_depeg * (1 - p_depeg) / n),
        "depeg_var": var,
        "depeg_tvar": loss[loss >= var].mean(),
    }
