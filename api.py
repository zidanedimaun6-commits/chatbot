import csv
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from market_data import get_candles
from signals import generate_signal
from tracker import save_signal

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "signals.csv"
TIMEFRAME = os.getenv("TIMEFRAME", "1min")

app = FastAPI(title="Forex Signal Bot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local testing. Restrict this when deployed.
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

PAIRS = {"EUR/USD", "GBP/USD"}


class ScanRequest(BaseModel):
    symbol: str = "EUR/USD"


def read_history() -> list[dict[str, str]]:
    if not CSV_FILE.exists():
        return []
    try:
        with CSV_FILE.open("r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except Exception:
        return []


@app.get("/api/status")
def root():
    return {"message": "Forex Signal Bot API is running", "timeframe": TIMEFRAME}


@app.get("/api/stats")
def stats() -> dict[str, Any]:
    rows = read_history()
    counts = {"BUY": 0, "SELL": 0, "WAIT": 0}
    outcomes = {"WIN": 0, "LOSS": 0, "TIE": 0, "PENDING": 0}
    for row in rows:
        signal = row.get("Signal", "")
        if signal in counts:
            counts[signal] += 1
        outcome = row.get("Outcome", "")
        if outcome in outcomes:
            outcomes[outcome] += 1
    decided = outcomes["WIN"] + outcomes["LOSS"]
    win_rate = round(outcomes["WIN"] / decided * 100, 1) if decided else None
    return {
        "total_signals": len(rows),
        "buy": counts["BUY"],
        "sell": counts["SELL"],
        "wait": counts["WAIT"],
        "wins": outcomes["WIN"],
        "losses": outcomes["LOSS"],
        "ties": outcomes["TIE"],
        "pending": outcomes["PENDING"],
        "win_rate": win_rate,
        "timeframe": TIMEFRAME,
        "note": "Win rate is calculated only from rows marked WIN or LOSS. PENDING signals are not counted."
    }


@app.get("/api/history")
def history(limit: int = 30):
    rows = read_history()
    rows.reverse()
    return {"items": rows[:max(1, min(limit, 100))]}


@app.post("/api/scan")
def scan(request: ScanRequest):
    symbol = request.symbol.upper().replace("-", "/").strip()
    if symbol not in PAIRS:
        raise HTTPException(status_code=400, detail="Use EUR/USD or GBP/USD.")
    try:
        candles = get_candles(symbol, interval=TIMEFRAME)
        result = generate_signal(candles)
        save_signal(symbol, result)
        return {
            "symbol": symbol,
            "timeframe": TIMEFRAME,
            "signal": result["signal"],
            "pattern": result["pattern"],
            "price": result["price"],
            "candle_time": result["candle_time"],
            "message": "Pattern-based analysis only. This is not a guaranteed trading signal."
        }
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Analysis failed: {str(exc)}")

from fastapi.staticfiles import StaticFiles
app.mount(
    "/",
    StaticFiles(directory=BASE_DIR / "miniapp", html=True),
    name="miniapp"
)
