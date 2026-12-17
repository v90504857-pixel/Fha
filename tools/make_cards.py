"""Speech bubbles, thought cloud and paper props drawn as transparent PNG 'cards'."""
import os, math
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'cards'); os.makedirs(OUT, exist_ok=True)
FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',
         'C:/Windows/Fonts/arialbd.ttf', '/Library/Fonts/Arial Bold.ttf']
def font(sz):
    for f in FONTS:
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
BLK = (18, 14, 20, 255)
S = 2

def bubble(name, text, w=560, h=250, tail=(0.3, 1.0), fs=64, fill=(255, 255, 255, 255), thought=False):
    im = Image.new('RGBA', (w * S, (h + 90) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx = [8 * S, 8 * S, (w - 8) * S, (h - 8) * S]
    if thought:
        for cx, cy, rx, ry in ((.2, .35, .2, .38), (.4, .2, .22, .35), (.62, .22, .22, .34), (.8, .4, .2, .36), (.5, .6, .35, .38), (.22, .62, .2, .3), (.78, .64, .2, .3)):
            d.ellipse([(cx - rx) * w * S, (cy - ry) * h * S, (cx + rx) * w * S, (cy + ry) * h * S], fill=fill, outline=BLK, width=6 * S)
        for cx, cy, rx, ry in ((.2, .35, .2, .38), (.4, .2, .22, .35), (.62, .22, .22, .34), (.8, .4, .2, .36), (.5, .6, .35, .38), (.22, .62, .2, .3), (.78, .64, .2, .3)):
            d.ellipse([(cx - rx) * w * S + 5 * S, (cy - ry) * h * S + 5 * S, (cx + rx) * w * S - 5 * S, (cy + ry) * h * S - 5 * S], fill=fill)
        for k, (cx, r) in enumerate(((.3, 26), (.22, 17), (.15, 11))):
            y = h + 12 + k * 26; d.ellipse([(cx * w - r) * S, (y - r) * S, (cx * w + r) * S, (y + r) * S], fill=fill, outline=BLK, width=5 * S)
    else:
        d.rounded_rectangle(bx, radius=60 * S, fill=fill, outline=BLK, width=7 * S)
        tx = tail[0] * w; pts = [((tx - 30) * S, (h - 12) * S), ((tx + 34) * S, (h - 12) * S), ((tx - 4) * S, (h + 80) * S)]
        d.polygon(pts, fill=fill); d.line([pts[0], pts[2], pts[1]], fill=BLK, width=7 * S, joint='curve'); d.line([((tx - 26) * S, (h - 10) * S), ((tx + 30) * S, (h - 10) * S)], fill=fill, width=9 * S)
    if text:
        f = font(fs * S); lines = text.split('\n'); lh = fs * 1.15 * S; y0 = (h / 2) * S - lh * len(lines) / 2 + lh / 2
        for i, ln in enumerate(lines): d.text((w * S / 2, y0 + i * lh), ln, font=f, fill=BLK, anchor='mm')
    return im

def paper(name, w=520, h=680, stamp=None, title='CERTIFICATE OF DEATH', rot=0):
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6 * S, 6 * S, (w - 6) * S, (h - 6) * S], radius=10 * S, fill=(244, 236, 214, 255), outline=BLK, width=6 * S)
    d.text((w * S / 2, 70 * S), title, font=font(34 * S), fill=(60, 40, 30, 255), anchor='mm')
    for i in range(7): d.line([(60 * S, (140 + i * 52) * S), ((w - 60) * S, (140 + i * 52) * S)], fill=(150, 140, 120, 255), width=3 * S)
    d.line([(90 * S, (h - 90) * S), (250 * S, (h - 120) * S), (330 * S, (h - 80) * S)], fill=(40, 30, 90, 255), width=5 * S)   # signature
    if stamp:
        st = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([40 * S, 250 * S, (w - 40) * S, 450 * S], radius=18 * S, outline=(190, 24, 28, 255), width=14 * S)
        sd.text((w * S / 2, 350 * S), stamp, font=font(150 * S), fill=(190, 24, 28, 255), anchor='mm')
        im = Image.alpha_composite(im, st.rotate(12, resample=Image.BICUBIC, center=(w * S / 2, 350 * S)))
    return im

def save(name, im): im.resize((im.width // S * 1, im.height // S * 1)).save(os.path.join(OUT, name + '.png')) if False else im.save(os.path.join(OUT, name + '.png'))

save('bubble_wind', bubble('w', "just the\nwind", 520, 230, (0.7, 1), 66))
save('bubble_youcheck', bubble('y', 'YOU GO\nCHECK!', 520, 260, (0.3, 1), 70))
save('bubble_nocheck', bubble('n', 'NO, YOU\nGO!', 520, 260, (0.7, 1), 70))
save('bubble_practiced', bubble('p', 'Wait...\npracticed?', 560, 260, (0.3, 1), 66))
save('paper_blank', paper('b'))
save('paper_dead', paper('d', stamp='DEAD'))
save('paper_iou', paper('i', 360, 470, title='I O U', stamp=None))
save('deed', paper('deed', 520, 640, title='DEED  -  THE HOUSE'))
# thought cloud with a coffin + bell
t = bubble('t', '', 640, 420, thought=True); d = ImageDraw.Draw(t)
cx, cy = 320 * S, 190 * S
d.polygon([(cx - 150 * S, cy - 40 * S), (cx - 90 * S, cy - 78 * S), (cx + 90 * S, cy - 78 * S), (cx + 150 * S, cy - 40 * S), (cx + 100 * S, cy + 70 * S), (cx - 100 * S, cy + 70 * S)], fill=(120, 76, 44, 255), outline=BLK, width=7 * S)
d.polygon([(cx - 100 * S, cy - 30 * S), (cx + 100 * S, cy - 30 * S), (cx + 70 * S, cy + 48 * S), (cx - 70 * S, cy + 48 * S)], fill=(58, 36, 30, 255))
d.polygon([(cx + 120 * S, cy - 150 * S), (cx + 150 * S, cy - 105 * S), (cx + 195 * S, cy - 105 * S), (cx + 225 * S, cy - 150 * S), (cx + 195 * S, cy - 180 * S), (cx + 150 * S, cy - 180 * S)], fill=(236, 184, 60, 255), outline=BLK, width=6 * S)
d.line([(cx + 172 * S, cy - 105 * S), (cx + 150 * S, cy - 40 * S)], fill=BLK, width=4 * S)
save('thought_coffin', t)
print('cards:', len(os.listdir(OUT)))
