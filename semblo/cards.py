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
    return f"""<li class="sb sb-card{' sb-card-selected' if selected else ''}">
  {sound_shape(levels, track.title)}
  <div class="sb-card-body">
    <div class="sb-card-top"><h3>{escape(track.title)}</h3><span aria-label="Similarity {track.score:.2f}">{track.score:.2f}</span></div>
    <div>{escape(track.artist)} · {escape(track.genre)}</div>
    <div>{web_link(track.licence_url, track.licence)} · {page}</div>
    <input type="range" class="seek" min="0" max="100" step="0.1" value="0" aria-label="Position in {escape(track.title)}">
    <audio preload="none" src="{escape(audio_url)}"></audio>
  </div>
</li>"""


def render_results(table, audio_url, heading="", levels=lambda track_id: ()):
    """The record, then the ranked list of result cards."""
    cards = "".join(render_card(t, audio_url(t.Index), levels(t.Index), rank == 0)
                    for rank, t in enumerate(table.itertuples()))
    title = f'<h2 class="hidden-heading">{escape(heading)}</h2>' if heading else ""
    return (f'{title}<div class="record">{turntable()}<p>Each track\'s shape shows its sound. '
            f'A needle nearer the centre means a closer match.</p></div><ol class="results">{cards}</ol>')
