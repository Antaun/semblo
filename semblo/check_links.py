"""Check which tracks' source pages still exist.

Run from the project folder: python -m semblo.check_links
"""
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from tqdm import tqdm

from semblo.download_audio import DATA

REPORT = DATA / "link_check.csv"
DEAD = {404, 410}  # anything else (timeouts, server errors) is unknown, so the track is kept


def status(url):
    """Return the HTTP status of a page after redirects, or 0 if there was no answer."""
    if not url.startswith(("http://", "https://")):
        return 0
    done = subprocess.run(
        ["curl", "-sIL", "-o", "/dev/null", "--max-time", "20", "-w", "%{http_code}", "--", url],
        capture_output=True, text=True)
    return int(done.stdout or 0)


def main():
    """Check every link not yet answered, saving as it goes."""
    tracks = pd.read_parquet(DATA / "tracks.parquet")
    old = pd.read_csv(REPORT) if REPORT.exists() else pd.DataFrame(columns=["track_id", "status"])
    answered = old[old.status.isin(DEAD | {200})]
    rows = list(answered.itertuples(index=False, name=None))
    todo = tracks[~tracks.index.isin(answered.track_id)]
    # shortcut: 6 requests at a time to stay polite to the site, about half an hour for 8,000
    with ThreadPoolExecutor(6) as pool:
        for n, row in enumerate(tqdm(zip(todo.index, pool.map(status, todo.source_url)), total=len(todo)), 1):
            rows.append(row)
            if n % 200 == 0 or n == len(todo):
                pd.DataFrame(rows, columns=["track_id", "status"]).to_csv(REPORT, index=False)
    print(pd.DataFrame(rows, columns=["track_id", "status"]).status.value_counts().to_string())


if __name__ == "__main__":
    main()
