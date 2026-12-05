
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ec7946e88e0a4fef8c06916a629d3fba")

BASE_URL = "https://api.twelvedata.com/time_series"


def get_candles(symbol="EUR/USD", interval=None):

    if interval is None:
        interval = os.getenv("TIMEFRAME", "1min")

    if not API_KEY:
        raise ValueError("Twelve Data API key is missing.")

    params = {
        "symbol": symbol,
        "interval": interval,
        "outputsize": 50,
        "timezone": "UTC",
        "format": "JSON"
    }

    headers = {
        "Authorization": f"apikey {API_KEY}"
    }

    response = requests.get(
        BASE_URL,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    if "values" not in data:
        raise ValueError(data.get("message", str(data)))

    df = pd.DataFrame(data["values"])

    numeric_columns = ["open", "high", "low", "close"]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column])

    df["datetime"] = pd.to_datetime(df["datetime"])

    # Arrange candles from oldest to newest
    df = df.sort_values("datetime").reset_index(drop=True)

    # Exclude the newest candle because it may still be forming
    if len(df) > 1:
        df = df.iloc[:-1].reset_index(drop=True)

    if len(df) < 3:
        raise ValueError("Not enough completed candles.")

    return df
