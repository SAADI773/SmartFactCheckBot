import argparse, json, os, time
import numpy as np, pandas as pd, torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import (accuracy_score, precision_recall_fscore_support, roc_auc_score,
                             confusion_matrix, ConfusionMatrixDisplay, classification_report)
from transformers import AutoTokenizer, AutoModelForSequenceClassification

NAMES = ["REAL", "FAKE"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model_dir", required=True)
    p.add_argument("--data_dir", required=True)     # has test.csv
    p.add_argument("--out_dir", required=True)
    a = p.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(a.model_dir)
    model = AutoModelForSequenceClassification.from_pretrained(a.model_dir).to(device).eval()
    max_len = json.load(open(f"{a.model_dir}/train_config.json"))["max_len"]

    test = pd.read_csv(f"{a.data_dir}/test.csv")
    texts, y = test["content"].tolist(), test["target"].values

    probs = []
    for i in range(0, len(texts), 64):
        enc = tok(texts[i:i + 64], truncation=True, max_length=max_len,
                  padding=True, return_tensors="pt").to(device)
        with torch.no_grad():
            probs.append(torch.softmax(model(**enc).logits, dim=-1).cpu().numpy())
    probs = np.vstack(probs)
    preds = probs.argmax(axis=1)

    acc = accuracy_score(y, preds)
    prec, rec, f1, _ = precision_recall_fscore_support(y, preds, average="binary", zero_division=0)
    auc = roc_auc_score(y, probs[:, 1])
    cm = confusion_matrix(y, preds)

    # single-text latency (model only, no explanation)
    lat = []
    for t in texts[:50]:
        s = time.time()
        enc = tok(t, truncation=True, max_length=max_len, return_tensors="pt").to(device)
        with torch.no_grad():
            model(**enc)
        lat.append((time.time() - s) * 1000)

    results = {"test_rows": len(y), "accuracy": acc, "precision": prec, "recall": rec,
               "f1": f1, "roc_auc": auc, "confusion_matrix": cm.tolist(),
               "avg_latency_ms": float(np.mean(lat[5:])), "latency_device": device}
    json.dump(results, open(f"{a.out_dir}/results.json", "w"), indent=2)
    print(json.dumps(results, indent=2))
    print(classification_report(y, preds, target_names=NAMES, digits=4))

    ConfusionMatrixDisplay(cm, display_labels=NAMES).plot(cmap="Blues", values_format="d")
    plt.title("Confusion matrix (test set)")
    plt.savefig(f"{a.out_dir}/04_confusion_matrix.png", dpi=150, bbox_inches="tight")
    plt.close()

    wrong = test.assign(pred=preds, p_fake=probs[:, 1])[preds != y]
    wrong.to_csv(f"{a.out_dir}/misclassified.csv", index=False)
    print("Misclassified:", len(wrong))


if __name__ == "__main__":
    main()
