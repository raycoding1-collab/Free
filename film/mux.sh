#!/bin/sh
# mux.sh SEGMENTS SCORE OUT [CRF]   joins the segments, sets the loudness in two passes, encodes the film
set -e
L=$(ffmpeg -hide_banner -nostats -i "$2" -af loudnorm=I=-16:TP=-1.5:LRA=18:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$L" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
ffmpeg -y -v error -f concat -safe 0 -i "$1/list.txt" -i "$2" -map 0:v -map 1:a \
  -af "loudnorm=I=-16:TP=-1.5:LRA=18:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" \
  -c:v libx264 -preset medium -crf "${4:-25}" -tune animation -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 256k -movflags +faststart -metadata title="I AM A WILD BEAST" "$3"
