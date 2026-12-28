"""Turn search results into the HTML shown on the page."""
from html import escape

from semblo.shapes import sound_shape, turntable


def web_link(url, text):
    """Link only to ordinary web addresses; the track data comes from outside."""
    url = str(url)
    if not url.startswith(("http://", "https://")):
        return escape(text)
    url = url.replace("http://", "https://", 1)
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(text)}</a>'


def render_card(track, audio_url, levels=(), selected=False):
    """One result: its sound shape and player, how close it is, and where it came from."""
    page = ("Track page no longer online." if getattr(track, "offline", False)
            else web_link(track.source_url, "Free Music Archive"))
    return f"""<li data-artist="{escape(track.artist)}" class="sb sb-card{' sb-card-selected' if selected else ''}">
  {sound_shape(levels, track.title)}
  <div class="sb-card-body">
    <div class="sb-card-top"><h3>{escape(track.title)}</h3><span aria-label="Similarity {track.score:.2f}">{track.score:.2f}</span></div>
    <div>{escape(track.artist)} · {escape(track.genre)}</div>
    <div>{web_link(track.licence_url, track.licence)} · {page}</div>
    <audio preload="none" src="{escape(audio_url)}"></audio>
  </div>
</li>"""


def render_results(table, audio_url, heading="", levels=lambda track_id: ()):
    """The listening deck: record and player beside the ranked list of result cards."""
    rows = list(table.itertuples())
    cards = "".join(render_card(t, audio_url(t.Index), levels(t.Index), rank == 0) for rank, t in enumerate(rows))
    title = f'<h2 class="hidden-heading">{escape(heading)}</h2>' if heading else ""
    first = rows[0]
    return f"""{title}<div class="sb sb-deck"><div class="sb-deck-main">
<section class="sb-deck-player">
  <div class="sb-deck-small">{turntable()}</div><div class="sb-deck-big">{turntable(large=True)}</div>
  <div class="sb-deck-title">{escape(first.title)}</div>
  <div><span class="deck-artist">{escape(first.artist)}</span></div>
  <div class="sb-score-note">A higher score means a closer match. It is not a percentage.</div>
  <input type="range" class="seek" min="0" max="100" step="0.1" value="0" aria-label="Position in the selected track">
</section>
<ol class="results sb-deck-list">{cards}</ol></div>
<div class="sb-notes">
  <p><strong>Before you reuse a track,</strong> open its licence. BY: credit the artist. NC: no commercial use.
  ND: no edits, and not as video backing. SA: share your version under the same licence.
  CC0 and public domain: free to reuse.</p>
  <p>Titles appear as the artists wrote them, and some contain offensive words.</p>
</div></div>"""
