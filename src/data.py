import pandas as pd


def load_daily_series(path, date_col="date", value_col="value"):
    df = pd.read_csv(path, parse_dates=[date_col])
    return df.set_index(date_col)[value_col].sort_index()


def net_redemptions(supply):
    # A fall in circulating supply is a net redemption; issuance is ignored.
    return (-supply.diff()).clip(lower=0.0).dropna()


def depeg_window(price, threshold):
    below = price[price < threshold]
    if below.empty:
        return None
    return {"start": below.index.min(), "end": below.index.max(),
            "min_price": below.min(), "min_date": below.idxmin()}
