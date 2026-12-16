import argparse, json, os
import numpy as np, pandas as pd, torch
from datasets import Dataset
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from transformers import (AutoTokenizer, AutoModelForSequenceClassification,
                          DataCollatorWithPadding, Trainer, TrainingArguments)

BASE_MODEL = "distilbert-base-uncased"
ID2LABEL = {0: "REAL", 1: "FAKE"}
LABEL2ID = {"REAL": 0, "FAKE": 1}


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data_dir", required=True)       # has train.csv, val.csv
    p.add_argument("--output_dir", required=True)     # final model + tokenizer
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--batch_size", type=int, default=16)
    p.add_argument("--lr", type=float, default=2e-5)
    p.add_argument("--max_len", type=int, default=256)
    p.add_argument("--smoke", action="store_true", help="tiny run to test the pipeline")
    return p.parse_args()


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    p, r, f1, _ = precision_recall_fscore_support(labels, preds, average="binary", zero_division=0)
    return {"accuracy": accuracy_score(labels, preds), "precision": p, "recall": r, "f1": f1}


def main():
    a = parse_args()
    train_df = pd.read_csv(f"{a.data_dir}/train.csv")
    val_df = pd.read_csv(f"{a.data_dir}/val.csv")
    if a.smoke:
        train_df = train_df.sample(2000, random_state=42)
        val_df = val_df.sample(500, random_state=42)

    tok = AutoTokenizer.from_pretrained(BASE_MODEL)

    def prep(df):
        ds = Dataset.from_dict({"text": df["content"].tolist(), "labels": df["target"].tolist()})
        return ds.map(lambda b: tok(b["text"], truncation=True, max_length=a.max_len),
                      batched=True, remove_columns=["text"])

    train_ds, val_ds = prep(train_df), prep(val_df)

    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=2, id2label=ID2LABEL, label2id=LABEL2ID)

    steps_per_epoch = -(-len(train_df) // a.batch_size)
    warmup_steps = int(0.1 * steps_per_epoch * a.epochs)

    args = TrainingArguments(
        output_dir=a.output_dir + "_checkpoints",
        num_train_epochs=a.epochs,
        per_device_train_batch_size=a.batch_size,
        per_device_eval_batch_size=64,
        learning_rate=a.lr,
        weight_decay=0.01,
        warmup_steps=warmup_steps,
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=1,
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        logging_steps=100,
        fp16=torch.cuda.is_available(),
        report_to="none",
        seed=42,
    )

    trainer = Trainer(
        model=model, args=args,
        train_dataset=train_ds, eval_dataset=val_ds,
        data_collator=DataCollatorWithPadding(tok),
        compute_metrics=compute_metrics,
        processing_class=tok,   # on an older transformers version, use tokenizer=tok
    )
    trainer.train()

    os.makedirs(a.output_dir, exist_ok=True)
    trainer.save_model(a.output_dir)
    tok.save_pretrained(a.output_dir)
    with open(f"{a.output_dir}/train_config.json", "w") as f:
        json.dump({"base_model": BASE_MODEL, "max_len": a.max_len, "epochs": a.epochs,
                   "batch_size": a.batch_size, "lr": a.lr, "id2label": ID2LABEL,
                   "train_rows": len(train_df)}, f, indent=2)
    with open(f"{a.output_dir}/training_log.json", "w") as f:
        json.dump(trainer.state.log_history, f, indent=2)
    print("Saved model + tokenizer to", a.output_dir)


if __name__ == "__main__":
    main()
