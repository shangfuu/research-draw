"""figlib: describe a paper figure once, get a native-text SVG and an editable draw.io file.

    import sys; sys.path.insert(0, "<skill>/scripts")
    from figlib import *
    F = Figure(1800, 640)
    F.group("g", 380, 60, 700, 420, "Hybrid Encoder", look="solid")
    F.node("enc", 200, 180, 130, 150, "**Image**\\nEncoder", "blue", size=28, shape="trap_r")
    F.cube("z", 430, 210, 90, 90, kind="green"); F.edge("enc", "z")
    F.save("figure")            # figure.svg + figure.drawio + layout warnings

Pixels, origin top-left, (x, y) = top-left corner. Later calls draw on top.
Labels: _{sub} ^{sup} *italic* **bold** [[red|coloured words]] and \\n. Hats and tildes: "x\\u0302", "x\\u0303".
Shapes:  node, poly, op, group, tokens, stack, slab (lying feature map), cube, bars (score bars)
Images:  image (upright), skew (tilted sheet, good for spectrograms and maps), icon (fire, snow, user)
Lines:   edge (attached; pts=bends, curve=True, color=RED/BLUE/GREEN for special paths), line (free), bigarrow (block arrow)
Drafts:  node(..., dash=True) for a part still undecided, pin(n, cx, cy) for a numbered discussion marker
Ports:   l r t b, a fraction (fx, fy), or ("l", y) / ("t", x) at an absolute coordinate, for straight lines between unequal boxes.
"""
import base64, html, io, math, re, unicodedata
import xml.etree.ElementTree as E
from PIL import Image, ImageFont

INK, GRAY, LINE = '#1A1A1A', '#6B6B6B', '#1A1A1A'
RED, BLUE, GREEN, ORANGE, PURPLE = '#D13414', '#0B6BC4', '#3C8A2E', '#E07B00', '#7A4FB5'; ROSE = RED
TINT = dict(red=RED, blue=BLUE, green=GREEN, orange=ORANGE, purple=PURPLE, gray=GRAY)
# name -> (fill, border). Dark outline on a solid fill, as papers do. "blue1" = lighter tint, for groups and secondary parts.
_FILL = dict(gray=('#D9D9D9', '#EFEFEF'), yellow=('#FFE08A', '#FFF4D1'), green=('#B5D99C', '#E3F1DA'), blue=('#B4D0EE', '#DEEAF7'),
             purple=('#CFC0E6', '#ECE5F5'), orange=('#F7BE94', '#FCE7D8'), red=('#F5A3A0', '#FBE0DE'), teal=('#A6D3CC', '#DDEFEC'), white=('#FFFFFF', '#FFFFFF'))
COLORS = {k+n: (v[j], INK) for k, v in _FILL.items() for j, n in enumerate(('', '1'))}
_TTF = ['/System/Library/Fonts/Supplemental/{}.ttf', '/usr/share/fonts/truetype/msttcorefonts/{}.ttf', 'C:/Windows/Fonts/{}.ttf']
esc = html.escape
_f = lambda v: f'{round(v, 2):g}'


def runs(line):
    """'*A*_{low} x' -> [(text, level, bold, italic), ...]; level 1 = sub, -1 = sup"""
    out = []; line = re.sub(r'\*\*(\[\[\w+\|)([^*\]]+)\]\]\*\*', r'\1**\2**]]', line)      # bold around a coloured word
    for c, part in [(m.group(1), m.group(2)) if m else (None, u) for u in re.split(r'(\[\[\w+\|.*?\]\])', line) for m in [re.fullmatch(r'\[\[(\w+)\|(.*?)\]\]', u)]]:
     for q in re.split(r'(\*\*.+?\*\*|\*[^*]+?\*)', part):
        b = len(q) > 4 and q.startswith('**') and q.endswith('**'); i = not b and len(q) > 2 and q[0] == q[-1] == '*'
        q = q[2:-2] if b else q[1:-1] if i else q
        for p in re.split(r'([_^]\{[^}]*\})', q):
            if p: out.append((p[2:-1], 1 if p[0] == '_' else -1, b, i, c) if re.fullmatch(r'[_^]\{[^}]*\}', p) else (p, 0, b, i, c))
    return out


def shade(c, f):
    """Darken (f < 1) or lighten (f > 1) a hex colour."""
    v = [int(c[k:k+2], 16) for k in (1, 3, 5)]
    return '#' + ''.join(f'{round(min(255, u*f if f <= 1 else u+(255-u)*(f-1))):02X}' for u in v)


def _icon(name, n=480):
    from PIL import ImageDraw
    im = Image.new('RGBA', (n, n), (255, 255, 255, 0)); d = ImageDraw.Draw(im); o = n/2
    if name == 'snow':
        c, w, Rr = (46, 134, 222, 255), int(n*.08), n*.45
        def ln(a, b): d.line([a, b], fill=c, width=w); [d.ellipse([q[0]-w/2, q[1]-w/2, q[0]+w/2, q[1]+w/2], fill=c) for q in (a, b)]
        for k in range(6):
            a = math.pi/6 + k*math.pi/3; P = lambda r: (o+r*math.cos(a), o+r*math.sin(a)); ln((o, o), P(Rr)); q = P(Rr*.58)
            for e in (-1, 1): ln(q, (q[0]+Rr*.36*math.cos(a+e*math.pi/4), q[1]+Rr*.36*math.sin(a+e*math.pi/4)))
    elif name == 'fire':
        F = [(.52, .02), (.60, .22), (.88, .36), (.86, .66), (.85, .88), (.68, .98), (.50, .98), (.30, .98), (.14, .86), (.14, .64),
             (.14, .48), (.24, .40), (.28, .28), (.34, .36), (.36, .42), (.40, .46), (.48, .34), (.52, .20), (.52, .02)]
        def shape(sc, dy, c):
            v = [((x-.5)*sc*n+o, (y-1)*sc*n+n+dy) for x, y in F]; out = []
            for k in range(0, len(v)-1, 3):
                for t in [j/24 for j in range(24)]:
                    out.append(tuple(sum(m*v[k+j][z] for j, m in enumerate(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3))) for z in (0, 1)))
            d.polygon(out, fill=c)
        shape(1, 0, (226, 74, 24, 255)); shape(.55, -n*.04, (255, 205, 70, 255))
    elif name == 'user':
        c = (26, 26, 26, 255); d.ellipse([n*.31, n*.06, n*.69, n*.44], fill=c); d.rounded_rectangle([n*.12, n*.52, n*.88, n*1.3], int(n*.26), fill=c)
    else: raise ValueError('icon: fire, snow or user')
    return im.resize((120, 120), Image.LANCZOS)


def png(src, px=None, nearest=False):
    """Path, PIL image or HxW[x3] array (0..1 or uint8) -> base64 PNG for image()."""
    if hasattr(src, 'dtype'):
        import numpy as np
        a = np.asarray(src)
        if a.dtype != np.uint8: a = (np.clip(a, 0, 1) * 255).round().astype('uint8')
        im = Image.fromarray(a)
    else: im = src if isinstance(src, Image.Image) else Image.open(src)
    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    if px: im = im.resize((px, max(1, round(im.height * px / im.width))), Image.NEAREST if nearest else Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode()


class Figure:
    def __init__(self, w, h, font='Times New Roman', bg='#FFFFFF'):
        self.W, self.H, self.font = w, h, font
        self.svg, self.box, self.meta, self.edges = [], {}, {}, []
        self.mx = E.Element('mxfile', host='app.diagrams.net')
        d = E.SubElement(self.mx, 'diagram', id='figure', name='figure')
        m = E.SubElement(d, 'mxGraphModel', dx=str(w), dy=str(h), grid='1', gridSize='5', page='1', pageScale='1',
                         pageWidth=str(w), pageHeight=str(h), math='0', shadow='0')
        self.root = E.SubElement(m, 'root')
        E.SubElement(self.root, 'mxCell', id='0'); E.SubElement(self.root, 'mxCell', id='1', parent='0')
        self.node('canvas', 0, 0, w, h, kind=(bg, 'none'), shape='rect')

    # ---------------------------------------------------------------- text
    def measure(self, s, size, bold=False, italic=False):
        fonts = {}
        def width(t, b, i):
            if (b, i) not in fonts:
                f = None
                for q in _TTF:
                    try: f = ImageFont.truetype(q.format(self.font + (' Bold' if b else '') + (' Italic' if i else '')), 100); break
                    except OSError: pass
                fonts[b, i] = f
            wide = sum(unicodedata.east_asian_width(c) in 'WF' for c in t)      # Times has no CJK glyphs; those are one em wide
            if wide: t = ''.join(c for c in t if unicodedata.east_asian_width(c) not in 'WF')
            return wide + (fonts[b, i].getlength(t) / 100 if fonts[b, i] else .5 * len(t))
        ls = s.split('\n')
        return max(sum(width(t, bold or b, italic or i) * size * (.72 if k else 1) for t, k, b, i, _ in runs(l)) for l in ls), size * 1.2 * len(ls)

    def _text(self, node_id, x, y, w, h, s, size, bold, italic, align, color, rot):
        if rot: self.svg.append(f'<g transform="rotate(-90 {_f(x+w/2)} {_f(y+h/2)})">'); x, y, w, h = x+w/2-h/2, y+h/2-w/2, h, w
        lines, lh = s.split('\n'), size * 1.2
        tx = dict(center=x+w/2, left=x+2, right=x+w-2)[align]; anchor = dict(center='middle', left='start', right='end')[align]
        y0 = y + h/2 - lh*(len(lines)-1)/2 + size*.35
        for n, line in enumerate(lines):
            out, cur = '', 0
            for t, k, b, i, c in runs(line):
                want = {0: 0, 1: .22, -1: -.36}[k] * size
                out += f'<tspan dy="{want-cur:.2f}"' + (f' font-size="{size*.72:.1f}"' if k else '') + (' font-weight="700"' if b else '') + (' font-style="italic"' if i else '') + (f' fill="{TINT[c]}"' if c else '') + f'>{esc(t)}</tspan>'; cur = want
            self.svg.append(f'<text data-node="{esc(str(node_id))}" x="{_f(tx)}" y="{_f(y0+n*lh)}" text-anchor="{anchor}" font-size="{size}" fill="{color}"'
                            + (' font-weight="700"' if bold else '') + (' font-style="italic"' if italic else '') + f' xml:space="preserve">{out}</text>')
        if rot: self.svg.append('</g>')

    # ---------------------------------------------------------------- shapes
    def node(self, i, x, y, w, h, s='', kind=None, size=22, bold=False, italic=False, align='center', color=INK, shape='round',
             dash=False, sw=1.7, rot=False, rad=None, taper=.2, img=None, stroke=None, shadow=False, poly=None):
        """shape: round | rect | panel | circle | trap_r (narrows rightwards: encoder) | trap_l (decoder) | trap_u | trap_d (vertical flow).
        kind: a COLORS name, a (fill, border) pair, or None for bare text. stroke: border override ('none' = flat). rot=True: vertical text."""
        assert i not in self.box, f'duplicate id {i}'
        fill, edge0 = COLORS[kind] if isinstance(kind, str) else (kind or ('none', 'none'))
        if stroke and fill != 'none' or stroke and kind: border = stroke
        else: border = edge0
        stroke = border
        self.box[i] = (x, y, w, h); self.meta[i] = dict(taper=taper, img=img, s=s, size=size, bold=bold, italic=italic, rot=rot, bare=not kind and img is None, align=align, shape=shape)
        d = ' stroke-dasharray="7 5"' if dash else ''
        common = f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}' + (' filter="url(#sh)"' if shadow else ''); r = 0
        if img is not None:
            self.svg.append(f'<image x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" preserveAspectRatio="none" href="data:image/png;base64,{img}"/>')
            style = f'shape=image;imageAspect=0;image=data:image/png,{img};'
        elif shape == 'circle':
            self.svg.append(f'<ellipse cx="{_f(x+w/2)}" cy="{_f(y+h/2)}" rx="{_f(w/2)}" ry="{_f(h/2)}" {common}/>'); style = 'ellipse;'
        elif poly or shape.startswith('trap'):
            if not poly:
                t = (h if shape[-1] in 'rl' else w) * taper / w if shape[-1] in 'ud' else taper
                poly = dict(trap_r=[(0, 0), (1, t), (1, 1-t), (0, 1)], trap_l=[(0, t), (1, 0), (1, 1), (0, 1-t)],
                            trap_u=[(t, 0), (1-t, 0), (1, 1), (0, 1)], trap_d=[(0, 0), (1, 0), (1-t, 1), (t, 1)])[shape]
            self.svg.append('<polygon points="' + ' '.join(f'{_f(x+u*w)},{_f(y+v*h)}' for u, v in poly) + f'" stroke-linejoin="round" {common}/>')
            style = 'shape=mxgraph.basic.polygon;polyline=0;polyCoords=[' + ','.join(f'[{u:.4f},{v:.4f}]' for u, v in poly) + '];'
        else:
            r = rad if rad is not None else dict(round=6, panel=14, rect=0)[shape]
            if kind: self.svg.append(f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{r}" {common}/>')
            style = f'rounded={int(r > 0)};absoluteArcSize=1;arcSize={2*r};'
        # 'text;' must come first: as a named style it would otherwise reset the alignment
        style = ('text;' if self.meta[i]['bare'] else '') + style + (
            f'whiteSpace=nowrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};fontFamily={self.font};fontSize={size};fontColor={color};'
            f'fontStyle={bold+2*italic};align={align};verticalAlign=middle;spacing=0;' + ('horizontal=0;' if rot else '')
            + ('dashed=1;fixDash=1;dashPattern=7 5;' if dash else '') + ('shadow=1;' if shadow else ''))
        val = ''
        if s:
            self._text(i, x, y, w, h, s, size, bold, italic, align, color, rot)
            tag = {1: 'sub', -1: 'sup'}
            def ht(t, k, b, i, c):
                v = esc(t).replace('  ', ' \u00a0'); v = f'<{tag[k]} style="line-height:0">{v}</{tag[k]}>' if k else v
                v = f'<i>{v}</i>' if i else v
                v = f'<font color="{TINT[c]}">{v}</font>' if c else v
                return f'<b>{v}</b>' if b else v
            val = '<br>'.join(''.join(ht(*q) for q in runs(l)) for l in s.split('\n'))
        c = E.SubElement(self.root, 'mxCell', id='n_'+i, value=val, style=style, vertex='1', parent='1')
        E.SubElement(c, 'mxGeometry', x=_f(x), y=_f(y), width=_f(w), height=_f(h), attrib={'as': 'geometry'})
        return i

    def text(self, i, x, y, w, h, s, size=22, **k): return self.node(i, x, y, w, h, s, None, size, **k)
    def caption(self, i, cx, y, s, size=24, w=160, **k): return self.text(i, cx-w/2, y, w, size*1.2*(s.count('\n')+1), s, size, **k)
    def op(self, i, cx, cy, s='+', r=17, size=None, kind='white'):
        """Operator circle centred on (cx, cy): + × ⊙ C σ ..."""
        return self.node(i, cx-r, cy-r, 2*r, 2*r, s, kind, size or (28 if s in '+×⊙−' else 22), shape='circle')
    def pin(self, n, cx, cy, color=RED, r=17):
        """Numbered discussion marker. Put it on the corner of the part it refers to; discuss.py makes it clickable."""
        self.svg.append(f'<g class="pin" data-pin="{int(n)}">')
        self.node(f'0pin-{int(n)}-img', cx-r, cy-r, 2*r, 2*r, str(int(n)), (color, '#FFFFFF'), 22, bold=True, color='#FFFFFF', shape='circle', sw=2)
        self.svg.append('</g>')
    def image(self, i, x, y, w, h, img, color=INK, sw=1.3):
        """img = png(...). The frame carries the id, so edges attach to it."""
        self.node(i+'-img', x, y, w, h, img=img)
        return self.node(i, x, y, w, h, kind=('none', color), shape='rect', sw=sw)
    def stack(self, i, x, y, w, h, kind='yellow', n=3, off=7, s='', **k):
        """n offset sheets = a feature tensor; the id belongs to the front sheet (bottom-left)."""
        for m in range(n-1, 0, -1): self.node(f'{i}-{m}', x+off*m, y-off*m, w, h, kind=kind, rad=2, sw=1.6)
        return self.node(i, x, y, w, h, s, kind, rad=2, sw=1.6, **k)
    def tokens(self, i, x, y, n, kind='blue', s=24, gap=6, vertical=False, w=None, stroke=None):
        """Row/column of token squares; s = height, w = width if not square (thin bars = frames). `kind` may be a list.
        Frame id = i, squares = i-0, i-1, ... Use an odd n if one arrow should meet a square."""
        w = w or s; L = n*(s if vertical else w) + (n-1)*gap
        self.node(i, x, y, w if vertical else L, L if vertical else s)
        for m in range(n):
            self.node(f'{i}-{m}', x + (0 if vertical else m*(w+gap)), y + (m*(s+gap) if vertical else 0), w, s,
                      kind=kind[m] if isinstance(kind, list) else kind, rad=0, sw=1.3, stroke=stroke)
        return i
    def poly(self, i, pts, kind, s='', **k):
        """Any polygon, absolute points."""
        xs, ys = zip(*pts); x, y = min(xs), min(ys); w, h = (max(xs)-x) or 1, (max(ys)-y) or 1
        return self.node(i, x, y, w, h, s, kind, poly=[((a-x)/w, (b-y)/h) for a, b in pts], **k)
    def group(self, i, x, y, w, h, title='', look='solid', kind=None, size=28, where='top', dash_color=None, **k):
        """Container. look: solid (grey or tinted fill, no border) | line (dark outline) | dash (dashed outline, no fill).
        where: title top (inside, centred) | above | below."""
        if isinstance(kind, (tuple, list)): kind, dash_color = kind[0], dash_color or kind[1]
        fill = COLORS[kind][0] if kind in COLORS else (kind or ('#EFEFEF' if look == 'solid' else '#FFFFFF' if look == 'line' else 'none'))
        self.node(i, x, y, w, h, kind=(fill, 'none' if look == 'solid' else dash_color or INK), shape='panel', dash=look == 'dash', **k)
        if title: self.text(i+'-t', x, dict(top=y+8, above=y-size*1.3, below=y+h+4)[where], w, size*1.2, title, size, bold=True)
        return i
    def slab(self, i, x, y, w, h, kind='green', thick=10, lean=.35, grid=None):
        """A feature map lying down (3-D plate). (w, h) = bounding box of the top face; grid=(cols, rows)."""
        k = w*lean; f = COLORS[kind][0]; sw = 1.2; tl, tr, br, bl = (x+k, y), (x+w, y), (x+w-k, y+h), (x, y+h); dn = lambda p: (p[0], p[1]+thick)
        self.node(i, x, y, w, h+thick); self.meta[i].update(shape='slab', taper=lean)
        self.poly(i+'-a', [bl, br, dn(br), dn(bl)], (shade(f, .84), INK), sw=sw); self.poly(i+'-b', [tr, dn(tr), dn(br), br], (shade(f, .7), INK), sw=sw)
        self.poly(i+'-c', [tl, tr, br, bl], (f, INK), sw=sw)
        if grid:
            for c in range(1, grid[0]): u = c/grid[0]*(w-k); self.line([(x+k+u, y), (x+u, y+h)], sw=.9, arrow=False)
            for r in range(1, grid[1]): v = r/grid[1]; self.line([(x+k*(1-v), y+v*h), (x+w-k*v, y+v*h)], sw=.9, arrow=False)
        return i
    def cube(self, i, x, y, w, h, kind='green', d=None, grid=(4, 4)):
        """Feature tensor as a box; (w, h) = front face, d = depth offset (up and to the right)."""
        d = d if d is not None else .35*min(w, h); f = COLORS[kind][0]; sw = 1.2; X, Y = x, y+d
        self.node(i, x, y, w+d, h+d)
        self.poly(i+'-a', [(X, Y), (X+d, y), (X+w+d, y), (X+w, Y)], (shade(f, 1.4), INK), sw=sw)
        self.poly(i+'-b', [(X+w, Y), (X+w+d, y), (X+w+d, y+h), (X+w, Y+h)], (shade(f, .74), INK), sw=sw)
        self.node(i+'-c', X, Y, w, h, kind=(f, INK), shape='rect', sw=sw)
        for c in range(1, grid[0]):
            u = X+c*w/grid[0]; self.line([(u, Y+h), (u, Y), (u+d, y)], sw=.8, arrow=False)
        for r in range(1, grid[1]):
            v = Y+r*h/grid[1]; self.line([(X, v), (X+w, v), (X+w+d, v-d)], sw=.8, arrow=False)
        return i
    def bars(self, i, x, y, w, h, vals, kind='yellow', keep=None):
        """Mini score bars (0..1) on a baseline; keep = indices drawn in colour, the rest grey."""
        self.node(i, x, y, w, h); n = len(vals); b = w/n
        for m, v in enumerate(vals):
            self.node(f'{i}-{m}', x+m*b+b*.12, y+h*(1-v), b*.76, h*v, kind=kind if keep is None or m in keep else 'gray', rad=0, sw=1.2)
        self.line([(x-3, y+h), (x+w+3, y+h)], arrow=False, sw=1.5)
        return i
    def skew(self, i, x, y, w, h, src, slant=None, nearest=False):
        """An image (path, PIL, array) as a tilted sheet: vertical sides, rising to the right. Draw several with an offset for a stack."""
        sl = slant if slant is not None else w*.45
        im = Image.open(io.BytesIO(base64.b64decode(png(src, nearest=nearest)))).convert('RGBA'); W, H = int(w*3), int(h*3); sy = im.height/((h-sl)*3)
        im = im.transform((W, H), Image.AFFINE, (im.width/W, 0, 0, sl*3/W*sy, sy, -sl*3*sy), Image.NEAREST if nearest else Image.BICUBIC)
        self.node(i+'-img', x, y, w, h, img=png(im)); self.meta[i+'-img']['shape'] = 'skew'
        return self.poly(i, [(x, y+sl), (x+w, y), (x+w, y+h-sl), (x, y+h)], ('none', INK), sw=1.2)
    def icon(self, i, x, y, name='fire', s=30): return self.node(i+'-img', x, y, s, s, img=png(_icon(name)))
    def bigarrow(self, i, x, y, w, h, dir='r', kind=(INK, INK)):
        """Block arrow filling the box. kind='white' = hollow."""
        L, T = (w, h) if dir in 'rl' else (h, w); hd = min(L*.55, T*.8)/L
        p = [(0, .28), (1-hd, .28), (1-hd, 0), (1, .5), (1-hd, 1), (1-hd, .72), (0, .72)]
        p = [dict(r=(a, b), l=(1-a, b), d=(b, a), u=(b, 1-a))[dir] for a, b in p]
        return self.poly(i, [(x+a*w, y+b*h) for a, b in p], kind, sw=1.5)
    def point(self, i, x, y, r=4, color=LINE):
        """Branch dot on a line; edges may start from it."""
        self.node(i, x-r, y-r, 2*r, 2*r, kind=(color, color), shape='circle'); self.meta[i]['dot'] = True; return i

    # ---------------------------------------------------------------- connectors
    def edge(self, a, b, pa='r', pb='l', pts=(), color=LINE, dash=False, arrow=True, sw=2.2, both=False, diag=False, corner=0, curve=False):
        """pa/pb: l r t b, or (fx, fy) as a fraction of the box. pts: explicit bends. Straight segments must be
        axis-aligned unless diag=True. curve=True: smooth curve with pts as control points."""
        A, B = self.box[a], self.box[b]
        P = dict(l=(0, .5), r=(1, .5), t=(.5, 0), b=(.5, 1))
        def port(i, p):
            x, y, w, h = self.box[i]
            if isinstance(p, str): p = P[p]
            elif isinstance(p[0], str): p = ({'l': 0, 'r': 1}[p[0]], (p[1]-y)/h) if p[0] in 'lr' else ((p[1]-x)/w, {'t': 0, 'b': 1}[p[0]])
            fx, fy = p; m = self.meta[i]; t = m['taper']; k = m['shape']                # land on the slanted side of a trapezoid
            if k in ('trap_r', 'trap_l') and fy in (0, 1): u = t*(fx if k == 'trap_r' else 1-fx); fy = u if fy == 0 else 1-u
            if k in ('trap_u', 'trap_d') and fx in (0, 1): u = t*(1-fy if k == 'trap_u' else fy); fx = u if fx == 0 else 1-u
            if k == 'slab' and fx in (0, 1): u = t*min(1, max(0, 1-fy)); fx = u if fx == 0 else 1-t+u
            return fx, fy
        (ax, ay), (bx, by) = port(a, pa), port(b, pb)
        if not pts and not diag and not curve:         # keep it straight: slide the end along its side to the start's row or column
            sd = lambda q: q if isinstance(q, str) else q[0] if isinstance(q[0], str) else None
            free = lambda q: isinstance(q, str); pa0, pb0 = sd(pa), sd(pb)
            if pa0 in ('l', 'r') and pb0 in ('l', 'r') and A[1]+ay*A[3] != B[1]+by*B[3]:
                y = A[1]+ay*A[3]
                if free(pb) and B[1] < y < B[1]+B[3]: by = (y-B[1])/B[3]
                elif free(pa) and A[1] < B[1]+by*B[3] < A[1]+A[3]: ay = (B[1]+by*B[3]-A[1])/A[3]
            if pa0 in ('t', 'b') and pb0 in ('t', 'b') and A[0]+ax*A[2] != B[0]+bx*B[2]:
                x = A[0]+ax*A[2]
                if free(pb) and B[0] < x < B[0]+B[2]: bx = (x-B[0])/B[2]
                elif free(pa) and A[0] < B[0]+bx*B[2] < A[0]+A[2]: ax = (B[0]+bx*B[2]-A[0])/A[2]
        p = [(A[0]+ax*A[2], A[1]+ay*A[3]), *pts, (B[0]+bx*B[2], B[1]+by*B[3])]
        diag = diag or curve
        if not diag:
            for u, v in zip(p, p[1:]):
                assert abs(u[0]-v[0]) < .6 or abs(u[1]-v[1]) < .6, f'{a}->{b}: segment {u}->{v} is not axis-aligned; add a bend in pts'
        self.edges.append((a, b, p, curve)); self._draw(p, color, dash, arrow, sw, both, corner, curve)
        self._mxedge(f'e{len(self.edges)}-{a}-{b}', p, color, dash, arrow, sw, both, corner, curve, dict(source='n_'+a, target='n_'+b),
                     f'exitX={ax:.4f};exitY={ay:.4f};exitDx=0;exitDy=0;exitPerimeter=0;entryX={bx:.4f};entryY={by:.4f};entryDx=0;entryDy=0;entryPerimeter=0;')

    def line(self, pts, color=INK, sw=2.2, dash=False, arrow=True, both=False, corner=0, curve=False):
        """Free line or arrow through absolute points (axes, dividers, brackets, strike-through)."""
        self.nl = getattr(self, 'nl', 0) + 1; self._draw(list(pts), color, dash, arrow, sw, both, corner, curve)
        self._mxedge(f'l{self.nl}', list(pts), color, dash, arrow, sw, both, corner, curve, {}, '')

    def _draw(self, p, color, dash, arrow, sw, both, corner, curve):
        z = 1 + max(0, sw-2)*.3
        def head(tip, frm):
            L = math.dist(tip, frm) or 1; ux, uy = (tip[0]-frm[0])/L, (tip[1]-frm[1])/L; l, w = 13*z, 5.2*z
            tri = [tip, (tip[0]-l*ux-w*uy, tip[1]-l*uy+w*ux), (tip[0]-l*ux+w*uy, tip[1]-l*uy-w*ux)]
            return (tip[0]-(l-2)*ux, tip[1]-(l-2)*uy), '<path d="M' + ' L'.join(f'{_f(u)} {_f(v)}' for u, v in tri) + f' Z" fill="{color}"/>'
        q, heads = list(p), []
        if arrow: q[-1], h = head(p[-1], p[-2]); heads.append(h)
        if both: q[0], h = head(p[0], p[1]); heads.append(h)
        path = f'M{_f(q[0][0])} {_f(q[0][1])}'
        if curve and len(q) > 2:                       # same construction as draw.io's curved=1
            for k in range(1, len(q)-2): m = ((q[k][0]+q[k+1][0])/2, (q[k][1]+q[k+1][1])/2); path += f' Q{_f(q[k][0])} {_f(q[k][1])} {_f(m[0])} {_f(m[1])}'
            path += f' Q{_f(q[-2][0])} {_f(q[-2][1])} {_f(q[-1][0])} {_f(q[-1][1])}'
        else:
            for k in range(1, len(q)):
                if k < len(q)-1 and corner:
                    u, v, w = q[k-1:k+2]; l1, l2 = math.dist(u, v), math.dist(v, w); r = min(corner, l1/2, l2/2)
                    if r > .5:
                        s1 = (v[0]+(u[0]-v[0])*r/l1, v[1]+(u[1]-v[1])*r/l1); s2 = (v[0]+(w[0]-v[0])*r/l2, v[1]+(w[1]-v[1])*r/l2)
                        path += f' L{_f(s1[0])} {_f(s1[1])} Q{_f(v[0])} {_f(v[1])} {_f(s2[0])} {_f(s2[1])}'; continue
                path += f' L{_f(q[k][0])} {_f(q[k][1])}'
        self.svg.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{sw}"' + (' stroke-dasharray="7 5"' if dash else '') + '/>' + ''.join(heads))

    def _mxedge(self, i, p, color, dash, arrow, sw, both, corner, curve, ends, ports):
        end = lambda on: 'blockThin' if on else 'none'
        c = E.SubElement(self.root, 'mxCell', id=i, value='', edge='1', parent='1', **ends,
                         style=f'edgeStyle=none;rounded={int(corner > 0)};arcSize={2*corner};curved={int(curve)};html=1;strokeColor={color};strokeWidth={sw};startArrow={end(both)};startFill=1;startSize=9;'
                               f'endArrow={end(arrow)};endFill=1;endSize=9;' + ports + ('dashed=1;fixDash=1;dashPattern=7 5;' if dash else ''))
        g = E.SubElement(c, 'mxGeometry', relative='1', attrib={'as': 'geometry'})
        if not ends:
            for u, n in ((p[0], 'sourcePoint'), (p[-1], 'targetPoint')): E.SubElement(g, 'mxPoint', x=_f(u[0]), y=_f(u[1]), attrib={'as': n})
        if len(p) > 2:
            ar = E.SubElement(g, 'Array', attrib={'as': 'points'})
            for x, y in p[1:-1]: E.SubElement(ar, 'mxPoint', x=_f(x), y=_f(y))

    # ---------------------------------------------------------------- checks + output
    def _ink(self, i):
        """Bounding box of the text itself, not of its (often larger) frame."""
        m, (x, y, w, h) = self.meta[i], self.box[i]
        tw, th = self.measure(m['s'], m['size'], m['bold'], m['italic'])
        if m['rot']: tw, th = th, tw
        x0 = dict(center=x+w/2-tw/2, left=x+2, right=x+w-2-tw)[m['align'] if not m['rot'] else 'center']
        return x0, y+h/2-th/2, tw, th

    def check(self, column='double'):
        """Layout problems a reader would notice. Advisory: look at the render before dismissing one."""
        out = []; B = self.box; ink = {i: self._ink(i) for i in B if self.meta[i]['s']}
        pt = (496 if column == 'double' else 240) / self.W          # text width of a CVPR-like page, in pt
        inside = lambda a, b, e=1: a[0] >= b[0]-e and a[1] >= b[1]-e and a[0]+a[2] <= b[0]+b[2]+e and a[1]+a[3] <= b[1]+b[3]+e
        hit = lambda a, b, e=0: a[0]+e < b[0]+b[2] and b[0]+e < a[0]+a[2] and a[1]+e < b[1]+b[3] and b[1]+e < a[1]+a[3]
        for i, t in ink.items():
            m, (x, y, w, h) = self.meta[i], B[i]
            if m['size']*pt < 5.5: out.append(f'SMALL  {i}: {m["size"]}px prints at {m["size"]*pt:.1f}pt (aim for 6pt or more)')
            if not inside(t, (0, 0, self.W, self.H)): out.append(f'CLIP   {i}: text leaves the canvas')
            if not m['bare'] and m['shape'] != 'circle':
                need = 1 if m['rot'] else 3
                if '-' not in i and not m['s'].strip('*').isdigit() and m['shape'] in ('round', 'rect') and t[2] < .42*w and t[3] < .42*h: out.append(f'LOOSE  {i}: small label in a big box; enlarge the text or shrink the box')
                if w-t[2] < 2*need or h-t[3] < 2*need: out.append(f'TIGHT  {i}: "{m["s"][:24]!s}" needs {t[2]:.0f}x{t[3]:.0f} plus margin, box is {w:.0f}x{h:.0f}')
            for j in B:
                if j == i or j == 'canvas' or j.endswith('-img'): continue
                if j in ink and j > i and hit(t, ink[j], 1): out.append(f'OVERLAP text {i} / text {j}')
                if m['bare'] and not self.meta[j]['bare'] and hit(t, B[j], 2) and not inside(t, B[j]): out.append(f'OVERLAP text {i} crosses the border of {j}')
        for i, t in ink.items():
            if self.meta[i]['bare']:
                for j, q in B.items():
                    if j in (i, 'canvas') or j.endswith('-img') or self.meta[j]['bare'] or inside(t, q, -3) or not hit(t, q, -3) or hit(t, q, 2): continue
                    c = (t[0]+t[2]/2, t[1]+t[3]*.5); out.append(f'NEAR   text {i} touches {j}')
        for j, q in B.items():                                        # text half on, half off what a cut-out picture shows
            near = [(i, t) for i, t in ink.items() if self.meta[i]['bare'] and hit(t, q)] if self.meta[j].get('img') else []
            if not near: continue
            im = Image.open(io.BytesIO(base64.b64decode(self.meta[j]['img'])))
            if im.mode != 'RGBA': continue
            al = im.getchannel('A'); sx, sy = im.width/q[2], im.height/q[3]
            for i, t in near:
                c = al.crop([round(v) for v in ((t[0]-q[0])*sx, (t[1]-q[1])*sy, (t[0]+t[2]-q[0])*sx, (t[1]+t[3]-q[1])*sy)]); f = sum(c.histogram()[41:])/max(1, c.width*c.height)
                if .03 < f < .97: out.append(f'COVER  text {i} lies partly on picture {j}: move it off, or fully onto a plain part')
        def cross(p1, p2, p3, p4):
            o = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
            return o(p1, p2, p3)*o(p1, p2, p4) < -1 and o(p3, p4, p1)*o(p3, p4, p2) < -1
        for n, (a, b, p, cv) in enumerate(self.edges):
            if math.dist(p[-1], p[-2]) < 22: out.append(f'SHORT  edge {a}->{b}: last segment {math.dist(p[-1], p[-2]):.0f}px, mostly arrowhead')
            for a2, b2, p2, cv2 in self.edges[n+1:]:
                if not cv and not cv2 and any(cross(u, v, s, t) for u, v in zip(p, p[1:]) for s, t in zip(p2, p2[1:])): out.append(f'XEDGE  {a}->{b} crosses {a2}->{b2}')
        for a, b, p, cv in self.edges:
            if cv: continue
            for (x1, y1), (x2, y2) in zip(p, p[1:]):
                if abs(x1-x2) > .6 and abs(y1-y2) > .6: continue
                s = (min(x1, x2), min(y1, y2), abs(x1-x2)+.1, abs(y1-y2)+.1)
                for j in B:
                    if j in (a, b, 'canvas') or j.endswith('-img') or self.meta[j].get('dot') or any(j.startswith(k+'-') for k in (a, b)): continue
                    if self.meta[j]['bare']:
                        if j in ink and hit(s, ink[j], 1): out.append(f'CROSS  edge {a}->{b} runs through text {j}')
                    elif hit(s, B[j], 2) and not any(inside(B[k], B[j]) for k in (a, b)) and self.meta[j]['shape'] != 'panel' and not (B[j][2] < 8):
                        out.append(f'CROSS  edge {a}->{b} runs through {j}')
        return list(dict.fromkeys(out))

    def save(self, stem, column='double', allow=()):
        """allow: substrings of warnings you have looked at and accept."""
        E.indent(self.mx, space=' ')
        E.ElementTree(self.mx).write(stem+'.drawio', encoding='utf-8', xml_declaration=True)
        with open(stem+'.svg', 'w', encoding='utf-8') as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" font-family="{self.font}, Times, serif">\n<defs><filter id="sh" x="-10%" y="-10%" width="130%" height="130%"><feDropShadow dx="2.5" dy="3" stdDeviation="2" flood-opacity=".35"/></filter></defs>\n' + '\n'.join(self.svg) + '\n</svg>\n')
        E.parse(stem+'.svg')
        w = [x for x in self.check(column) if not any(a in x for a in allow)]
        print(f'{stem}: {len(self.box)} shapes, {len(self.edges)} edges, {len(w)} warnings'); [print(' ', x) for x in w]
        return w
