"""Score de lisibilité (vraisemblance en français) d'un texte sans espaces."""
from __future__ import annotations

import math

from .language_stats import BIGRAM_FREQ, LETTER_FREQ

_LOG_LETTER = {c: math.log(p / 100) for c, p in LETTER_FREQ.items()}
_LOG_BIGRAM = {b: math.log(p / 100) for b, p in BIGRAM_FREQ.items()}
_LOG_BIGRAM_FLOOR = math.log(0.02 / 100)


def score_text(text: str) -> float:
    """Plus le score est élevé, plus le texte ressemble à du français."""
    if not text:
        return float("-inf")
    letters = sum(_LOG_LETTER[c] for c in text) / len(text)
    if len(text) < 2:
        return letters
    bigrams = sum(_LOG_BIGRAM.get(text[i:i + 2], _LOG_BIGRAM_FLOOR) for i in range(len(text) - 1))
    return letters + bigrams / (len(text) - 1)
