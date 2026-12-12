#  SmartFactCheckBot

> **AI-powered real-time misinformation detection — via Telegram and the Web.**
> Fine-tuned DistilBERT classifier with an explainability engine. Built as open-source public-interest technology.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange)](https://pytorch.org/)
[![Transformers](https://img.shields.io/badge/🤗-Transformers-yellow)](https://huggingface.co/transformers/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-green)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

---

##  Overview

Misinformation spreads faster than fact-checkers can respond. **SmartFactCheckBot** gives anyone a fast, free, and transparent way to check whether a news snippet looks **real or fake** — in seconds, on the platform they already use.

The system exposes **two interfaces** backed by one model:

| Interface | Use case |
|-----------|----------|
|  **Telegram Bot** | Check claims on the go — paste text, get a verdict instantly |
|  **Web App** | Paste an article/headline and see a detailed, explainable result |

Unlike black-box detectors, every prediction comes with an **explainability layer** so users understand *why* the model reached its verdict.

---

##  Features

- ✅ **DistilBERT classifier** fine-tuned on the Kaggle Fake News dataset
- ✅ **Dual interface** — Telegram bot + FastAPI web app
- ✅ **Explainability engine** — highlights influential tokens / rationale behind each prediction
- ✅ **Fast inference** — ~72 ms per prediction
- ✅ **Confidence scoring** — returns probability, not just a binary label
- ✅ **Production-ready stack** — FastAPI + Nginx + systemd + HTTPS
- ✅ **Analytics** — GA4 + CloudWatch monitoring hooks

---

##  Performance

| Metric | Value |
|--------|-------|
| Accuracy | **94.7%** |
| F1 Score | **94.1%** |
| Inference latency | **~72 ms** |
| Base model | DistilBERT (66M params) |
| Dataset | Kaggle Fake News Classification |

> Numbers are from the reference deployment. Re-run `evaluate.py` on your own split to reproduce.

---

##  Architecture

```
                ┌──────────────────┐
   Telegram ───▶│  Telegram Bot    │──┐
                └──────────────────┘  │
                                      ▼
                ┌──────────────────┐  ┌─────────────────────┐
   Browser  ───▶│  FastAPI Web App │─▶│  DistilBERT Model   │
                └──────────────────┘  │  + Explainability   │
                                      └─────────────────────┘
                                                │
                                                ▼
                                      ┌─────────────────────┐
                                      │  Verdict + Confidence│
                                      │  + Explanation       │
                                      └─────────────────────┘
```

**Stack:**
- **Model:** DistilBERT (HuggingFace `transformers`)
- **API:** FastAPI + Uvicorn
- **Bot:** `python-telegram-bot`
- **Explainability:** attention weights / token attribution (e.g., Integrated Gradients or LIME)
- **Deployment:** Nginx reverse proxy + systemd + HTTPS (Let's Encrypt), AWS EC2 `t2.small`

---

##  Quick Start

### 1. Clone

```bash
git clone https://github.com/<your-username>/smartfactcheck-bot.git
cd smartfactcheck-bot
```

### 2. Create environment & install

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
MODEL_PATH=./models/distilbert-fakenews
HF_MODEL_NAME=distilbert-base-uncased
API_HOST=0.0.0.0
API_PORT=8000
```

### 4. Download / train the model

```bash
# Option A: use the pre-trained checkpoint
python scripts/download_model.py

# Option B: fine-tune from scratch
python train.py --epochs 3 --batch_size 16 --lr 2e-5
```

### 5. Run the API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://localhost:8000/docs` for interactive Swagger docs.

### 6. Run the Telegram bot

```bash
python bot.py
```

Message your bot with any headline or paragraph → get a verdict + explanation.

---

##  How It Works

1. **Input** — user submits text via Telegram or the web form.
2. **Preprocessing** — clean, truncate to 512 tokens, tokenize with DistilBERT tokenizer.
3. **Classification** — model outputs `P(fake)` and `P(real)`.
4. **Explainability** — token-attribution scores highlight which words drove the decision.
5. **Response** — verdict (`REAL` / `FAKE`), confidence %, and the top contributing tokens.

### Example API call

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Scientists confirm the moon is made of cheese."}'
```

```json
{
  "label": "FAKE",
  "confidence": 0.982,
  "explanation": {
    "top_tokens": ["moon", "cheese", "confirm"],
    "method": "integrated_gradients"
  }
}
```

---

##  Project Structure

```
smartfactcheck-bot/
├── app/
│   ├── main.py              # FastAPI entrypoint
│   ├── model.py             # Model loading & inference
│   ├── explain.py           # Explainability engine
│   └── schemas.py           # Pydantic request/response models
├── bot/
│   └── telegram_bot.py      # Telegram interface
├── training/
│   ├── train.py             # Fine-tuning script
│   └── evaluate.py          # Metrics & evaluation
├── models/                  # Saved checkpoints (gitignored)
├── data/                    # Dataset (gitignored)
├── scripts/
│   └── download_model.py
├── tests/
│   └── test_api.py
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 🐳 Docker

```bash
docker compose up --build
```

Services: `api` (FastAPI) and `bot` (Telegram). Model volume mounted from `./models`.

---

##  Testing

```bash
pytest tests/ -v
```

---

##  Dataset

- **Source:** [Kaggle Fake News Classification](https://www.kaggle.com/datasets)
- **Labels:** `0 = real`, `1 = fake`
- **Split:** 80 / 10 / 10 (train / val / test)

> Please respect the dataset license. Do not commit raw data to the repo.

---

##  Roadmap

- [ ] Multilingual support (XLM-R)
- [ ] Image & video claim analysis
- [ ] Source credibility scoring
- [ ] Browser extension
- [ ] Human-in-the-loop fact-checker dashboard
- [ ] Blockchain-anchored audit log

---

##  Contributing

Contributions are welcome! Please:

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/your-feature`)
3. Commit (`git commit -m "feat: add ..."`)
4. Push and open a Pull Request

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for details.

---

## ⚠️ Disclaimer

SmartFactCheckBot is a **decision-support tool**, not a ground-truth oracle. It can be wrong. Always verify critical information with authoritative sources before acting on it.

---

##  License

MIT License — see [`LICENSE`](LICENSE) for details.

---

##  Citation

If you use this work, please cite:

```bibtex
@inproceedings{smartfactcheckbot2025,
  title     = {SmartFactCheckBot: A Dual-Interface AI Platform for Real-Time
               Misinformation Detection with Explainable Predictions},
  author    = {<Your Name>},
  year      = {2025},
  publisher = {IEEE}
}
```

---

## 🙏 Acknowledgements

- [HuggingFace Transformers](https://huggingface.co/transformers/)
- [DistilBERT](https://arxiv.org/abs/1910.01108) (Sanh et al., 2019)
- [FastAPI](https://fastapi.tiangolo.com/)
- [python-telegram-bot](https://python-telegram-bot.org/)
