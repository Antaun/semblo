"""The page before the first search: the design system's hero, mood band, example cards and three steps."""
from html import escape

from semblo.shapes import spoke_path

MOODS = ["rainy evening", "late-night drive", "sunday kitchen", "slow sunrise", "dance floor", "campfire"]
TONES = [("white", -2), ("coral", 2), ("navy", -1.5), ("white", 1.5)]


def hero():
    """Large record, wordmark and headline; the search controls follow on the page."""
    grooves = "".join(f'<circle cx="200" cy="200" r="{r}" fill="none" stroke="var(--groove)" stroke-width="1.5"/>'
                      for r in range(84, 190, 12))
    return f"""<svg class="sb-record" viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="198" fill="var(--navy)"/>{grooves}
<circle cx="200" cy="200" r="132" fill="none" stroke="var(--coral)" stroke-width="3" stroke-dasharray="4 9"/><circle cx="200" cy="200" r="72" fill="var(--coral)"/>
<text x="200" y="178" text-anchor="middle" font-weight="800" font-size="19" fill="var(--navy)">semblo</text><circle cx="200" cy="200" r="7" fill="var(--navy)"/></svg>
<div class="intro"><strong class="sb-wordmark">semblo</strong>
<h1>Find music by how it <span>sounds.</span></h1><p>No genres to pick. Just say what you want to hear.</p></div>
<h1 class="wordmark"><a href="./">semblo</a></h1>"""


def example_card(number, text, levels):
    """A tilted card that runs an example search; its shape is the top match's real sound."""
    tone, tilt = TONES[number % len(TONES)]
    disc, mark = ("var(--coral)", "var(--navy)") if tone == "navy" else ("var(--navy)", "var(--coral)")
    return f"""<button type="button" class="sb sb-example sb-example-{tone}" style="transform:rotate({tilt}deg)" data-click="#ex{number}">
<svg width="64" height="64" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="28" fill="{disc}"/>
<path d="{spoke_path(levels)}" stroke="{mark}" stroke-width="1.6" stroke-linecap="round"/><circle cx="28" cy="28" r="8" fill="{mark}"/>
<path d="M25.5 23.8L32.5 28L25.5 32.2Z" fill="{disc}"/></svg><span>{escape(text)}</span></button>"""


def examples(texts, shapes):
    """The mood band, then the example searches."""
    moods = "".join(f"<li>{mood}</li>" for mood in MOODS)
    cards = "".join(example_card(i, text, levels) for i, (text, levels) in enumerate(zip(texts, shapes)))
    return f"""<div class="sb sb-band-wrap"><ul class="sb-band" aria-label="Moods you could describe">{moods}</ul></div>
<section class="try"><h2>Try one of these</h2><div class="cards">{cards}</div></section>"""


def how_it_works(track_count):
    """Three numbered steps on white."""
    steps = [("Say it or play it", "Describe a sound in your own words, or upload a short clip."),
             ("Semblo listens", f"It compares your request with the sound of {track_count:,} free tracks. "
                                "Titles and genre tags are never used."),
             ("Five come back", "Play them, check the licence and open the source.")]
    items = "".join(f'<li><span aria-hidden="true">{n}</span><strong>{title}</strong><p>{text}</p></li>'
                    for n, (title, text) in enumerate(steps, 1))
    return f'<section class="sb sb-how" id="sb-how"><h2>How it works</h2><ol>{items}</ol></section>'
