"""A pure 2D method figure for Native Sparse Attention (NSA, Yuan et al., ACL 2025 Best Paper).
No Blender or raster images: three parallel sparse KV branches (compression, block selection, sliding window)
aligned on the same sequence axis, combined by a learned gate, beside the resulting 2D causal sparsity pattern."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from figlib import *

F = Figure(1800, 730)
CB, CO, CG, CP = '#2B6CB0', '#D96B16', '#2E7D32', '#6B46C1'
CB1, CO1, CG1 = '#EEF5FC', '#FEF4EA', '#EFF8EE'
CELL_OFF = '#EBEBEB'

# ---- 1. Left: Full KV Cache (k_:t, v_:t) ----
KX, KY, KW, KH = 24, 96, 130, 480
F.text('kvh', KX-8, 44, KW+16, 40, '**KV Cache**', 28)
F.node('kvbox', KX, KY, KW, KH, '', ('#F8F8F8', INK), shape='panel', sw=1.8)
for k in range(16):
    y = KY + 12 + k * 28.8
    c = '#BDE3B2' if k >= 12 else '#FBD4AE' if k in (2, 3, 4, 8, 9, 10) else '#D4E4F7'
    F.node(f'kvc{k}', KX+14, y, KW-28, 22, '', (c, INK), shape='rect', sw=1.0)
F.text('kvcap', KX-14, KY+KH+10, KW+28, 66, '*k*_{:t}, *v*_{:t}\n(*t* tokens)', 24)

# Vertical bus splitting KV cache to the three parallel branches
BUS = 194
Y1, Y2, Y3 = 128, 338, 536
F.line([(KX+KW, Y2), (BUS, Y2)], arrow=False, sw=2.4)
F.line([(BUS, Y1), (BUS, Y3)], arrow=False, sw=2.4)
F.point('bk2', BUS, Y2, 4.5, INK)

# ---- 2. Middle: Three Parallel Sparse Branches (aligned sequence axis 1..t) ----
LX, LW = 226, 858
F.node('l1', LX, 34, LW, 174, '', (CB1, CB), shape='panel', sw=1.6)
F.node('l2', LX, 238, LW, 194, '', (CO1, CO), shape='panel', sw=1.6)
F.node('l3', LX, 452, LW, 152, '', (CG1, CG), shape='panel', sw=1.6)

F.text('lt1', LX+16, 40, 360, 34, '**1. Token Compression**', 26, align='left', color=CB)
F.text('lt2', LX+16, 244, 360, 34, '**2. Token Selection**', 26, align='left', color=CO)
F.text('lt3', LX+16, 458, 360, 34, '**3. Sliding Window**', 26, align='left', color=CG)

# Shared sequence strip geometry: 16 slots across SX..SX+SW
SX, SW, NCELL = 468, 384, 16
CW = SW / NCELL  # 24 px per cell
AX, AW = 908, 156

# -- Branch 1: Token Compression --
F.node('cmp', 248, Y1-36, 172, 72, '**Compress** *φ*\nblock *l*, stride *d*', 'blue', 24)
F.line([(BUS, Y1), (248, Y1)], sw=2.4)

for b in range(4):
    bx = SX + b * (SW / 4)
    F.node(f'cblk{b}', bx+2, Y1-22, SW/4-8, 44, '', ('#8BB8EC', INK), shape='rect', sw=1.6)
F.node('ckv', SX, Y1-22, SW-4, 44)
F.edge('cmp', 'ckv', 'r', 'l', sw=2.2)
F.text('ckvl', SX, Y1+28, SW, 32, 'Coarse *K\u0303*^{cmp}_{t}, *V\u0303*^{cmp}_{t}', 24, color=CB)

F.node('att1', AX, Y1-34, AW, 68, '**Attn**_{cmp}', 'blue', 26)
F.node('q1', AX+AW-54, Y1-70, 54, 36, '*q*_{t}', 'purple', 22, rad=4)
F.edge('ckv', 'att1', 'r', 'l', sw=2.2)

# -- Branch 2: Token Selection --
F.node('sel', 248, Y2-36, 172, 72, '**Top-***n* **Select**\nblocks *I*_{t} (GQA)', 'orange', 24)
F.line([(BUS, Y2), (248, Y2)], sw=2.4)

# Importance scores p^cmp flowing from Attn_cmp down into Top-n Select along gap y=223
F.line([(AX+AW/2, Y1+34), (AX+AW/2, 223), (334, 223), (334, Y2-36)], color=CO, sw=2.6, corner=6)
F.node('pcmp', 528, 206, 260, 34, 'scores *p*^{cmp}_{t} → *p*^{slc}_{t}', ('#FFFFFF', CO), 22, color=CO, sw=1.5, rad=8)

# Mini block-importance score bars directly above the selected KV strip
ACTIVE = {2, 3, 4, 8, 9, 10}
F.bars('sbars', SX+2, Y2-62, SW-6, 32,
       [.14, .18, .92, .86, .78, .22, .14, .20, .86, .96, .82, .18, .22, .16, .20, .14],
       kind='orange', keep=ACTIVE)

for k in range(NCELL):
    on = k in ACTIVE
    F.node(f'sblk{k}', SX + k*CW + 1, Y2-22, CW-3, 44, '', ('#F5A65B' if on else CELL_OFF, INK if on else '#B5B5B5'), shape='rect', sw=1.6 if on else 0.9)
F.node('sgrp0', SX + 2*CW, Y2-24, 3*CW-1, 48, '', ('none', CO), shape='rect', sw=2.8)
F.node('sgrp1', SX + 8*CW, Y2-24, 3*CW-1, 48, '', ('none', CO), shape='rect', sw=2.8)
F.node('skv', SX, Y2-22, SW-2, 44)
F.edge('sel', 'skv', 'r', 'l', sw=2.2)
F.text('skvl', SX, Y2+30, SW, 32, 'Selected *K\u0303*^{slc}_{t}, *V\u0303*^{slc}_{t}  (*n* blocks of *l*′)', 24, color=CO)

F.node('att2', AX, Y2-34, AW, 68, '**Attn**_{slc}', 'orange', 26)
F.node('q2', AX+AW-54, Y2-70, 54, 36, '*q*_{t}', 'purple', 22, rad=4)
F.edge('skv', 'att2', 'r', 'l', sw=2.2)

# -- Branch 3: Sliding Window --
F.node('win', 248, Y3-32, 172, 64, '**Window** *w*\nrecent tokens', 'green', 24)
F.line([(BUS, Y3), (248, Y3)], sw=2.4)

for k in range(NCELL):
    on = k >= 12
    F.node(f'wblk{k}', SX + k*CW + 1, Y3-20, CW-3, 40, '', ('#8FCF7B' if on else CELL_OFF, INK if on else '#B5B5B5'), shape='rect', sw=1.5 if on else 0.9)
F.node('wgrp', SX + 12*CW, Y3-22, 4*CW-1, 44, '', ('none', CG), shape='rect', sw=2.8)
F.node('wkv', SX, Y3-20, SW-2, 40)
F.edge('win', 'wkv', 'r', 'l', sw=2.2)
F.text('wkvl', SX, Y3+26, SW, 32, 'Local *K\u0303*^{win}_{t}, *V\u0303*^{win}_{t}  (*k*_{t−w:t}, *v*_{t−w:t})', 24, color=CG)

F.node('att3', AX, Y3-32, AW, 64, '**Attn**_{win}', 'green', 26)
F.node('q3', AX+AW-54, Y3-68, 54, 36, '*q*_{t}', 'purple', 22, rad=4)
F.edge('wkv', 'att3', 'r', 'l', sw=2.2)

# ---- 3. Gated Combine + Query Gate (100% planar, zero crossings) ----
GX, GW = 1164, 146
F.node('comb', GX, 86, GW, 488, '', ('#F6F3FC', CP), shape='panel', sw=2.0)
F.text('combt', GX+4, 184, GW-8, 72, '**Gated**\n**Sum**', 28, color=CP)
F.op('sumop', GX+GW/2, Y2, '+', r=24, kind='purple')
F.text('combf', GX+4, 386, GW-8, 56, 'Σ *g*^{c}_{t} · *o*^{c}_{t}', 24, color=CP)

F.edge('att1', 'comb', 'r', ('l', Y1), color=CB, sw=2.6)
F.edge('att2', 'comb', 'r', ('l', Y2), color=CO, sw=2.6)
F.edge('att3', 'comb', 'r', ('l', Y3), color=CG, sw=2.6)
F.text('o1l', 1094, Y1-36, 66, 30, '*o*^{cmp}_{t}', 23, color=CB)
F.text('o2l', 1094, Y2-36, 66, 30, '*o*^{slc}_{t}', 23, color=CO)
F.text('o3l', 1094, Y3-36, 66, 30, '*o*^{win}_{t}', 23, color=CG)

# Output arrow o*_t on right of Gated Sum -> clean output badge
F.node('out', 1310, Y2-36, 54, 72)
F.line([(GX+GW, Y2), (1368, Y2)], sw=2.8)
F.text('outl', GX+GW+4, Y2-44, 62, 34, '*o*^{\u2217}_{t}', 28)

# Query q_t -> Gate (MLP + sigmoid) directly below Gated Sum
F.node('qbot', 908, 636, 156, 62, '**Query** *q*_{t}', 'purple', 26)
F.node('gate', GX, 636, GW, 62, '**Gate** (*σ*)', 'purple', 26)
F.edge('qbot', 'gate', 'r', 'l', color=CP, sw=2.4)
F.edge('gate', 'comb', 't', 'b', color=CP, sw=2.6)

# Three colour-coded gate chips inside bottom of Gated Sum
for idx, (col, dx) in enumerate(((CB, -42), (CO, 0), (CG, 42))):
    F.node(f'gc{idx}', GX+GW/2+dx-16, 522, 32, 32, '', (col, INK), shape='rect', sw=1.3)
F.text('gcl', GX+4, 480, GW-8, 32, '*g*^{cmp}, *g*^{slc}, *g*^{win}', 22, color=CP)

# ---- Vertical dashed divider between architecture and sparsity pattern ----
F.line([(1384, 44), (1384, 696)], arrow=False, color='#C0C0C0', sw=1.6, dash=True)

# ---- 4. Far Right: 2D Causal Sparse Attention Pattern (N_t << t) ----
MX, MY, GMS = 1412, 108, 308
F.text('mh', MX-6, 44, 370, 40, '**Sparse Attention Pattern**', 28)

# Left compressed summary strip (EXACT same height GMS = 308 as matrix!)
COMP_X, COMP_W = MX, 34
F.node('mc_frame', COMP_X, MY, COMP_W, GMS, '', ('#FFFFFF', INK), shape='rect', sw=1.6)
for r in range(12):
    ry = MY + r * (GMS / 12)
    alpha_c = '#7FAEE8' if r >= 2 else '#DCE9F8'
    F.node(f'mc{r}', COMP_X+2, ry+1, COMP_W-4, GMS/12-2, '', (alpha_c, 'none'), shape='rect')
for b in (3, 6, 9):
    y = MY + b * (GMS / 12)
    F.line([(COMP_X, y), (COMP_X+COMP_W, y)], arrow=False, color=INK, sw=1.0)

# Main 12x12 causal matrix (x = MX + 46 .. MX + 46 + 308 = 1766)
GMX = MX + 46
SCELL = GMS / 12
F.node('mframe', GMX, MY, GMS, GMS, '', ('#FFFFFF', INK), shape='rect', sw=1.8)
SEL_MAP = {
    4: {0, 1}, 5: {0, 1}, 6: {1, 2}, 7: {1, 2},
    8: {0, 1, 4, 5}, 9: {0, 1, 4, 5},
    10: {2, 3, 6, 7}, 11: {2, 3, 6, 7},
}
for r in range(12):
    for c in range(r + 1):
        if r - c <= 2:
            col = '#7AC567'
        elif c in SEL_MAP.get(r, ()):
            col = '#F39C4F'
        else:
            col = '#EFEFEF'
        F.node(f'm_{r}_{c}', GMX + c*SCELL + 0.8, MY + r*SCELL + 0.8, SCELL - 1.6, SCELL - 1.6,
               '', (col, '#DCDCDC' if col == '#EFEFEF' else INK), shape='rect', sw=0.6)

F.text('m_cmp', COMP_X-10, MY+GMS+10, COMP_W+20, 30, 'cmp', 22, color=CB)
F.text('m_key', GMX, MY+GMS+10, GMS, 30, 'Keys *k*_{:t}  (*N*_{t} ≪ *t* active)', 23)

# Compact legend under the matrix
LY = 496
for idx, (col, txt, y) in enumerate((
    ('#7FAEE8', 'Compressed global blocks', LY),
    ('#F39C4F', 'Top-*n* selected blocks', LY+42),
    ('#7AC567', 'Sliding local window', LY+84),
    ('#EFEFEF', 'Skipped (no compute)', LY+126),
)):
    F.node(f'lg{idx}', MX+12, y+4, 24, 22, '', (col, INK), shape='rect', sw=1.1)
    F.text(f'lgt{idx}', MX+46, y, 316, 30, txt, 24, align='left')

# Clean bottom equation caption (Eq. 5 from paper)
F.text('eq', 220, 646, 650, 44, '*o*^{\u2217}_{t} = Σ_{c ∈ C} *g*^{c}_{t} · Attn(*q*_{t}, *K\u0303*^{c}_{t}, *V\u0303*^{c}_{t})    (*C* = {cmp, slc, win})', 24)

F.save('figure_nsa')
