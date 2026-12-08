#!/usr/bin/env python3
"""Builds the combined open-plan office (desks + meeting table + kitchen + lounge) from the Coppercrumb pack.

Usage: python3 -I tools/build_main.py <path to extracted pack (folder with sprites/, shadows/, maps/)> [preview.png]
Writes public/assets/ground/main_office.png and adds 'main_office' to public/assets/scenes.json
(furniture, hangout spots and the entrance door).
"""
import glob, json, os, shutil, sys
from PIL import Image

PACK = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'assets')
W, H, WALL = 304, 320, 48

def sp(name): return Image.open(os.path.join(PACK, 'sprites', name + '.png')).convert('RGBA')

# collision boxes from the pack's Tiled tilesets
BOX = {}
for m in glob.glob(os.path.join(PACK, 'maps', '*.tmj')):
    for ts in json.load(open(m))['tilesets']:
        for t in ts.get('tiles', []):
            o = (t.get('objectgroup') or {}).get('objects') or []
            if o and 'image' in t: BOX.setdefault(os.path.basename(t['image'])[:-4], [o[0]['x'], o[0]['y'], o[0]['width'], o[0]['height']])

ITEMS = []      # (name, x, y, sort or None, extra)
def add(n, x, y, sort=None, **kw): ITEMS.append((n, x, y, sort, kw))

# ---- back wall: windows, the entrance, the kitchen
add('window_city', 20, 6, 38); add('window_blinds', 74, 6, 38)
add('door_office', 128, 2, 50, door=True)
add('poster_coffee', 168, 0, 32)
add('counter_break', 166, 30, 62); add('counter_break_sink', 214, 30, 62)
add('coffee_machine', 176, 13, 62.1, anim='coffee_machine_brew'); add('cups_stack', 192, 28, 62.2); add('kettle', 228, 27, 62.1)
add('water_cooler', 262, 16, 64, anim='water_cooler_bubbles')

# ---- desks: 3 columns x 2 rows, chairs face the monitors (people sit with their backs to you)
DESK = [('desk_sage', 'monitor', 'monitor_typing', 'chair_office_back'), ('desk_walnut', 'monitor_chart', 'chart_update', 'chair_mesh_back'),
        ('desk_industrial', 'laptop_open', 'laptop_inbox', 'chair_wood_back'), ('desk_walnut', 'monitor_mail', None, 'chair_office_back'),
        ('desk_sage', 'monitor', 'monitor_typing', 'chair_mesh_back'), ('desk_industrial', 'monitor_chart', 'chart_update', 'chair_office_back')]
DECO = ['mug_desk', 'plant_desk', 'pen_cup', 'sticky_notes', 'headset', 'mug_desk']
for i, (desk, mon, anim, chair) in enumerate(DESK):
    x, y = 24 + (i % 3) * 54, 76 + (i // 3) * 64
    s = y + 32
    add(desk, x, y, s); add(mon, x + 4, y - 5, s + .1, anim=anim); add('keyboard', x + 12, y + 4, s + .2)
    add(DECO[i], x + 31, y + 3, s + .3)
    add(chair, x + 12, y + 12, s + 12, seat='desk')
add('plant_ficus', 4, 186, None); add('printer_small', 132, 212, None) if os.path.exists(os.path.join(PACK, 'sprites', 'printer_small.png')) else None

# ---- meeting table (bottom left)
mx, my = 40, 244
for i, cx in enumerate([16, 40, 64]): add('chair_office_front', mx + cx, my - 18, my + 14, seat='meeting')
add('chair_office_right', mx - 11, my + 8, my + 40, seat='meeting'); add('chair_office_left', mx + 91, my + 8, my + 40, seat='meeting')
add('table_meeting', mx, my, my + 48)
add('laptop_back', mx + 10, my + 10, my + 48.1); add('phone_conference', mx + 41, my + 5, my + 48.07); add('desk_papers', mx + 56, my + 9, my + 48.3)
add('mug_desk', mx + 5, my + 12, my + 48.4); add('laptop_open', mx + 22, my + 24, my + 48.6, anim='laptop_inbox'); add('paper_stack', mx + 58, my + 22, my + 48.7)
for cx in [16, 40, 64]: add('chair_office_back', mx + cx, my + 29, my + 61, seat='meeting')

# ---- lounge (right)
add('sofa_lounge', 192, 88, None); add('table_coffee', 208, 116, None); add('mug_desk', 208, 119, 148.1); add('laptop_closed', 222, 120, 148.2)
add('sofa_lounge_back', 192, 150, None)
add('lamp_floor', 176, 82, None)
add('beanbag', 266, 104, None); add('beanbag', 266, 146, None)
add('plant_monstera', 268, 56, None)
# cafe table
tx, ty = 244, 206
add('chair_visitor_front', tx + 8, ty - 16, ty + 16, group='cafe'); add('chair_visitor_right', tx - 16, ty - 2, ty + 30, group='cafe')
add('chair_visitor_left', tx + 32, ty - 4, ty + 28, group='cafe'); add('table_break_round', tx, ty, ty + 32); add('fruit_tray', tx + 8, ty, ty + 32.1)
add('chair_visitor_back', tx + 8, ty + 15, ty + 47, group='cafe')
# ping pong
px_, py_ = 172, 252
add('ping_pong', px_, py_, None)
add('plant_snake', 286, 262, None)
ITEMS = [i for i in ITEMS if i]

ANIM = {n: kw['anim'] for n, _, _, _, kw in ITEMS if kw.get('anim')}
NO_SHADOW = {'window_city', 'window_blinds', 'poster_coffee', 'plant_hanging', 'door_office', 'monitor', 'monitor_chart', 'monitor_mail', 'laptop_open',
             'laptop_back', 'keyboard', 'mug_desk', 'plant_desk', 'pen_cup', 'sticky_notes', 'headset', 'coffee_machine', 'cups_stack', 'kettle',
             'phone_conference', 'desk_papers', 'paper_stack', 'laptop_closed', 'fruit_tray'}


# ---- ground: sage walls; oak floor, carpet under the desks, tiles in the kitchen + lounge
g = Image.new('RGBA', (W, H))
tiles = {0: sp('wall_cap_sage'), 1: sp('wall_paint_sage'), 2: sp('wall_base_sage')}
oak, carpet, tile = sp('floor_wood_oak_a'), sp('floor_carpet_taupe_a'), sp('floor_tile_break_a')
for ty in range(H // 16):
    for tx in range(W // 16):
        x, y = tx * 16, ty * 16
        t = tiles.get(ty) or (tile if x >= 176 else carpet if y < 208 and x >= 16 else oak)
        g.alpha_composite(t, (x, y))
for n, x, y, *_ in ITEMS:
    if n in NO_SHADOW: continue
    p = os.path.join(PACK, 'shadows', n + '_shadow.png')
    if not os.path.exists(p): continue
    s, im = Image.open(p).convert('RGBA'), sp(n)
    sx, sy = x + (im.width - s.width) // 2, y + im.height - 4
    if sx >= 0 and sy + s.height <= H: g.alpha_composite(s, (sx, sy))
for ty in range(H // 16 - 1):
    g.alpha_composite(sp('edge_auto_07'), (0, ty * 16)); g.alpha_composite(sp('edge_auto_13'), (W - 16, ty * 16))
for tx in range(1, W // 16 - 1): g.alpha_composite(sp('edge_auto_11'), (tx * 16, H - 16))
g.alpha_composite(sp('edge_auto_03'), (0, H - 16)); g.alpha_composite(sp('edge_auto_09'), (W - 16, H - 16))
os.makedirs(os.path.join(OUT, 'ground'), exist_ok=True)
g.save(os.path.join(OUT, 'ground', 'main_office.png'))

# ---- scene: furniture + where people hang out
out = []
for n, x, y, sort, kw in ITEMS:
    im = sp(n)
    box = None if n in NO_SHADOW else BOX.get(n)
    it = {'name': n, 'x': x, 'y': y, 'sort': sort if sort is not None else y + im.height, 'anim': kw.get('anim'), 'box': box}
    for k in ('seat', 'group', 'door'):
        if k in kw: it[k] = kw[k]
    out.append(it)
    for src, dst in [(os.path.join(PACK, 'sprites', n + '.png'), os.path.join(OUT, 'sprites', n + '.png'))] + \
                    ([(os.path.join(PACK, 'animations', kw['anim'] + '.png'), os.path.join(OUT, 'anims', kw['anim'] + '.png'))] if kw.get('anim') else []):
        if not os.path.exists(dst): shutil.copy(src, dst)
SPOTS = [
    {'x': 184, 'y': 68, 'dir': 'up', 'anim': 'idle', 'kind': 'coffee'},
    {'x': 252, 'y': 72, 'dir': 'right', 'anim': 'idle', 'group': 'cooler'}, {'x': 278, 'y': 72, 'dir': 'left', 'anim': 'idle', 'group': 'cooler'},
    {'x': 168, 'y': 290, 'dir': 'right', 'anim': 'idle', 'group': 'pong'}, {'x': 242, 'y': 290, 'dir': 'left', 'anim': 'idle', 'group': 'pong'},
    {'x': 212, 'y': 113, 'dir': 'down', 'anim': 'sit', 'seat': True, 'sort': 120.5, 'group': 'sofa1'}, {'x': 232, 'y': 113, 'dir': 'down', 'anim': 'sit', 'seat': True, 'sort': 120.5, 'group': 'sofa1'},
    {'x': 212, 'y': 175, 'dir': 'up', 'anim': 'sit', 'seat': True, 'sort': 181.5, 'group': 'sofa2'}, {'x': 232, 'y': 175, 'dir': 'up', 'anim': 'sit', 'seat': True, 'sort': 181.5, 'group': 'sofa2'},
    {'x': 282, 'y': 129, 'dir': 'down', 'anim': 'sleep', 'seat': True, 'sort': 136.5, 'sleep': True}, {'x': 282, 'y': 171, 'dir': 'down', 'anim': 'sleep', 'seat': True, 'sort': 178.5, 'sleep': True},
]
scenes = json.load(open(os.path.join(OUT, 'scenes.json')))
scenes['main_office'] = {'w': W, 'h': H, 'wall_h': WALL, 'items': out, 'spots': SPOTS, 'door': {'x': 144, 'y': 62}}
json.dump(scenes, open(os.path.join(OUT, 'scenes.json'), 'w'))

if len(sys.argv) > 2:                    # a quick look at the room, furniture drawn in sort order
    pv = g.copy()
    for it in sorted(out, key=lambda i: i['sort']): pv.alpha_composite(sp(it['name']), (max(0, it['x']), max(0, it['y'])))
    for s in SPOTS: pv.putpixel((s['x'], s['y']), (255, 0, 0, 255))
    pv.resize((W * 3, H * 3), Image.NEAREST).save(sys.argv[2])
print('built main_office', W, 'x', H, 'with', len(out), 'items')
