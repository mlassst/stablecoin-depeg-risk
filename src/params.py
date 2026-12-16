# All modelling assumptions live here. Units: billions of USD, days.

SEED = 20230310
N_SIMS = 10_000
CALM_HORIZON_DAYS = 30
STRESS_HORIZON_DAYS = 8  # 10 to 18 March 2023, the observed USDC outflow window
DEPEG_THRESHOLD = 0.99   # a price below this counts as a depeg
LIQUIDITY_LEVEL = 0.995  # quantile used for liquidity buffers, as in Solvency II

# Calibration windows on USDC circulating supply (DefiLlama).
CALM_WINDOW = ("2022-06-01", "2023-02-28")
STRESS_WINDOW = ("2023-03-10", "2023-03-18")

# Hawkes decay rate (per day): excitation halves in ln(2)/beta days. Not
# identifiable from daily data, so it is fixed and varied in a sensitivity test.
HAWKES_BETA = 1.0
HAWKES_BETA_GRID = [0.5, 1.0, 2.0, 4.0]

# USDC reserves as of 6 March 2023 (Circle USDC Reserve Report, Grant Thornton,
# 28 April 2023). The SVB amount (3.3) was disclosed by Circle on 10 March 2023.
USDC_SUPPLY = 43.744
USDC_FUND_TBILLS = 32.366
USDC_BANK_CASH = 11.433
USDC_CASH_AT_SVB = 3.3

# Tranche fields: haircut is the discount at zero volume; impact is the extra
# discount per bn sold in one day (linear price impact); delay is the number of
# days before the tranche can be sold; reflexive is the extra haircut per unit
# of cumulative redemptions / initial supply. Haircuts and impacts are
# assumptions, not estimates.
TBILL = {"haircut": 0.0005, "impact": 0.0005, "delay": 1, "reflexive": 0.0}
CASH = {"haircut": 0.0, "impact": 0.0, "delay": 0, "reflexive": 0.0}

# Loss given default on deposits at a failed bank, before any public guarantee.
SVB_HAIRCUTS = [0.0, 0.25, 0.5, 1.0]

# MiCA deposit floors: Art. 54(a) (e-money tokens) and Art. 45(7)(b)
# (significant asset-referenced tokens), Regulation (EU) 2023/1114.
MICA_DEPOSIT_SHARES = [0.30, 0.60]
MICA_N_BANKS = 5

# UST is stylised: the amounts are illustrative, not taken from a report.
UST_SUPPLY = 18.7  # DefiLlama, 8 May 2022
UST_TRANCHES = [
    {"name": "btc_reserve", "amount": 3.0, "haircut": 0.05, "impact": 0.01, "delay": 0, "reflexive": 0.0},
    {"name": "luna_mint", "amount": 30.0, "haircut": 0.10, "impact": 0.02, "delay": 0, "reflexive": 0.0},
]
UST_REFLEXIVE_GRID = [0.0, 1.0, 2.0, 3.0, 4.0]
