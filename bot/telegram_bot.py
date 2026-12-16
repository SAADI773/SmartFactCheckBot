

import asyncio
import logging
import os
from typing import Any

import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_BASE_URL = os.getenv(
    "API_BASE_URL", "http://127.0.0.1:8000"
).rstrip("/")

REQUEST_TIMEOUT = 30

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message:
        await update.message.reply_text(
            "Welcome to SmartFactCheckBot!\n\n"
            "Send me a news article or claim, and "
            "I will analyze it using our AI fact-checking backend."
        )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message:
        await update.message.reply_text(
            "Send a news claim or article as a text message.\n\n"
            "I will return:\n"
            "- Prediction\n"
            "- Confidence\n"
            "- Explanation\n"
            "- Influential tokens\n"
            "- Explainability method"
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
        raise ValueError("Invalid prediction API response.")

    return result


def format_prediction(result: dict[str, Any]) -> str:

    prediction = result.get("prediction", "Unknown")
    confidence = result.get("confidence")
    explanation = result.get(
        "explanation", "No explanation provided."
    )
    tokens = result.get("influential_tokens", [])
    method = result.get(
        "explainability_method", "Not available"
    )

    confidence_text = (
        f"{confidence:.2f}%"
        if isinstance(confidence, (int, float))
        else "Unavailable"
    )

    if isinstance(tokens, list):
        token_text = ", ".join(
            str(token) for token in tokens
        ) or "None"
    else:
        token_text = str(tokens)

    return (
        f"Prediction: {prediction}\n"
        f"Confidence: {confidence_text}\n"
        f"Explanation: {explanation}\n"
        f"Influential Tokens: {token_text}\n"
        f"Explainability Method: {method}"
    )


async def handle_news(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:

    if not update.message or not update.message.text:
        return

    try:

        result = await asyncio.to_thread(
            request_prediction,
            update.message.text
        )

        await update.message.reply_text(
            format_prediction(result)
        )

    except requests.RequestException as error:

        logger.warning(
            "Prediction API request failed: %s", error
        )

        await update.message.reply_text(
            "Unable to connect to the AI prediction backend. "
            "Please try again later."
        )

    except (ValueError, TypeError, KeyError) as error:

        logger.exception("Invalid prediction response: %s", error)

        await update.message.reply_text(
            "The prediction backend returned an invalid response."
        )


def main() -> None:

    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is missing from .env"
        )

    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("help", help_command)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_news
        )
    )

    logger.info("SmartFactCheckBot started.")

    application.run_polling()


if __name__ == "__main__":
    main()
