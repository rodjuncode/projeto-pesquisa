#!/usr/bin/env bash
# Uso: scripts/encode-video.sh entrada.mov nome-saida
# Gera em assets/video/: <nome>.mp4 (H.264+AAC, máxima compatibilidade), <nome>.webm (VP9+Opus)
# e assets/img/<nome>-poster.jpg. Saída limitada a 1280 px de largura.
set -euo pipefail
in="${1:?entrada}"; name="${2:?nome-saida}"
root="$(cd "$(dirname "$0")/.." && pwd)"
vf="scale='min(1280,iw)':-2,format=yuv420p"
ffmpeg -y -i "$in" -vf "$vf" -c:v libx264 -profile:v high -level 4.1 -preset slow -crf 23 \
  -c:a aac -b:a 128k -movflags +faststart "$root/assets/video/$name.mp4"
ffmpeg -y -i "$in" -vf "$vf" -c:v libvpx-vp9 -crf 33 -b:v 0 -row-mt 1 \
  -c:a libopus -b:a 96k "$root/assets/video/$name.webm"
ffmpeg -y -ss 1 -i "$in" -frames:v 1 -vf "scale='min(1280,iw)':-2" -q:v 3 "$root/assets/img/$name-poster.jpg"
ls -lh "$root/assets/video/$name".* "$root/assets/img/$name-poster.jpg"
