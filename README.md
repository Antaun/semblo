---
title: Semblo
sdk: gradio
sdk_version: 6.34.0
python_version: "3.13"
app_file: app.py
pinned: false
---

# Semblo

Find music by how it sounds. Type a description, or upload a short clip, and get the five closest
tracks. This is a non-commercial student project.

## Problem

Most free music libraries are searched by title, genre and tags. Those are often missing or too broad:
"Rock" does not tell you whether a track is calm or aggressive. Semblo searches the audio itself.

## Approach

1. **Music.** `fma_small` from the Free Music Archive: 8,000 clips of 30 seconds. 23 without a
   recognised Creative Commons or public domain licence were left out, 6 files could not be read, and
   12 repeat uploads are shown once, leaving 7,959.
2. **Model.** CLAP (`laion/larger_clap_music_and_speech`, pinned revision) turns both audio and text
   into vectors, so a description can be compared directly with a recording.
3. **Embedding.** Each clip is resampled to 48 kHz mono, cut into 10 second windows, embedded, and
   the window vectors are averaged.
4. **Search.** Cosine similarity in NumPy. At this size no vector database is needed.

One thing worth knowing: the published weights of `laion/larger_clap_music` are untrained (every
phrase gets the same vector). A sanity check now runs before any embedding and stops if unrelated
inputs come out nearly identical.

## Results

Twenty phrases, five each for mood, instrument, tempo and setting. Each method's top five results
were marked relevant or not by ear, without showing title, genre or method. The score is the share of
the five places that held a relevant track (precision at 5).

| | Semblo | Keyword search on genre, tags, title |
|---|---|---|
| All phrases | **82%** | 56% |
| Mood | **96%** | 60% |
| Tempo | **88%** | 56% |
| Instrument | **76%** | 32% |
| Setting | 68% | **76%** |

![Precision at 5](reports/evaluation.png)

Semblo did worse on "a quiet coffee shop" (0% against 80%), "driving, steady rhythm" (60% against
100%) and "background music for a documentary about space" (80% against 100%).

## Limits

- One person marked the results, and that person built the app. Twenty phrases is a small set.
- Details can get lost. "A singer with a soft voice" scored 20% for both methods.
- Keyword search left 11 of its 100 places empty, which count as misses.
- The library is what FMA offered: eight broad genres, 30 second excerpts, no mainstream releases.
- 1,276 of the searchable tracks no longer have a page on the Free Music Archive. Their cards say so.
- Track titles are shown as the artists wrote them, and some contain offensive words.
- Uploads are limited to 15 MB; only the first 30 seconds are used, and the file is then deleted.
  `.m4a` voice memos may not be readable.

## Run it yourself

Needs Python 3.13. The download is about 7.5 GB.

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# download https://os.unil.cloud.switch.ch/fma/fma_metadata.zip and unpack its CSV files into data/fma_metadata/
python -m semblo.licence_report
python -m semblo.download_audio
python -m semblo.embed
python -m semblo.check_links
python app.py
```

Tests: `python -m tests.test_core`, `tests.test_licences`, `tests.test_app`, `tests.test_eval`,
`tests.test_model`. Evaluation: `python judge.py`, then `python -m semblo.evaluation`.

## Credits

- Music: the artists on the [Free Music Archive](https://freemusicarchive.org), each under the licence
  shown on the track's card.
- Dataset: [FMA](https://github.com/mdeff/fma), Defferrard, Benzi, Vandergheynst and Bresson, ISMIR 2017.
- Model: CLAP by [LAION](https://github.com/LAION-AI/CLAP), Wu et al., ICASSP 2023.
- Built with Gradio, PyTorch, Transformers and librosa.
