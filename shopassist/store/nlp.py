"""Tiny rule-based NLP: intent detection + entity extraction (category, budget, brand)."""
import re

INTENTS = [
    ("greet", r"^\s*(hi|hello|hey|namaste|good (morning|evening))\b"),
    ("track", r"\b(track|status|where is)\b.*\border|\border\b.*\b(status|track)"),
    ("compare", r"\b(compare|vs|versus|difference between)\b"),
    ("help", r"\b(help|how (do|to|can)|what can you)\b"),
    ("recommend", r"\b(recommend|suggest|best|top|good|which)\b"),
]
CATEGORY_WORDS = {
    "Laptops": ["laptop", "laptops", "notebook", "macbook", "ultrabook"],
    "Smartphones": ["phone", "phones", "mobile", "smartphone", "smartphones"],
    "Footwear": ["shoe", "shoes", "sneaker", "sneakers", "sandals", "footwear", "running"],
    "Headphones": ["headphone", "headphones", "earbuds", "earphones", "headset"],
    "Watches": ["watch", "watches", "smartwatch"],
    "Home & Kitchen": ["kitchen", "cooker", "mixer", "blender", "kettle", "vacuum", "appliance"],
}
NUM = r"(?:rs\.?|₹|inr)?\s*([\d,]+(?:\.\d+)?)\s*(k|thousand|lakh)?"


def detect_intent(text):
    t = text.lower()
    for name, pat in INTENTS:
        if re.search(pat, t):
            return name
    return "search"


def _num(m):
    v = float(m.group(1).replace(",", ""))
    unit = (m.group(2) or "").lower()
    return v * (1000 if unit in ("k", "thousand") else 100000 if unit == "lakh" else 1)


def extract_filters(text, categories=(), brands=()):
    t, f = text.lower(), {}
    m = re.search(r"(?:under|below|less than|within|upto|up to|max|budget(?: of)?|<)\s*" + NUM, t)
    if m:
        f["max_price"] = _num(m)
    m = re.search(r"(?:above|over|more than|at least|min|>)\s*" + NUM, t)
    if m:
        f["min_price"] = _num(m)
    words = set(re.findall(r"[a-z&]+", t))
    for cat in categories:
        if cat.lower() in t or words & set(CATEGORY_WORDS.get(cat, [])):
            f["category"] = cat
            break
    for b in brands:
        if b.lower() in t:
            f["brand"] = b
            break
    return f
