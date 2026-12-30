"""Sleek flat 2D editorial icons for teaser_searchr1.py: drawn as SVG, rasterised via render.py (transparent)."""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.join(HERE, '..', 'scripts', 'render.py')
OUT = os.path.join(HERE, 'art_searchr1')
os.makedirs(OUT, exist_ok=True)

K = '#1A1A1A'
o = f'stroke="{K}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"'

ICONS = {
    # Layered knowledge corpus + crisp blue magnifying glass
    'search': (
        200, 180,
        f'<rect x="18" y="34" width="112" height="126" rx="12" fill="#E8EEF5" {o}/>'
        f'<rect x="32" y="20" width="112" height="126" rx="12" fill="#FFFFFF" {o}/>'
        f'<line x1="52" y1="50" x2="124" y2="50" stroke="#9AA5B1" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="52" y1="74" x2="112" y2="74" stroke="#9AA5B1" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="52" y1="98" x2="120" y2="98" stroke="#9AA5B1" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="52" y1="122" x2="96" y2="122" stroke="#9AA5B1" stroke-width="7" stroke-linecap="round"/>'
        # Magnifying glass
        f'<line x1="146" y1="122" x2="182" y2="158" stroke="{K}" stroke-width="14" stroke-linecap="round"/>'
        f'<line x1="146" y1="122" x2="182" y2="158" stroke="#2B6CB0" stroke-width="7" stroke-linecap="round"/>'
        f'<circle cx="122" cy="98" r="36" fill="#D8EAFC" {o}/>'
        f'<circle cx="122" cy="98" r="24" fill="#FFFFFF" stroke="#2B6CB0" stroke-width="3.5"/>'
        f'<path d="M108 90 Q114 80 126 82" fill="none" stroke="#85B8EA" stroke-width="4" stroke-linecap="round"/>'
    ),
    # Single-shot doc card: mentions distributor (pale amber), missing headquarters
    'doc_miss': (
        160, 180,
        f'<path d="M16 12 H118 L146 40 V168 H16 Z" fill="#FFFFFF" {o}/>'
        f'<path d="M118 12 V40 H146 Z" fill="#E4E7EB" {o}/>'
        f'<rect x="30" y="54" width="96" height="16" rx="5" fill="#FDE6CC" stroke="#D97706" stroke-width="2.5"/>'
        f'<line x1="32" y1="90" x2="126" y2="90" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="32" y1="112" x2="114" y2="112" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="32" y1="134" x2="92" y2="134" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        # Small red missing badge
        f'<circle cx="124" cy="142" r="22" fill="#FDE2E1" stroke="#C9302C" stroke-width="4"/>'
        f'<text x="124" y="151" text-anchor="middle" font-family="Times New Roman, serif" font-weight="bold" font-size="28" fill="#C9302C">?</text>'
    ),
    # Hop-1 doc card: highlights bridge entity in crisp blue
    'doc_hop1': (
        160, 180,
        f'<path d="M16 12 H118 L146 40 V168 H16 Z" fill="#FFFFFF" {o}/>'
        f'<path d="M118 12 V40 H146 Z" fill="#DCEBFB" {o}/>'
        f'<line x1="32" y1="56" x2="104" y2="56" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<rect x="28" y="74" width="102" height="22" rx="6" fill="#CBE3FA" stroke="#2B6CB0" stroke-width="3"/>'
        f'<line x1="32" y1="116" x2="122" y2="116" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="32" y1="138" x2="94" y2="138" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<circle cx="124" cy="142" r="22" fill="#2B6CB0" stroke="{K}" stroke-width="3.5"/>'
        f'<text x="124" y="151" text-anchor="middle" font-family="Times New Roman, serif" font-weight="bold" font-size="26" fill="#FFFFFF">1</text>'
    ),
    # Hop-2 doc card: highlights final answer in crisp green
    'doc_hop2': (
        160, 180,
        f'<path d="M16 12 H118 L146 40 V168 H16 Z" fill="#FFFFFF" {o}/>'
        f'<path d="M118 12 V40 H146 Z" fill="#D9F0DC" {o}/>'
        f'<line x1="32" y1="56" x2="108" y2="56" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="32" y1="78" x2="120" y2="78" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<rect x="28" y="96" width="102" height="22" rx="6" fill="#C6EBC9" stroke="#12803A" stroke-width="3"/>'
        f'<line x1="32" y1="138" x2="88" y2="138" stroke="#B8C0CC" stroke-width="7" stroke-linecap="round"/>'
        f'<circle cx="124" cy="142" r="22" fill="#12803A" stroke="{K}" stroke-width="3.5"/>'
        f'<path d="M114 142 L121 149 L135 134" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    ),
}

with tempfile.TemporaryDirectory() as tmp:
    for name, (w, h, body) in ICONS.items():
        svg = os.path.join(tmp, f'{name}.svg')
        with open(svg, 'w', encoding='utf-8') as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>')
        subprocess.run([sys.executable, RENDER, svg, '2.5'], check=True)
        os.replace(os.path.join(tmp, f'{name}.png'), os.path.join(OUT, f'{name}.png'))
