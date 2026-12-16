from lime.lime_text import LimeTextExplainer

CLASS_NAMES = ["REAL", "FAKE"]
_explainer = LimeTextExplainer(class_names=CLASS_NAMES, random_state=42)

STOP = {"the","a","an","is","are","was","were","be","been","of","to","in","on","at","for","and",
        "or","but","by","with","as","it","its","that","this","these","those","from","has","have",
        "had","not","no","he","she","they","we","you","i","his","her","their","our","will","would",
        "can","could","said","says","also","than","then","so","if","about","into","over","after"}


def explain_prediction(text, proba_fn, label_id, top_k=5, num_samples=500, max_words=200):
    """LIME explanation. Returns [(word, weight)], strongest first, filler words removed."""
    snippet = " ".join(text.split()[:max_words])
    exp = _explainer.explain_instance(
        snippet, proba_fn, labels=(label_id,),
        num_features=25, num_samples=num_samples)
    pairs = [(str(w), float(s)) for w, s in exp.as_list(label=label_id)
             if s > 0 and w.lower() not in STOP and len(w) > 2]
    pairs.sort(key=lambda x: -x[1])
    return pairs[:top_k]
