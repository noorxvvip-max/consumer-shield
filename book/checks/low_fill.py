"""Flag pages whose content ends above 30% of the page height (the page-number footer is ignored).
Usage: low_fill.py BOOK.pdf MAP.json  -> prints flagged pages; part dividers, cover and title pages are exempt."""
import json, subprocess, sys, tempfile, os
from PIL import Image

pdf, mp = sys.argv[1], sys.argv[2]
M = json.load(open(mp))
exempt = set(M.get('dividers', [])) | set(M.get('skip', []))
tmp = tempfile.mkdtemp()
subprocess.run(['pdftoppm', '-r', '20', '-gray', pdf, f'{tmp}/p'], check=True)
flag = []
files = sorted(os.listdir(tmp))
for f in files:
    i = int(f.split('-')[1].split('.')[0]) - 1
    im = Image.open(f'{tmp}/{f}')
    w, h = im.size
    px = im.load()
    bottom = 0
    for y in range(int(h * 0.92)):  # ignore the footer band with the page number
        if any(px[x, y] < 235 for x in range(int(w * 0.04), int(w * 0.96))):
            bottom = y
    frac = bottom / h
    if frac < 0.30 and i not in exempt:
        flag.append((i, round(frac, 2)))
print(f'{len(files)} pages checked; exempt (cover/title/dividers): {sorted(exempt)}')
print(f'low-fill pages (content ends above 30%): {len(flag)}')
for i, fr in flag:
    print(f'  physical page {i + 1}: content ends at {fr:.0%}')
