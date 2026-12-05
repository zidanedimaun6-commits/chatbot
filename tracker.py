
import csv
import os
from datetime import datetime, timezone

FILE_NAME = "signals.csv"


def save_signal(symbol, result):

    file_exists = os.path.exists(FILE_NAME)

    with open(FILE_NAME, "a", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Recorded UTC",
                "Pair",
                "Signal",
                "Pattern",
                "Price",
                "Candle Time UTC",
                "Outcome"
            ])

        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            symbol,
            result["signal"],
            result["pattern"],
            result["price"],
            result["candle_time"],
            "PENDING"
        ])
