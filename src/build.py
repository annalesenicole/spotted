#!/usr/bin/env python3
"""build: src/spotted.src.html -> public/index.html
   python3 src/build.py                  normal build
   python3 src/build.py --single out.html   also writes one self-contained file (map library inlined)"""
import base64, json, re, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
root = Path(__file__).resolve().parent.parent
pub = root / 'public'
ver = datetime.now(ZoneInfo('America/New_York')).strftime('%b %-d · %H:%M').lower()
html = (root / 'src/spotted.src.html').read_text('utf-8').replace('__BUILD__', ver)
(pub / 'index.html').write_text(html, 'utf-8')
print('built public/index.html, version', ver)
if '--single' in sys.argv:
    css = (pub / 'vendor/maplibre-gl.css').read_text('utf-8')
    js = (pub / 'vendor/maplibre-gl.js').read_text('utf-8').replace('</script', '<\\/script')
    html = re.sub(r'<link rel="(manifest|apple-touch-icon|icon)"[^>]*>\n', '', html)
    html = html.replace('<link rel="stylesheet" href="vendor/maplibre-gl.css">', f'<style>{css}</style>')
    pix = {f.stem: 'data:image/jpeg;base64,' + base64.b64encode(f.read_bytes()).decode() for f in (pub / 'photos').glob('*.jpg')}
    html = html.replace('<script>\nconst BUILD', '<script>window.PIX=' + json.dumps(pix) + '</script>\n<script>\nconst BUILD')
    html = html.replace('<script src="vendor/maplibre-gl.js"></script>', f'<script>{js}</script>')
    html = re.sub(r'url\((fonts/[\w-]+\.woff2)\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode((pub / m[1]).read_bytes()).decode() + ')', html)
    Path(sys.argv[sys.argv.index('--single') + 1]).write_text(html, 'utf-8')
