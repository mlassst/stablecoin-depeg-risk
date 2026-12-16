# Stablecoin depeg risk

A ruin model for fiat-backed stablecoins, applied to USDC in March 2023, to MiCA-style reserves, and in stylised form to UST in May 2022.

## Question

What is the probability that a stablecoin loses its peg, and by how much, given the composition of its reserves and the intensity of redemptions?

## Data

All data are public. Details are in [`data/README.md`](data/README.md).

- USDC and UST circulating supply, daily: DefiLlama stablecoins API.
- USDC price, hourly, 8 to 16 March 2023, and UST price, daily: DefiLlama coins API (CoinGecko source).
- USDC reserves as of 6 March 2023: Circle, *USDC Reserve Report*, examined by Grant Thornton LLP (28 April 2023). USDC in circulation was 43.744 bn. Reserves were 32.366 bn in the Circle Reserve Fund (US Treasury bills) and 11.433 bn of cash at banks.
- USDC reserves held at Silicon Valley Bank: 3.3 bn, as disclosed by Circle on 10 March 2023.
- Regulation (EU) 2023/1114 on markets in crypto-assets (MiCA), OJ L 150, 9.6.2023.

![USDC price and supply, March 2023](figures/usdc_march_2023.png)

USDC traded below 0.99 for 51 hours, from 11 March 02:00 to 13 March 09:00 UTC. Its lowest hourly price was 0.8767, on 11 March at 07:58 UTC. Supply fell by 7.28 bn between 10 and 18 March.

## Method

**Redemptions.** Cumulative redemptions follow a compound process $S_t = \sum_{i=1}^{N_t} Y_i$ with lognormal sizes $Y_i$.

- In the calm regime, $N_t$ is Poisson with rate $\lambda$.
- In the stress regime, $N_t$ is a Hawkes process with intensity

$$\lambda_t = \mu + \sum_{t_i < t} \alpha e^{-\beta (t - t_i)} .$$

Each redemption triggers on average $n = \alpha/\beta$ further redemptions (the branching ratio). Paths are simulated by Ogata thinning.

**Calibration.** Daily supply data cannot separate the number of redemptions from their size.

- Simplifying assumption: each day with a net redemption counts as one event. Then $P(\text{no event}) = e^{-\lambda}$ gives $\lambda$, and the positive daily net redemptions give the lognormal parameters. Calm window: June 2022 to February 2023.
- For the stress window, the observed outflow is compared with the calm expectation $\lambda\,\mathbb{E}[Y]\,T$. A Hawkes process started empty with $\mu = \lambda$ has

$$\mathbb{E}[N_T] = \frac{\mu T}{1-n} - \frac{\mu n \left(1-e^{-\beta(1-n)T}\right)}{\beta(1-n)^2} ,$$

which follows from $\frac{d}{dt}\mathbb{E}[\lambda_t] = \beta\mu - (\beta-\alpha)\,\mathbb{E}[\lambda_t]$.
- Matching the outflow ratio gives an implied branching ratio $n$ for a fixed $\beta$. One moment cannot identify both parameters, so $\beta$ is varied.

**Reserves.** Reserves are split into tranches, sold in order of liquidity. Tranche $k$ has a haircut $h_k$, a linear price impact $\gamma_k$ and a delay $d_k$ before it can be sold. Selling face value $f$ in one day yields

$$f(1-h_k) - \tfrac{1}{2}\gamma_k f^2 .$$

A deposit at a failed bank is a tranche frozen over the horizon, valued with a loss given default (LGD). For UST, the haircut grows with cumulative redemptions $s$ (as a share of initial supply): $h(s) = h_0 + \kappa s$.

**Depeg.**

- Ruin is the first day on which redemptions cannot be paid in full.
- The price proxy is the coverage ratio $\min(1, V_t / S_t)$, where $V_t$ is the liquidation value of the remaining reserves and $S_t$ the supply still outstanding. This is an arbitrage bound, not a price model: it ignores expectations of a public rescue and periods when redemptions are closed.
- A depeg is a minimum price below 0.99 over the horizon.
- Each scenario uses 10,000 Monte Carlo paths with a fixed seed. All parameters are in [`src/params.py`](src/params.py).

**MiCA.** The relevant provisions of Regulation (EU) 2023/1114:

- Art. 49(4): an e-money token is redeemable at any time and at par.
- Art. 54(a): at least 30% of the funds received are deposited in credit institutions; the rest goes into highly liquid, low-risk instruments, per Art. 54(b) and Art. 38(1).
- Art. 58(1)(a): for significant e-money tokens, Articles 36, 37, 38 and 45(1) to (4) apply.
- Art. 45(7)(b): the EBA's regulatory technical standards set a minimum amount of deposits that "cannot be lower than 60 %".
- Art. 36(4)(d): sets a 30% floor for asset-referenced tokens.

I have not read the technical standards themselves, so their concentration limits per bank are not modelled. The MiCA scenarios put 30% or 60% of reserves in deposits split equally over five banks, with the rest in T-bills, and let one bank fail.

## Results

All figures below are produced by [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb).

**Calibration.**

- Calm regime: $\lambda = 0.891$ per day; lognormal sizes with $\mu = -2.298$ and $\sigma = 1.289$, for a mean size of 0.231 bn.
- Stress regime: the 7.28 bn outflow is 4.43 times the calm expectation of 1.64 bn.
- Implied branching ratios:

| $\beta$ (per day) | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|
| implied $n$ | 1.230 | 0.957 | 0.844 | 0.803 |

- The stress scenarios use $\beta = 1$, $n = 0.957$. Their simulated mean outflow over the window is 7.19 bn.

**USDC, March 2023 (stress regime, 8 days).**

| SVB LGD | P(ruin) | P(depeg) | median min price | 1% quantile |
|---|---|---|---|---|
| 0% | 0.0020 | 0.0009 | 1.000 | 1.000 |
| 25% | 0.0018 | 1.0000 | 0.979 | 0.948 |
| 50% | 0.0008 | 1.0000 | 0.958 | 0.904 |
| 100% | 0.0017 | 1.0000 | 0.914 | 0.791 |

![Distribution of the minimum price](figures/usdc_min_price.png)

- **Liquidity was not the binding constraint.** The probability of failing to pay redemptions stays near 0.2% whatever the LGD. The depeg is driven by the loss on the SVB deposit.
- **Redeeming early pays.** The lower tail is much wider than the median because early redeemers are paid at par from the good assets, which leaves the loss to those who stay.
- **The market priced a larger loss than SVB alone.** The observed minimum of 0.8767 is below the median under a total loss on SVB (0.914), though inside the simulated tail (1% quantile 0.791). At par coverage, it corresponds to 5.32 bn of impaired reserves, more than the 3.3 bn at SVB. Two plausible reasons, neither of which is modelled. First, Circle also held cash at Signature Bank and Silvergate Bank, according to its attestation. Second, 11 and 12 March fell on a weekend, when US dollar bank transfers do not settle, so redemptions could not be completed. I have not checked the second point against a Circle statement.

**Liquidity buffer.** The 99.5% quantile of the largest one-day redemption is:

- 23.8% of supply in the calm regime (30 days);
- 29.6% of supply in the stress regime (8 days).

USDC's cash outside SVB on 6 March 2023 was 18.6% of supply.

**MiCA-style reserves, one of five banks failing (stress regime).**

| reserves | share of reserves in the failed bank | median min price, LGD 50% | median min price, LGD 100% |
|---|---|---|---|
| USDC actual | 7.5% | 0.958 | 0.914 |
| 30% deposits | 6.0% | 0.965 | 0.930 |
| 60% deposits | 12.0% | 0.931 | 0.862 |

The probability of ruin is at most 0.2% in every case. A higher deposit floor lowers liquidity risk but raises the exposure to any single bank. With five banks, a 60% floor gives a worse depeg than USDC's actual reserves for the same LGD. This depends directly on the number of banks assumed.

**UST, May 2022 (stylised).** Reserve amounts are illustrative, so these results only show the mechanism.

| reflexivity $\kappa$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| P(ruin) | 0.0000 | 0.0046 | 0.0571 | 0.1475 | 0.2465 |
| P(depeg) | 0.0000 | 0.0591 | 0.3324 | 0.5229 | 0.6555 |
| median min price | 1.000 | 1.000 | 1.000 | 0.957 | 0.696 |

When the collateral loses value as it is used, ruin becomes likely under the same redemption flows that USDC absorbed. The observed UST price fell to 0.775 on 11 May and to 0.124 on 13 May 2022.

## Limitations and next steps

- **Data resolution.** Daily supply data force one event per day. On-chain mint and burn events would allow a proper maximum-likelihood fit of the Hawkes process (the likelihood is in `src/calibration.py`) and would identify $\beta$.
- **Price proxy.** The coverage ratio is an upper bound for the price under working arbitrage. A next step would model periods when redemptions cannot settle, and the probability of a public guarantee.
- **Haircuts and price impact** on T-bills are assumptions, not estimates.
- **Bank failures.** Only SVB is modelled. Losses at Signature and Silvergate, and correlation between bank failures, are left out. A credit model of the banks holding deposits would make the MiCA comparison more meaningful.
- **Contagion** between stablecoins (for example DAI, which held USDC) is not modelled.
- **MiCA technical standards** on liquidity and deposit concentration were not read; reading them is the next step for the regulatory comparison.

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python scripts/fetch_data.py   # optional: data are already in data/raw/
jupyter nbconvert --to notebook --execute --inplace notebooks/analysis.ipynb
```

Layout: `src/` holds the modules (`params`, `withdrawals`, `reserves`, `depeg`, `calibration`, `data`), `notebooks/` the analysis, `tests/` the pytest tests, and `note/` a two-page summary.

## License

MIT.
