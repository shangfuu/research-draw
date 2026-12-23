"""Render STEM.svg (browser) and STEM.drawio (draw.io desktop) to STEM.svg.png / STEM.drawio.png, side by side in time.
Usage: python3 render.py STEM [scale=1.5]      A missing tool is reported, not fatal.
       python3 render.py drawing.svg [scale=2]  One small SVG illustration -> drawing.png with a transparent background."""
import os, pathlib, re, shutil, subprocess, sys, tempfile
one = sys.argv[1].endswith('.svg'); stem = os.path.abspath(sys.argv[1][:-4] if one else sys.argv[1]); scale = sys.argv[2] if len(sys.argv) > 2 else '2' if one else '1.5'
head = re.search(r'<svg[^>]*>', open(stem+'.svg', encoding='utf-8').read()).group(); box = re.search(r'viewBox="[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', head)
size = [re.search(rf'\s{k}="([\d.]+)(?:px)?"', head) for k in ('width', 'height')]
if not all(size) and not box: sys.exit('The <svg> needs a width and height, or a viewBox.')
w, h = (round(float(v)) for v in ([m.group(1) for m in size] if all(size) else box.groups()))
def find(*c): return next((p for p in c if p and os.path.exists(p)), None)
A = '/Applications/'
browser = find(*[A+f'{n}.app/Contents/MacOS/{n}' for n in ('Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser')], *map(shutil.which, ('google-chrome', 'chromium', 'microsoft-edge')))
drawio = find(A+'draw.io.app/Contents/MacOS/draw.io', shutil.which('drawio'))
tmp, jobs = tempfile.mkdtemp(), {}
if one:
    if not browser: sys.exit('NOT RENDERED: needs Chrome, Chromium or Edge')
    out = stem+'.png'; page = os.path.join(tmp, 'p.html')
    with open(page, 'w', encoding='utf-8') as fh: fh.write(f'<style>body{{margin:0}}img{{display:block;width:{w}px;height:{h}px}}</style><img src="{pathlib.Path(stem+".svg").as_uri()}">')
    new = os.path.join(tmp, 'p.png')
    try: subprocess.run([browser, '--headless=new', f'--user-data-dir={tmp}/b', '--hide-scrollbars', '--default-background-color=00000000', f'--force-device-scale-factor={scale}', f'--window-size={w},{h}', f'--screenshot={new}', pathlib.Path(page).as_uri()], timeout=45, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: pass
    ok = os.path.exists(new)
    if ok: shutil.move(new, out)
    shutil.rmtree(tmp, ignore_errors=True); print(out if ok else 'NOT RENDERED'); sys.exit(not ok)
for f in ('.svg.png', '.drawio.png'):
    if os.path.exists(stem+f): os.remove(stem+f)
q = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if browser: jobs['.svg.png'] = subprocess.Popen([browser, '--headless=new', f'--user-data-dir={tmp}/b', '--hide-scrollbars', f'--force-device-scale-factor={scale}', f'--window-size={w},{h}', f'--screenshot={stem}.svg.png', 'file://'+stem+'.svg'], **q)
def export():                 # draw.io shares one profile, so parallel exports take turns
    lock = open(os.path.join(tempfile.gettempdir(), 'figlib-drawio.lock'), 'w')
    try: import fcntl; fcntl.flock(lock, fcntl.LOCK_EX)
    except ImportError: pass
    for _ in range(2):
        try: subprocess.run([drawio, '-x', '-f', 'png', '-s', scale, '-o', stem+'.drawio.png', stem+'.drawio'], timeout=40, **q)
        except subprocess.TimeoutExpired: pass
        if os.path.exists(stem+'.drawio.png'): return
if drawio: export()
for f, p in jobs.items():
    try: p.wait(45)
    except subprocess.TimeoutExpired: p.kill()
for f, t in (('.svg.png', browser), ('.drawio.png', drawio)): print(stem+f if os.path.exists(stem+f) else f'NOT RENDERED {f} (tool: {t})')
shutil.rmtree(tmp, ignore_errors=True)
