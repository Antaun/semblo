---
license: other
pretty_name: Semblo clips
---

# Semblo clips

The 30 second clips behind [Semblo](https://huggingface.co/spaces/AntaunBobby/semblo), a
non-commercial student project that searches music by how it sounds.

The clips are an unchanged subset of `fma_small` from the
[FMA dataset](https://github.com/mdeff/fma) (Defferrard et al., ISMIR 2017). Only tracks under a
recognised Creative Commons or public domain licence are included.

**Each track has its own licence.** `tracks.parquet` lists the title, artist, licence, licence link
and source page of every track. Follow that licence if you reuse a clip: many forbid commercial use
(NC) or changes (ND). `sync_ok` is false for tracks that must not be set to video or edited.

`embeddings/` holds one vector per clip from
[laion/larger_clap_music_and_speech](https://huggingface.co/laion/larger_clap_music_and_speech),
and `link_check.csv` records which source pages were still online in December 2026.

If you are the artist and want a track removed, open a discussion here.
