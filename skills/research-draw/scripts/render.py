"""Render STEM.svg (browser) and STEM.drawio (draw.io desktop) to STEM.svg.png / STEM.drawio.png, side by side in time.
Usage: python3 render.py STEM [scale=1.5]      A missing tool is reported, not fatal."""
import os, re, shutil, subprocess, sys, tempfile
stem = os.path.abspath(sys.argv[1]); scale = sys.argv[2] if len(sys.argv) > 2 else '1.5'
w, h = re.search(r'width="(\d+)" height="(\d+)"', open(stem+'.svg', encoding='utf-8').read(3000)).groups()
def find(*c): return next((p for p in c if p and os.path.exists(p)), None)
A = '/Applications/'
browser = find(*[A+f'{n}.app/Contents/MacOS/{n}' for n in ('Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser')], *map(shutil.which, ('google-chrome', 'chromium', 'microsoft-edge')))
drawio = find(A+'draw.io.app/Contents/MacOS/draw.io', shutil.which('drawio'))
tmp, jobs = tempfile.mkdtemp(), {}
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
