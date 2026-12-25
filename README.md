---
title: Semblo
sdk: gradio
sdk_version: 6.34.0
python_version: "3.13"
app_file: app.py
pinned: false
license: mit
---

# Semblo

Find music by how it sounds. Type a description, or upload a short clip, and get the five closest
tracks from 7,959 freely licensed ones. This is a non-commercial student project.

**[Try it live](https://huggingface.co/spaces/AntaunBobby/semblo)**

![The Semblo home page: a headline, a search box and a large record](docs/images/landing.png)

## Contents

[Problem](#problem) · [Features](#features) · [Screens](#screens) · [How it works](#how-it-works) ·
[Results](#results) · [Limits](#limits) · [Run it yourself](#run-it-yourself) ·
[Project structure](#project-structure) · [Deploy](#deploy) · [Licences and privacy](#licences-and-privacy) ·
[Credits](#credits)

## Problem

Most free music libraries are searched by title, genre and tags. Those are often missing or too broad:
"Rock" does not tell you whether a track is calm or aggressive. Semblo searches the audio itself.

## Features

- **Search by description**, such as "calm piano for a rainy evening".
- **Search by sound**: upload a short clip and get tracks that sound like it.
- **Ready-made examples** to try with one click.
- **Listening deck**: the selected track sits on a large record. The needle rests nearer the centre
  for a closer match, and a slider moves through the clip.
- **Sound shapes**: each card's play button is drawn from that clip's real loudness.
- **On every result**: title, artist, genre, similarity score, licence and source link.
- **Works on phones**, respects the reduced motion setting, and plays one track at a time.

## Screens

Results on a wide screen (900 px and up):

![Results page: a record player on the left and five track cards on the right](docs/images/results.png)

On a phone the same results stack in one column:

<img src="docs/images/phone.png" alt="Results on a phone: the record above the track cards" width="300">

## How it works

```
8,000 clips ─▶ licence filter ─▶ CLAP audio model ─▶ one vector per track ─┐
                                                                           ├─▶ cosine similarity ─▶ top 5
typed words (or an uploaded clip) ─▶ CLAP ─▶ one vector ───────────────────┘
```

1. **Music.** `fma_small` from the Free Music Archive: 8,000 clips of 30 seconds. 23 without a
   recognised Creative Commons or public domain licence were left out, 6 files could not be read, and
   12 repeat uploads are shown once, leaving 7,959.
2. **Model.** CLAP turns both audio and text into vectors (lists of numbers) in the same space, so a
   description can be compared directly with a recording. Semblo uses
   `laion/larger_clap_music_and_speech` at a pinned revision.
3. **Embedding.** Each clip is resampled to 48 kHz mono, cut into 10 second windows, embedded, and
   the window vectors are averaged and scaled to the same length. Vectors are stored with NumPy and
   track details in Parquet.
4. **Search.** Cosine similarity in NumPy. At this size no vector database is needed.

**Choosing the model.** On a 200 clip trial, the closest other clip had the same genre 56% of the
time with `music_and_speech` and 48% with `larger_clap_general` (chance is about 12%). Details are in
[reports/stage2_model_comparison.md](reports/stage2_model_comparison.md). The published weights of
`laion/larger_clap_music` are untrained (every phrase gets the same vector), so a sanity check now
runs before any embedding and stops if unrelated inputs come out nearly identical.

**The app.** A single Gradio page. `design/` holds the design system (cobalt, navy and coral, with
the Unbounded and Figtree fonts), `style.css` adapts it to Gradio, and `player.js` handles the record,
needle, slider and play buttons. It runs on a Mac's GPU or on an ordinary CPU.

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

![Bar chart of precision at 5 for Semblo and keyword search](reports/evaluation.png)

Semblo did worse on "a quiet coffee shop" (0% against 80%), "driving, steady rhythm" (60% against
100%) and "background music for a documentary about space" (80% against 100%). Every phrase is listed
in [reports/evaluation.md](reports/evaluation.md).

## Limits

- One person marked the results, and that person built the app. Twenty phrases is a small set.
- Details can get lost. "A singer with a soft voice" scored 20% for both methods.
- Keyword search left 11 of its 100 places empty, which count as misses.
- The library is what FMA offered: eight broad genres, 30 second excerpts, no mainstream releases.
- 1,276 of the searchable tracks no longer have a page on the Free Music Archive. Their cards say so.
- Track titles are shown as the artists wrote them, and some contain offensive words.
- Uploads are limited to 15 MB; only the first 30 seconds are used. `.m4a` voice memos may not be
  readable.

## Run it yourself

You need Python 3.13, `curl`, and about 16 GB of free disk space (the music download is 7.7 GB and
is then unpacked). The CLAP model downloads on first use.

```bash
git clone https://github.com/Antaun/semblo.git && cd semblo
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
mkdir -p data/raw data/fma_metadata
```

Download [fma_metadata.zip](https://os.unil.cloud.switch.ch/fma/fma_metadata.zip) and unpack its CSV
files into `data/fma_metadata/`. Then build the library once:

```bash
python -m semblo.licence_report   # keep clearly licensed tracks
python -m semblo.download_audio   # download, check and unpack the clips
python -m semblo.embed            # turn every clip into a vector (slow; resumes if stopped)
python -m semblo.check_links      # find source pages that no longer exist
python app.py                     # open http://localhost:7860
```

Search from the terminal instead: `python -m semblo.search "calm piano"`.

**Tests**

```bash
for t in core licences app eval model; do python -m tests.test_$t; done
```

**Evaluation**: `python judge.py` to mark results by ear, then `python -m semblo.evaluation` to score
them and redraw the chart.

## Project structure

```
semblo/
├── app.py                  The web app
├── judge.py                Blind marking tool for the evaluation
├── player.js               Record, needle, slider and play buttons
├── style.css               Page layout on top of the design system
├── requirements.txt
├── design/                 Design system: colours, type and components
├── semblo/
│   ├── licence_report.py   Licence filtering
│   ├── download_audio.py   Download, checksum and unpack
│   ├── audio.py            Load audio and cut it into windows
│   ├── model.py            CLAP model, pinned revisions
│   ├── sanity.py           Stops a broken model before embedding
│   ├── embed.py            Embed all tracks, with resume
│   ├── check_links.py      Check source pages
│   ├── search.py           Cosine similarity search
│   ├── hosting.py          Local files or Hugging Face dataset
│   ├── landing.py          Home page HTML
│   ├── cards.py            Results HTML
│   ├── shapes.py           Sound shapes, record, loading and error drawings
│   ├── compare.py          Side by side model comparison
│   ├── keyword_search.py   Baseline for the evaluation
│   ├── evaluation.py       Scoring
│   └── evaluation_plot.py  Chart
├── tests/                  Self-checks
├── eval/                   Phrases, search runs and marks
├── reports/                Licence, model comparison and evaluation reports
├── deploy/                 Hugging Face publish script and dataset card
└── docs/                   Design notes and screenshots
```

`data/` (music, metadata and vectors) is created on your computer and is not stored in Git.

## Deploy

Live at [huggingface.co/spaces/AntaunBobby/semblo](https://huggingface.co/spaces/AntaunBobby/semblo), on CPU
Basic, with the clips in a separate
[dataset repository](https://huggingface.co/datasets/AntaunBobby/semblo-clips) and fetched as needed. After `hf auth login`, both commands below make
things **public**, and the dataset must go first (about 7.5 GB):

```bash
sh deploy/publish.sh dataset
sh deploy/publish.sh space
```

## Licences and privacy

- The code is under the [MIT License](LICENSE). It does not cover the music, the CLAP model or the
  FMA metadata, which keep their own licences.
- Each track keeps its own licence, shown on its card with a link to the source.
- Of the 7,977 licence-approved tracks, 2,789 are NoDerivatives and are marked `sync_ok = False`: do
  not use them as backing for video. Many others are NonCommercial. Check the card before reusing
  anything. The full breakdown is in [reports/licence_report.md](reports/licence_report.md).
- No paid APIs and no streaming service data.
- An uploaded clip is used for one search and then deleted.

## Credits

- Music: the artists on the [Free Music Archive](https://freemusicarchive.org), each under the licence
  shown on the track's card.
- Dataset: [FMA](https://github.com/mdeff/fma), Defferrard, Benzi, Vandergheynst and Bresson, ISMIR 2017.
- Model: CLAP by [LAION](https://github.com/LAION-AI/CLAP), Wu et al., ICASSP 2023.
- Built with Gradio, PyTorch, Transformers and librosa.
