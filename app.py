"""Semblo: find music by how it sounds. Run from the project folder: python app.py"""
import os
from html import escape
from pathlib import Path

import gradio as gr

from semblo import landing
from semblo.cards import render_results
from semblo.download_audio import DATA
from semblo.hosting import audio_url, clip_path, dataset_id, fetch_library
from semblo.model import DEFAULT_MODEL, Clap
from semblo.search import closest, embed_clip, load_library
from semblo.shapes import error_message, loading, loudness

ROOT = Path(__file__).parent
EXAMPLES = ["calm piano for a rainy evening", "upbeat dance", "warm folk guitar", "dreamy synths at night"]
HOW = """
**Semblo listens to all {TRACKS} free tracks, then matches your words or clip by sound alone.** Titles and genre tags are never used.

1. An AI model called CLAP has learned, from many recordings paired with descriptions, to turn both sounds and words into lists of numbers. Things that sound alike get similar numbers.
2. Every track here was turned into numbers ahead of time, from a 30 second clip.
3. Your description, or your clip, is turned into numbers the same way. The five closest tracks are shown.

**Similarity** says how close the numbers are. 1 would be identical. Compare it within one search only: typed descriptions usually score lower than uploaded clips.

It gets things wrong, especially with several details at once, such as an instrument and a voice.

Uploaded clips are used for one search and then deleted. Only the first 30 seconds are used.
"""

REPO = dataset_id(os.environ)
if REPO:
    fetch_library(REPO)
clap = Clap(DEFAULT_MODEL)
vectors, tracks = load_library(DEFAULT_MODEL)
HOW = HOW.replace("{TRACKS}", f"{len(tracks):,}")
if not REPO:
    gr.set_static_paths(paths=[DATA / "fma_small"])


def shape(track_id):
    """The loudness outline of one clip; a failed download just leaves it plain."""
    try:
        return loudness(clip_path(track_id, REPO))
    except Exception:
        return []


def results(query_vector, heading):
    """Find and draw the five closest tracks."""
    return render_results(closest(query_vector, vectors, tracks), lambda i: audio_url(i, REPO), heading, shape)


def search_words(text):
    """Search by a typed description."""
    text = (text or "").strip()
    if not text:
        yield error_message("There is nothing to search for", "Describe a mood or an instrument.",
                            "Try upbeat dance", "#ex1")
        return
    yield loading()
    try:
        yield results(clap.embed_text([text])[0], f"Closest to “{text}”")
    except Exception:
        yield error_message("The search didn't work", "Your search is still here.", "Try again", "#spin")


# each example card is drawn from the sound of its closest track
EXAMPLE_SHAPES = [shape(closest(q, vectors, tracks, k=1).index[0]) for q in clap.embed_text(EXAMPLES)]


def example_search(example):
    """A handler that types an example into the box and searches for it."""
    def run():
        for page in search_words(example):
            yield example, page
    return run


def clip_ready(path):
    """Show the chosen file's name, with buttons to search or remove it."""
    if not path:
        return gr.skip(), gr.skip(), gr.skip()
    name = escape(Path(path).name)
    return gr.update(visible=False), gr.update(visible=True), f'<strong class="sb-file-name">{name}</strong>'


def forget(path):
    """Delete an uploaded file."""
    if path and os.path.exists(path):
        os.remove(path)


def search_clip(path):
    """Search by the uploaded clip, then delete it."""
    if not path:
        return
    done = gr.update(visible=False)
    yield loading(), gr.skip(), done
    try:
        page = results(embed_clip(clap, path), "Closest to your clip")
    except Exception:
        page = error_message("We couldn't read that file", "Try an MP3, WAV, FLAC or OGG of at least 1 second.",
                             "Choose another file", "#upload")
    finally:
        forget(path)
    yield page, None, done


def remove_clip(path):
    """Throw the chosen file away and offer the picker again."""
    forget(path)
    return None, gr.update(visible=True), gr.update(visible=False)


# bring the new results into view, without animation for people who ask for less motion
SCROLL = """() => document.getElementById('results').scrollIntoView({
    behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'})"""

with gr.Blocks(title="Semblo", delete_cache=(600, 600)) as demo:
    with gr.Column(elem_id="hero", elem_classes=["sb", "sb-hero"]):
        gr.HTML(landing.hero(), elem_id="hero-top")
        with gr.Row(elem_id="search"):
            text = gr.Textbox(show_label=False, placeholder="Describe a sound", max_length=200, container=False,
                              elem_id="ask")
            button = gr.Button("Spin", variant="primary", elem_id="spin")
        with gr.Column(visible=False, elem_id="clip-idle") as idle:
            clip = gr.File(file_types=["audio"], type="filepath", show_label=False, elem_id="clip")
            gr.HTML("<p>A short audio file, up to 15 MB. Only the first 30 seconds are used, "
                    "and it is deleted after the search.</p>")
        with gr.Column(visible=False, elem_id="clip-ready", elem_classes="sb-panel") as ready:
            name = gr.HTML()
            with gr.Row():
                spin_clip = gr.Button("Spin", variant="primary")
                remove = gr.Button("Remove", elem_classes="quiet")
        with gr.Row(elem_id="examples"):
            upload = gr.Button("Upload a clip", elem_id="upload")
            upload_landing = gr.Button("or upload a clip", elem_id="upload-landing")
            examples = [gr.Button(example, elem_id=f"ex{i}") for i, example in enumerate(EXAMPLES)]
    gr.HTML(landing.examples(EXAMPLES, EXAMPLE_SHAPES), elem_id="landing-more")
    output = gr.HTML(elem_id="results")
    with gr.Accordion("How it works", open=False, elem_id="how"):
        gr.Markdown(HOW)
    gr.HTML(landing.how_it_works(len(tracks)), elem_id="landing-how")
    gr.HTML('<footer>A non-commercial student project. Music from the '
            '<a href="https://github.com/mdeff/fma" target="_blank" rel="noopener noreferrer">FMA dataset</a>, '
            'each track under the licence shown on its card.</footer>')

    quiet = {"show_progress": "hidden"}
    for start in (text.submit, button.click):
        start(search_words, text, output, **quiet).success(None, js=SCROLL)
    for example, chosen in zip(EXAMPLES, examples):
        chosen.click(example_search(example), None, [text, output], **quiet).success(None, js=SCROLL)
    for opener in (upload, upload_landing):
        opener.click(lambda: (gr.update(visible=True), gr.update(visible=False), None), None, [idle, ready, clip])
    clip.upload(clip_ready, clip, [idle, ready, name], **quiet)
    spin_clip.click(search_clip, clip, [output, clip, ready], **quiet).success(None, js=SCROLL)
    remove.click(remove_clip, clip, [clip, idle, ready], **quiet)


if __name__ == "__main__":
    demo.launch(max_file_size="15mb", css_paths=[ROOT / "design/tokens.css", ROOT / "design/bundle.css",
                                                 ROOT / "style.css"],
                theme=gr.themes.Base(), footer_links=[],
                head='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
                     'family=Figtree:wght@400;600;700&family=Unbounded:wght@500;800&display=swap">'
                     f'<script>{(ROOT / "player.js").read_text()}</script>')
