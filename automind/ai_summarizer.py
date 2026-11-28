"""Lightweight extractive text & log summarizer with keyword extraction."""

from __future__ import annotations

import re
from collections import Counter


STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "is", "are", "was", "were", "be", "been", "this", "that", "it", "as",
    "by", "from", "into", "we", "you", "they", "i",
}


def summarize_text(text: str, max_sentences: int = 3) -> dict[str, object]:
    """Score sentences by term frequency and extract key topics."""
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return {"summary": "", "keywords": [], "sentence_count": 0}

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    words = [w.lower() for w in re.findall(r"[a-zA-Z]{3,}", cleaned) if w.lower() not in STOPWORDS]
    freq = Counter(words)

    scored: list[tuple[int, float, str]] = []
    for idx, sentence in enumerate(sentences):
        tokens = [w.lower() for w in re.findall(r"[a-zA-Z]{3,}", sentence) if w.lower() not in STOPWORDS]
        score = sum(freq[t] for t in tokens) / max(len(tokens), 1)
        scored.append((idx, score, sentence))

    top_sentences = sorted(scored, key=lambda x: x[1], reverse=True)[:max_sentences]
    ordered = [item[2] for item in sorted(top_sentences, key=lambda x: x[0])]
    keywords = [word for word, _ in freq.most_common(6)]

    return {
        "summary": " ".join(ordered),
        "keywords": keywords,
        "sentence_count": len(sentences),
    }
