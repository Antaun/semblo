"""Score Semblo against keyword search from your blind marks.

Mark results first (python judge.py), then run: python -m semblo.evaluation
"""
from pathlib import Path

import pandas as pd

EVAL = Path(__file__).parent.parent / "eval"
QUERIES, RUNS, MARKS = EVAL / "queries.txt", EVAL / "runs.csv", EVAL / "marks.csv"
METHODS = {"semblo": "Semblo (listens to the audio)", "keyword": "Keyword search (genre, tags, title)"}


def read_queries(path=QUERIES):
    """Read "category: phrase" lines, ignoring comments and blank lines."""
    lines = [line.strip() for line in Path(path).read_text().splitlines()]
    rows = [line.split(":", 1) for line in lines if line and not line.startswith("#")]
    return pd.DataFrame([(c.strip(), q.strip()) for c, q in rows], columns=["category", "query"])


def build_runs(queries, semblo, keyword):
    """One row for every result either method returned, noting which method found it."""
    rows = [(c, q, name, track_id)
            for c, q in queries.itertuples(index=False)
            for name, search in (("semblo", semblo), ("keyword", keyword))
            for track_id in search(q)]
    return pd.DataFrame(rows, columns=["category", "query", "method", "track_id"])


def unmarked(runs, marks):
    """The (query, track) pairs still to judge, each listed once."""
    pairs = runs[["query", "track_id"]].drop_duplicates()
    merged = pairs.merge(marks, how="left", on=["query", "track_id"])
    return merged[merged.relevant.isna()][["query", "track_id"]]


def precision_at_5(runs, marks):
    """Share of each method's five places holding a relevant track, per query."""
    joined = runs.merge(marks, on=["query", "track_id"])
    hits = joined.groupby(["query", "method"]).relevant.sum().unstack()
    hits = hits.reindex(index=runs["query"].unique(), columns=list(METHODS))
    return hits.fillna(0) / 5


def format_report(runs, scores):
    """Write the results, including where Semblo loses, as Markdown."""
    category = runs.drop_duplicates("query").set_index("query").category
    empty = {m: 5 * len(scores) - (runs.method == m).sum() for m in METHODS}
    lines = ["# Evaluation: precision at 5", "",
             f"{len(scores)} search phrases. Each method's top 5 was marked relevant or not by ear,",
             "without showing the title, genre or which method found it.", "",
             "| | " + " | ".join(METHODS.values()) + " |", "|---|---|---|"]
    groups = [("**All phrases**", scores)] + [(c, scores[category[scores.index] == c]) for c in category.unique()]
    lines += [f"| {name} | " + " | ".join(f"{g[m].mean():.0%}" for m in METHODS) + " |" for name, g in groups]
    lines += ["", "![Precision at 5](evaluation.png)", "", "## Every phrase", "",
              "| Phrase | Semblo | Keyword |", "|---|---|---|"]
    lines += [f"| {q} | {r.semblo:.0%} | {r.keyword:.0%} |" for q, r in scores.iterrows()]
    worse = scores[scores.semblo < scores.keyword].index.tolist()
    lines += ["", "## Where Semblo did worse", "",
              "\n".join(f"- {q}" for q in worse) if worse else "On no phrase in this set.",
              "", "## Limits", "",
              "- One person marked everything, and that person built the app.",
              "- Twenty phrases is a small set; a gap of a few points means little.",
              f"- Places left empty count as misses: keyword search left {empty['keyword']}, "
              f"Semblo {empty['semblo']}.",
              "- Keyword search depends on FMA's tags, which many tracks lack.", ""]
    return "\n".join(lines)


def main():
    """Score the saved runs against the marks and write the report and chart."""
    from semblo.evaluation_plot import plot_precision

    if not RUNS.exists() or not MARKS.exists():
        raise SystemExit("Nothing to score yet. Run python judge.py and mark the results first.")
    runs, marks = pd.read_csv(RUNS), pd.read_csv(MARKS)
    left = len(unmarked(runs, marks))
    if left:
        raise SystemExit(f"{left} results are still unmarked. Run python judge.py to finish.")
    scores = precision_at_5(runs, marks)
    reports = EVAL.parent / "reports"
    plot_precision(runs, scores, METHODS, reports / "evaluation.png")
    text = format_report(runs, scores)
    (reports / "evaluation.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
