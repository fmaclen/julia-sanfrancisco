"""Sport club: the waitress at the host stand of the clubhouse restaurant, seen by the visitor who has just come in.

The room is laid out the way a clubhouse restaurant works. The host stand stands just inside the entrance, facing
the door; she stands behind it, menus held to her chest, her other hand on the reservation book, and looks at the
visitor as if they are keeping her from her tables. Behind her the dining room, set for lunch, runs away to the left
under tall windows hung with sheers; on the wall behind her the club's rackets, team photographs and trophies; to
her right the bar with its bottles and stools. Near the entrance, in the foreground at the left, a coat stand with a
racket bag hanging from it stands against a panelled pillar.

The camera is the visitor, standing in the doorway at eye height, turned 30 degrees to the left: the host stand's
front and right side both show, and the back wall runs away to the left. Her visible middle sits on the jig's middle
line (horizon moved with frame.Cam's cy).

Low, warm late-afternoon sun comes in from the upper left through a window in the entrance wall behind the visitor,
out of frame, and falls across her front, the stand's top and the open book; the dining room windows only glow through
their sheers. The two lamps over the bar are on; there is no lamp at the host stand.

EMPTY=1 in the environment renders the room without her.

Rendered per theme by ../../kit/storyboard.py: the theme's acting beat in scene.json picks the gaze.
"""
import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import asset, blob, box, cyl, mannequin, rod  # noqa: E402
from frame import Cam  # noqa: E402

if os.environ['THEME'] == 'latin-america':           # the tennis pro on the clay court: a different place, its own layout
    __import__('runpy').run_path(str(Path(__file__).with_name('court.py')))
    sys.exit()
if os.environ['THEME'] == 'africa':                  # the bartender behind the club's bar: its own set
    __import__('runpy').run_path(str(Path(__file__).with_name('bar.py')))
    sys.exit()

CAM = Cam(yaw=-30, cy=300)
k.start(11)

WX, WZ = CAM.ahead(4.2)                       # the waitress, close enough to fill the phone view
ZB = WZ + 2.8                                 # the back wall
BX = WX + (ZB - WZ) * math.tan(CAM.yaw)       # the point on it straight behind her, as seen
XL, XR = BX - 9.0, WX + 2.6                   # side walls
TOP = 3.2
FLOOR, BOARD, WALL, TRIM = 'b5835a', '85603e', 'efe6d2', '7a5236'
WOOD, DARK, GLASS = '7a4a2a', '4a2c18', 'f6f0e2'
GLOW = []                                     # (object, colour, strength): lit from within at render time
EMPTY = bool(os.environ.get('EMPTY'))


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1):
    """A lamp's light at world point `at`, casting no shadow; areas aim at a point."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, False
    if kind == 'AREA':
        data.size = size
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def chair(x, z, turn):
    """A plain wooden dining chair facing `turn` degrees (0 faces the camera, -z)."""
    t = math.radians(turn)

    def at(u, v):                                                          # chair-local (u right, v back) to world
        return x + u * math.cos(t) + v * math.sin(t), z - u * math.sin(t) + v * math.cos(t)
    for u, v in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)):
        px, pz = at(u, v)
        rod((px, 0, pz), (px, 0.45, pz), 0.018, DARK)
    for u in (-0.19, 0.19):
        px, pz = at(u, 0.19)
        rod((px, 0.45, pz), (px, 0.9, pz), 0.02, DARK)
    box(x - 0.22, x + 0.22, 0.43, 0.48, z - 0.22, z + 0.22, WOOD, turn=turn)
    bx, bz = at(0, 0.2)
    for y in (0.62, 0.8):
        box(bx - 0.2, bx + 0.2, y, y + 0.07, bz - 0.015, bz + 0.015, WOOD, turn=turn)


def lunch_table(x, z, seats):
    """A small round table set for lunch, its chairs drawn up at the given headings (degrees, 0 faces the camera)."""
    cyl(x, z, 0.25, 0, 0.02, DARK)
    rod((x, 0.02, z), (x, 0.72, z), 0.03, DARK)
    cyl(x, z, 0.42, 0.72, 0.75, 'f4efe4')                                  # white cloth
    for a in (40, 220):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        cyl(x + 0.24 * c, z + 0.24 * s, 0.09, 0.75, 0.76, 'fbf8f2')         # plates
        cyl(x + 0.12 * c - 0.1 * s, z + 0.12 * s + 0.1 * c, 0.028, 0.75, 0.87, 'dfe8ea')   # glasses
    cyl(x, z, 0.03, 0.75, 0.9, '5a7a4a', r2=0.02)                           # a small vase
    for h in seats:
        t = math.radians(h)
        chair(x + 0.55 * math.sin(t), z + 0.55 * math.cos(t), h)            # drawn up, facing the table


# the room: plank floor, ceiling, back wall and the left wall; the door wall is behind us, the right wall out of view
box(XL, XR, -0.05, 0, -1.0, ZB, FLOOR)
for i in range(int((XR - XL) / 0.16) + 1):
    x = XL + i * 0.16
    box(x - 0.004, x + 0.004, 0, 0.002, -1.0, ZB, BOARD)
box(XL, XR, TOP, TOP + 0.2, -1.0, ZB, WALL)
back = box(XL, XR, 0, TOP, ZB, ZB + 0.12, WALL)                       # thin, so the low sun gets through its windows
box(XL - 0.12, XL, 0, TOP, -1.0, ZB, WALL)
box(XR, XR + 0.12, 0, TOP, -1.0, ZB, WALL)
box(XL, XR, 0, 1.0, ZB - 0.03, ZB, 'a0714a')                           # wood panelling to dado height
box(XL, XR, 1.0, 1.05, ZB - 0.05, ZB, TRIM)                            # dado rail
box(XL, XR, TOP - 0.15, TOP, ZB - 0.08, ZB, TRIM)                      # cornice

# tall windows down the dining room, hung with sheers: their light comes in, nothing outside shows
for w0 in (BX - 5.8, BX - 3.7):
    w1 = w0 + 1.3
    cut(back, box(w0, w1, 0.9, 2.75, ZB - 0.3, ZB + 0.4, '000000'))
    for a, b in ((w0, w0 + 0.06), (w1 - 0.06, w1), ((w0 + w1) / 2 - 0.025, (w0 + w1) / 2 + 0.025)):
        box(a, b, 0.9, 2.75, ZB + 0.04, ZB + 0.1, 'f4f1ea')
    for y in (0.9, 1.85, 2.69):
        box(w0, w1, y, y + 0.06, ZB + 0.04, ZB + 0.1, 'f4f1ea')
    s = (ZB + 2.5) / ZB
    GLOW.append((box(w0 * s - 0.4, w1 * s + 0.4, 0, 4.0, ZB + 2.5, ZB + 2.55, GLASS), GLASS, 0.8))

# the entrance wall behind the visitor, out of frame: the low sun comes in through its window, behind and to the left
# of the visitor, passes right of the pillar and the coat stand, and falls across her, the host stand and the book
front = box(XL - 0.12, XR + 0.12, 0, TOP + 0.2, -1.12, -1.0, WALL)
cut(front, box(-2.95, -1.65, 1.9, 3.05, -1.4, -0.7, '000000'))       # a high window: its band misses the floor

# the club on the wall behind her: crossed rackets, two team photographs, a pennant, a shelf of trophies
for sd in (-1, 1):
    rx = BX - 0.75
    rod((rx + sd * 0.28, 1.35, ZB - 0.05), (rx - sd * 0.02, 1.75, ZB - 0.05), 0.016, '3a2a1a')      # handle
    blob(rx - sd * 0.12, 1.9, ZB - 0.05, 0.13, 0.17, 0.015, 'f4efe4' if sd < 0 else 'c8382c')      # racket head
for px, py, col in ((BX + 0.55, 1.55, '3e6b3a'), (BX + 1.25, 1.75, '3a5a7a')):
    box(px - 0.3, px + 0.3, py - 0.22, py + 0.22, ZB - 0.04, ZB, '2a1e14')                  # frame
    box(px - 0.26, px + 0.26, py - 0.18, py + 0.18, ZB - 0.045, ZB - 0.04, col)             # the team on the grass
    for i in range(5):
        box(px - 0.2 + i * 0.09, px - 0.16 + i * 0.09, py - 0.1, py + 0.03, ZB - 0.05, ZB - 0.045, 'f4efe4')
bm = bmesh.new()
for v in ((0, 0, 0), (0, 0, 0.26), (0.5, 0, 0.13)):
    bm.verts.new(v)
bm.faces.new(bm.verts)
bmesh.ops.translate(bm, vec=(BX + 0.5, ZB - 0.05, 2.25), verts=bm.verts)
k.obj(bm, '2e4a8a')                                                                          # pennant
box(BX - 1.25, BX - 0.25, 2.33, 2.36, ZB - 0.22, ZB, DARK)                                    # trophy shelf, over the rackets
for i, (h, col) in enumerate(((0.3, 'c9a227'), (0.22, 'b8b8b8'), (0.34, 'c9a227'), (0.18, 'a86a3a'))):
    tx = BX - 1.1 + i * 0.25
    cyl(tx, ZB - 0.12, 0.05, 2.36, 2.4, DARK)
    rod((tx, 2.4, ZB - 0.12), (tx, 2.36 + h * 0.6, ZB - 0.12), 0.012, col)
    cyl(tx, ZB - 0.12, 0.035, 2.36 + h * 0.6, 2.36 + h, col, r2=0.075)                    # the cup, flaring up
    for sd in (-1, 1):
        blob(tx + sd * 0.085, 2.36 + h * 0.85, ZB - 0.12, 0.02, 0.035, 0.01, col)                  # its handles

# the bar to her right: counter with stools, bottle shelves and two small lamps over it
bx0, bx1, bz0, bz1 = BX + 1.9, XR - 0.3, ZB - 1.3, ZB - 0.75
box(bx0, bx1, 0, 1.05, bz0, bz1, WOOD)
box(bx0 - 0.04, bx1 + 0.04, 1.05, 1.1, bz0 - 0.08, bz1, DARK)                              # bar top
box(bx0, bx1, 0.15, 0.19, bz0 - 0.1, bz0, 'b8923a')                                         # brass foot rail
for i, sx in enumerate((bx0 + 0.35, bx0 + 1.0, bx0 + 1.7)):
    if sx < bx1 - 0.2:
        rod((sx, 0, bz0 - 0.4), (sx, 0.72, bz0 - 0.4), 0.025, '2a2a2a')
        cyl(sx, bz0 - 0.4, 0.2, 0.0, 0.02, '2a2a2a')
        cyl(sx, bz0 - 0.4, 0.18, 0.72, 0.8, '7a2e2a')
for y in (1.35, 1.75):
    box(bx0, bx1, y, y + 0.03, ZB - 0.25, ZB, DARK)
    x = bx0 + 0.08
    rng = __import__('random').Random(int(y * 10))
    while x < bx1 - 0.1:
        h = rng.uniform(0.2, 0.32)
        cyl(x, ZB - 0.14, 0.035, y + 0.03, y + 0.03 + h * 0.7, rng.choice(['2e5a2a', '6b2a1a', 'c9a227', 'd8d0b8', '3a2a1a']))
        cyl(x, ZB - 0.14, 0.013, y + 0.03 + h * 0.7, y + 0.03 + h, '2a2a2a')
        x += rng.uniform(0.09, 0.16)
for lx in (bx0 + 0.5, bx0 + 1.5):
    if lx < bx1:
        rod((lx, TOP, bz0 + 0.25), (lx, 2.25, bz0 + 0.25), 0.006, '2a2a2a')
        cyl(lx, bz0 + 0.25, 0.1, 2.1, 2.25, '2e4a3a', r2=0.03)
        GLOW.append((cyl(lx, bz0 + 0.25, 0.09, 2.09, 2.1, 'fff0c8'), 'ffe8b0', 5))
        light('POINT', (lx, 2.0, bz0 + 0.25), 25)

# the dining room, set for lunch, running away to the left under the windows
lunch_table(WX - 1.4, WZ + 0.9, (180, 60))
lunch_table(BX - 1.6, ZB - 1.5, (180, 0))
lunch_table(BX - 3.2, ZB - 1.0, (180, 90))
lunch_table(BX - 3.6, WZ + 0.4, (180, 0, 270))
lunch_table(BX - 5.4, ZB - 1.2, (180, 0))

# a panelled pillar near the entrance, and against it the coat stand, a jacket and the racket bag hanging from it
PX, PZ = -3.05, 1.76
box(PX - 0.15, PX + 0.15, 0, TOP, PZ - 0.15, PZ + 0.15, WALL)
box(PX - 0.165, PX + 0.165, 0, 1.0, PZ - 0.165, PZ + 0.165, 'a0714a')
box(PX - 0.18, PX + 0.18, 1.0, 1.05, PZ - 0.18, PZ + 0.18, TRIM)
cx, cz = PX + 0.3, PZ
for a in (0, 120, 240):
    rod((cx, 0.02, cz), (cx + 0.22 * math.cos(math.radians(a)), 0.0, cz + 0.22 * math.sin(math.radians(a))), 0.015, DARK)
rod((cx, 0, cz), (cx, 1.8, cz), 0.02, DARK)
blob(cx, 1.84, cz, 0.04, 0.03, 0.04, DARK)
blob(cx - 0.02, 1.45, cz - 0.12, 0.13, 0.3, 0.08, '3a4a5a')                                        # a jacket
rod((cx + 0.02, 1.7, cz), (cx + 0.14, 1.35, cz - 0.02), 0.01, '2a2a2a')                     # the bag's strap
cyl(cx + 0.16, cz - 0.05, 0.11, 0.95, 1.35, '1f2f4f')                                        # the racket bag, hanging

# the host stand facing the door: a panelled wooden lectern, the reservation book and a pen
SZ, SW, SD, SH = WZ - 0.5, 0.64, 0.42, 1.04
SX = SZ * math.tan(CAM.yaw) + 0.05                                                   # on the visitor's line of sight to her
box(SX - SW / 2, SX + SW / 2, 0.04, SH - 0.04, SZ - SD / 2, SZ + SD / 2, WOOD)
box(SX - SW / 2 - 0.03, SX + SW / 2 + 0.03, 0, 0.06, SZ - SD / 2 - 0.03, SZ + SD / 2 + 0.03, DARK)
box(SX - SW / 2 - 0.03, SX + SW / 2 + 0.03, SH - 0.04, SH, SZ - SD / 2 - 0.03, SZ + SD / 2 + 0.03, DARK)
for y0, y1 in ((0.12, 0.5), (0.58, SH - 0.1)):
    for a, b, c, d in ((SX - SW / 2 + 0.06, SX + SW / 2 - 0.06, y0, y0 + 0.02), (SX - SW / 2 + 0.06, SX + SW / 2 - 0.06, y1 - 0.02, y1),
                       (SX - SW / 2 + 0.06, SX - SW / 2 + 0.08, y0, y1), (SX + SW / 2 - 0.08, SX + SW / 2 - 0.06, y0, y1)):
        box(a, b, c, d, SZ - SD / 2 - 0.012, SZ - SD / 2, '9a6a42')                           # moulded front panels
box(SX - 0.24, SX + 0.12, SH, SH + 0.035, SZ - 0.13, SZ + 0.13, '7a2e2a')                   # the open book's covers
box(SX - 0.22, SX + 0.1, SH + 0.035, SH + 0.045, SZ - 0.11, SZ + 0.11, 'f4efe4')            # its pages
rod((SX - 0.02, SH + 0.05, SZ - 0.05), (SX + 0.08, SH + 0.05, SZ + 0.02), 0.006, '2a2a2a')  # pen

# the waitress behind it: menus held to her chest, her other hand on the book
THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert beat['pose'] == 'tea', beat
d = math.hypot(WX, WZ)
look = {'aside': (1, 0, 0), 'camera': (-WX / d, 0, -WZ / d)}[beat['look']]
if not EMPTY:
    before = set(k.scene.objects)
    mannequin(WX, WZ, look, table_z=SZ + SD / 2, pose='tea', table_y=SH)
    for o in set(k.scene.objects) - before:
        if tuple(round(c, 4) for c in o.color) == tuple(round(c, 4) for c in k.rgb('d8e4e8')):
            bpy.data.objects.remove(o)                                                       # no glass: she holds menus
    box(WX - 0.24, WX + 0.02, 1.02, 1.42, WZ - 0.3, WZ - 0.27, '2e4a3a')                    # the menus


def glow(scene, *_):
    """Just before the shaded pass: shades and the window sheers lit from within, the sun warm and low."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.08, 0.26, -0.96))
