"""Build a local discussion page from an idea sketch.
Usage: python3 discuss.py idea.json [out.html]      SVG paths are relative to the JSON file. Format: references/idea.md"""
import html, json, os, re, sys

TEXT = {
    'en': dict(key='Solid parts are in the original idea. Dashed parts with a number still have something filled in or undecided. Click a number to jump to it.',
               points='Points to discuss', filled='Filled in', open='Undecided', drawn='in the figure', other='Something else', note='Comment',
               general='Anything else about the idea', bet='What has to be true', test='Smallest test', copy='Copy reply', copied='Copied. Paste it into the chat.',
               manual='Copy the text below and paste it into the chat.', count='answered', none='no answer, still open', head='Reply on', comment='comment'),
    'zh-TW': dict(key='實線是原本想法裡講到的部分。虛線加編號的部分，有些做法是先補上的或還沒決定，點編號會跳到對應的討論。',
                  points='要討論的地方', filled='先補上的', open='還沒決定', drawn='圖上畫的是這個', other='都不是，我想的是別的', note='留言',
                  general='對整個想法的其他意見', bet='要成立的前提', test='最小的驗證實驗', copy='複製回覆', copied='已複製，貼回對話就可以。',
                  manual='請複製下面的文字，貼回對話。', count='題已回答', none='沒有回答，先保留', head='回覆', comment='留言'),
}

PAGE = r"""<!DOCTYPE html>
<html lang="%(lang)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>%(title)s</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#1a1a1a;font:16px/1.6 -apple-system,"Segoe UI","PingFang TC","Microsoft JhengHei",sans-serif;padding-bottom:90px}
main{max-width:1240px;margin:0 auto;padding:36px 24px}
h1{font-size:28px;line-height:1.3;margin:0 0 8px} h2{font-size:20px;margin:40px 0 12px}
.sum{font-size:18px;max-width:48em;margin:0 0 8px} .key,.cap{color:#555;font-size:14px;margin:6px 0}
figure{margin:24px 0} .art{overflow-x:auto} .art svg{display:block;width:100%%;min-width:760px;height:auto}
.pin{cursor:pointer} .pin.on ellipse{stroke:#1a1a1a;stroke-width:4}
.pin:focus-visible{outline:3px solid #0b6bc4}
.pt{border-top:1px solid #ccc;padding:18px 0;scroll-margin-top:12px;display:grid;grid-template-columns:44px 1fr;gap:4px 12px}
.pt.on{background:#fff6e5;box-shadow:0 0 0 10px #fff6e5}
.num{width:32px;height:32px;border:0;border-radius:50%%;background:#d13414;color:#fff;font:700 17px/32px sans-serif;text-align:center;padding:0;cursor:pointer}
.pt h3{font-size:18px;margin:0} .kind{font-size:13px;font-weight:400;color:#555;margin-left:8px} .pt p{margin:2px 0 8px}
label.o{display:flex;gap:10px;padding:5px 0;cursor:pointer;align-items:baseline} label.o small{color:#555;font-size:14px;display:block} .drawn{font-size:13px;color:#0b5aa5;margin-left:6px}
textarea{width:100%%;min-height:44px;border:1px solid #999;border-radius:4px;padding:8px 10px;font:inherit;resize:vertical;background:#fff;color:inherit}
dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px} dt{font-weight:600} dd{margin:0}
.bar{position:fixed;inset:auto 0 0;background:#fff;border-top:1px solid #ccc;padding:12px 24px;display:flex;gap:16px;align-items:center;justify-content:flex-end}
.bar button{background:#1a1a1a;color:#fff;border:0;border-radius:4px;padding:10px 18px;font:600 16px sans-serif;cursor:pointer}
#out{margin-top:20px;min-height:200px} [hidden]{display:none!important}
@media(max-width:600px){dl{grid-template-columns:1fr}.pt{grid-template-columns:1fr}}
</style></head><body><main>
<h1>%(title)s</h1><p class="sum">%(summary)s</p><p class="key">%(key)s</p>
%(figures)s
<h2>%(points)s</h2>%(cards)s
%(facts)s
<h2><label for="general">%(general)s</label></h2><textarea id="general" data-k="general"></textarea>
<textarea id="out" hidden readonly></textarea>
</main><div class="bar"><span id="msg" role="status"></span><button id="copy">%(copy)s</button></div>
<script>
const D=%(data)s,T=D.text,KEY='idea:'+D.key;let S={};try{S=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
const all=q=>[...document.querySelectorAll(q)],msg=document.getElementById('msg'),out=document.getElementById('out');
function count(){msg.textContent=D.points.filter(p=>S['o'+p.id]!=null||(S['c'+p.id]||'').trim()).length+' / '+D.points.length+' '+T.count}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}count()}
all('input[type=radio]').forEach(r=>{r.checked=S[r.name]===r.value;r.onchange=()=>{S[r.name]=r.value;save()}});
all('textarea[data-k]').forEach(t=>{t.value=S[t.dataset.k]||'';t.oninput=()=>{S[t.dataset.k]=t.value;save()}});
function mark(n){all('.on').forEach(e=>e.classList.remove('on'));all('[data-pin="'+n+'"],#p'+n).forEach(e=>e.classList.add('on'))}
all('.pin').forEach(g=>{const n=g.dataset.pin,go=()=>{mark(n);document.getElementById('p'+n).scrollIntoView({block:'center'})};
 g.setAttribute('tabindex',0);g.setAttribute('role','button');g.setAttribute('aria-label',n+'. '+D.points.find(p=>p.id==n).title);g.onclick=go;g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}}});
all('.num').forEach(b=>b.onclick=()=>{mark(b.dataset.n);document.querySelector('.pin[data-pin="'+b.dataset.n+'"]').scrollIntoView({block:'center',inline:'center'})});
function reply(){const L=[T.head+' '+D.title];for(const p of D.points){const o=S['o'+p.id],c=(S['c'+p.id]||'').trim();
 let a=o==='other'?T.other:o!=null&&p.options[o]?p.options[o]:'';if(c)a+=(a?' | ':'')+T.comment+': '+c;L.push(p.id+'. '+p.title+': '+(a||T.none))}
 const g=(S.general||'').trim();if(g)L.push(T.general+': '+g);return L.join('\n')}
document.getElementById('copy').onclick=async()=>{out.value=reply();try{await navigator.clipboard.writeText(out.value);msg.textContent=T.copied}catch(e){out.hidden=false;out.focus();out.select();msg.textContent=T.manual}};
count();
</script></body></html>"""


def build(spec, base='.'):
    e = lambda s: html.escape(str(s))
    t = TEXT['zh-TW' if str(spec.get('lang', 'en')).lower().startswith('zh') else 'en']
    pts, figs, found = spec['points'], [], []
    ids = [int(p['id']) for p in pts]
    for f in spec['figures']:
        with open(os.path.join(base, f['svg']), encoding='utf-8') as fh: svg = fh.read()
        svg = svg[svg.index('<svg'):]; found += [int(n) for n in re.findall(r'class="pin" data-pin="(\d+)"', svg)]
        figs.append(f'<figure><div class="art">{svg}</div>' + (f'<figcaption class="cap">{e(f["caption"])}</figcaption>' if f.get('caption') else '') + '</figure>')
    if len(set(ids)) != len(ids): sys.exit(f'Two points share an id: {sorted(ids)}')
    if set(ids) != set(found): sys.exit(f'Markers and points differ. In the figures only: {sorted(set(found)-set(ids))}. In the points only: {sorted(set(ids)-set(found))}')
    cards = []
    for p in pts:
        n = int(p['id']); opts = p.get('options', [])
        if p.get('kind') not in ('filled', 'open'): sys.exit(f'Point {n}: kind must be "filled" or "open"')
        if p.get('drawn') is not None and not 0 <= p['drawn'] < len(opts): sys.exit(f'Point {n}: drawn is not an option index')
        row = lambda v, label, effect='', drawn=False: (f'<label class="o"><input type="radio" name="o{n}" value="{v}"><span>{e(label)}' + (f'<span class="drawn">({t["drawn"]})</span>' if drawn else '')
                                                       + (f'<small>{e(effect)}</small>' if effect else '') + '</span></label>')
        cards.append(f'<section class="pt" id="p{n}"><button class="num" data-n="{n}">{n}</button><div><h3>{e(p["title"])}<span class="kind">{t[p["kind"]]}</span></h3><p>{e(p.get("why", ""))}</p>'
                     + ''.join(row(k, o['label'], o.get('effect', ''), k == p.get('drawn')) for k, o in enumerate(opts)) + (row('other', t['other']) if opts else '')
                     + f'<textarea data-k="c{n}" aria-label="{t["note"]} {n}" placeholder="{t["note"]}"></textarea></div></section>')
    facts = ''.join(f'<dt>{t[k]}</dt><dd>{e(spec[k])}</dd>' for k in ('bet', 'test') if spec.get(k))
    data = dict(title=spec['title'], key=spec['title'] + '|' + '|'.join(f['svg'] for f in spec['figures']), text=t,
                points=[dict(id=int(p['id']), title=p['title'], options=[o['label'] for o in p.get('options', [])]) for p in pts])
    return PAGE % dict({k: t[k] for k in ('key', 'points', 'general', 'copy')}, lang=e(spec.get('lang', 'en')), title=e(spec['title']), summary=e(spec['summary']), figures='\n'.join(figs),
                       cards=''.join(cards), facts=f'<dl>{facts}</dl>' if facts else '', data=json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): sys.exit(__doc__)
    src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + '.html'
    with open(src, encoding='utf-8') as fh: page = build(json.load(fh), os.path.dirname(os.path.abspath(src)))
    with open(out, 'w', encoding='utf-8') as fh: fh.write(page)
    print(os.path.abspath(out))
