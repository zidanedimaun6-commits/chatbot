
import os


def format_signal(symbol, result):

    signal = result["signal"]
    pattern = result["pattern"]
    price = result["price"]
    candle_time = result["candle_time"]

    if signal == "BUY":
        emoji = "🟢"
    elif signal == "SELL":
        emoji = "🔴"
    else:
        emoji = "🟡"

    message = f"""
🤖 FOREX PATTERN ANALYZER

📊 Pair: {symbol}
⏱ Timeframe: {os.getenv("TIMEFRAME", "1min")}

{emoji} SIGNAL: {signal}

🔍 Pattern: {pattern}
💰 Latest Closed Price: {price}
🕒 Candle Time (UTC): {candle_time}

⚠️ Pattern-based analysis only.
Confirm the market conditions before trading.
"""

    return message
