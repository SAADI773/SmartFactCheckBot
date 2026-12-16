import json, os
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

try:
    from .explain import explain_prediction   # when imported as app.model (FastAPI)
except ImportError:
    from explain import explain_prediction    # when run from the same folder


DEFAULT_MODEL_DIR = os.environ.get("MODEL_PATH", "./models/distilbert-fakenews")
ID2LABEL = {0: "REAL", 1: "FAKE"}


class FakeNewsModel:
    def __init__(self, model_dir=DEFAULT_MODEL_DIR, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_dir).to(self.device).eval()
        self.max_len = json.load(open(os.path.join(model_dir, "train_config.json")))["max_len"]

    def predict_proba(self, texts):
        """list[str] -> np.ndarray (n, 2) with columns [P(REAL), P(FAKE)]."""
        out = []
        for i in range(0, len(texts), 32):
            enc = self.tokenizer(texts[i:i + 32], truncation=True, max_length=self.max_len,
                                 padding=True, return_tensors="pt").to(self.device)
            with torch.no_grad():
                logits = self.model(**enc).logits
            out.append(torch.softmax(logits, dim=-1).cpu().numpy())
        return np.vstack(out)

    def predict_proba_soft(self, texts, T=4.0):
        """Temperature-softened probabilities, used only by the explainer."""
        out = []
        for i in range(0, len(texts), 32):
            enc = self.tokenizer(texts[i:i + 32], truncation=True, max_length=self.max_len,
                                 padding=True, return_tensors="pt").to(self.device)
            with torch.no_grad():
                logits = self.model(**enc).logits / T
            out.append(torch.softmax(logits, dim=-1).cpu().numpy())
        return np.vstack(out)

    def predict(self, text, explain=True, top_k=5):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text must be a non-empty string")
        probs = self.predict_proba([text])[0]
        label_id = int(probs.argmax())
        result = {
            "label": ID2LABEL[label_id],
            "confidence": round(float(probs[label_id]), 4),
            "probabilities": {"REAL": round(float(probs[0]), 4), "FAKE": round(float(probs[1]), 4)},
            "top_tokens": [],
            "method": None,
        }
        if explain:
            pairs = explain_prediction(text, self.predict_proba_soft, label_id, top_k=top_k)
            result["top_tokens"] = [w for w, _ in pairs]
            result["token_weights"] = {w: round(s, 4) for w, s in pairs}
            result["method"] = "lime"
        return result


_instance = None

def get_model(model_dir=DEFAULT_MODEL_DIR):
    """Load once, reuse (use this in FastAPI startup)."""
    global _instance
    if _instance is None:
        _instance = FakeNewsModel(model_dir)
    return _instance


def predict_news(text, explain=True):
    """The function Member 2 calls."""
    return get_model().predict(text, explain=explain)
