"""Palace, council chamber: the privy councillor gathering his papers at the head of the table after a meeting.

The meeting has just broken up. A long polished table runs down the middle of a panelled state room, six armchairs a
side pushed back at angles where the councillors got up, water glasses, notepads and loose papers left at their
places, a water carafe down the middle. At the far end, the head of the table, the privy councillor, a man in his
sixties in a dark suit, stands behind the table, his own tall chair pushed back behind him: both hands hold a stack of
papers upright by its sides, squaring it on the table before it goes into the open leather folder at his left hand.
He has looked up at the door: straight at the visitor, cagey.

The room is the same in every city of the theme. Tall windows down the left wall between heavy red curtains, a fabric
pelmet over each; the right wall answers them with a portrait in each bay, a sideboard under the far one with the
water tray; the far wall carries a big moulded centre panel, a pair of sconces and a pair of portraits. Walnut
wainscot all round, oak panelling with gilt mouldings above it, a parquet floor under a carpet, two chandeliers over the
table. The portraits are dark canvases: nothing to recognise. A table lamp on a side table in the far left corner, a
plant in the far right one.

The camera is the visitor at the near end of the table, just inside the door, eye 1.3 m above the floor, looking
straight down the table (frontal, yaw 0): one-point perspective, the table's edges and the rows of chairs run to a
vanishing point at his chest. The table's near end runs out under the subtitle band; the far chandelier hangs in the top of
the frame, above his head. His visible middle sits on the jig's middle line (horizon moved with frame.Cam's cy).

Low afternoon sun from the upper left comes through the windows and lays a bright shaft across the table from each;
the last one falls across the head of the table and on him. The far end beyond him is out of the sun and darker; the
chandeliers, sconces and the corner lamp are on. A soft fill from the door side keeps his face readable.

Run for the mediterranean theme by layout.py: this is its own set. EMPTY=1 in the environment renders the room
without him.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import asset, blob, box, cyl, rod  # noqa: E402
from frame import PHONE, SE, Cam  # noqa: E402

CAM = Cam(pos=(0, 1.3, 0), yaw=0, f=1150, cy=378)
k.start(11)

XW, ZN, ZF, TOP = 3.2, -1.0, 7.0, 4.2         # side walls at x -XW and XW, the door wall behind us, the far wall
DADO = 0.85                                   # the wainscot's height, and the window sills
T0, T1, TW, TT = 0.5, 5.3, 0.7, 0.76          # the table: from z T0 to T1, x -TW to TW, its top at TT
WX, WZ = 0.0, 5.6                             # the councillor, standing at the head of the table
WINS = (0.5, 3.0, 5.5)                        # the windows' centres along the left wall; portrait bays opposite
SILL, HEAD, WHALF = DADO, 3.4, 0.6
CREAM, PANEL, WALNUT, DARKW, GILT = 'e6dcc4', '8e6644', '5a3622', '3a2216', 'b8923a'
TABLE, CURTAIN, LEATHER, BRASS = '7a3822', '7a2530', '7a2e2a', 'c9a227'
PAPER, GLASS = 'f4f1ea', 'e2ecee'
GLOW = []                                     # (object, colour, strength): lit from within at render time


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


def tumbler(x, z, y0, water=None, upside_down=False):
    """A plain water tumbler, 7 cm across and 10 cm tall, open at the top: inside the rim shows the water left in it,
    or the empty glass; upside down, it is a clean one waiting on the tray."""
    if upside_down:
        return cyl(x, z, 0.035, y0, y0 + 0.1, GLASS, r2=0.03)
    cyl(x, z, 0.03, y0, y0 + 0.1, GLASS, r2=0.035)
    cyl(x, z, 0.031, y0 + 0.1, y0 + 0.101, 'a9c4cc' if water else 'c4d0d2')   # what shows inside the rim


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def on_wall(wall, a0, a1, y0, y1, d, col):
    """A box standing `d` proud of a wall: 'far', 'left' or 'right'; a0-a1 runs along it (x on the far wall, z on a
    side wall)."""
    if wall == 'far':
        return box(a0, a1, y0, y1, ZF - d, ZF, col)
    if wall == 'left':
        return box(-XW, -XW + d, y0, y1, a0, a1, col)
    return box(XW - d, XW, y0, y1, a0, a1, col)


def moulding(wall, a0, a1, y0, y1, col=GILT, w=0.035, d=0.045):
    """A moulded panel on a wall: a thin frame standing proud of it."""
    for p0, p1, q0, q1 in ((a0, a1, y0, y0 + w), (a0, a1, y1 - w, y1), (a0, a0 + w, y0, y1), (a1 - w, a1, y0, y1)):
        on_wall(wall, p0, p1, q0, q1, d, col)


def wainscot(wall, a0, a1, panels):
    """Walnut wainscot along a wall from a0 to a1: skirting, cap rail, and raised panels between those edges."""
    on_wall(wall, a0, a1, 0, DADO, 0.03, WALNUT)
    on_wall(wall, a0, a1, 0, 0.14, 0.05, DARKW)
    on_wall(wall, a0, a1, DADO - 0.04, DADO + 0.03, 0.07, DARKW)
    for p0, p1 in zip(panels, panels[1:]):
        moulding(wall, p0 + 0.08, p1 - 0.08, 0.24, DADO - 0.12, col=DARKW, w=0.03, d=0.05)


def portrait(wall, a, y, w, h, canvas):
    """A portrait in a deep gilt frame, centred on `a` along the wall at height y: a dark canvas, nothing on it."""
    on_wall(wall, a - w / 2, a + w / 2, y - h / 2, y + h / 2, 0.06, GILT)
    on_wall(wall, a - w / 2 + 0.09, a + w / 2 - 0.09, y - h / 2 + 0.09, y + h / 2 - 0.09, 0.065, canvas)


# ---------------------------------------------------------------------------------------------------------------------
# the room: parquet floor under a carpet, ceiling, four walls; the door wall is behind us
box(-XW, XW, -0.05, 0, ZN, ZF, 'a0723f')
for i in range(int(2 * XW / 0.16)):
    x = -XW + i * 0.16
    box(x - 0.004, x + 0.004, 0, 0.002, ZN, ZF, '6e4a2a')                  # parquet strips run away from us
box(-2.35, 2.35, 0, 0.01, -0.3, 6.5, 'a8823a')                            # the carpet's border
box(-2.2, 2.2, 0, 0.014, -0.15, 6.35, '2f4650')
box(-XW, XW, TOP, TOP + 0.2, ZN, ZF, CREAM)
box(-XW, XW, 0, TOP, ZF, ZF + 0.15, PANEL)
box(XW, XW + 0.15, 0, TOP, ZN, ZF, PANEL)
box(-XW, XW, 0, TOP, ZN - 0.15, ZN, PANEL)
left = box(-XW - 0.3, -XW, 0, TOP, ZN, ZF, PANEL)                        # deep, so the windows have reveals
for wall, a0, a1 in (('far', -XW, XW), ('left', ZN, ZF), ('right', ZN, ZF)):
    on_wall(wall, a0, a1, TOP - 0.3, TOP, 0.14, 'd8ccb0')                  # cornice
    on_wall(wall, a0, a1, TOP - 0.36, TOP - 0.3, 0.06, GILT)

# the tall windows down the left wall: white glazing bars in the reveal, daylight beyond, heavy curtains either side
# under a fabric pelmet
sky = box(-XW - 4.0, -XW - 3.9, -3, 12, ZN, 30, 'fff2dc')                  # daylight beyond the windows
sky.visible_shadow = False                                                 # lets the sun through
GLOW.append((sky, 'fff2dc', 1.4))
cut(left, *[box(-XW - 0.4, -XW + 0.05, SILL, HEAD, zc - WHALF, zc + WHALF, '000000') for zc in WINS])
for zc in WINS:
    z0, z1 = zc - WHALF, zc + WHALF
    for a, b in ((z0, z0 + 0.07), (z1 - 0.07, z1), (zc - 0.03, zc + 0.03)):
        box(-XW - 0.2, -XW - 0.14, SILL, HEAD, a, b, 'efe9dc')
    for y in (SILL, 1.45, 2.05, 2.65, HEAD - 0.07):
        box(-XW - 0.2, -XW - 0.14, y, y + 0.05, z0, z1, 'efe9dc')
    box(-XW - 0.3, -XW + 0.06, SILL - 0.05, SILL, z0 - 0.08, z1 + 0.08, 'efe9dc')   # sill
    for c0, c1 in ((z0 - 0.5, z0 + 0.04), (z1 - 0.04, z1 + 0.5)):
        n = 3
        r = (c1 - c0) / n / 2
        for i in range(n):                                                 # a curtain: soft vertical folds
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=1, radius2=1, depth=HEAD + 0.35)
            bmesh.ops.scale(bm, vec=(0.09, r * 1.05, 1), verts=bm.verts)
            bmesh.ops.translate(bm, vec=(-XW + 0.12, c0 + r * (2 * i + 1), (HEAD + 0.35) / 2), verts=bm.verts)
            k.obj(bm, CURTAIN)
    box(-XW, -XW + 0.24, HEAD + 0.05, HEAD + 0.5, z0 - 0.55, z1 + 0.55, CURTAIN)   # pelmet
    box(-XW, -XW + 0.26, HEAD + 0.03, HEAD + 0.07, z0 - 0.55, z1 + 0.55, GILT)
wainscot('left', ZN, ZF, [ZN, ZF])

# the far wall: wainscot, five equal moulded panels above it, a portrait in each outer one, sconces between
PW = 2 * XW / 5
wainscot('far', -XW, XW, [-XW + i * PW / 2 for i in range(11)])
for i in range(5):
    moulding('far', -XW + i * PW + 0.12, -XW + (i + 1) * PW - 0.12, 1.15, 3.45)
portrait('far', -2 * PW, 2.2, 0.72, 0.95, '4a4034')
portrait('far', 2 * PW, 2.2, 0.72, 0.95, '3e4038')


def sconce(x, y):
    """A two-candle sconce on the far wall, on a gilt backplate, its bulbs lit."""
    on_wall('far', x - 0.05, x + 0.05, y - 0.15, y + 0.15, 0.03, GILT)
    for sd in (-1, 1):
        px, pz = x + sd * 0.14, ZF - 0.16
        rod((x, y - 0.05, ZF - 0.03), (px, y, pz), 0.012, BRASS)
        cyl(px, pz, 0.028, y, y + 0.02, BRASS)
        cyl(px, pz, 0.012, y + 0.02, y + 0.1, 'f4f1ea')
        GLOW.append((blob(px, y + 0.14, pz, 0.028, 0.045, 0.028, 'ffe8b0'), 'ffe8b0', 3))
    light('POINT', (x, y + 0.15, ZF - 0.25), 4, size=0.1)


sconce(-1.5 * PW, 2.1)
sconce(1.5 * PW, 2.1)

# the right wall answers the windows: a portrait in each bay, a sideboard with the water tray under the far one
wainscot('right', ZN, ZF, [ZN] + [c + d for c in WINS for d in (-0.75, 0.75)] + [ZF])
for zc, (w, h, canvas) in zip(WINS, ((0.9, 1.15, '453a30'), (0.8, 1.05, '3a3e36'), (0.95, 1.2, '4a3a2e'))):
    moulding('right', zc - 0.75, zc + 0.75, 1.15, 3.45)
    portrait('right', zc, 2.25, w, h, canvas)
sb0, sb1 = WINS[2] - 0.65, WINS[2] + 0.65
box(XW - 0.5, XW, 0.1, 0.86, sb0, sb1, WALNUT)
box(XW - 0.53, XW, 0.86, 0.9, sb0 - 0.03, sb1 + 0.03, DARKW)
box(XW - 0.46, XW - 0.04, 0, 0.1, sb0 + 0.04, sb1 - 0.04, DARKW)
for z0, z1 in ((sb0 + 0.05, sb0 + 0.63), (sb1 - 0.63, sb1 - 0.05)):
    box(XW - 0.505, XW - 0.49, 0.18, 0.78, z0, z1, '6e4428')              # its doors
box(XW - 0.44, XW - 0.1, 0.9, 0.91, sb0 + 0.15, sb0 + 0.65, 'c8ccd0')    # a silver tray
cyl(XW - 0.27, sb0 + 0.3, 0.048, 0.91, 1.07, GLASS, r2=0.04)              # a carafe, and glasses upside down
cyl(XW - 0.27, sb0 + 0.3, 0.02, 1.07, 1.16, GLASS, r2=0.024)
for dx, dz in ((-0.1, 0.48), (0.02, 0.55), (-0.05, 0.6)):
    tumbler(XW - 0.27 + dx, sb0 + dz, 0.91, upside_down=True)
box(XW - 0.42, XW - 0.12, 0.9, 0.96, sb1 - 0.5, sb1 - 0.15, '5a3a22', turn=6)   # spare folders
box(XW - 0.4, XW - 0.14, 0.96, 0.99, sb1 - 0.48, sb1 - 0.18, '2e3a4e', turn=-3)

# the far corners: a side table with a lamp on the left, a plant on the right
cx, cz = -XW + 0.35, ZF - 0.35
box(cx - 0.25, cx + 0.25, 0.68, 0.72, cz - 0.25, cz + 0.25, WALNUT)
for sx in (-1, 1):
    for sz in (-1, 1):
        rod((cx + sx * 0.2, 0, cz + sz * 0.2), (cx + sx * 0.2, 0.68, cz + sz * 0.2), 0.018, DARKW)
cyl(cx, cz, 0.07, 0.72, 0.74, BRASS)
cyl(cx, cz, 0.025, 0.74, 1.08, BRASS)
GLOW.append((cyl(cx, cz, 0.17, 1.02, 1.24, 'f2e4c4', r2=0.11, seg=24), 'ffe2b0', 1.3))
light('POINT', (cx, 1.1, cz), 4, size=0.1)
asset('potted_plant_02', XW - 0.4, ZF - 0.4, 1.45, ['3e6b34', 'c8c2b4'])


def chandelier(z, bottom=2.2):
    """A low, wide brass chandelier over the table: a slim stem on a chain from a ceiling rose, a small bowl, one ring
    of eight arms with candle bulbs lit, crystal drops. Only 0.34 m from its lowest point to the flames' tips."""
    y = bottom + 0.16                                                      # the candle cups
    blob(0, TOP - 0.02, z, 0.16, 0.04, 0.16, GILT)
    rod((0, TOP, z), (0, bottom + 0.45, z), 0.012, BRASS)
    cyl(0, z, 0.02, bottom + 0.14, bottom + 0.45, BRASS, r2=0.015)
    blob(0, bottom + 0.1, z, 0.1, 0.05, 0.1, BRASS)
    blob(0, bottom + 0.03, z, 0.02, 0.03, 0.02, BRASS)
    for i in range(8):
        a = 2 * math.pi * i / 8
        px, pz = 0.5 * math.cos(a), z + 0.5 * math.sin(a)
        rod((0, bottom + 0.1, z), (px * 0.6, bottom + 0.08, z + (pz - z) * 0.6), 0.011, BRASS)
        rod((px * 0.6, bottom + 0.08, z + (pz - z) * 0.6), (px, y, pz), 0.011, BRASS)
        cyl(px, pz, 0.032, y, y + 0.02, BRASS)
        cyl(px, pz, 0.012, y + 0.02, y + 0.1, 'f4f1ea')
        GLOW.append((blob(px, y + 0.14, pz, 0.02, 0.035, 0.02, 'ffe8b0'), 'ffe8b0', 4))
        blob(px * 0.8, bottom + 0.06, z + (pz - z) * 0.8, 0.012, 0.03, 0.012, 'e8f0f4')   # a crystal drop
    light('POINT', (0, bottom + 0.25, z), 25, size=0.4)


# two, each a third of the table in from its end. The far one hangs on a longer drop, its bottom 1 m over the table:
# the whole fitting shows under the phones' top bar with a head's height clear above his; the near one is out of frame
for f, bottom in ((1 / 3, 2.2), (2 / 3, 1.77)):
    chandelier(T0 + f * (T1 - T0), bottom)


# ---------------------------------------------------------------------------------------------------------------------
# the table: a polished top on an apron and eight turned legs
box(-TW, TW, TT - 0.05, TT, T0, T1, TABLE)
box(-TW + 0.06, TW - 0.06, TT - 0.15, TT - 0.05, T0 + 0.06, T1 - 0.06, '3e1e12')
for z in (T0 + 0.12, T0 + (T1 - T0) / 3, T0 + 2 * (T1 - T0) / 3, T1 - 0.12):
    for sd in (-1, 1):
        cyl(sd * (TW - 0.12), z, 0.05, 0, TT - 0.15, '3e1e12', r2=0.035)


def chair(x, z, heading, back=1.02):
    """A council armchair at (x, z), a sitter in it facing `heading` (degrees, 0 = +z, 90 = +x): a dark wooden frame,
    a red leather seat and upholstered back."""
    h = math.radians(heading)
    fx, fz, rx, rz = math.sin(h), math.cos(h), math.cos(h), -math.sin(h)

    def at(u, v, y):
        return x + u * rx + v * fx, y, z + u * rz + v * fz

    def slab(u, v, w, d, y0, y1, col):
        cx_, _, cz_ = at(u, v, 0)
        box(cx_ - w, cx_ + w, y0, y1, cz_ - d, cz_ + d, col, turn=-heading)

    slab(0, 0, 0.26, 0.25, 0.36, 0.42, DARKW)
    slab(0, 0.01, 0.245, 0.24, 0.42, 0.49, LEATHER)
    for u in (-0.23, 0.23):
        rod(at(u, 0.21, 0), at(u, 0.21, 0.42), 0.02, DARKW)
        rod(at(u, -0.22, 0), at(u, -0.22, back), 0.022, DARKW)
        slab(u * 1.1, 0.02, 0.03, 0.24, 0.64, 0.68, DARKW)                   # arm rests on their posts
        rod(at(u * 1.1, 0.2, 0.42), at(u * 1.1, 0.2, 0.64), 0.016, DARKW)
    slab(0, -0.22, 0.21, 0.03, 0.52, back - 0.05, LEATHER)
    slab(0, -0.225, 0.25, 0.035, back - 0.06, back, DARKW)


# a dozen chairs, six a side, pushed back from the table at angles as the councillors got up
PLACES = [T0 + 0.45 + i * 0.78 for i in range(6)]
PULL = {-1: (0.3, 0.55, 0.2, 0.45, 0.35, 0.5), 1: (0.45, 0.25, 0.5, 0.3, 0.55, 0.6)}   # how far each was pushed back
TURN = {-1: (-18, 25, 8, -30, 15, -22), 1: (20, -12, 30, -25, 10, 24)}
for sd in (-1, 1):
    for i, z in enumerate(PLACES):
        chair(sd * (TW + 0.22 + PULL[sd][i]), z, -sd * 90 + TURN[sd][i])
# his own tall chair at the head, pushed back behind him and turned as he stood
chair(0.4, WZ + 0.55, 180 - 28, back=1.2)

# what the meeting left behind: at each place a glass, most with papers, a notepad or a pen
rt = random.Random(5)
for sd in (-1, 1):
    for i, z in enumerate(PLACES[1:], 1):                                  # the nearest places, beside us, out of frame
        gx, gz = sd * (TW - 0.12) + rt.uniform(-0.05, 0.05), z + 0.25 + rt.uniform(-0.05, 0.05)
        water = rt.random() < 0.6
        a, b = CAM.p2(gx - 0.035, TT, gz)[0], CAM.p2(gx + 0.035, TT, gz)[0]
        if not any(a < e < b for e in (*PHONE, *SE)):                      # a glass never straddles a phone strip edge
            tumbler(gx, gz, TT, water)
        kind = rt.choice(['papers', 'papers', 'pad', 'pad', 'none', 'papers'])
        px, pz = sd * (TW - 0.33), z - 0.05
        if kind == 'papers':
            for j in range(rt.randint(1, 3)):
                t = rt.uniform(-35, 35)
                box(px - 0.105 + rt.uniform(-0.05, 0.05), px + 0.105, TT + j * 0.003, TT + j * 0.003 + 0.003,
                    pz - 0.15 + rt.uniform(-0.06, 0.06), pz + 0.15, PAPER, turn=t)
        elif kind == 'pad':
            t = rt.uniform(-20, 20)
            box(px - 0.1, px + 0.1, TT, TT + 0.012, pz - 0.14, pz + 0.14, 'efe6c8', turn=t)
            rod((px - 0.05, TT + 0.02, pz - 0.05), (px + 0.08, TT + 0.02, pz + 0.04), 0.004, '1a1a2a')
# a water carafe on a small silver tray down the middle
cyl(-0.22, 3.4, 0.09, TT, TT + 0.008, 'c8ccd0')
cyl(-0.22, 3.4, 0.048, TT + 0.008, TT + 0.16, GLASS, r2=0.04)                # a litre carafe, 25 cm tall
cyl(-0.22, 3.4, 0.02, TT + 0.16, TT + 0.25, GLASS, r2=0.024)

# his place: the open leather folder at his left hand, a loose sheet or two at his right, his glass
FZ = T1 - 0.2                                  # where the stack stands, 20 cm in from the table's end
box(0.14, 0.4, TT, TT + 0.012, FZ - 0.36, FZ, '5a3222', turn=-4)          # the folder, open: two leather leaves
box(0.4, 0.66, TT, TT + 0.012, FZ - 0.36, FZ, '5a3222', turn=-4)
box(0.18, 0.37, TT + 0.012, TT + 0.02, FZ - 0.33, FZ - 0.04, PAPER, turn=-4)
box(-0.44, -0.23, TT, TT + 0.003, FZ - 0.4, FZ - 0.1, PAPER, turn=20)
box(-0.4, -0.19, TT + 0.003, TT + 0.006, FZ - 0.42, FZ - 0.12, PAPER, turn=-8)
tumbler(-0.5, FZ + 0.05, TT, water=True)


# ---------------------------------------------------------------------------------------------------------------------
def councillor(x, z, stack_z, look, lean=0.12):
    """The kit's wooden mannequin as the councillor, standing at (x, z) facing us across the table's end, leaning a
    little over it: both hands grip a stack of papers upright by its sides, its foot on the table at `stack_z`,
    squaring it. His head faces `look` (a world direction); short grey hair shows which way that is."""
    W = k.WOOD

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(x, 1.24, z - 0.7 * lean, 0.2, 0.2, 0.12, W)                       # chest, belly, pelvis
    blob(x, 1.08, z - 0.3 * lean, 0.16, 0.14, 0.11, W)
    blob(x, 0.97, z, 0.17, 0.1, 0.11, W)
    for sd in (-1, 1):
        limb((x + sd * 0.1, 0.92, z), (x + sd * 0.1, 0.5, z - 0.02), 0.065)
        limb((x + sd * 0.1, 0.5, z - 0.02), (x + sd * 0.1, 0.08, z), 0.05)
        blob(x + sd * 0.1, 0.045, z - 0.04, 0.045, 0.045, 0.1, W)
        sh, el = (x + sd * 0.2, 1.4, z - lean), (x + sd * 0.3, 1.13, z - lean - 0.12)
        wr = (x + sd * 0.125, TT + 0.17, stack_z)
        limb(sh, el, 0.045)
        limb(el, wr, 0.038)
        blob(*wr, 0.022, 0.06, 0.05, W)                                     # palm flat on the stack's edge
    box(x - 0.105, x + 0.105, TT, TT + 0.297, stack_z - 0.012, stack_z + 0.012, PAPER)      # the stack, upright
    box(x - 0.1, x + 0.09, TT + 0.005, TT + 0.305, stack_z - 0.016, stack_z - 0.012, 'ece6d6')
    limb((x, 1.44, z - lean), (x, 1.52, z - lean - 0.01), 0.035)
    hx, hy, hz = x, 1.62, z - lean - 0.02
    lk = Vector(look).normalized()
    blob(hx, hy, hz, 0.075, 0.105, 0.085, W)
    blob(hx + lk.x * 0.085, hy + lk.y * 0.085 - 0.015, hz + lk.z * 0.085, 0.02, 0.028, 0.02, W)
    h = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s) / h, (lk.x * s + lk.z * c) / h
        blob(hx + ex * h * 0.078, hy + lk.y * 0.078 + 0.015, hz + ez * h * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lk.x * 0.03, hy + 0.04, hz - lk.z * 0.03, 0.08, 0.075, 0.088, '9a9690')   # short grey hair


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('square-papers', 'camera'), beat
if not os.environ.get('EMPTY'):
    head = Vector((WX, 1.62, WZ - 0.14))
    councillor(WX, WZ, FZ, Vector(CAM.pos) - head)
    light('AREA', (-0.8, 2.2, 2.6), 10, 'fff0dc', aim=(WX, 1.4, WZ), size=1.5)   # a soft fill from the door side


def glow(scene, *_):
    """Just before the shaded pass: bulbs, shades and daylight lit from within, a dim room, the sun warm and low."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.07, 0.065, 0.06, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 10, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.6, 0.25, -0.47))
