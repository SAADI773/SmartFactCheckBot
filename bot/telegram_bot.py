import asyncio
import logging
import os
from typing import Any

import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
REQUEST_TIMEOUT = 10

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Send me a news claim or article, and I'll check it with the fact-checking API."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Send a news claim as a text message. I'll return the API's prediction, "
            "confidence, explanation, and influential tokens."
        )


def request_prediction(text: str) -> dict[str, Any]:
    response = requests.post(
        f"{API_BASE_URL}/predict",
        json={"text": text},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    result = response.json()
    if not isinstance(result, dict):
        raise ValueError("The prediction API returned an invalid response.")
    return result


def format_prediction(result: dict[str, Any]) -> str:
    prediction = result.get("prediction", "Unknown")
    confidence = result.get("confidence")
    explanation = result.get("explanation", "No explanation provided.")
    tokens = result.get("influential_tokens", [])

    confidence_text = (
        f"{confidence:.1%}" if isinstance(confidence, (int, float)) else "Unavailable"
    )
    if isinstance(tokens, list):
        token_text = ", ".join(str(token) for token in tokens) or "None"
    else:
        token_text = str(tokens)

    return (
        f"Prediction: {prediction}\n"
        f"Confidence: {confidence_text}\n"
        f"Explanation: {explanation}\n"
        f"Influential tokens: {token_text}"
    )


async def handle_news(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    try:
        result = await asyncio.to_thread(request_prediction, update.message.text)
        await update.message.reply_text(format_prediction(result))
    except (requests.RequestException, ValueError) as error:
        logger.warning("Prediction API request failed: %s", error)
        await update.message.reply_text(
            "I couldn't get a prediction right now. Please try again later."
        )


def main() -> None:
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing from the environment.")

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_news)
    )
    application.run_polling()


if __name__ == "__main__":
    main()
