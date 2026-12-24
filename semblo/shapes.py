"""The design system's drawings, as SVG and HTML: sound shape, record, loading and messages."""
from html import escape
from math import cos, pi, sin

import librosa
import numpy as np

SPOKES = 48


def loudness(path, seconds=30):
    """48 loudness values from 0 to 1 along a clip, or none if it cannot be read."""
    try:
        samples, _ = librosa.load(path, sr=None, mono=True, duration=seconds)
        rms = np.array([np.sqrt(np.mean(part**2)) for part in np.array_split(samples, SPOKES)])
    except Exception:
        return []  # no spokes is honest; a made-up shape is not
    peak = rms.max()
    return (rms / peak).tolist() if peak > 0 else []


def spoke_path(levels):
    """SVG lines around a circle, one per loudness value."""
    path = ""
    for k, level in enumerate(levels):
        angle, end = k / len(levels) * 2 * pi, 12 + 13 * max(0, min(1, level))
        path += (f"M{28 + 10 * cos(angle):.1f} {28 + 10 * sin(angle):.1f}"
                 f"L{28 + end * cos(angle):.1f} {28 + end * sin(angle):.1f}")
    return path


def sound_shape(levels, title):
    """The round play button, with one spoke per loudness value."""
    return f"""<button type="button" class="sb sb-shape-btn" aria-label="Play {escape(title)}">
<svg width="100%" height="100%" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="28" fill="var(--navy)"/>
<path d="{spoke_path(levels)}" stroke="var(--coral)" stroke-width="1.6" stroke-linecap="round"/><circle cx="28" cy="28" r="8" fill="var(--coral)"/>
<path class="icon-play" d="M25.5 23.8L32.5 28L25.5 32.2Z" fill="var(--navy)"/>
<path class="icon-pause" d="M24.8 24h2.4v8h-2.4zM28.8 24h2.4v8h-2.4z" fill="var(--navy)"/></svg></button>"""


def turntable():
    """The record with its needle on match 1; player.js moves it to the selected card."""
    grooves = "".join(f'<circle cx="140" cy="135" r="{r}" fill="none" stroke="var(--groove)"/>'
                      for r in (128, 118, 108, 98, 88, 78, 68, 58))
    return f"""<svg class="sb-turntable" width="358" height="270" viewBox="0 0 358 270" role="img" aria-label="Needle at match number 1">
<circle cx="140" cy="135" r="134" fill="var(--navy)"/>{grooves}
<circle class="ring" cx="140" cy="135" r="88" fill="none" stroke="var(--coral)" stroke-width="2" stroke-dasharray="3 5"/>
<circle cx="140" cy="135" r="50" fill="var(--coral)"/>
<text x="140" y="124" text-anchor="middle" font-size="22" font-weight="800" fill="var(--navy)">1</text>
<circle cx="140" cy="140" r="5" fill="var(--navy)"/>
<path class="arm" d="M322 40L258 100L228 135" fill="none" stroke="var(--white)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="322" cy="40" r="24" fill="var(--white)"/><circle cx="322" cy="40" r="9" fill="var(--navy)"/>
<circle class="needle" cx="228" cy="135" r="9" fill="var(--coral)" stroke="var(--white)" stroke-width="3"/></svg>"""


def loading():
    """Spinning ring and five card outlines, shown while a search runs."""
    row = ('<div class="sb-card sb-skeleton" aria-hidden="true"><span class="sb-skel-disc"></span>'
           '<span class="sb-skel-lines"><i></i><i></i><i></i></span></div>')
    return f"""<div class="sb sb-loading">
<svg width="96" height="96" viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="48" r="48" fill="var(--navy)"/>
<circle class="sb-spin" cx="48" cy="48" r="34" fill="none" stroke="var(--coral)" stroke-width="3" stroke-dasharray="6 9"/>
<circle cx="48" cy="48" r="18" fill="var(--coral)"/><circle cx="48" cy="48" r="4" fill="var(--navy)"/></svg>
<div role="status" class="sb-loading-text"><span class="quick">Listening for matches…</span>
<span class="slow">Still working. The first search can take longer while Semblo wakes up.</span></div>{row * 5}</div>"""


def error_message(title, text, action, target):
    """What went wrong, what to do, and one button that clicks `target` on the page."""
    return f"""<div class="sb sb-status" role="alert">
<svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true" style="flex:none"><circle cx="20" cy="20" r="20" fill="var(--coral)"/>
<path d="M20 10v13M20 29v1" stroke="var(--navy)" stroke-width="4" stroke-linecap="round"/></svg>
<div class="sb-status-body"><strong>{title}</strong><div>{text}</div>
<div class="sb-actions"><button type="button" class="sb-btn sb-btn-solid" data-click="{target}">{action}</button></div></div></div>"""
