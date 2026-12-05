from patterns import detect_pattern


def generate_signal(df):

    pattern = detect_pattern(df)

    if pattern in ["Bullish Engulfing", "Hammer"]:
        signal = "BUY"

    elif pattern in ["Bearish Engulfing", "Shooting Star"]:
        signal = "SELL"

    else:
        signal = "WAIT"

    return {
        "signal": signal,
        "pattern": pattern,
        "price": float(df.iloc[-1]["close"]),
        "candle_time": str(df.iloc[-1]["datetime"])
    }
