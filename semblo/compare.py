"""Write the same searches from every model side by side, for choosing between them.

Run from the project folder: python -m semblo.compare
"""
import numpy as np

from semblo.download_audio import DATA, clip_name
from semblo.embed import output_dir
from semblo.search import search_texts

REPORT = DATA.parent / "reports" / "stage2_model_comparison.md"
QUERIES = [
    "calm piano for a rainy evening",
    "upbeat electronic dance music with a fast tempo",
    "gentle acoustic guitar and a soft voice",
    "aggressive distorted rock guitars",
    "hip hop beat with rapping",
    "traditional folk music from another country",
]


def genre_agreement(model_name):
    """Return how often a clip's closest other clip has the same genre."""
    import pandas as pd

    out = output_dir(model_name)
    vectors = np.load(out / "embeddings.npy")
    genres = pd.read_parquet(out / "metadata.parquet")["genre"].to_numpy()
    scores = vectors @ vectors.T
    np.fill_diagonal(scores, -np.inf)
    return float((genres[scores.argmax(axis=1)] == genres).mean())


def format_comparison(results, agreement):
    """Build the Markdown report; each title links to the local clip so it can be played."""
    lines = ["# Stage 2 model comparison (200 clips)", "",
             "Click a title to play the clip. Scores are only comparable within one model.", "",
             "| Model | Closest clip has the same genre (chance is about 12%) |", "|---|---:|",
             *(f"| {name} | {value:.0%} |" for name, value in agreement.items())]
    for number, query in enumerate(QUERIES):
        lines += ["", f'## "{query}"']
        for name, tables in results.items():
            lines += ["", f"**{name}**", ""]
            for t in tables[number].itertuples():
                lines.append(
                    f"1. [{t.title}](../data/{clip_name(t.Index)}) by {t.artist}, {t.genre}, "
                    f"{t.licence}, [source]({t.source_url}), score {t.score:.2f}"
                )
    return "\n".join(lines) + "\n"


def main():
    """Search with each model and save the comparison."""
    from semblo.model import MODELS, Clap

    results = {name: search_texts(Clap(name), QUERIES) for name in MODELS}
    agreement = {name: genre_agreement(name) for name in MODELS}
    REPORT.write_text(format_comparison(results, agreement))
    print(REPORT.read_text())


if __name__ == "__main__":
    main()
