"""Word-by-word captions (bold white, black outline, simple slide-fade) synced to the voice -> build/captions.ass"""
import os, json
ROOT = os.path.join(os.path.dirname(__file__), '..')
words = json.load(open(os.path.join(ROOT, 'data', 'words.json'))); text = open(os.path.join(ROOT, 'data', 'transcript.txt')).read().split()
TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json'))); dur = TL['duration']
if len(text) != len(words):                       # fall back to the aligner's own tokens
    text = [w[0] for w in words]
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return '%d:%02d:%05.2f' % (h, m, s)
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,DejaVu Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,2,2,60,60,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
for i, (tok, s, e) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else dur
    end = nxt if nxt - e < 0.4 else e + 0.18
    word = text[i].replace('{', '').replace('}', '')
    ev.append('Dialogue: 0,%s,%s,Word,,0,0,0,,{\\an2\\fad(70,0)\\move(540,1415,540,1398,0,120)}%s' % (ts(s), ts(end), word))
os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
open(os.path.join(ROOT, 'build', 'captions.ass'), 'w').write(hdr + '\n'.join(ev) + '\n'); print('captions:', len(ev))
