"""Where the data and clips live: on this computer, or in the Space's dataset repository."""
from urllib.parse import quote

from semblo.download_audio import DATA, clip_name


def dataset_id(environ):
    """The clip dataset of a running Space (same owner), or None on your own computer."""
    space = environ.get("SPACE_ID")
    return f"{space.split('/')[0]}/semblo-clips" if space else None


def fetch_library(repo):
    """Download the vectors and track details, but not the audio."""
    from huggingface_hub import snapshot_download

    snapshot_download(repo, repo_type="dataset", local_dir=DATA,
                      allow_patterns=["embeddings/*", "link_check.csv"])


def audio_url(track_id, repo):
    """Address the browser uses to fetch one clip, only when it is played."""
    if repo:
        return f"https://huggingface.co/datasets/{repo}/resolve/main/{clip_name(track_id)}"
    return "gradio_api/file=" + quote(str(DATA / clip_name(track_id)))


def clip_path(track_id, repo):
    """A clip as a file on this machine, fetching it from the dataset if needed."""
    if not repo:
        return DATA / clip_name(track_id)
    from huggingface_hub import hf_hub_download

    return hf_hub_download(repo, clip_name(track_id), repo_type="dataset", local_dir=DATA)
