"""Self-checks for windowing, search and resumable embedding. Run: python -m tests.test_core"""
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from semblo.audio import SAMPLE_RATE, split_windows
from semblo.embed import embed_tracks, export
from semblo.sanity import near_identical
from semblo.search import top_k

sec = SAMPLE_RATE


def lengths(n):
    return [len(w) for w in split_windows(np.zeros(n))]


assert lengths(30 * sec) == [10 * sec] * 3
assert lengths(30 * sec - 100) == [10 * sec, 10 * sec, 10 * sec - 100]
assert lengths(20 * sec + 100) == [10 * sec] * 2, "a sliver under 1 s is dropped"
assert lengths(3 * sec) == [3 * sec]
assert lengths(100) == []

vectors = np.array([[1, 0], [0, 1], [0.6, 0.8]], dtype=np.float32)
ids, scores = top_k(np.array([0.0, 2.0]), vectors, np.array([10, 20, 30]), k=2)
assert ids.tolist() == [20, 30] and np.allclose(scores, [1.0, 0.8])


calls = []


def fake_load(track_id):
    calls.append(track_id)
    if track_id == 2:
        raise ValueError("corrupt")
    return [np.full(4, track_id), np.full(4, track_id)]


def fake_embed(windows):
    return np.stack(windows).astype(np.float32)


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    embed_tracks([1, 2, 3], fake_load, fake_embed, out, batch_size=2)
    calls.clear()
    embed_tracks([1, 2, 3, 4], fake_load, fake_embed, out, batch_size=2)
    assert sorted(calls) == [2, 4], "done tracks are skipped, failed ones retried"
    assert "2\t" in (out / "failed.log").read_text()
    tracks = pd.DataFrame({"title": list("abcd")}, index=pd.Index([1, 2, 3, 4], name="track_id"))
    export(tracks, out)
    saved = pd.read_parquet(out / "metadata.parquet")
    assert saved.index.tolist() == [1, 3, 4] and saved.title.tolist() == list("acd")
    saved_vectors = np.load(out / "embeddings.npy")
    assert saved_vectors.shape == (3, 4)
    assert np.allclose(np.linalg.norm(saved_vectors, axis=1), 1)
same = np.array([[1, 0], [0.999, 0.04], [0, 1]], dtype=np.float32)
assert [(a, b) for a, b, _ in near_identical(same, ["x", "y", "z"])] == [("x", "y")]
assert near_identical(np.eye(3, dtype=np.float32), ["x", "y", "z"]) == []
print("core OK")
