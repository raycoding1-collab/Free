#!/bin/sh
# Builds the whole film from nothing. Needs python packages from the README and ffmpeg.
set -e
cd "$(dirname "$0")"; B=_cache/build; mkdir -p $B
python textures.py
python cues.py
python score.py $B/score.wav
python render.py $B/seg
sh mux.sh $B/seg $B/score.wav I_AM_A_WILD_BEAST.mp4
