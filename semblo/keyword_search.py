"""The baseline: ordinary word matching on genre, tags and title. It never hears the audio."""
import re

import numpy as np

STOPWORDS = {"a", "an", "and", "the", "for", "of", "in", "on", "with", "at", "to", "about", "music"}


def words(text):
    """The set of lower-case words in a piece of text."""
    return set(re.findall(r"[a-z0-9]+", str(text).lower()))


def keyword_search(query, tracks, k=5):
    """Return up to k tracks sharing words with the query; rarer words count for more."""
    texts = [words(f"{t.genre} {t.title} {' '.join(t.tags)}") for t in tracks.itertuples()]
    scores = np.zeros(len(tracks))
    for word in words(query) - STOPWORDS:
        has = np.array([word in text for text in texts])
        if has.any():
            scores += has * np.log(1 + len(tracks) / has.sum())
    # ties are common, so break them by a fixed shuffle rather than by track number
    order = np.random.default_rng(0).permutation(len(tracks))
    best = order[np.argsort(-scores[order], kind="stable")][:k]
    return tracks.iloc[best[scores[best] > 0]]
