"""Embed tracks with resume support.

Run from the project folder: python -m semblo.embed [--limit 200] [--model larger_clap_general]
"""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from tqdm import tqdm

from semblo.audio import load_audio, split_windows
from semblo.download_audio import DATA, clip_name



def output_dir(model_name):
    """Keep each model's vectors apart, so resuming can never mix two models."""
    return DATA / "embeddings" / model_name


def normalise(vectors):
    """Scale each vector to length 1."""
    return vectors / np.linalg.norm(vectors, axis=-1, keepdims=True)


def track_vector(rows):
    """Average a clip's window vectors into one unit vector."""
    return normalise(rows.mean(axis=0))


def read_checkpoint(out):
    """Return the track IDs and vectors finished so far."""
    path = out / "checkpoint.npz"
    if not path.exists():
        return [], []
    with np.load(path) as saved:
        return saved["ids"].tolist(), list(saved["vectors"])


def write_checkpoint(out, ids, vectors):
    """Save progress in one step, so a crash cannot leave a half-written file."""
    temporary = out / "checkpoint.tmp.npz"
    np.savez(temporary, ids=np.array(ids), vectors=np.array(vectors, dtype=np.float32))
    os.replace(temporary, out / "checkpoint.npz")


def embed_tracks(track_ids, load, embed, out, batch_size=8):
    """Embed every track not yet done; log and skip the ones that cannot be read."""
    out.mkdir(parents=True, exist_ok=True)
    ids, vectors = read_checkpoint(out)
    done = set(ids)
    todo = [i for i in track_ids if i not in done]

    def try_load(track_id):
        try:
            windows = load(track_id)
            if not windows:
                raise ValueError("less than 1 s of audio")
            return track_id, windows, None
        except Exception as error:  # any unreadable file is skipped, never fatal
            return track_id, None, error

    with ThreadPoolExecutor() as pool, tqdm(total=len(todo), unit="track") as progress:
        for start in range(0, len(todo), batch_size):
            batch = list(pool.map(try_load, todo[start:start + batch_size]))
            good = [(i, w) for i, w, error in batch if error is None]
            with (out / "failed.log").open("a") as log:
                log.writelines(f"{i}\t{e!r}\n" for i, _, e in batch if e is not None)
            if good:
                rows = embed([window for _, windows in good for window in windows])
                ends = np.cumsum([len(windows) for _, windows in good])
                for (track_id, _), part in zip(good, np.split(rows, ends[:-1])):
                    ids.append(track_id)
                    vectors.append(track_vector(part))
                write_checkpoint(out, ids, vectors)
            progress.update(len(batch))


def export(tracks, out):
    """Write embeddings.npy and metadata.parquet with rows in the same order."""
    ids, vectors = read_checkpoint(out)
    np.save(out / "embeddings.npy", np.array(vectors, dtype=np.float32))
    tracks.loc[ids].to_parquet(out / "metadata.parquet")


def sample_ids(tracks, limit):
    """Pick about `limit` tracks spread evenly across genres, the same ones each run."""
    per_genre = limit // tracks["genre"].nunique()
    return tracks.groupby("genre").sample(per_genre, random_state=0).index.tolist()


def main():
    """Embed a sample or the whole usable set, then export."""
    from semblo.model import DEFAULT_MODEL, MODELS, Clap
    from semblo.sanity import check_model

    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="embed only this many, spread across genres")
    parser.add_argument("--model", choices=MODELS, default=DEFAULT_MODEL)
    args = parser.parse_args()
    limit, out = args.limit, output_dir(args.model)
    tracks = pd.read_parquet(DATA / "tracks.parquet")
    ids = sample_ids(tracks, limit) if limit else tracks.index.tolist()
    clap = Clap(args.model)
    check_model(clap)
    print(f"sanity check OK; using {clap.name} on {clap.device}")

    def load(track_id):
        return split_windows(load_audio(DATA / clip_name(track_id)))

    embed_tracks(ids, load, clap.embed_audio, out)
    export(tracks, out)
    print(f"saved {len(read_checkpoint(out)[0])} embeddings to {out.relative_to(DATA.parent)}")


if __name__ == "__main__":
    main()
