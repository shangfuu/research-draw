"""A contrast teaser for the same made-up idea as idea.py: a robot that acts at once against one that imagines first.
Both rows start from the same picture and use the same columns, so the eye finds the one thing that changed."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from figlib import *
from PIL import Image, ImageOps

def art(name, dream=False):
    im = Image.open(os.path.join(HERE, 'art', name + '.png')).convert('RGBA'); w, h = im.size
    if dream:
        bg = Image.new('RGBA', im.size, (222, 214, 244, 255)); im = Image.alpha_composite(bg, im).convert('RGB')
        im = Image.blend(im, ImageOps.colorize(im.convert('L'), (60, 40, 120), (250, 247, 255)), .42)
    return im.crop((0, int(h*.08), w, h))

F = Figure(1800, 820); W, H, OK, BAD = 1772, 372, '#12803A', '#C9302C'; R = .92*648/864
for x, w, t in ((14, 470, 'It sees'), (520, 690, 'Before it moves'), (1250, 536, 'What happens')): F.text('h'+t, x, 2, w, 40, f'**{t}**', 32)
for k, (y, title, line, col, end, note) in enumerate(((46, '(a) Acts at once', '#9A9A9A', INK, 'fall', 'the tower falls'), (434, '(b) Imagines first', OK, OK, 'stand', 'the tower stands'))):
    F.node(f'row{k}', 14, y, W, H, kind=('#F3FAF4' if k else '#FAFAFA', line), shape='panel', sw=2 if k else 1.4); F.text(f't{k}', 32, y+8, 440, 40, f'**{title}**', 32, align='left', color=col)
    F.node(f'see{k}-img', 62, y+52, 380, 380*R, img=png(art('now'), 880)); F.node(f'end{k}-img', 1312, y+36, 400, 400*R, img=png(art(end), 1000))
    F.text(f'g{k}', 24, y+H-54, 460, 40, '“put the red block on top”', 28, italic=True); F.text(f'n{k}', 1250, y+H-54, 536, 40, f'**{note}**', 32, color=OK if k else BAD)
    F.bigarrow(f'in{k}', 482, y+150, 44, 38, kind=('#8A8A8A', 'none')); F.bigarrow(f'out{k}', 1206, y+150, 44, 38, kind=('#8A8A8A', 'none'))
F.node('policy', 702, 46+114, 330, 104, 'one guess', 'white', 48, sw=2)
for j, (n, t) in enumerate((('fall', 'falls'), ('lean', 'tips over'), ('stand', 'stands'))):
    good = n == 'stand'; x = 544+j*220; h = 206*R; F.image(n, x, 434+104, 206, h, png(art(n, True), 420), color=OK if good else INK, sw=6 if good else 1.3)
    F.text('v'+n, x, 434+110+h, 206, 40, f'**✓ {t}**' if good else f'✗ {t}', 30, color=OK if good else BAD)
F.text('dream', 544, 434+54, 646, 40, 'three imagined futures', 30); F.text('pick', 544, 434+H-54, 646, 40, 'only the good one is carried out', 30, color=OK)
F.save('teaser_contrast')
