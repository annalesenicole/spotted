#!/usr/bin/env python3
"""build: src/spotted.src.html -> public/index.html
   python3 src/build.py                  normal build
   python3 src/build.py --single out.html   also writes one self-contained file (fonts + photos inlined)"""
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
    html = re.sub(r'<link rel="(manifest|apple-touch-icon|icon)"[^>]*>\n', '', html)
    pix = {f.stem: 'data:image/jpeg;base64,' + base64.b64encode(f.read_bytes()).decode() for f in (pub / 'photos').glob('*.jpg')}
    html = html.replace('<script>\nconst BUILD', '<script>window.PIX=' + json.dumps(pix) + '</script>\n<script>\nconst BUILD')
    html = re.sub(r'url\((fonts/[\w-]+\.woff2)\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode((pub / m[1]).read_bytes()).decode() + ')', html)
    Path(sys.argv[sys.argv.index('--single') + 1]).write_text(html, 'utf-8')
