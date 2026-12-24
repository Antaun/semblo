"""The CLAP model: turns audio and text into vectors in the same space."""
import os

# Stop transformers fetching a second, converted copy of the weights in the background.
os.environ["DISABLE_SAFETENSORS_CONVERSION"] = "1"

import torch
from transformers import ClapModel, ClapProcessor

from semblo.audio import SAMPLE_RATE

# Pinned revisions, so audio and text always come from exactly the same weights.
MODELS = {
    "larger_clap_music_and_speech": "195c3a3e68faebb3e2088b9a79e79b43ddbda76b",
    "larger_clap_general": "ada0c23a36c4e8582805bb38fec3905903f18b41",
}
DEFAULT_MODEL = "larger_clap_music_and_speech"


def _load(loader, name):
    """Load from the local cache, downloading only the first time."""
    repo, revision = f"laion/{name}", MODELS[name]
    try:
        return loader.from_pretrained(repo, revision=revision, local_files_only=True)
    except OSError:
        return loader.from_pretrained(repo, revision=revision)


class Clap:
    """A loaded CLAP model on the Mac GPU when available, otherwise the CPU."""

    def __init__(self, name=DEFAULT_MODEL):
        """Load the model and its input processor."""
        self.name = name
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.processor = _load(ClapProcessor, name)
        self.model = _load(ClapModel, name).to(self.device).eval()

    @torch.inference_mode()
    def embed_audio(self, windows):
        """Return one vector per audio window."""
        inputs = self.processor(audio=windows, sampling_rate=SAMPLE_RATE, return_tensors="pt")
        return self.model.get_audio_features(**inputs.to(self.device)).pooler_output.cpu().numpy()

    @torch.inference_mode()
    def embed_text(self, texts):
        """Return one vector per text description."""
        inputs = self.processor(text=texts, padding=True, return_tensors="pt")
        return self.model.get_text_features(**inputs.to(self.device)).pooler_output.cpu().numpy()
