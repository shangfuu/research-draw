"""The teaser for the same made-up method as figure.py: one photo becomes a place you can look at from anywhere.
No network, no module names. Pictures carry the message and colour links each camera to what it sees."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from figlib import *
from PIL import Image, ImageDraw

def art(name, sky=True):
    im = Image.open(os.path.join(HERE, 'art', name + '.png')).convert('RGBA')
    if not sky: return im.crop(im.getchannel('A').point(lambda a: 255 * (a > 40)).getbbox())
    bg = Image.new('RGBA', im.size); d = ImageDraw.Draw(bg); h = im.height
    for y in range(h): t = y / h; d.line([(0, y), (im.width, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((118, 176, 228), (253, 226, 196))) + (255,))
    return Image.alpha_composite(bg, im).convert('RGB')

F = Figure(1800, 800)
F.image('photo', 20, 216, 330, 330, png(art('photo'), 660), sw=1.6); F.text('t1', 20, 152, 330, 52, '**One photo**', 40)
hero = art('tour', sky=False); h = 700; w = h * hero.width / hero.height; x = 830 - w / 2
F.node('hero-img', x, 84, w, h, img=png(hero, 1500)); F.text('t2', 480, 14, 700, 56, '**A place you can look around**', 40)
F.line([(362, 381), (436, 381)], sw=7)
for k, (v, col) in enumerate((('view1', '#E5484D'), ('view2', '#2F7FE0'), ('view3', '#2E9E4F'))):
    F.image(v, 1330 + (k % 2) * 232, 84 + (k // 2) * 232, 218, 218, png(art(v), 480), color=col, sw=6) if k < 2 else F.image(v, 1330, 316, 450, 450, png(art(v), 900), color=col, sw=6)
F.text('t3', 1330, 14, 450, 56, '**From any side**', 40)
F.save('teaser')
