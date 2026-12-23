"""Content-based recommender: TF-IDF cosine similarity + small popularity / rating boost."""
import re
from django.db.models import Count


def recommend(text, qs):
    items = list(qs.annotate(pop=Count("orderitem")))
    if not items:
        return []
    docs = [f"{p.title} {p.brand} {p.category.category_name} {p.description}" for p in items]
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        m = TfidfVectorizer(stop_words="english").fit_transform(docs + [text])
        sims = cosine_similarity(m[-1], m[:-1])[0]
    except Exception:  # fallback: plain keyword overlap (report s.9 Reliability)
        q = set(re.findall(r"\w+", text.lower()))
        sims = [len(q & set(re.findall(r"\w+", d.lower()))) / (len(q) or 1) for d in docs]
    scored = [(p, float(s), float(s) + 0.05 * p.rating / 5 + 0.01 * min(p.pop, 10)) for p, s in zip(items, sims)]
    scored.sort(key=lambda x: -x[2])
    return [(p, s) for p, s, _ in scored]


def similar(product, qs, k=4):
    others = qs.exclude(pk=product.pk).select_related("category")
    text = f"{product.title} {product.brand} {product.category.category_name} {product.description}"
    return [p for p, _ in recommend(text, others)[:k]]
