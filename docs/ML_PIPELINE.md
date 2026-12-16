# SmartFactCheckBot: ML Pipeline

Author: Aayla Zahid (Member 1, AI/ML Engineer)

## Dataset
WELFake (Kaggle "Fake News Classification"), 72,134 articles. Verified: 0 = REAL, 1 = FAKE
(label 0 articles contain "(Reuters)" in 61% of cases, label 1 in 0.04%).

## Cleaning and split (training/data_utils.py)
Dropped rows without text, texts under 20 words, label conflicts and exact duplicates.
Removed URLs and "(Reuters)" tags. Result: 62,729 articles.
Stratified 80/10/10 split (seed 42): train 50,183 / val 6,273 / test 6,273.

## Model (training/train.py)
distilbert-base-uncased, max length 256 tokens, 3 epochs, batch size 16, learning rate 2e-5,
weight decay 0.01, 10% warmup, best checkpoint by validation F1. Trained on a T4 GPU in about 18 minutes.

## Results on our own test set (training/evaluate.py)
| Metric | Value |
|---|---|
| Accuracy | 99.20% |
| Precision | 99.46% |
| Recall | 98.75% |
| F1 | 99.10% |
| ROC-AUC | 0.9998 |
| Latency (model only, T4 GPU) | ~10 ms |

Confusion matrix (rows = true REAL, FAKE; columns = predicted REAL, FAKE): [[3461, 15], [35, 2762]].
Graphs and results.json are in docs/results/. These numbers are our own; the README's 94.7% was not reproduced and not used.

## Explainability (app/explain.py)
LIME on the first 200 words, 500 samples, using temperature-softened probabilities, with filler words removed.
Returns the top 5 words pushing toward the predicted class. Explanations take a few seconds on CPU, so make them optional.

## Integration (app/model.py)
`get_model()` loads the model once. `predict_news(text, explain=True)` returns:
label (REAL/FAKE), confidence, probabilities, top_tokens, token_weights, method ("lime").
Set the MODEL_PATH environment variable to the model folder.
Model download: https://drive.google.com/drive/folders/1zim0Fk09UAMfeRSsDj8zKJQZHfCsxibw?usp=sharing

## Limitations
- External check on 17 hand-written examples outside the dataset: 13/17 correct (76%). All 9 real examples were correct,
  but only 4/8 fake examples were caught. Every missed fake was written in a calm, official tone, and the model was
  still 88-100% confident.
- The model mostly learns writing style from the training data and does not verify facts. Its confidence is not the
  probability that a claim is true.
- Inputs are truncated to the first 256 tokens.
- The training data is mostly political news from around 2016-2018.
- Treat results as decision support and verify important claims with authoritative sources.
- Leakage check: no exact duplicate articles exist between train and test, and only 0.8% of test articles have
  near-duplicates in the training set. The dataset does contain a small source shortcut: 24.9% of real training
  articles end with a "- The New York Times" or "- Breitbart" tag, against 3.7% of fake articles. Removing these tags
  lowered accuracy on a 1,500-article test sample from 99.3% to 97.8%. A simple TF-IDF + logistic regression baseline
  reaches 94.95%, so the dataset is largely separable by vocabulary and style. The 99.2% is a valid in-distribution
  score, but it overstates real-world performance.
- Training note: validation loss rose slightly in epoch 3 (0.031 to 0.042) while accuracy stayed flat, so 2 epochs
  would have been enough.
