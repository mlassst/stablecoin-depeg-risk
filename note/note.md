# Stablecoin depeg risk: summary note

## Question

How likely is a fiat-backed stablecoin to lose its peg, and by how much, given its reserves and the intensity of redemptions?

## Approach

- **Redemptions as claims.** The issuer is treated as an insurer whose claims are redemptions.
  - Calm regime: compound Poisson.
  - Stress regime: Hawkes process, in which each redemption triggers on average $n$ others.
- **Calibration.** Both regimes are calibrated on USDC daily supply. The branching ratio is implied from the 7.28 bn outflow of 10 to 18 March 2023, which was 4.43 times the calm expectation. With a decay rate of one per day, $n = 0.957$.
- **Reserves.** These are tranches with a haircut, a price impact and a delay before sale. The USDC reserves are those attested on 6 March 2023, including 3.3 bn frozen at Silicon Valley Bank.
- **Price proxy.** The price is approximated by the coverage ratio of the remaining reserves.

## Findings

1. **USDC's depeg was a solvency event, not a liquidity event.** The probability of failing to pay redemptions stays near 0.2%. The depeg is set by the loss on the SVB deposit:
   - median minimum price of 0.958 for a 50% loss, and 0.914 for a total loss;
   - 1% quantile of 0.791 for a total loss, because early redeemers leave the loss to those who stay.
2. **The market priced a larger loss than SVB alone.** The observed minimum of 0.8767 is below the median under a total loss on SVB (0.914), though inside the simulated tail. It corresponds to 5.32 bn of impaired reserves, against 3.3 bn at SVB. Exposure to other failing banks, and redemptions that could not settle over the weekend of 11 and 12 March, are plausible missing pieces.
3. **The largest one-day redemption needs a sizeable cash buffer.** At the 99.5% level it is 29.6% of supply in the stress regime, close to the 30% deposit floor of MiCA Art. 54(a).
4. **Deposit floors trade liquidity risk for bank credit risk.** With 60% of reserves in deposits over five banks, as for significant tokens through Art. 58(1)(a) and 45(7)(b), one bank holds 12% of reserves. Its failure gives a median minimum price of 0.862 at full loss, against 0.914 for USDC's actual reserves.
5. **Reflexive collateral turns the same flows into a run.** When the collateral loses value as it is used, as with UST, the same redemption flows lead to ruin with probability 0.2465 for $\kappa = 4$. This case is stylised and the reserve amounts are illustrative.

## Main limitations

- Daily data limit the identification of the Hawkes process.
- The price proxy ignores rescue expectations and the times when redemptions are closed.
- Haircuts on T-bills are assumed.
- Only one bank failure is modelled.
- The EBA technical standards under MiCA were not read.
