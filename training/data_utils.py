import re
import pandas as pd
from sklearn.model_selection import train_test_split

URL_RE = re.compile(r"https?://\S+|www\.\S+")
DATELINE_RE = re.compile(r"^[^()]{0,60}\(Reuters\)\s*[-–—]?\s*")


def clean_text(t):
    t = "" if pd.isna(t) else str(t)
    t = URL_RE.sub(" ", t)
    t = DATELINE_RE.sub("", t)          # "WASHINGTON (Reuters) - " style prefix
    t = t.replace("(Reuters)", " ")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def load_and_prepare(csv_path, fake_label_in_csv, min_words=20):
    """Returns DataFrame[content, target] with target 1=FAKE, 0=REAL."""
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=["text", "label"]).copy()     # titles may be missing, keep those rows
    df["target"] = (df["label"] == fake_label_in_csv).astype(int)
    t = df["title"].map(clean_text)
    b = df["text"].map(clean_text)
    df["content"] = (t + ". " + b).where(t != "", b).str.strip()
    df = df[df["content"].str.split().str.len() >= min_words]
    # drop texts that appear with conflicting labels, then exact duplicates
    conflict = df.groupby("content")["target"].transform("nunique") > 1
    df = df[~conflict].drop_duplicates("content")
    return df[["content", "target"]].reset_index(drop=True)


def split_data(df, seed=42):
    """80/10/10 stratified split."""
    train, temp = train_test_split(df, test_size=0.2, stratify=df["target"], random_state=seed)
    val, test = train_test_split(temp, test_size=0.5, stratify=temp["target"], random_state=seed)
    return (train.reset_index(drop=True),
            val.reset_index(drop=True),
            test.reset_index(drop=True))
