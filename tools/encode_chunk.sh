#!/bin/bash
# usage: encode_chunk.sh <frames_dir> <out.mp4> <first_frame> <last_frame> <step>
# PNG frames (rendered every <step>-th frame) -> a 30 fps segment with exactly last-first+1 frames
set -e
D=$1; OUT=$2; A=$3; B=$4; STEP=${5:-1}; COUNT=$((B - A + 1))
ffmpeg -v error -y -framerate $((30 / STEP)) -pattern_type glob -i "$D/f_*.png" -vf "fps=30,format=yuv420p" -frames:v $COUNT \
  -c:v libx264 -preset veryfast -crf 10 -r 30 "$OUT"
