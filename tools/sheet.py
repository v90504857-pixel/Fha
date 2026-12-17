import sys, glob, json, os
from PIL import Image
t = json.load(open('data/timeline.json'))['shots']; ns = [int(x) for x in sys.argv[2:]]; ims = []
for n in ns:
    f = (t[n-1]['f0'] + t[n-1]['f1']) // 2; p = f'out/still_{n:02d}_{f}.png'
    ims.append(Image.open(p).convert('RGB').resize((300, 533)) if os.path.exists(p) else Image.new('RGB', (300, 533)))
cols = 3; rows = (len(ims) + cols - 1) // cols; sh = Image.new('RGB', (300 * cols, 533 * rows))
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 300, (i // cols) * 533))
sh.save(sys.argv[1]); print(sh.size)
