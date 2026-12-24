# Semblo design notes

The full specification and stages are in `semblo-prompt.md`. Approved 2026-12-23.

## Decisions on top of the spec
- Python 3.13 in `.venv`; data lives in `data/` (not in Git).
- Licences are classified by the licence web address in `raw_tracks.csv`, because licence names often omit the version.
- Kept: CC BY, BY-SA, BY-NC, BY-NC-SA, BY-ND, BY-NC-ND, CC0, public domain mark/dedication. Everything else is excluded as unclear (Sampling Plus, Art Libre, FMA Music Sharing, missing).
- The licence report comes before the large audio download.
- Long clips are cut into 10 s windows by our code, so the model's random cropping never applies.

## Approaches
One sensible way, fixed by the spec: CLAP embeddings, NumPy cosine search, Gradio on CPU Basic. A vector database is ruled out and unnecessary for 8,000 tracks.

## Model change (2026-12-23)
`larger_clap_music` is untrained on the text side (all descriptions gave the same vector). Stage 2 compares `larger_clap_music_and_speech` with `larger_clap_general`; a sanity check (`semblo/sanity.py`) runs before any embedding.

- 2026-12-24: tracks whose Free Music Archive page is gone (1,279 of 7,977) stay searchable; the card says the page is offline instead of linking to it.
