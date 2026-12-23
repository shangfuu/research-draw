"""A made-up method, drawn in the target style: one continuous flow, dark outlines, big labels, one detailed region."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from figlib import *
from PIL import Image, ImageDraw, ImageEnhance

def scene(n=480):
    """A drawn landscape, so the example carries no third-party photo."""
    im=Image.new('RGB',(n,n)); d=ImageDraw.Draw(im)
    for y in range(n): d.line([(0,y),(n,y)],fill=(120+y//5,175+y//8,235-y//12))
    d.ellipse([330,50,410,130],fill=(255,236,150)); d.polygon([(0,330),(150,130),(300,330)],fill=(112,128,150)); d.polygon([(190,340),(340,180),(480,330),(480,360)],fill=(88,106,130))
    d.polygon([(110,184),(150,130),(192,186),(150,204)],fill=(244,247,250)); d.rectangle([0,320,n,n],fill=(116,164,88)); d.polygon([(200,n),(300,n),(262,322),(250,322)],fill=(226,206,160))
    d.rectangle([60,290,170,390],fill=(214,110,80)); d.polygon([(45,292),(115,225),(185,292)],fill=(126,60,52)); d.rectangle([98,335,130,390],fill=(92,58,44)); d.rectangle([385,330,401,400],fill=(104,76,52)); d.ellipse([345,235,441,345],fill=(62,122,70))
    return im
gt=scene(); lo=ImageEnhance.Brightness(gt).enhance(.22)
F=Figure(1800,530); Y=170
F.image('x',20,Y-90,180,180,png(lo,360)); F.caption('xl',110,Y+96,'Input *I*_{low}',28,w=200)
F.node('enc',250,Y-80,130,160,'**Encoder**','blue',30); F.icon('s',300,Y+18,'snow',34)
F.edge('x','enc')
F.group('g',430,20,850,420,'Memory-guided Fusion',size=32)
F.cube('z',460,Y-55,84,84,'blue'); F.edge('enc','z'); F.caption('zl',502,Y+66,'*F*_{low}',28)
F.node('q',650,Y-34,200,76,'**Retrieval**','yellow',30); F.edge('z','q')
cols=['green','orange','red','purple','teal','yellow','blue']
F.tokens('mem',610,340,7,cols,s=34,gap=6); F.caption('ml',750,382,'Memory bank',28,w=240); F.icon('f',880,382,'fire',34)
for k in range(7): F.edge(f'mem-{k}','q','t',('b',690+k*20),pts=[(627+k*40,305),(690+k*20,290)],curve=True,color=RED if k in(1,4) else '#9A9A9A',sw=2.6 if k in(1,4) else 1.5,dash=k not in(1,4))
for k,c in enumerate(['blue','orange','teal']): F.slab(f'sl{k}',910,Y-75+k*48,140,36,c)
F.edge('q','sl1',pb=('l',Y+4),pa=('r',Y+4))
F.node('fu',1130,Y-60,120,130,'**Fusion**','green',30)
F.edge('sl1','fu',pa=('r',Y+4),pb=('l',Y+4))
F.node('dec',1340,Y-80,130,160,'**Decoder**','orange',30); F.icon('f2',1388,Y+18,'fire',34)
F.edge('fu','dec',pa=('r',Y),pb='l')
F.image('y',1530,Y-110,240,240,png(gt,480)); F.edge('dec','y',pb=('l',Y)); F.caption('yl',1650,Y+136,'Output *I\u0302*',28,w=200)
F.line([(315,Y+80),(315,480),(1405,480),(1405,Y+80)],color=BLUE,sw=2.4); F.text('sk',430,486,850,34,'skip features',26,italic=True,color=BLUE)
F.icon('k1',1490,452,'snow',30); F.text('k1t',1526,450,90,34,'Frozen',26,align='left'); F.icon('k2',1636,452,'fire',30); F.text('k2t',1672,450,110,34,'Trained',26,align='left')
F.save('figure')
