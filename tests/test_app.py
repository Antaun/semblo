"""Self-checks for the app's library filtering, clip search and result cards. Run: python -m tests.test_app"""
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile

from semblo.cards import render_results
from semblo.hosting import audio_url, dataset_id
from semblo.search import embed_clip, usable
from semblo.shapes import loudness

tracks = pd.DataFrame({"title": list("abc")}, index=pd.Index([1, 2, 3], name="track_id"))
vectors = np.array([[1, 0], [1, 0], [0, 1]], dtype=np.float32)
kept_vectors, kept = usable(vectors, tracks, dead=[])
assert kept.index.tolist() == [1, 3] and len(kept_vectors) == 2, "identical audio shows once"
kept_vectors, kept = usable(vectors, tracks, dead=[1, 3])
assert kept.index.tolist() == [2, 3], "of two identical uploads, the live page is kept"
assert kept.offline.tolist() == [False, True], "dead links stay searchable, marked"
assert np.allclose(kept_vectors, [[1, 0], [0, 1]])


with tempfile.TemporaryDirectory() as tmp:
    ramp = Path(tmp) / "ramp.wav"
    soundfile.write(ramp, np.linspace(0, 1, 8000), 8000)
    levels = loudness(ramp)
    assert len(levels) == 48 and levels[0] < levels[-1] == 1, "the shape follows the clip's loudness"
    assert loudness(Path(tmp) / "missing.mp3") == [], "no made-up shape for an unreadable clip"


class FakeClap:
    def embed_audio(self, windows):
        assert [len(w) for w in windows] == [480_000] * 3, "only the first 30 s are used"
        return np.array([[2.0, 0], [0, 2.0], [0, 2.0]])


with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "long.wav"
    soundfile.write(path, np.zeros(45 * 8000), 8000)
    assert np.allclose(embed_clip(FakeClap(), path), np.array([1, 2]) / 5**0.5)

row = pd.DataFrame([{
    "title": "<script>alert(1)</script>", "artist": 'A & "B"', "genre": "Rock", "licence": "CC BY",
    "licence_url": "http://creativecommons.org/licenses/by/4.0/",
    "source_url": "javascript:alert(1)", "score": 0.5,
}], index=pd.Index([2], name="track_id"))
page = render_results(row, lambda track_id: f"audio/{track_id}.mp3")
assert "<script>" not in page and "&lt;script&gt;" in page
assert "javascript:" not in page, "only web links are shown"
assert 'src="audio/2.mp3"' in page and "0.50" in page and "CC BY" in page
page = render_results(row.assign(source_url="http://example.org/x", offline=True), str)
assert "no longer online" in page and "example.org" not in page
assert dataset_id({}) is None
assert dataset_id({"SPACE_ID": "someone/semblo"}) == "someone/semblo-clips"
assert audio_url(2, "someone/semblo-clips").endswith("semblo-clips/resolve/main/fma_small/000/000002.mp3")
assert audio_url(2, None).startswith("gradio_api/file=")
print("app OK")
