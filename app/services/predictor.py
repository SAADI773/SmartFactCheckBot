
from app.model import get_model, predict_news as ml_predict_news

DISCLAIMER = (
    "This is an AI estimate based on writing style, "
    "not a fact check. Please verify with trusted sources."
)


def load_prediction_model():
    """Load the trained model once and reuse it."""
    return get_model()


def predict_news(text: str) -> dict:
    """
    Generate a REAL/FAKE prediction using the trained DistilBERT model.
    LIME explains which words influenced the prediction.
    """

    result = ml_predict_news(text, explain=True)

    label = result["label"]
    tokens = result.get("top_tokens") or []

    if tokens:
        explanation = (
            f"This text looks like {label.lower()} news. "
            f"Words that influenced this result most: "
            f"{', '.join(tokens)}. {DISCLAIMER}"
        )
    else:
        explanation = (
            f"This text looks like {label.lower()} news. "
            f"No single words stood out strongly. {DISCLAIMER}"
        )

    return {
        "prediction": label,
        "confidence": round(result["confidence"] * 100, 2),
        "explanation": explanation,
        "influential_tokens": tokens,
        "explainability_method": (result.get("method") or "none").upper()
    }
