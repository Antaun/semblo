"""Download FMA small, check it, and unpack only the licence-approved clips.

Run from the project folder: python -I semblo/download_audio.py
"""
import hashlib
import subprocess
import zipfile
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
ARCHIVE = DATA / "raw" / "fma_small.zip"
URL = "https://os.unil.cloud.switch.ch/fma/fma_small.zip"
SHA1 = "ade154f733639d52e35e32f5593efe5be76c6d70"  # published in the FMA README
BYTES = 7_679_594_875


def download(url, path, size):
    """Download url to path, resuming a partial file."""
    if path.exists() and path.stat().st_size == size:
        return
    subprocess.run(["curl", "--fail", "--retry", "20", "--retry-all-errors", "-C", "-",
                    "-sS", "-o", str(path), url], check=True)


def verify(path, sha1):
    """Stop if the file does not match its published checksum."""
    with path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha1").hexdigest()
    if actual != sha1:
        raise SystemExit(f"Checksum mismatch for {path.name}: delete it and run again.")


def clip_name(track_id):
    """Return a track's path inside the archive."""
    return f"fma_small/{track_id // 1000:03d}/{track_id:06d}.mp3"


def extract(archive, track_ids, dest):
    """Unpack the clips for these tracks and return the IDs the archive lacks."""
    missing = []
    with zipfile.ZipFile(archive) as z:
        names = set(z.namelist())
        for track_id in track_ids:
            if clip_name(track_id) in names:
                z.extract(clip_name(track_id), dest)
            else:
                missing.append(track_id)
    return missing


def main():
    """Download, verify and unpack, then report what arrived."""
    ids = pd.read_parquet(DATA / "tracks.parquet").index
    download(URL, ARCHIVE, BYTES)
    print("downloaded", flush=True)
    verify(ARCHIVE, SHA1)
    print("checksum OK", flush=True)
    missing = extract(ARCHIVE, ids, DATA)
    files = [DATA / clip_name(i) for i in ids if i not in set(missing)]
    small = sorted(f.name for f in files if f.stat().st_size < 100_000)
    print(f"unpacked {len(files)} of {len(ids)} clips; missing {len(missing)}")
    print(f"suspiciously small (likely corrupt or very short): {len(small)} {small}")


if __name__ == "__main__":
    main()
