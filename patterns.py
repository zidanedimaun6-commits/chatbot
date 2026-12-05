
def detect_pattern(df):

    if len(df) < 3:
        return "No Pattern"

    previous = df.iloc[-2]
    current = df.iloc[-1]

    open_price = current["open"]
    close_price = current["close"]
    high_price = current["high"]
    low_price = current["low"]

    body = abs(close_price - open_price)
    candle_range = high_price - low_price

    if candle_range <= 0:
        return "No Pattern"

    upper_shadow = high_price - max(open_price, close_price)
    lower_shadow = min(open_price, close_price) - low_price

    # Previous candle direction
    previous_bearish = previous["close"] < previous["open"]
    previous_bullish = previous["close"] > previous["open"]

    # Current candle direction
    current_bullish = close_price > open_price
    current_bearish = close_price < open_price

    # Bullish Engulfing
    if (
        previous_bearish
        and current_bullish
        and open_price <= previous["close"]
        and close_price >= previous["open"]
    ):
        return "Bullish Engulfing"

    # Bearish Engulfing
    if (
        previous_bullish
        and current_bearish
        and open_price >= previous["close"]
        and close_price <= previous["open"]
    ):
        return "Bearish Engulfing"

    # Hammer
    if (
        lower_shadow >= body * 2
        and upper_shadow <= max(body * 0.5, candle_range * 0.05)
        and body <= candle_range * 0.4
    ):
        return "Hammer"

    # Shooting Star
    if (
        upper_shadow >= body * 2
        and lower_shadow <= max(body * 0.5, candle_range * 0.05)
        and body <= candle_range * 0.4
    ):
        return "Shooting Star"

    return "No Pattern"
