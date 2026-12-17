"""Build data/timeline.json (shot start/end in seconds and frames) from the word timings.
Shots start on word indices (ANCHORS) so they move with the voice if timings are re-aligned."""
import json, os, math, subprocess, sys
ROOT = os.path.join(os.path.dirname(__file__), '..')
ANCHORS = [0, 12, 24, 41, 52, 65, 83, 93, 102, 120, 129, 136, 153, 169, 181, 193, 199, 214]   # first word of each shot
FPS = 30
def duration(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).decode().strip()
    return float(out)
def main():
    words = json.load(open(os.path.join(ROOT, 'data', 'words.json')))
    dur = duration(os.path.join(ROOT, 'assets', 'voice.mp3'))
    total = int(math.ceil(dur * FPS))
    shots = []
    for i, a in enumerate(ANCHORS):
        t0 = 0.0 if i == 0 else words[a][1]
        t1 = dur if i == len(ANCHORS) - 1 else words[ANCHORS[i + 1]][1]
        f0 = int(round(t0 * FPS)) + 1
        f1 = total if i == len(ANCHORS) - 1 else int(round(t1 * FPS))
        shots.append(dict(n=i + 1, t0=round(t0, 3), t1=round(t1, 3), f0=f0, f1=f1))
    json.dump(dict(duration=dur, frames=total, fps=FPS, shots=shots), open(os.path.join(ROOT, 'data', 'timeline.json'), 'w'), indent=1)
    print('frames', total, 'shots', len(shots))
if __name__ == '__main__': main()
