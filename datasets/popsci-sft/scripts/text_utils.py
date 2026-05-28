"""Shared text normalization and quote_hash for popsci-sft."""

from __future__ import annotations

import hashlib
import re
import unicodedata


def normalize_for_hash(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def quote_hash(text: str) -> str:
    """SHA256 first 8 hex chars (lowercase), per tech plan §2.2."""
    norm = normalize_for_hash(text)
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:8]


def char_ngrams(text: str, n: int = 3) -> set[str]:
    text = re.sub(r"\s+", "", text.lower())
    if not text:
        return set()
    if len(text) <= n:
        return {text}
    return {text[i : i + n] for i in range(len(text) - n + 1)}


def jaccard_similarity(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0
