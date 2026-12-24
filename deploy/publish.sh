#!/bin/sh
# Uploads Semblo to Hugging Face. Both steps make things PUBLIC.
# Log in first with `hf auth login`; no token is stored here.
#   sh deploy/publish.sh dataset   # clips and search data, about 7.4 GB
#   sh deploy/publish.sh space     # the app (upload the dataset first)
set -eu
cd "$(dirname "$0")/.."
HF=.venv/bin/hf
OWNER=$($HF auth whoami | sed -n 's/.*user=\([^ ]*\).*/\1/p')
[ -n "$OWNER" ] || { echo "Could not read your user name. Run: $HF auth login"; exit 1; }

case "${1:-}" in
  dataset)
    $HF upload "$OWNER/semblo-clips" deploy/dataset_card.md README.md --repo-type dataset
    $HF upload "$OWNER/semblo-clips" data . --repo-type dataset \
      --include "fma_small/*.mp3" \
      --include "embeddings/larger_clap_music_and_speech/embeddings.npy" \
      --include "embeddings/larger_clap_music_and_speech/metadata.parquet" \
      --include "link_check.csv" --include "tracks.parquet" ;;
  space)
    $HF repos create "$OWNER/semblo" --repo-type space --space-sdk gradio --exist-ok
    $HF upload "$OWNER/semblo" . . --repo-type space \
      --include "app.py" --include "LICENSE" --include "style.css" --include "design/*.css" --include "player.js" --include "requirements.txt" \
      --include "README.md" --include "semblo/*.py" --include "reports/*" --include "docs/images/*.png" ;;
  *)
    echo "Usage: sh deploy/publish.sh dataset|space"; exit 1 ;;
esac
