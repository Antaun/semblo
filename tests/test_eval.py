"""Self-checks for the keyword baseline and the scoring. Run: python -m tests.test_eval"""
import pandas as pd

from semblo.evaluation import build_runs, precision_at_5, read_queries, unmarked
from semblo.keyword_search import keyword_search

tracks = pd.DataFrame({
    "title": ["Pianoforte", "Night piano", "Loud", "Quiet piano"],
    "genre": ["Rock", "Instrumental", "Rock", "Pop"],
    "tags": [[], ["calm"], [], []],
}, index=pd.Index([1, 2, 3, 4], name="track_id"))
found = keyword_search("calm solo piano", tracks).index.tolist()
assert found == [2, 4], "best match first; whole words only, so Pianoforte is not piano"
assert keyword_search("a with the", tracks).empty
assert keyword_search("rock", tracks).index.tolist() == keyword_search("rock", tracks).index.tolist()

queries = pd.DataFrame({"category": ["mood"], "query": ["calm piano"]})
runs = build_runs(queries, semblo=lambda q: [1, 2, 3, 4, 5], keyword=lambda q: [2, 4])
assert len(runs) == 7
marks = pd.DataFrame({"query": ["calm piano"] * 2, "track_id": [1, 2], "relevant": [1, 1]})
assert unmarked(runs, marks).track_id.tolist() != [] and len(unmarked(runs, marks)) == 3
marks = pd.DataFrame({"query": ["calm piano"] * 5, "track_id": [1, 2, 3, 4, 5], "relevant": [1, 1, 0, 0, 1]})
scores = precision_at_5(runs, marks)
assert scores.loc["calm piano", "semblo"] == 0.6
assert scores.loc["calm piano", "keyword"] == 0.2, "empty places count against the method"

queries = read_queries("eval/queries.txt")
assert len(queries) == 20 and set(queries.category) == {"mood", "instrument", "tempo", "setting"}
print("eval OK")
