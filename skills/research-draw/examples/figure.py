"""A made-up method: one photo in, a 3D scene you can walk around out. One continuous flow, dark outlines, big labels.
The result is the largest thing in the figure, because it is what a reader should remember."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from figlib import *
from PIL import Image, ImageDraw

def art(name, sky=True, box=None):
    im = Image.open(os.path.join(HERE, 'art', name + '.png')).convert('RGBA'); im = im.crop(box) if box else im
    if not sky: return im
    bg = Image.new('RGBA', im.size); d = ImageDraw.Draw(bg); h = im.height
    for y in range(h): t = y / h; d.line([(0, y), (im.width, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((118, 176, 228), (253, 226, 196))) + (255,))
    return Image.alpha_composite(bg, im).convert('RGB')

F = Figure(1800, 660); Y = 330
CAM = [('red', RED), ('blue', BLUE), ('green', GREEN)]
F.image('x', 24, Y-125, 250, 250, png(art('photo'), 500)); F.caption('xl', 149, Y+136, 'One photo *I*', 30, w=250)
F.node('enc', 322, Y-80, 142, 160, '**Image**\n**Encoder**', 'blue', 30); F.icon('s', 376, Y+36, 'snow', 34); F.edge('x', 'enc')

# the module that deserves detail, read from bottom to top: queries in, Gaussians out
F.group('g', 512, 74, 304, 404, 'Lifting Transformer', size=30); F.icon('f', 522, 116, 'fire', 34)
F.node('head', 552, 164, 224, 62, '**Gaussian head**', 'green', 28)
F.node('rep', 534, 266, 260, 190, kind=('#FFFFFF', INK), shape='panel', dash=True)
F.node('a2', 552, 284, 224, 60, 'Cross-attention', 'orange', 28, shape='rect'); F.node('a1', 552, 348, 224, 60, 'Self-attention', 'yellow', 28, shape='rect')
F.text('xl2', 716, 414, 70, 36, '×*L*', 30); F.edge('a2', 'head', 't', 'b')
F.tokens('q', 579, 552, 5, 'purple', s=30, gap=5); F.edge('q-2', 'a1', 't', 'b'); F.caption('ql', 664, 590, '3D queries *Q*', 28, w=260)
F.line([(464, 314), (552, 314)])

# hero: points on the left, finished world on the right
F.image('w', 868, 30, 560, 560, png(art('hero', sky=False), 1100), color='none', sw=0)
F.caption('wl', 1148, 600, '3D Gaussians  *G* = {*μ*, *Σ*, *c*, *α*}', 30, w=520)
F.line([(776, 195), (905, 195)], sw=2.8)

# three cameras and what each one sees
def camera(i, x, y, ang, kind, s=1.0):
    c, n = math.cos(math.radians(ang)), math.sin(math.radians(ang)); P = lambda u, v: (x+(u*c-v*n)*s, y+(u*n+v*c)*s)
    F.poly(i+'l', [P(12, -8), P(34, -22), P(34, 22), P(12, 8)], kind); F.poly(i+'b', [P(-22, -15), P(12, -15), P(12, 15), P(-22, 15)], kind)
for k, ((kind, col), (cx, cy, ang), v) in enumerate(zip(CAM, [(1410, 115, 150), (1466, 317, 180), (1404, 519, 212)], ('view1', 'view2', 'view3'))):
    y = 22+k*202; F.image(v, 1590, y, 186, 186, png(art(v), 420), color=col, sw=4); camera(f'c{k}', cx, cy, ang, kind, 1.15)
    F.line([(cx+36, y+93), (1587, y+93)], color=col, sw=3)
F.caption('vl', 1683, 618, 'Any new view', 30, w=220)
F.icon('k1', 40, 604, 'snow', 30); F.text('k1t', 78, 602, 90, 34, 'Frozen', 28, align='left'); F.icon('k2', 186, 604, 'fire', 30); F.text('k2t', 222, 602, 100, 34, 'Trained', 28, align='left')
F.save('figure')
