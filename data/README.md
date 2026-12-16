# Data sources

All files in `raw/` are public and were downloaded on 12 December 2026 with `scripts/fetch_data.py`.

| File | Content | Source |
|---|---|---|
| `usdc_supply_daily.csv` | USDC circulating supply, bn USD, daily, 2021-2023 | DefiLlama stablecoins API, `stablecoins.llama.fi/stablecoin/2` |
| `ust_supply_daily.csv` | UST circulating supply, bn USD, daily, Jan-Jul 2022 (series stops on 11 May 2022) | DefiLlama stablecoins API, `stablecoins.llama.fi/stablecoin/3` |
| `usdc_price_hourly_mar2023.csv` | USDC price, USD, hourly, 8-16 March 2023 | DefiLlama coins API (CoinGecko id `usd-coin`) |
| `ust_price_daily_2022.csv` | UST price, USD, daily, 20 April - 29 May 2022 | DefiLlama coins API (CoinGecko id `terrausd`) |

Reserve figures used in `src/params.py`:

- Circle, *USDC Reserve Report* as of 6 March 2023 and 31 March 2023, examined by Grant Thornton LLP, dated 28 April 2023 (Circle transparency page). On 6 March 2023: USDC in circulation 43,744,257,742; Circle Reserve Fund 32,366,463,626; other reserve assets (bank cash) 11,432,613,785.
- 3.3 bn of USDC reserves at Silicon Valley Bank: disclosed by Circle on 10 March 2023 and widely reported (e.g. Wall Street Journal, 11 March 2023).

Regulation: Regulation (EU) 2023/1114 (MiCA), OJ L 150, 9.6.2023, Articles 36, 38, 45, 49, 50, 54 and 58.
