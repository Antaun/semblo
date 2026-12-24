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


# radius step per rank, drawing size and pivot for the phone and desktop records
RECORDS = {
    False: dict(cls="", view="0 0 358 270", c=(140, 135), disc=134, grooves=range(58, 129, 10), groove=1,
                ring=88, ring_width=2, dash="3 5", label=50, text=(124, 22), hole=(140, 5),
                pivot=(322, 40, 24, 9), elbow=(30, 100), arm=7, needle=(9, 3)),
    True: dict(cls=" sb-turntable-large", view="0 0 700 602", c=(300, 300), disc=296, grooves=range(122, 290, 14),
               groove=1.5, ring=145, ring_width=3, dash="4 8", label=104, text=(276, 44), hole=(300, 7),
               pivot=(650, 60, 34, 13), elbow=(75, 175), arm=10, needle=(13, 4)),
}


def turntable(large=False):
    """The record with its needle on match 1; player.js moves it to the selected card."""
    r = RECORDS[large]
    (cx, cy), (px, py, outer, inner) = r["c"], r["pivot"]
    x = cx + r["ring"]
    grooves = "".join(f'<circle cx="{cx}" cy="{cy}" r="{g}" fill="none" stroke="var(--groove)" stroke-width="{r["groove"]}"/>'
                      for g in r["grooves"])
    return f"""<svg class="sb-turntable{r['cls']}" viewBox="{r['view']}" role="img" aria-label="Needle at match number 1">
<circle cx="{cx}" cy="{cy}" r="{r['disc']}" fill="var(--navy)"/>{grooves}
<circle class="ring" cx="{cx}" cy="{cy}" r="{r['ring']}" fill="none" stroke="var(--coral)" stroke-width="{r['ring_width']}" stroke-dasharray="{r['dash']}"/>
<circle cx="{cx}" cy="{cy}" r="{r['label']}" fill="var(--coral)"/>
<text x="{cx}" y="{r['text'][0]}" text-anchor="middle" font-size="{r['text'][1]}" font-weight="800" fill="var(--navy)">1</text>
<circle cx="{cx}" cy="{r['hole'][0] if large else 140}" r="{r['hole'][1]}" fill="var(--navy)"/>
<path class="arm" d="M{px} {py}L{x + r['elbow'][0]} {r['elbow'][1]}L{x} {cy}" fill="none" stroke="var(--white)" stroke-width="{r['arm']}" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="{px}" cy="{py}" r="{outer}" fill="var(--white)"/><circle cx="{px}" cy="{py}" r="{inner}" fill="var(--navy)"/>
<circle class="needle" cx="{x}" cy="{cy}" r="{r['needle'][0]}" fill="var(--coral)" stroke="var(--white)" stroke-width="{r['needle'][1]}"/></svg>"""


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
