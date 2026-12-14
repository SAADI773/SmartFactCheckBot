
def predict_news(text: str):
    """
    Temporary dummy predictor for API testing.
    Real AI model will be integrated later.
    """

    return {
        "prediction": "FAKE",
        "confidence": 85.0,
        "explanation": "This is a temporary dummy prediction for API testing.",
        "influential_tokens": ["example", "news", "claim"],
        "explainability_method": "Dummy"
    }
