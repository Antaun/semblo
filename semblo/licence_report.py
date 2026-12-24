"""Keep only clearly licensed FMA small tracks and report what survives.

Run from the project folder: python -I semblo/licence_report.py
"""
import html
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
METADATA = ROOT / "data" / "fma_metadata"
TRACKS_OUT = ROOT / "data" / "tracks.parquet"
REPORT_OUT = ROOT / "reports" / "licence_report.md"

_CC_URL = re.compile(
    r"https?://creativecommons\.org/(?:"
    r"licenses/(?P<cc>by(?:-nc)?(?:-sa|-nd)?)/\d\.\d(?:/[a-z]+)?"
    r"|(?P<zero>publicdomain/zero/1\.0)"
    r"|(?P<pd>publicdomain/mark/1\.0|licenses/publicdomain)"
    r")/?"
)


def classify_licence(url):
    """Return the short licence name for a CC or public domain URL, else None."""
    match = _CC_URL.fullmatch(url) if isinstance(url, str) else None
    if not match:
        return None
    if match["cc"]:
        return "CC " + match["cc"].upper()
    return "CC0" if match["zero"] else "Public Domain"


def load_small_tracks(metadata_dir):
    """Load the 8,000 FMA small tracks with one row per track ID."""
    tracks = pd.read_csv(metadata_dir / "tracks.csv", index_col=0, header=[0, 1])
    tracks = tracks[tracks[("set", "subset")] == "small"]
    raw = pd.read_csv(metadata_dir / "raw_tracks.csv", index_col=0).reindex(tracks.index)
    return pd.DataFrame(
        {
            "title": tracks[("track", "title")].map(html.unescape, na_action="ignore"),
            "artist": tracks[("artist", "name")].map(html.unescape, na_action="ignore"),
            "genre": tracks[("track", "genre_top")],
            "tags": tracks[("track", "tags")],
            "licence_name": tracks[("track", "license")],
            "licence_url": raw["license_url"],
            "source_url": raw["track_url"],
        }
    ).rename_axis("track_id")


def filter_tracks(tracks):
    """Split tracks into (kept, excluded); kept rows gain `licence` and `sync_ok`."""
    licence = tracks["licence_url"].map(classify_licence)
    # Every result must show title, artist and link, so a track missing one is unusable.
    complete = tracks[["title", "artist", "source_url"]].notna().all(axis=1)
    keep = licence.notna() & complete
    kept = tracks[keep].assign(licence=licence[keep])
    kept["sync_ok"] = ~kept["licence"].str.endswith("-ND")
    return kept, tracks[~keep]


def format_report(kept, excluded):
    """Build the Markdown report of survivors by licence and genre."""
    total = len(kept) + len(excluded)
    table = pd.crosstab(kept["genre"], kept["licence"], margins=True, margins_name="Total")
    by_licence = kept["licence"].value_counts()
    dropped = excluded["licence_name"].fillna("(no licence given)").value_counts()

    def rows(header, pairs):
        return [f"| {header} | Tracks |", "|---|---:|", *(f"| {k} | {v} |" for k, v in pairs)]

    grid = [
        "| Genre | " + " | ".join(table.columns) + " |",
        "|---|" + "---:|" * len(table.columns),
        *(f"| {g} | " + " | ".join(map(str, r)) + " |" for g, r in zip(table.index, table.values)),
    ]
    return "\n".join(
        [
            "# Semblo licence report",
            "",
            f"**{len(kept)} of {total} tracks survive** ({len(excluded)} excluded).",
            f"{(~kept['sync_ok']).sum()} of the survivors are NoDerivatives (`sync_ok = False`).",
            "",
            "## By licence",
            "",
            *rows("Licence", by_licence.items()),
            "",
            "## By genre and licence",
            "",
            *grid,
            "",
            "## Excluded",
            "",
            *rows("Licence as listed by FMA", dropped.items()),
            "",
        ]
    )


def main():
    """Filter the tracks, save the survivors and write the report."""
    kept, excluded = filter_tracks(load_small_tracks(METADATA))
    kept.to_parquet(TRACKS_OUT)
    report = format_report(kept, excluded)
    REPORT_OUT.write_text(report)
    print(report)


if __name__ == "__main__":
    main()
