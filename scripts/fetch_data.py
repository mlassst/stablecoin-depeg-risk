"""Download the public series used in the analysis into data/raw/ (run once)."""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SUPPLY_URL = "https://stablecoins.llama.fi/stablecoin/{id}"
PRICE_URL = "https://coins.llama.fi/chart/coingecko:{gecko}?start={start}&span={span}&period={period}"


def get_json(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.load(response)


def unix(date):
    return int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp())


def fetch_supply(llama_id, start, end):
    tokens = get_json(SUPPLY_URL.format(id=llama_id))["tokens"]
    df = pd.DataFrame({"date": pd.to_datetime([t["date"] for t in tokens], unit="s"),
                       "value": [t["circulating"]["peggedUSD"] / 1e9 for t in tokens]})
    return df[(df["date"] >= start) & (df["date"] <= end)]


def fetch_price(gecko, start, span, period):
    data = get_json(PRICE_URL.format(gecko=gecko, start=unix(start), span=span, period=period))
    prices = next(iter(data["coins"].values()))["prices"]
    return pd.DataFrame({"date": pd.to_datetime([p["timestamp"] for p in prices], unit="s"),
                         "value": [p["price"] for p in prices]})


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    fetch_supply(2, "2021-01-01", "2023-12-31").to_csv(RAW / "usdc_supply_daily.csv", index=False)
    fetch_supply(3, "2022-01-01", "2022-07-31").to_csv(RAW / "ust_supply_daily.csv", index=False)
    fetch_price("usd-coin", "2023-03-08", 8 * 24, "1h").to_csv(RAW / "usdc_price_hourly_mar2023.csv", index=False)
    fetch_price("terrausd", "2022-04-20", 40, "1d").to_csv(RAW / "ust_price_daily_2022.csv", index=False)
