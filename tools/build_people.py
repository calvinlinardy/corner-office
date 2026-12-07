#!/usr/bin/env python3
"""Pack the character layers (skin, hair, outfit, accessory) into public/atlas/people.png + people.json.

The office composes custom workers from these in the browser (Name & look editor).
Maintainers only: run tools/setup_assets.py with the purchased pack first.

    python3 tools/build_people.py
"""
import json, os, re
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = os.path.join(ROOT, 'public', 'assets')
OUT = os.path.join(ROOT, 'public', 'atlas')
W, H, COLS = 96, 1280, 42

html = open(os.path.join(ROOT, 'public', 'index.html')).read()
cast = list(json.loads(re.search(r'const CAST_NAMES = (\{.*?\});', html).group(1)))
meta = json.load(open(os.path.join(SRC, 'characters.json')))
names = sorted(f[:-4] for f in os.listdir(os.path.join(SRC, 'layers'))
               if f.endswith('.png') and re.match(r'^(body|hair|outfit|accessory)_', f))

sheet = Image.new('RGBA', (COLS * W, -(-len(names) // COLS) * H))
frames = {}
for i, n in enumerate(names):
    im = Image.open(os.path.join(SRC, 'layers', n + '.png')).convert('RGBA')
    assert im.size == (W, H), (n, im.size)
    x, y = (i % COLS) * W, (i // COLS) * H
    sheet.paste(im, (x, y)); frames[n] = [x, y]

def groups(prefix):                      # hair_bob_ginger -> {'bob': ['ginger', ...]}
    g = {}
    for n in names:
        if n.startswith(prefix + '_'):
            style, _, colour = n[len(prefix) + 1:].rpartition('_')
            if not style: style, colour = colour, ''
            g.setdefault(style, []).append(colour)
    return g

recipes = {}
for c in cast:
    r = dict(meta['premade'][c]); a = meta.get('premade_accessory', {}).get(c)
    if a: r['acc'] = a
    recipes[c] = r

sheet.save(os.path.join(OUT, 'people.png'), optimize=True)
json.dump({'image': 'people.png', 'w': W, 'h': H, 'frames': frames, 'recipes': recipes,
           'parts': {'body': [n[5:] for n in names if n.startswith('body_')], 'hair': groups('hair'), 'outfit': groups('outfit'),
                     'acc': [n[10:] for n in names if n.startswith('accessory_')]}},
          open(os.path.join(OUT, 'people.json'), 'w'), separators=(',', ':'))
print(f'people atlas: {len(names)} layers, {sheet.width}x{sheet.height}')
