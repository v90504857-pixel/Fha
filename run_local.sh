#!/bin/bash
# Render the whole video on your own computer (Blender 4.0+, ffmpeg, python3 with numpy+pillow in PATH).
# usage: ./run_local.sh [draft|standard|final]
set -e
P=${1:-draft}; STEP=1; [ "$P" = "draft" ] && STEP=2
python3 tools/make_sprites.py && python3 tools/make_cards.py
python3 tools/align.py || true                      # optional Whisper refinement (skipped if not installed)
python3 tools/plan.py && python3 tools/make_env.py && python3 tools/make_captions.py && python3 tools/make_audio.py
rm -rf frames build/seg; mkdir -p build/seg
python3 - <<PY > build/jobs.txt
import json
for s in json.load(open('data/timeline.json'))['shots']: print(s['n'], s['f0'], s['f1'])
PY
while read N A B; do
  echo "== shot $N  frames $A-$B"
  blender -b -P blender/render.py -- --shot $N --start $A --end $B --preset $P --out frames
  bash tools/encode_chunk.sh frames/shot$(printf %02d $N) build/seg/s$(printf %02d $N)_$(printf %05d $A).mp4 $A $B $STEP
done < build/jobs.txt
python3 tools/assemble.py build/seg out/bell_story.mp4
echo "DONE -> out/bell_story.mp4"
