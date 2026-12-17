"""usage: plan_matrix.py <preset> <chunk_frames>  -> prints the GitHub matrix JSON (one job per chunk of a shot)"""
import json, sys, os
ROOT = os.path.join(os.path.dirname(__file__), '..'); TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json')))
preset = sys.argv[1] if len(sys.argv) > 1 else 'draft'; chunk = int(sys.argv[2]) if len(sys.argv) > 2 else 40
step = {'draft': 2}.get(preset, 1); jobs = []
for s in TL['shots']:
    a = s['f0']
    while a <= s['f1']:
        b = min(s['f1'], a + chunk - 1)
        if s['f1'] - b < chunk // 3: b = s['f1']               # no tiny tail chunks
        jobs.append(dict(shot=s['n'], start=a, end=b, name='s%02d_%05d' % (s['n'], a))); a = b + 1
print(json.dumps(dict(include=jobs)))
