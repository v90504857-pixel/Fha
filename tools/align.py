"""Optional: refine data/words.json with Whisper word timestamps (needs `pip install faster-whisper`).
Maps Whisper's words onto the transcript tokens, so shots/captions/sfx keep the same word indices.
If anything looks off (coverage < 85%) the existing words.json is kept."""
import os, re, json, difflib, sys
ROOT = os.path.join(os.path.dirname(__file__), '..')
def norm(x):
    x = x.lower()
    if re.search(r'\d', x): x = {'2:00': 'two'}.get(x, x)
    return re.sub(r"[^a-z0-9']", '', x)
def main():
    try: from faster_whisper import WhisperModel
    except Exception as e: print('faster-whisper not installed -> keeping data/words.json'); return
    ref = [norm(t) for t in open(os.path.join(ROOT, 'data', 'transcript.txt')).read().split()]
    model = WhisperModel(os.environ.get('WHISPER_MODEL', 'small.en'), device='cpu', compute_type='int8')
    segs, _ = model.transcribe(os.path.join(ROOT, 'assets', 'voice.mp3'), word_timestamps=True, language='en', beam_size=5)
    asr = []
    for s in segs:
        for w in s.words:
            n = norm(w.word.strip())
            if n.isdigit() and n == '2': n = 'two'
            if n and n != '00' and n != '0': asr.append((n, w.start, w.end))
    sm = difflib.SequenceMatcher(None, ref, [a[0] for a in asr], autojunk=False); t = [None] * len(ref)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): t[i1 + k] = (asr[j1 + k][1], asr[j1 + k][2])
    got = sum(x is not None for x in t); print('matched %d / %d tokens' % (got, len(ref)))
    if got < 0.85 * len(ref): print('coverage too low -> keeping data/words.json'); return
    i = 0
    while i < len(t):                                    # interpolate the gaps
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None: j += 1
            a = t[i - 1][1] if i > 0 else 0.0; b = t[j][0] if j < len(t) else a + 0.3 * (j - i)
            for k in range(i, j): f0 = (k - i) / (j - i); f1 = (k - i + 1) / (j - i); t[k] = (a + (b - a) * f0, a + (b - a) * f1)
            i = j
        else: i += 1
    out = []; last = 0.0
    for tok, (s, e) in zip(ref, t):
        s = max(s, last); e = max(e, s + 0.05); out.append([tok, round(s, 3), round(e, 3)]); last = s
    out[0][1] = 0.0
    json.dump(out, open(os.path.join(ROOT, 'data', 'words.json'), 'w')); print('words.json updated from Whisper')
if __name__ == '__main__': main()
