"""Find the tracks that sound closest to a description.

Run from the project folder: python -m semblo.search "calm piano" [--model larger_clap_general]
"""
import argparse

import numpy as np
import pandas as pd

from semblo.audio import load_audio, split_windows
from semblo.check_links import DEAD, REPORT
from semblo.embed import normalise, output_dir, track_vector


def top_k(query, vectors, ids, k=5):
    """Return the IDs and cosine similarities of the k closest unit vectors."""
    scores = vectors @ normalise(query)
    best = np.argsort(scores)[::-1][:k]
    return ids[best], scores[best]


def usable(vectors, tracks, dead):
    """Mark tracks whose source page is gone, and drop repeat uploads of identical audio."""
    tracks = tracks.assign(offline=tracks.index.isin(dead))
    order = np.argsort(tracks.offline.to_numpy(), kind="stable")  # a repeat keeps its live page
    vectors, tracks = vectors[order], tracks.iloc[order]
    first = ~pd.DataFrame(vectors).duplicated().to_numpy()
    return vectors[first], tracks[first]


def load_library(model_name):
    """Return the vectors and track details that search runs over."""
    out = output_dir(model_name)
    dead = []
    if REPORT.exists():
        links = pd.read_csv(REPORT)
        dead = links.track_id[links.status.isin(DEAD)]
    return usable(np.load(out / "embeddings.npy"), pd.read_parquet(out / "metadata.parquet"), dead)


def closest(query, vectors, tracks, k=5):
    """Return a table of the k closest tracks with their scores."""
    ids, scores = top_k(query, vectors, tracks.index.to_numpy(), k)
    return tracks.loc[ids].assign(score=scores)


def embed_clip(clap, path):
    """Embed the first 30 s of an audio file the same way the library was embedded."""
    windows = split_windows(load_audio(path))
    if not windows:
        raise ValueError("less than 1 s of audio")
    return track_vector(clap.embed_audio(windows))


def search_texts(clap, queries, k=5):
    """Return, for each description, a table of the k closest tracks with their scores."""
    vectors, tracks = load_library(clap.name)
    return [closest(q, vectors, tracks, k) for q in clap.embed_text(queries)]


def main():
    """Print the top 5 tracks for each description given on the command line."""
    from semblo.model import DEFAULT_MODEL, MODELS, Clap

    parser = argparse.ArgumentParser()
    parser.add_argument("queries", nargs="+", help="descriptions to search for")
    parser.add_argument("--model", choices=MODELS, default=DEFAULT_MODEL)
    args = parser.parse_args()
    for query, table in zip(args.queries, search_texts(Clap(args.model), args.queries)):
        print(f'\n"{query}"')
        for t in table.itertuples():
            print(f"  {t.score:.3f}  [{t.genre}] {t.artist} - {t.title} ({t.licence})\n         {t.source_url}")


if __name__ == "__main__":
    main()
