# All modelling assumptions live here. Units: billions of USD, days.
# Reserve figures are rounded orders of magnitude, to be checked against the
# published attestations in step 3 before being quoted anywhere.

SEED = 20230310
N_SIMS = 10_000
HORIZON_DAYS = 30
DEPEG_THRESHOLD = 0.99  # a price below this counts as a depeg

# Tranches are sold in the order listed (most liquid first).
# haircut: fire-sale discount at zero volume; impact: extra discount per bn sold
# in one day (linear price impact); delay: days before the tranche can be sold;
# reflexive: extra haircut per unit of cumulative redemptions / initial supply.
SCENARIOS = {
    "usdc_march_2023": {
        "supply": 43.5,
        "tranches": [
            {"name": "cash_other_banks", "amount": 7.8, "haircut": 0.0, "impact": 0.0, "delay": 0, "reflexive": 0.0},
            {"name": "tbills_repo", "amount": 32.4, "haircut": 0.002, "impact": 0.001, "delay": 1, "reflexive": 0.0},
            {"name": "cash_svb", "amount": 3.3, "haircut": 0.5, "impact": 0.0, "delay": 30, "reflexive": 0.0},
        ],
    },
    "mica_minimum": {
        # Same size as USDC, reserves split to meet the deposit floor for a
        # significant e-money token issuer (share to be confirmed on EUR-Lex).
        "supply": 43.5,
        "tranches": [
            {"name": "bank_deposits", "amount": 26.1, "haircut": 0.0, "impact": 0.0, "delay": 0, "reflexive": 0.0},
            {"name": "short_govt_bonds", "amount": 17.4, "haircut": 0.002, "impact": 0.001, "delay": 1, "reflexive": 0.0},
        ],
    },
    "ust_may_2022": {
        # Collateral is mostly the sister token, whose value falls with redemptions.
        "supply": 18.0,
        "tranches": [
            {"name": "btc_reserve", "amount": 3.0, "haircut": 0.05, "impact": 0.01, "delay": 0, "reflexive": 0.0},
            {"name": "luna_mint", "amount": 30.0, "haircut": 0.1, "impact": 0.02, "delay": 0, "reflexive": 3.0},
        ],
    },
}

# Withdrawal arrivals (per day) and sizes (bn, lognormal).
ARRIVALS = {
    "calm": {"model": "poisson", "rate": 5.0},
    "panic": {"model": "hawkes", "mu": 5.0, "alpha": 4.0, "beta": 5.0},
}
SIZE_LOGNORMAL = {"mu": -3.0, "sigma": 1.2}
