"""A 2D contrast teaser for Search-R1 (Jin et al., COLM 2025, arXiv:2503.09516):
Standard RAG retrieves once up front and misses the second hop; Search-R1 learns via RL to interleave
thinking and multi-turn search, carrying discovered clues into follow-up queries."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from figlib import *

OK, BAD, BLU, AMB, NEU = '#12803A', '#C9302C', '#1D5FA7', '#B35C00', '#8A8A8A'
pic = {n: png(os.path.join(HERE, 'art_searchr1', n + '.png'), 360) for n in ('search', 'doc_miss', 'doc_hop1', 'doc_hop2')}

F = Figure(1800, 990)
QX, QW = 34, 344
MX, MW = 438, 926
AX, AW = 1424, 342
Q_TXT = 'Where is the company\nthat distributed the single\n“Revenge” based?'

# Column headers
for x, w, t in ((QX, QW, 'Asked'), (MX, MW, 'How it searches & reasons'), (AX, AW, 'Answer')):
    F.text('h'+t[:3], x, 4, w, 40, f'**{t}**', 32)

def row(k, y, h, title, line, fill, col):
    F.node(f'row{k}', 14, y, 1772, h, kind=(fill, line), shape='panel', sw=2.2 if k else 1.4)
    F.text(f't{k}', 34, y+10, 1460, 40, title, 31, align='left', color=col)

def go(i, x, cy, col=NEU):
    F.bigarrow(i, x, cy-18, 40, 36, kind=(col, 'none'))

# =====================================================================
# (a) Standard RAG: retrieves once up front, stops before the 2nd hop
# =====================================================================
Y0, H0 = 48, 286
row(0, Y0, H0, '**(a) Standard RAG:** retrieves once from the raw question, never follows up', '#9A9A9A', '#FAFAFA', INK)
cy0 = Y0 + 162

F.node('qa', QX, cy0-64, QW, 128, Q_TXT, 'white', 26, italic=True, rad=18)
go('ga1', 388, cy0)

F.node('sa_ico-img', 452, cy0-46, 102, 92, img=pic['search'])
F.text('sa_lbl', 442, cy0+50, 124, 32, '1 search', 24, color=GRAY)
F.line([(562, cy0), (620, cy0)], sw=2.4, color=NEU)

F.node('da_card', 626, cy0-64, 424, 128, '', ('#FFFFFF', '#9A9A9A'), shape='panel', sw=1.5)
F.node('da_ico-img', 638, cy0-48, 84, 95, img=pic['doc_miss'])
F.text('da_txt', 730, cy0-52, 310, 104, '“Revenge” — released by\n**Empire Distribution** …\n[[gray|(no headquarters listed)]]', 24, align='left')

F.node('stop_box', 1088, cy0-52, 266, 104, '**✗ stops here**\nno follow-up search\nfor the company HQ', ('#FDF0EF', BAD), 23, color=BAD, sw=1.8, dash=True)
F.line([(1050, cy0), (1086, cy0)], sw=2.2, color=BAD, dash=True)

go('ga2', 1372, cy0)
F.node('aa', AX, cy0-58, AW, 116, 'missing 2nd-hop fact\n— **forced to guess**', ('#FFFFFF', BAD), 26, color=BAD, sw=1.8, rad=16)

# =====================================================================
# (b) Search-R1: multi-turn <think> <-> <search> Z-sweep, learned via RL
# =====================================================================
Y1, H1 = 352, 494
row(1, Y1, H1, '**(b) Search-R1:** interleaves thinking and search in a loop, learned end-to-end with RL', OK, '#F3FAF4', OK)

H1Y, H2Y = Y1 + 66, Y1 + 272
CARD_X, CARD_W, CARD_H = 442, 916, 166
cy_h1, cy_h2 = H1Y + CARD_H / 2, H2Y + CARD_H / 2

# Question aligned with Hop 1 -> natural left-to-right Z-sweep!
F.node('qb', QX, cy_h1-64, QW, 128, Q_TXT, 'white', 26, italic=True, rad=18)
go('gb1', 388, cy_h1, OK)

# Compact RL training callout neatly under the question (aligned with Hop 2)
F.node('rl_box', QX+12, H2Y+24, QW-24, 118, '**Trained with RL**\noutcome reward +\n**retrieved-token masking**', ('#E8F5EA', OK), 23, color=OK, sw=1.5, rad=12)

# --- HOP 1 ---
F.node('hop1', CARD_X, H1Y, CARD_W, CARD_H, '', ('#FFFFFF', BLU), shape='panel', sw=2.0)
F.node('h1tag', CARD_X+16, H1Y+12, 92, 34, '**Hop 1**', ('#DCEBFB', BLU), 22, color=BLU, sw=1.4, rad=6)

F.node('t1pill', CARD_X+16, H1Y+56, 114, 36, '**<think>**', ('#FFF3D6', AMB), 20, color=AMB, sw=1.3, rad=6)
F.text('t1txt', CARD_X+140, H1Y+58, 260, 34, 'find the distributor first', 23, align='left', italic=True)

F.node('s1pill', CARD_X+16, H1Y+108, 114, 38, '**<search>**', ('#DCEBFB', BLU), 20, color=BLU, sw=1.3, rad=6)
F.text('s1txt', CARD_X+140, H1Y+110, 260, 34, '“Revenge” distributor', 23, align='left')

F.line([(CARD_X+420, H1Y+98), (CARD_X+458, H1Y+98)], sw=2.4, color=BLU)
F.node('s1ico-img', CARD_X+462, H1Y+56, 84, 76, img=pic['search'])
F.line([(CARD_X+550, H1Y+98), (CARD_X+584, H1Y+98)], sw=2.4, color=BLU)

F.node('i1box', CARD_X+590, H1Y+22, 314, 124, '', ('#F2F8FE', BLU), shape='panel', sw=1.8)
F.node('i1ico-img', CARD_X+600, H1Y+37, 74, 84, img=pic['doc_hop1'])
F.text('i1lbl', CARD_X+682, H1Y+32, 214, 32, '**<information>**', 21, align='left', color=BLU)
F.text('i1txt', CARD_X+682, H1Y+66, 216, 72, 'released by\n**[[blue|Empire Distribution]]**', 23, align='left')

# --- Vivid BLUE bridge arrow connecting Hop 1 clue -> Hop 2 query ---
MIDY = H1Y + CARD_H + 18
F.line([(CARD_X+754, H1Y+CARD_H), (CARD_X+754, MIDY), (CARD_X+260, MIDY), (CARD_X+260, H2Y)], color=BLU, sw=3.0, corner=8)
F.node('bridge', CARD_X+364, MIDY-17, 292, 34, 'uses clue: **[[blue|Empire Distribution]]**', ('#FFFFFF', BLU), 21, sw=1.5, rad=8)

# --- HOP 2 ---
F.node('hop2', CARD_X, H2Y, CARD_W, CARD_H, '', ('#FFFFFF', OK), shape='panel', sw=2.2)
F.node('h2tag', CARD_X+16, H2Y+12, 92, 34, '**Hop 2**', ('#DDF2E1', OK), 22, color=OK, sw=1.4, rad=6)

F.node('t2pill', CARD_X+16, H2Y+56, 114, 36, '**<think>**', ('#FFF3D6', AMB), 20, color=AMB, sw=1.3, rad=6)
F.text('t2txt', CARD_X+140, H2Y+58, 260, 34, 'now look up its location', 23, align='left', italic=True)

F.node('s2pill', CARD_X+16, H2Y+108, 114, 38, '**<search>**', ('#DCEBFB', BLU), 20, color=BLU, sw=1.3, rad=6)
F.text('s2txt', CARD_X+140, H2Y+110, 274, 34, '**[[blue|Empire Distribution]]** HQ', 23, align='left')

F.line([(CARD_X+420, H2Y+98), (CARD_X+458, H2Y+98)], sw=2.4, color=OK)
F.node('s2ico-img', CARD_X+462, H2Y+56, 84, 76, img=pic['search'])
F.line([(CARD_X+550, H2Y+98), (CARD_X+584, H2Y+98)], sw=2.4, color=OK)

F.node('i2box', CARD_X+590, H2Y+22, 314, 124, '', ('#ECF9EE', OK), shape='panel', sw=1.8)
F.node('i2ico-img', CARD_X+600, H2Y+37, 74, 84, img=pic['doc_hop2'])
F.text('i2lbl', CARD_X+682, H2Y+32, 214, 32, '**<information>**', 21, align='left', color=OK)
F.text('i2txt', CARD_X+682, H2Y+66, 216, 72, 'headquartered in\n**[[green|San Francisco, CA]]**', 23, align='left')

F.text('bnote', CARD_X, H2Y+CARD_H+10, CARD_W, 34, '**decides when and what to search — no fixed retrieval pipeline**', 26, color=OK)

# Final verified answer aligned with Hop 2
go('gb2', 1372, cy_h2, OK)
F.node('ab_card', AX, H2Y+8, AW, 152, '', ('#FFFFFF', OK), shape='panel', sw=2.8)
F.node('ab_pill', AX+104, H2Y+20, 134, 34, '**<answer>**', ('#DDF2E1', OK), 21, color=OK, sw=1.3, rad=6)
F.text('ab_txt', AX+12, H2Y+62, AW-24, 42, '**San Francisco, California**', 27)
F.text('ab_ok', AX+12, H2Y+110, AW-24, 36, '**✓ exact match (verified)**', 24, color=OK)

# =====================================================================
# Bottom measured strip (Table 2, Qwen2.5-7B, Jin et al., COLM 2025)
# =====================================================================
SY = 874
for j, (x, title, u, v, note) in enumerate((
    (36, '**Multi-hop QA**\n(HotpotQA EM)', 29.9, 43.3, ''),
    (920, '**7-Benchmark Avg.**\n(Qwen2.5-7B EM)', 30.4, 43.1, '  (+41% rel.)'),
)):
    F.text(f'st{j}', x, SY+8, 250, 78, title, 26, align='left')
    for r, (name, val, col) in enumerate((('RAG', u, '#BDBDBD'), ('Search-R1', v, OK))):
        yy = SY + r * 48
        F.text(f'sn{j}{r}', x+240, yy, 134, 38, name, 26, align='right')
        bw = val * 5.2
        F.node(f'sb{j}{r}', x+384, yy+3, bw, 32, kind=(col, 'none'), shape='rect')
        lbl = f'**{val}%**' + (f'{note}' if r and note else '')
        F.text(f'sv{j}{r}', x+394+bw, yy, 236, 38, lbl, 25, align='left', color=OK if r else INK)

F.save('teaser_searchr1')
