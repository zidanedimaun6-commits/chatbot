
import os
import asyncio

from dotenv import load_dotenv

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes
)

from market_data import get_candles
from signals import generate_signal
from telegram_bot import format_signal
from tracker import save_signal

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

PAIRS = ["EUR/USD", "GBP/USD"]
TIMEFRAME = os.getenv("TIMEFRAME", "1min")


# START COMMAND
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [[
        InlineKeyboardButton(
            "📊 Open Trading Dashboard",
            web_app=WebAppInfo(
                url="https://YOUR-PUBLIC-HTTPS-URL"
            )
        )
    ]]

    reply_markup = InlineKeyboardMarkup(keyboard)

    message = f"""
🤖 Welcome to Forex Pattern Analyzer!

Available commands:

/scan EUR/USD - Analyze EUR/USD
/scan GBP/USD - Analyze GBP/USD
/help - Show commands

Timeframe: {TIMEFRAME}

This bot provides pattern-based signals.
"""

    await update.message.reply_text(
        message,
        reply_markup=reply_markup
    )


# HELP COMMAND
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Commands:\n"
        "/scan EUR/USD\n"
        "/scan GBP/USD\n"
        "/help"
    )


# SCAN COMMAND
async def scan(update: Update, context: ContextTypes.DEFAULT_TYPE):

    symbol = "EUR/USD"

    if context.args:
        symbol = context.args[0].upper().replace("-", "/")

    if symbol not in PAIRS:
        await update.message.reply_text(
            "Unsupported pair.\n"
            "Use /scan EUR/USD or /scan GBP/USD"
        )
        return

    await update.message.reply_text(
        f"🔍 Analyzing {symbol} {TIMEFRAME} candles..."
    )

    try:
        df = await asyncio.to_thread(
            get_candles,
            symbol,
            interval=TIMEFRAME
        )

        result = generate_signal(df)

        save_signal(symbol, result)

        message = format_signal(symbol, result)

        await update.message.reply_text(message)

    except Exception as error:

        print("Error:", error)

        await update.message.reply_text(
            "❌ Analysis failed.\n"
            "Check your API key, internet connection, "
            "or Twelve Data API limits."
        )


# MAIN
def main():

    if not BOT_TOKEN:
        raise ValueError(
            "Telegram bot token is missing in .env"
        )

    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(30)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("scan", scan))

    print("Forex Signal Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    asyncio.set_event_loop(asyncio.new_event_loop())
    main()
