"""An idea sketch. The user said: "Before a robot moves, let it imagine a few possible futures
and only act on one that ends well." Solid = said, dashed + number = filled in or undecided."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from figlib import *
from PIL import Image, ImageOps

def art(name, dream=False):
    im = Image.open(os.path.join(HERE, 'art', name + '.png')).convert('RGBA'); bg = Image.new('RGBA', im.size, (232, 240, 250, 255) if not dream else (222, 214, 244, 255))
    im = Image.alpha_composite(bg, im).convert('RGB')
    if dream: im = Image.blend(im, ImageOps.colorize(im.convert('L'), (60, 40, 120), (250, 247, 255)), .42)       # imagined pictures look like a dream
    return im

F = Figure(1800, 724); Y = 370
F.text('goal', 20, 96, 350, 76, '“Put the red block\non top.”', 30, italic=True)
F.image('now', 30, Y-124, 330, 248, png(art('now'), 660)); F.caption('nl', 195, Y+134, 'What the robot sees', 28, w=320)
F.node('im', 420, Y-60, 176, 120, '**Imagine**\n**futures**', 'purple', 32, dash=True); F.edge('now', 'im', pb=('l', Y))

F.group('g', 664, 2, 336, 712, 'Not real yet', kind='#EFEAF8', size=30)
for k, (n, c) in enumerate((('fall', LINE), ('lean', LINE), ('stand', GREEN))):
    y = 50+k*218; F.image(n, 696, y, 272, 204, png(art(n, True), 560), color=GREEN if n == 'stand' else INK, sw=5 if n == 'stand' else 1.6)
    F.line([(596, Y-30+30*k), (630, Y-30+30*k), (630, y+102), (692, y+102)] if k != 1 else [(596, Y), (692, Y)], color=c, sw=3.4 if n == 'stand' else 2.2, corner=0)
    F.line([(970, y+102), (1064, y+102)], color=c, sw=3.4 if n == 'stand' else 2.2)
F.node('judge', 1068, 50, 176, 640, '', 'yellow', dash=True); F.text('jt', 1068, 226, 176, 76, '**Does it**\n**end well?**', 32)
for y, t, c in ((152, 'falls', RED), (370, 'tips over', RED), (588, 'stands', GREEN)): F.text('r'+t, 1068, y-20, 176, 40, ('✗ ' if c == RED else '✓ ')+t, 30, bold=c == GREEN, color=c)
F.line([(1244, 588), (1330, 588)], color=GREEN, sw=3.4)
F.image('act', 1334, 390, 430, 322, png(art('stand'), 860), color=GREEN, sw=5); F.text('al', 1334, 336, 430, 44, '**Then move, once**', 34)
F.node('none', 1390, 92, 320, 92, '**No good future?**', 'red', 32, dash=True); F.line([(1244, 138), (1386, 138)], color=RED, dash=True)
F.pin(1, 596, Y-60); F.pin(2, 1244, 50); F.pin(3, 1710, 92)
F.save('idea')
