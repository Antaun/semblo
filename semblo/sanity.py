"""Catch a broken model before it embeds anything: unrelated inputs must give different vectors."""
import numpy as np
import pandas as pd

from semblo.audio import load_audio, split_windows
from semblo.download_audio import DATA, clip_name

LIMIT = 0.95
PHRASES = [
    "calm solo piano",
    "aggressive heavy metal with distorted guitars",
    "hip hop beat with rapping",
    "birds singing in a forest",
]
CLIP_GENRES = ["Electronic", "Folk", "Hip-Hop", "Rock"]


def near_identical(vectors, labels, limit=LIMIT):
    """Return every pair of unit vectors whose cosine similarity is above the limit."""
    scores = vectors @ vectors.T
    return [
        (labels[i], labels[j], float(scores[i, j]))
        for i in range(len(labels))
        for j in range(i + 1, len(labels))
        if scores[i, j] > limit
    ]


def sanity_clips():
    """Pick one fixed clip from each of four clearly different genres."""
    tracks = pd.read_parquet(DATA / "tracks.parquet")
    picked = tracks[tracks["genre"].isin(CLIP_GENRES)].groupby("genre").sample(1, random_state=0)
    return picked.index.tolist()


def check_model(clap):
    """Stop with an explanation if any two phrases or any two clips look alike."""
    ids = sanity_clips()
    clips = np.stack([
        clap.embed_audio(split_windows(load_audio(DATA / clip_name(i)))).mean(axis=0) for i in ids
    ])
    clips /= np.linalg.norm(clips, axis=1, keepdims=True)
    problems = near_identical(clap.embed_text(PHRASES), PHRASES)
    problems += near_identical(clips, [f"track {i}" for i in ids])
    if problems:
        lines = "\n".join(f"  {score:.3f}  {a}  /  {b}" for a, b, score in problems)
        raise SystemExit(f"Sanity check FAILED for {clap.name}: near-identical pairs:\n{lines}")
