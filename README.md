# SmartFactCheckBot

> **AI-powered misinformation detection via Telegram and the Web.**
> A fine-tuned DistilBERT classifier with an explainability layer, built as open-source public-interest technology.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange)](https://pytorch.org/)
[![Transformers](https://img.shields.io/badge/🤗-Transformers-yellow)](https://huggingface.co/transformers/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-green)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

---

## Overview

Misinformation spreads faster than fact-checkers can respond. **SmartFactCheckBot** gives anyone a fast, free and transparent way to check whether a news snippet *looks* real or fake, on the platform they already use.

One model serves two interfaces:

| Interface | Use case |
|-----------|----------|
| **Telegram Bot** | Paste a headline or paragraph and get a verdict in seconds |
| **Web App** | Paste an article and see the verdict, confidence and influential words |

Unlike black-box detectors, every prediction comes with an **explainability layer** that shows which words pushed the model toward its verdict.

> **Important:** SmartFactCheckBot classifies the *writing style* of a text. It does **not** verify facts against external sources. Treat its output as decision support, not as proof. See [Limitations](#limitations).

---

## Features

- **DistilBERT classifier** fine-tuned on the WELFake dataset (Kaggle "Fake News Classification")
- **Dual interface:** Telegram bot and FastAPI web app, both using one `/predict` endpoint
- **Explainability:** LIME highlights the words that influenced each prediction
- **Confidence score** returned with every verdict
- **Fast model inference:** about 10 ms per prediction on a T4 GPU (model only; explanations take longer, see [Performance](#performance))
- **Docker setup:** `docker compose` runs the API and the Telegram bot
- **Reproducible ML pipeline:** cleaning, splitting, training and evaluation scripts, plus the full notebook

---

## Performance

All numbers below come from **our own evaluation** on a held-out test set that was not used for training or model selection.

| Metric | Value |
|--------|-------|
| Test articles | 6,273 |
| Accuracy | **99.20%** |
| Precision (FAKE) | 99.46% |
| Recall (FAKE) | 98.75% |
| F1 score | **99.10%** |
| ROC-AUC | 0.9998 |
| Model latency (T4 GPU, model only) | about 10 ms |
| Base model | `distilbert-base-uncased` (about 66M parameters) |

Confusion matrix (rows = true label, columns = predicted):

|  | Predicted REAL | Predicted FAKE |
|---|---|---|
| **True REAL** | 3,461 | 15 |
| **True FAKE** | 35 | 2,762 |

Graphs (training curves, confusion matrix) and `results.json` are in [`docs/results/`](docs/results/).

**Latency note:** the figure above is for the classifier alone, on a GPU. LIME explanations require many model passes and take a few seconds on a CPU, so the API is slower when explanations are included. Measure it on your own deployment hardware.

---

## Limitations

Please read this section before relying on the model.

- **It detects style, not truth.** The model learned the writing patterns of the WELFake dataset. A false claim written in a calm, official tone can be classified as REAL.
- **Performance drops outside the dataset.** On a small external check of 17 hand-written examples, the model scored 13/17 (76%). All 9 real-news examples were correct, but it caught only 4 of 8 fake examples. Every missed fake was calmly worded, and the model was still 88 to 100% confident. This check is small and informal; it is a warning sign, not a benchmark.
- **Confidence is not the probability that a claim is true.** It reflects how closely the text matches patterns seen in training, and it is often very high even when the model is wrong.
- **The training data is mostly political news from around 2016 to 2018** and is labeled largely by source, so it may not match other topics or today's writing styles.
- **Source shortcuts exist in the dataset.** About 25% of real training articles carry a "- The New York Times" or "- Breitbart" style tag, against about 4% of fake ones. Removing these tags lowered accuracy on a 1,500-article test sample from 99.3% to 97.8%, so the model uses them slightly but does not depend on them.
- **Inputs are truncated** to the first 256 tokens (roughly 150 to 200 words).

### Leakage check

After training we checked for train/test leakage. There are no exact duplicate articles between the splits, and only 0.8% of test articles have near-duplicates in the training set. A simple TF-IDF + logistic regression baseline reaches 94.95%, so this dataset is largely separable by vocabulary and style. We therefore consider 99.2% a valid score on this dataset that overstates real-world performance.

---

## Architecture

```
                ┌──────────────────┐
   Telegram ───▶│  Telegram Bot    │──┐
                └──────────────────┘  │  HTTP
                                      ▼
                ┌──────────────────┐  ┌───────────────────────────┐
   Browser  ───▶│  FastAPI Web App │─▶│  /predict                 │
                └──────────────────┘  │  DistilBERT + LIME        │
                                      └───────────────────────────┘
                                                │
                                                ▼
                                      ┌───────────────────────────┐
                                      │ Verdict + Confidence +    │
                                      │ Explanation + Key words   │
                                      └───────────────────────────┘
```

**Stack**

- **Model:** DistilBERT (Hugging Face `transformers`, PyTorch)
- **Explainability:** LIME
- **API and web app:** FastAPI + Uvicorn
- **Bot:** `python-telegram-bot`
- **Deployment:** Docker and Docker Compose

The Telegram bot does not load the model. It sends user text to the FastAPI `/predict` endpoint, which runs the model.

---

## Quick Start

### 1. Clone

```bash
git clone https://github.com/SAADI773/SmartFactCheckBot.git
cd SmartFactCheckBot
```

### 2. Create an environment and install

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-ml.txt
```

### 3. Get the trained model

The model files (about 250 MB) are not stored in Git. Download the `distilbert-fakenews` folder from the shared link below and place it at `./models/distilbert-fakenews`:

> **Model download:** `<ADD GOOGLE DRIVE LINK HERE>`

The folder contains the model weights, the tokenizer and `train_config.json`.

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill it in:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
MODEL_PATH=./models/distilbert-fakenews
```

See `.env.example` for the full list of variables (API address for the bot, text length limits, and so on).

### 5. Run the API and web app

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- Web app: `http://localhost:8000`
- Interactive API docs (Swagger): `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### 6. Run the Telegram bot

```bash
python -m bot.telegram_bot
```

Send your bot any headline or paragraph to receive a verdict, confidence and the influential words.

### Docker

```bash
docker compose up --build
```

This starts the `api` (FastAPI) and `bot` (Telegram) services. The model folder is mounted from `./models`.

---

## How It Works

1. **Input:** the user submits text through Telegram or the web form (20 to 10,000 characters).
2. **Preprocessing:** the text is tokenized with the DistilBERT tokenizer and truncated to 256 tokens.
3. **Classification:** the model outputs a probability for REAL and for FAKE.
4. **Explainability:** LIME perturbs the text and ranks the words that pushed the model toward its verdict. Common filler words are filtered out.
5. **Response:** verdict, confidence, a short explanation and the top influential words.

### Example API call

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Scientists confirm the moon is made of cheese, NASA hiding the truth."}'
```

Example response (the values are illustrative):

```json
{
  "prediction": "FAKE",
  "confidence": 99.95,
  "explanation": "This text looks like fake news. Words that influenced this result most: NASA, moon, truth. This is an AI estimate based on writing style, not a fact check. Please verify with trusted sources.",
  "influential_tokens": ["NASA", "moon", "truth"],
  "explainability_method": "LIME"
}
```

| Field | Meaning |
|-------|---------|
| `prediction` | `REAL` or `FAKE` |
| `confidence` | 0 to 100, the model's certainty about the predicted label |
| `explanation` | Short readable summary, including a disclaimer |
| `influential_tokens` | Words that most influenced the verdict (can be empty) |
| `explainability_method` | `LIME` |

---

## ML Pipeline

The full pipeline is documented in [`docs/ML_PIPELINE.md`](docs/ML_PIPELINE.md) and implemented in [`training/`](training/) and the notebook in [`notebooks/`](notebooks/).

| Step | Details |
|------|---------|
| Dataset | WELFake (Kaggle "Fake News Classification"), 72,134 articles. Labels verified as `0 = REAL`, `1 = FAKE` |
| Cleaning | Dropped rows without text, texts under 20 words, label conflicts and exact duplicates; removed URLs and "(Reuters)" tags. Result: 62,729 articles |
| Split | Stratified 80/10/10 (seed 42): 50,183 train / 6,273 validation / 6,273 test |
| Model | `distilbert-base-uncased`, max length 256 |
| Training | 3 epochs, batch size 16, learning rate 2e-5, weight decay 0.01, 10% warmup; best checkpoint chosen by validation F1 |
| Evaluation | Accuracy, precision, recall, F1, ROC-AUC, confusion matrix, latency, misclassified examples |
| Explainability | LIME on the first 200 words, with temperature-softened probabilities for more useful weights |

### Using the model in Python

```python
from app.model import get_model, predict_news

result = predict_news("Some news text ...", explain=True)
# {"label": "FAKE", "confidence": 0.9995, "probabilities": {...},
#  "top_tokens": [...], "token_weights": {...}, "method": "lime"}
```

`explain=False` skips LIME and returns much faster (without influential words). Set `MODEL_PATH` to the model folder first.

### Retraining

```bash
python training/train.py --data_dir data_splits --output_dir models/distilbert-fakenews \
    --epochs 3 --batch_size 16 --lr 2e-5 --max_len 256

python training/evaluate.py --model_dir models/distilbert-fakenews \
    --data_dir data_splits --out_dir docs/results
```

A GPU is strongly recommended (training takes about 18 minutes on a T4). Prepare `data_splits/` with `training/data_utils.py` or follow the notebook.

---

## Project Structure

```
SmartFactCheckBot/
├── app/
│   ├── main.py              # FastAPI entrypoint
│   ├── config.py            # Settings and limits
│   ├── schemas.py           # Request/response models
│   ├── model.py             # Model loading and prediction
│   ├── explain.py           # LIME explainability
│   ├── services/
│   │   └── predictor.py     # Connects the API to the model
│   ├── static/              # Web app assets
│   └── templates/           # Web app pages
├── bot/
│   └── telegram_bot.py      # Telegram interface
├── mock_api/                # Mock API for testing the bot without the model
├── training/
│   ├── data_utils.py        # Cleaning and splitting
│   ├── train.py             # Fine-tuning script
│   └── evaluate.py          # Metrics and evaluation
├── docs/
│   ├── ML_PIPELINE.md       # ML pipeline documentation
│   └── results/             # Graphs and results.json
├── notebooks/               # Full ML notebook
├── tests/                   # API tests
├── requirements.txt         # API, web app and bot dependencies
├── requirements-ml.txt      # Model and training dependencies
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

Model files and datasets are not stored in the repository.

---

## Testing

```bash
pytest tests/ -v
```

---

## Dataset

- **Source:** WELFake dataset, Kaggle "Fake News Classification" (72,134 articles, merged from four public news datasets)
- **Labels:** `0 = REAL`, `1 = FAKE` (verified by checking the articles; the original dataset page states the opposite)
- **Split:** 80 / 10 / 10 (train / validation / test)

> Please respect the dataset license and do not commit raw data to the repository.

---

## Roadmap

- [ ] Train on more varied and recent data, including calmly worded misinformation
- [ ] Source credibility scoring and retrieval-based fact checking
- [ ] Multilingual support (XLM-R)
- [ ] Image and video claim analysis
- [ ] Browser extension
- [ ] Human-in-the-loop fact-checker dashboard
- [ ] Faster explanations (cached or approximate attribution)

---

## Contributing

Contributions are welcome. Please:

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/your-feature`)
3. Commit (`git commit -m "feat: add ..."`)
4. Push and open a Pull Request

---

## Disclaimer

SmartFactCheckBot is a **decision-support tool**, not a ground-truth oracle. It judges the writing style of a text, it can be wrong, and its confidence score is not the probability that a claim is true. Always verify important information with authoritative sources before acting on it.

---

## License

MIT License. See [`LICENSE`](LICENSE) for details.

---

## Acknowledgements

- [Hugging Face Transformers](https://huggingface.co/transformers/)
- [DistilBERT](https://arxiv.org/abs/1910.01108) (Sanh et al., 2019)
- [LIME](https://github.com/marcotcr/lime) (Ribeiro et al., 2016)
- [FastAPI](https://fastapi.tiangolo.com/)
- [python-telegram-bot](https://python-telegram-bot.org/)
- WELFake dataset: Verma, Agrawal, Amorim and Prodan, "WELFake: Word Embedding Over Linguistic Features for Fake News Detection," *IEEE Transactions on Computational Social Systems*, 2021.
