"""Load audio and cut it into model-sized windows."""
import librosa

SAMPLE_RATE = 48_000
WINDOW_SECONDS = 10


def load_audio(path, max_seconds=30):
    """Read up to `max_seconds` of a file as 48 kHz mono samples."""
    samples, _ = librosa.load(path, sr=SAMPLE_RATE, mono=True, duration=max_seconds)
    return samples


def split_windows(samples):
    """Cut samples into 10 s windows, dropping pieces shorter than 1 s."""
    size = WINDOW_SECONDS * SAMPLE_RATE
    windows = [samples[i:i + size] for i in range(0, len(samples), size)]
    return [w for w in windows if len(w) >= SAMPLE_RATE]
