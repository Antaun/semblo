"""Blind marking: hear a result, say whether it fits the phrase. Run: python judge.py"""
import gradio as gr
import pandas as pd

from semblo.download_audio import DATA, clip_name
from semblo.evaluation import MARKS, RUNS, build_runs, read_queries, unmarked
from semblo.keyword_search import keyword_search
from semblo.model import DEFAULT_MODEL, Clap
from semblo.search import closest, load_library


def make_runs():
    """Run both methods on every phrase and save what each one found."""
    queries = read_queries()
    clap = Clap(DEFAULT_MODEL)
    vectors, tracks = load_library(DEFAULT_MODEL)
    embedded = dict(zip(queries["query"], clap.embed_text(queries["query"].tolist())))
    runs = build_runs(queries,
                      semblo=lambda q: closest(embedded[q], vectors, tracks).index,
                      keyword=lambda q: keyword_search(q, tracks).index)
    runs.to_csv(RUNS, index=False)
    return runs


runs = make_runs()
# shuffled once, so neither the order nor the position hints at the method
pairs = runs[["query", "track_id"]].drop_duplicates().sample(frac=1, random_state=1)
pairs = pairs.sort_values("query", key=lambda q: q.map({v: i for i, v in enumerate(runs["query"].unique())}),
                          kind="stable")


def read_marks():
    """The marks saved so far."""
    return pd.read_csv(MARKS) if MARKS.exists() else pd.DataFrame(columns=["query", "track_id", "relevant"])


def next_item():
    """Show the next unmarked result: only the phrase and the sound."""
    marks = read_marks()
    todo = unmarked(pairs, marks)
    done = len(pairs) - len(todo)
    if todo.empty:
        return (None, f"## All {len(pairs)} marked\nNow run `python -m semblo.evaluation`.", None,
                gr.update(interactive=False), gr.update(interactive=False))
    query, track_id = todo.iloc[0]
    return ((query, int(track_id)), f"{done + 1} of {len(pairs)}\n## {query}",
            str(DATA / clip_name(int(track_id))), gr.update(interactive=True), gr.update(interactive=True))


def mark(item, relevant):
    """Save one judgement and move on."""
    if item:
        row = pd.DataFrame([(item[0], item[1], relevant)], columns=["query", "track_id", "relevant"])
        row.to_csv(MARKS, mode="a", header=not MARKS.exists(), index=False)
    return next_item()


def undo():
    """Forget the last judgement."""
    read_marks().iloc[:-1].to_csv(MARKS, index=False)
    return next_item()


with gr.Blocks(title="Semblo marking") as demo:
    item = gr.State()
    heading = gr.Markdown()
    player = gr.Audio(autoplay=True, interactive=False, show_label=False, buttons=[])
    gr.Markdown("Does this sound like the phrase?")
    with gr.Row():
        yes = gr.Button("Relevant", variant="primary")
        no = gr.Button("Not relevant")
    back = gr.Button("Undo last", size="sm")
    outputs = [item, heading, player, yes, no]
    demo.load(next_item, None, outputs)
    yes.click(lambda i: mark(i, 1), item, outputs)
    no.click(lambda i: mark(i, 0), item, outputs)
    back.click(undo, None, outputs)

if __name__ == "__main__":
    demo.launch(server_port=7861)
