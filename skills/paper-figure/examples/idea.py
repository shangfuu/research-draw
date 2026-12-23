"""An idea sketch. The user said: "For questions about long videos, keep a small memory of key moments
and only go back to the video when the model is unsure." Solid = said, dashed + number = filled in or undecided."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from figlib import *
from PIL import Image, ImageDraw

def frame(k, n=240):
    """A drawn kitchen scene: the key moves from the table (early) to the drawer (late)."""
    im = Image.new('RGB', (n, n), (238, 226, 205)); d = ImageDraw.Draw(im)
    d.rectangle([0, 170, n, n], fill=(190, 160, 125)); d.rectangle([20, 110, 130, 122], fill=(130, 88, 58)); d.rectangle([30, 122, 40, 185], fill=(130, 88, 58)); d.rectangle([110, 122, 120, 185], fill=(130, 88, 58))
    d.rectangle([150, 95, 225, 190], fill=(120, 150, 170)); d.rectangle([158, 105, 217, 140], fill=(150, 180, 198)); d.rectangle([158, 148, 217, 183], fill=(150, 180, 198))
    x, y = [(60, 98), (60, 98), (100, 60), (180, 120), (180, 120)][k]
    d.ellipse([x-13, y-9, x+5, y+9], outline=(200, 140, 0), width=5); d.line([(x+5, y), (x+28, y)], fill=(200, 140, 0), width=5); d.line([(x+22, y), (x+22, y+9)], fill=(200, 140, 0), width=5)
    return im

F = Figure(1800, 600); Y = 230
for k in range(5): F.image(f'v{k}', 30+k*26, Y-95+k*13, 140, 140, png(frame(k), 280))
F.caption('vl', 155, Y+110, 'Long video', 28, w=240)
F.node('pick', 370, Y-50, 170, 100, '**Pick key**\n**moments**', 'yellow', 28, dash=True); F.edge('v4', 'pick', pa=('r', Y), pb=('l', Y))
F.group('g', 610, Y-125, 300, 250, 'Small memory', size=30)
for k, t in enumerate(['key on table', 'key picked up', 'key in drawer']): F.node(f'm{k}', 640, Y-66+k*58, 240, 46, t, 'blue', 26, shape='rect')
F.edge('pick', 'g', pb=('l', Y))
F.node('ans', 1000, Y-60, 180, 120, '**Answer**\n**model**', 'green', 30); F.edge('g', 'ans', pa=('r', Y))
F.text('q', 930, 40, 320, 40, '“Where is the key?”', 28, italic=True); F.edge('q', 'ans', 'b', 't')
F.node('sure', 1290, Y-45, 150, 90, '**Sure?**', 'orange', 30, dash=True); F.edge('ans', 'sure')
F.node('out', 1560, Y-45, 210, 90, '“In the\ndrawer”', 'white', 28); F.edge('sure', 'out'); F.text('yes', 1465, Y-44, 70, 34, 'yes', 26, italic=True)
F.node('look', 900, 460, 380, 76, '**Look at the video again**', 'red', 28, dash=True)
F.line([(1365, Y+45), (1365, 498), (1280, 498)], color=RED, sw=2.8); F.text('no', 1378, Y+90, 50, 34, 'no', 26, italic=True, color=RED)
F.line([(155, 380), (155, 498), (900, 498)], color=LINE); F.line([(1090, 460), (1090, Y+60)], color=RED, sw=2.8); F.text('new', 925, 400, 155, 34, 'new evidence', 26, italic=True, color=RED)
F.pin(1, 540, Y-50); F.pin(2, 1440, Y-45); F.pin(3, 1280, 460)
F.save('idea')
