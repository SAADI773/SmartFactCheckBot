from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="SmartFactCheckBot Mock API", version="1.0.0")


class PredictionRequest(BaseModel):
    text: str = Field(min_length=1, description="News claim or article to evaluate")


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    explanation: str
    influential_tokens: list[str]


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest) -> PredictionResponse:
    """Return a deterministic mock result; this is not a real fact check."""
    text = request.text.strip()
    lowered_text = text.lower()

    suspicious_phrases = ("shocking", "you won't believe", "secret cure", "100% guaranteed")
    matched_phrases = [phrase for phrase in suspicious_phrases if phrase in lowered_text]

    if matched_phrases:
        return PredictionResponse(
            prediction="FAKE",
            confidence=0.87,
            explanation="Mock result: sensational wording was detected.",
            influential_tokens=matched_phrases,
        )

    words = [word.strip(".,!?;:\"'()[]{}") for word in text.split()]
    influential_tokens = [word for word in words if word][:3]
    return PredictionResponse(
        prediction="REAL",
        confidence=0.76,
        explanation="Mock result: no configured sensational phrases were detected.",
        influential_tokens=influential_tokens,
    )
