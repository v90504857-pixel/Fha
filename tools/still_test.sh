#!/bin/bash
# quick look at the middle frame of shots: tools/still_test.sh look 1 2 3
P=$1; shift
for n in "$@"; do
  F=$(python3 -c "import json;s=json.load(open('data/timeline.json'))['shots'][$n-1];print((s['f0']+s['f1'])//2)")
  echo "== shot $n frame $F"; timeout 280 blender -b -P blender/render.py -- --shot $n --preset $P --still $F --out out 2>&1 | grep -E "Traceback|Error:|File \"/home|NameError|AttributeError|TypeError|KeyError|ValueError" | head -6
done
