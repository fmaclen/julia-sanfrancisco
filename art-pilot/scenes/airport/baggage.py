"""Airport, baggage make-up hall: the baggage clerk heaving a suitcase off the carousel onto a baggage cart.

Behind the check-in counters, the bags go down to the make-up hall: a long, low hall with a concrete floor and a
closed roof on steel columns. Down its middle runs a sloped-plate make-up carousel, a long oval loop: on each run a
steel skirt to the floor, overlapping steel plates sloping down from 0.72 m at the loop's inside to 0.42 m at its
outside, and there a flat steel lip, 0.52 m up, that stops the bags. Its straight run passes in front of him and
bends round only well to his right, out of the picture, where the hall is dark; the feed belt from check-in joins
the loop out of sight at its far end. Bags lie on the plates against the lip. Along the far side of the loop a
painted cart lane, two yellow lines 1.95 m apart, holds a train of open baggage carts square in it, their near
curtains rolled up, the tug at its head; the rear cart, beside him on his right, is half full. Around the hall's edges what piles up in
one: plastic tubs stacked by a column, a pair of cones, a stool with a jacket over it and a water bottle, a waste
bin, a fire extinguisher on the column.

The baggage clerk, a man in his twenties in a hi-vis vest, ear defenders round his neck, stands on the floor
outside the loop, a step back from the lip, the half-full cart at his right shoulder. Leaning forward, both hands on the handle
of a large hard-shell check-in case (75 x 50 x 30 cm) standing on end, he has just hauled it off the plates over the
lip and holds it hanging at his left, clear of the floor, about to swing it round to the cart. He has looked up at
the visitor on the walkway above: caught mid-task.

The camera is the visitor on the steel walkway along the check-in wall, 2.5 m up, eye 4.1 m above the floor, over
the near side of the loop, looking down at him at about 30 degrees (the horizon far above the picture, moved with
frame.Cam's cy, so verticals stay vertical). Turned 35 degrees to the right: the carousel's run, the cart lane and
the cart train all run diagonally away to the right, to one vanishing point. His middle, head to hands, sits on the
jig's middle line.

Light: industrial high-bay lamps under the roof, 9 m apart, throw pools of cool-white light on the floor with dark
between; one pool takes in the carousel and him, and the carts' roofs leave the floor under them dark. From the
upper left, a strip of warm late daylight comes in through the open airside door in the far wall and lies across the
floor behind the carts. Every surface is matte.

Run for the latin-america theme by layout.py: its own set. EMPTY=1 in the environment renders the hall without him.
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
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

k.start(13)
EMPTY = bool(os.environ.get('EMPTY'))
# the hall: x along it, z across it away from the walkway, y up. He stands at the origin, outside the loop on the
# cart side; the loop's straight beside him runs along z ZB, its other straight ZB2 under the walkway; both its ends
# curve round out of the picture; the far wall with the airside door at ZW
ZB, ZB2, XL, XR = -0.95, -3.75, -9.0, 7.0     # the loop's straights (belt centrelines) and the centres of its ends
ZW, X0, X1, Z0, ROOF = 7.0, -16.0, 18.0, -6.0, 8.0
FLOOR, JOINT, PAINT = 'a7a59e', '8e8c85', 'e2b52c'
PLATE, SKIRT, LIP = 'a3a7aa', '5f656b', 'b3b7ba'
GLOW = []                                     # (object, colour, strength): lit from within at render time


def light(kind, at, energy, col='ffffff', aim=None, size=0.1, spot=None, shadow=False):
    """A light at world point `at`; spots and areas aim at a point."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
    if spot:
        data.spot_size, data.spot_blend = math.radians(spot), 0.5
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def mesh(faces, col):
    """One object from faces given as lists of world points."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return k.obj(bm, col)


# ---------------------------------------------------------------------------------------------------------------------
# the hall: a tiled concrete floor with saw-cut joints, walls, a closed roof; the far wall's airside door open on a
# bright apron. The sun gets in only through that door
xs, zs = [X0 + 2 * i for i in range(18)], [Z0 + 2 * i for i in range(8)]
mesh([((a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)) for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])], FLOOR)
joints = [((x - 0.02, 0.002, Z0), (x + 0.02, 0.002, Z0), (x + 0.02, 0.002, ZW), (x - 0.02, 0.002, ZW)) for x in range(-12, 18, 6)]
joints += [((X0, 0.002, z - 0.02), (X1, 0.002, z - 0.02), (X1, 0.002, z + 0.02), (X0, 0.002, z + 0.02)) for z in (5.0, -5.5)]
mesh(joints, JOINT)
D0, D1, DH = -7.5, -2.5, 4.5                  # the airside door's opening in the far wall
for a, b, y0, y1 in ((X0, D0, 0, ROOF), (D1, X1, 0, ROOF), (D0, D1, DH, ROOF)):
    box(a, b, y0, y1, ZW, ZW + 0.3, 'c9c5ba')
box(D0 - 0.3, D1 + 0.3, DH, DH + 0.7, ZW - 0.5, ZW, '7d8085')                # the rolled-up door's box
box(X0 - 0.3, X0, 0, ROOF, Z0, ZW, 'c9c5ba')
box(X1, X1 + 0.3, 0, ROOF, Z0, ZW, 'c9c5ba')
box(X0, X1, 0, ROOF, Z0 - 0.3, Z0, 'c9c5ba')
box(X0, X1, ROOF, ROOF + 0.3, Z0, ZW + 0.3, '6c6f72')
box(D0 - 2, D1 + 12, -0.05, 0, ZW + 0.3, ZW + 40, 'c7c2b6')                  # the apron outside
sky = box(D0 - 30, D1 + 60, 0, 40, ZW + 40, ZW + 40.3, 'dfe8ee')
sky.visible_shadow = False
GLOW.append((sky, 'dfe8ee', 1.4))
for x in (-12.0, -3.0, 6.0, 15.0):                                           # the steel columns, hazard-striped feet
    z = 4.6
    box(x - 0.15, x + 0.15, 0, ROOF, z - 0.15, z + 0.15, '6f7a86')
    for i in range(4):
        box(x - 0.17, x + 0.17, 0.25 * i, 0.25 * i + 0.125, z - 0.17, z + 0.17, PAINT if i % 2 == 0 else '222222')

# the cart lane along the loop's far side: two yellow lines, the carts parked square between them
for z in (0.75, 2.7):
    mesh([((X0 + 1, 0.004, z - 0.05), (X1 - 1, 0.004, z - 0.05), (X1 - 1, 0.004, z + 0.05), (X0 + 1, 0.004, z + 0.05))], PAINT)

# ---------------------------------------------------------------------------------------------------------------------
# the sloped-plate make-up carousel: an oval loop of overlapping steel plates, each sloping down from the loop's inner
# edge (0.72 m) to its outer edge (0.42 m), where a flat steel lip, a box section 0.16 m wide rising 0.1 m above the
# plates, stops the bags; a steel skirt to the floor under the lip outside, another inside. Swept round the belt
# centreline, a plate every 0.3 m, each riding up over the next
RC, ZC = (ZB - ZB2) / 2, (ZB + ZB2) / 2
UO, UI, YO, YI = 0.44, -0.5, 0.42, 0.72       # the plates' outer and inner edges (outward of the centreline), heights
LO, LY0, LY1 = 0.6, 0.4, 0.52                 # the lip's outer face, its underside and its flat top
AL = math.atan2(YI - YO, UO - UI)             # their slope


def py(u):
    """The plates' surface height at `u` outward of the belt centreline."""
    return YO + (UO - u) * math.tan(AL)


def loop():
    """Points round the belt centreline, each with its outward horizontal normal (nx, nz); a plate between each."""
    n = int((XR - XL) / 0.3)
    pts = [((XL + (XR - XL) * i / n, ZB), (0, 1)) for i in range(n)]
    pts += [((XR + RC * math.sin(a), ZC + RC * math.cos(a)), (math.sin(a), math.cos(a)))
            for a in [math.pi * i / 20 for i in range(20)]]
    pts += [((XR - (XR - XL) * i / n, ZB2), (0, -1)) for i in range(n)]
    pts += [((XL - RC * math.sin(a), ZC - RC * math.cos(a)), (-math.sin(a), -math.cos(a)))
            for a in [math.pi * i / 20 for i in range(20)]]
    return pts


def at(pt, u, y):
    """The world point `u` outward of loop point `pt`, at height y."""
    (x, z), (nx, nz) = pt
    return (x + nx * u, y, z + nz * u)


def slab(top, t):
    """Faces of a plate `t` thick under its four top corners."""
    bot = [(x, y - t, z) for x, y, z in top]
    return [top, bot[::-1]] + [(top[i], bot[i], bot[(i + 1) % 4], top[(i + 1) % 4]) for i in range(4)]


pts = loop()
plates, seams, skirt, lip = ([], []), [], [], []
for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
    ao, ai, lo, li = at(a, UO, YO), at(a, UI, YI), at(b, UO, YO), at(b, UI, YI)
    lo = (lo[0] + (lo[0] - ao[0]) * 0.12, lo[1] + 0.022, lo[2] + (lo[2] - ao[2]) * 0.12)   # the leading edge rides
    li = (li[0] + (li[0] - ai[0]) * 0.12, li[1] + 0.022, li[2] + (li[2] - ai[2]) * 0.12)   # up over the next plate
    plates[i % 2].extend(slab([ao, lo, li, ai], 0.012))
    eo, ei = (lo[0], YO + 0.012, lo[2]), (li[0], YI + 0.012, li[2])        # the shadow just ahead of each overlap
    seams.append((eo, (eo[0] + (lo[0] - ao[0]) * 0.1, eo[1], eo[2] + (lo[2] - ao[2]) * 0.1),
                  (ei[0] + (li[0] - ai[0]) * 0.1, ei[1], ei[2] + (li[2] - ai[2]) * 0.1), ei))
    skirt.append((at(a, LO - 0.03, 0), at(b, LO - 0.03, 0), at(b, LO - 0.03, LY0), at(a, LO - 0.03, LY0)))
    skirt.append((at(a, UI - 0.02, 0), at(a, UI - 0.02, YI + 0.02), at(b, UI - 0.02, YI + 0.02), at(b, UI - 0.02, 0)))
    lip.append((at(a, UO, YO - 0.02), at(b, UO, YO - 0.02), at(b, UO, LY1), at(a, UO, LY1)))          # inner face
    lip.append((at(a, LO, LY0), at(a, LO, LY1), at(b, LO, LY1), at(b, LO, LY0)))                      # outer face
    lip.append((at(a, UO, LY1), at(a, LO, LY1), at(b, LO, LY1), at(b, UO, LY1)))                      # flat top
mesh(plates[0], PLATE)
mesh(plates[1], '9a9ea2')                                                  # plates weathered unevenly
mesh(seams, '6a6e72')
mesh(skirt, SKIRT)
mesh(lip, LIP)


def case(x, z, y0, w, h, t, col, turn=0, upright=False):
    """A hard-shell suitcase lying on its back (w long, t thick, h across) or standing on its end (w wide, h tall),
    turned about y: the shell, its seam round the edge between the two shells, and a top handle."""
    if upright:
        box(x - w / 2, x + w / 2, y0, y0 + h, z - t / 2, z + t / 2, col, turn=turn)
        box(x - w / 2 - 0.005, x + w / 2 + 0.005, y0 - 0.005, y0 + h + 0.005, z - 0.012, z + 0.012, '2a2a2a', turn=turn)
        box(x - 0.08, x + 0.08, y0 + h, y0 + h + 0.03, z - 0.02, z + 0.02, '2a2a2a', turn=turn)
    else:
        box(x - w / 2, x + w / 2, y0, y0 + t, z - h / 2, z + h / 2, col, turn=turn)
        box(x - w / 2 - 0.005, x + w / 2 + 0.005, y0 + t * 0.45, y0 + t * 0.55, z - h / 2 - 0.005, z + h / 2 + 0.005, '2a2a2a', turn=turn)


def on_plates(pt, w, h, t, col, turn=0):
    """A case lying on the sloping plates at loop point `pt`, slid down against the lip: w long along the belt, h across
    the slope, t thick, with its seam."""
    (x, z), (nx, nz) = pt
    n, up = Vector((nx, 0, nz)), Vector((0, 1, 0))
    N, A = n * math.sin(AL) + up * math.cos(AL), -n * math.cos(AL) + up * math.sin(AL)
    u = UO - 0.02 - h / 2 * math.cos(AL)
    c = Vector((x + nx * u, py(u), z + nz * u))
    r = math.radians(turn)
    d0 = Vector((-nz, 0, nx))
    d, A = d0 * math.cos(r) + A * math.sin(r), A * math.cos(r) - d0 * math.sin(r)
    q = [c + d * (sx * w / 2) + A * (sy * h / 2) + N * (sz * t) for sx in (-1, 1) for sy in (-1, 1) for sz in (0, 1)]
    mesh([[tuple(q[i]) for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))], col)
    sm = [c + d * (sx * (w / 2 + 0.004)) + A * (sy * (h / 2 + 0.004)) + N * (t * 0.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    band = [[tuple(v + N * dt) for v in sm] for dt in (-0.012, 0.012)]
    mesh([(band[0][i], band[0][(i + 1) % 4], band[1][(i + 1) % 4], band[1][i]) for i in range(4)], '2a2a2a')


# bags going round on the plates, spaced as they were turned out onto them; a gap in front of him where he took his case
COLS = ['2b2d33', '3b5f8a', '8a2f34', '5a5f66', '1f3a2e', 'c9b27a', '6b4a8a', '2e2e2e', 'b0452a', '4a6a5a', 'd7d4cc']
for x, w, h, t, col, turn in ((1.7, 0.66, 0.44, 0.26, '3b5f8a', 8), (3.6, 0.58, 0.4, 0.24, '5a5f66', -12),
                              (-7.0, 0.7, 0.46, 0.28, '2b2d33', 5)):
    on_plates(pts[int((x - XL) / 0.3)], w, h, t, col, turn=turn)


# ---------------------------------------------------------------------------------------------------------------------
# the cart train along the far side of the loop, their near curtains rolled up: open baggage carts (a deck on four
# wheels, four corner posts, a roof, canvas curtains, a drawbar), the tug at the head; the rear one half loaded
CZ0, CZ1 = 1.0, 2.45                          # the carts' near and far sides


def cart(x0, x1, frame, curtain):
    box(x0, x1, 0.42, 0.55, CZ0, CZ1, frame)                                  # the deck
    box(x0 + 0.1, x1 - 0.1, 0.3, 0.42, CZ0 + 0.1, CZ1 - 0.1, '2e3033')
    for x in (x0 + 0.45, x1 - 0.45):
        for z in (CZ0 + 0.12, CZ1 - 0.12):
            rod((x, 0.2, z - 0.07), (x, 0.2, z + 0.07), 0.2, '1f1f1f', seg=14)
    for x in (x0 + 0.03, x1 - 0.03):
        for z in (CZ0 + 0.03, CZ1 - 0.03):
            box(x - 0.03, x + 0.03, 0.55, 1.95, z - 0.03, z + 0.03, frame)
    box(x0 - 0.04, x1 + 0.04, 1.95, 2.05, CZ0 - 0.04, CZ1 + 0.04, '9fa3a6')  # the roof
    box(x0 + 0.02, x1 - 0.02, 0.6, 1.93, CZ1 - 0.02, CZ1, curtain)          # the far curtain, down
    rod((x0 + 0.05, 1.85, CZ0), (x1 - 0.05, 1.85, CZ0), 0.07, curtain)      # the near curtain, rolled up
    rod((x1, 0.4, (CZ0 + CZ1) / 2), (x1 + 0.55, 0.35, (CZ0 + CZ1) / 2), 0.03, '2e3033')   # the drawbar


cart(-4.0, -0.8, '3e5a7a', '2b3a52')
cart(-0.1, 3.1, '6a6f74', '8a4a2a')
# the half-loaded rear cart, filled from its front end: a bottom layer of cases lying flat, square to the deck in three
# rows, and a shorter second layer on top
rl = random.Random(9)
for layer, xs in ((0, (-1.2, -1.95)), (1, (-1.2,))):
    for z in (1.3, 1.73, 2.16)[layer:]:
        for x in xs:
            case(x, z, 0.55 + 0.27 * layer, 0.7, 0.42, 0.26, rl.choice(COLS))
tx = 3.7                                                                    # the tug: a low tractor, its seat, wheel
box(tx, tx + 2.0, 0.3, 1.0, CZ0 + 0.1, CZ1 - 0.1, 'd9a52a')
box(tx + 0.9, tx + 1.3, 1.0, 1.35, CZ0 + 0.35, CZ1 - 0.35, '2e3033')
rod((tx + 1.55, 1.0, (CZ0 + CZ1) / 2), (tx + 1.45, 1.4, (CZ0 + CZ1) / 2), 0.02, '2e3033')
rod((tx + 1.45, 1.42, CZ0 + 0.55), (tx + 1.45, 1.42, CZ1 - 0.55), 0.02, '2e3033')
for x in (tx + 0.4, tx + 1.6):
    for z in (CZ0 + 0.2, CZ1 - 0.2):
        rod((x, 0.3, z - 0.1), (x, 0.3, z + 0.1), 0.3, '1f1f1f', seg=14)
rod((tx, 0.4, (CZ0 + CZ1) / 2), (tx - 0.6, 0.35, (CZ0 + CZ1) / 2), 0.03, '2e3033')

# what piles up by the column: tubs stacked behind it, cones, a stool with a jacket and a water bottle, a waste bin, a fire
# extinguisher on the column, a pallet with more tubs
cx, cz = -3.0, 4.6
for i in range(5):
    box(cx - 0.3, cx + 0.3, 0.12 * i, 0.12 * i + 0.14, cz + 0.2, cz + 0.6, '5c6670')
box(cx - 1.2, cx - 0.4, 0, 0.14, cz - 0.6, cz + 0.2, 'b08a5a')              # the pallet
for dx, n in ((-1.05, 3), (-0.6, 2)):
    for i in range(n):
        box(cx + dx - 0.18, cx + dx + 0.18, 0.14 + 0.12 * i, 0.26 + 0.12 * i, cz - 0.45, cz - 0.05, '4a6a8a')
cyl(cx - 0.05, cz - 0.3, 0.05, 0.6, 1.1, 'b02a22')                          # the extinguisher, on its bracket
for x, z in ((1.8, 3.9), (2.3, 4.05)):                                      # the cones
    cyl(x, z, 0.16, 0, 0.5, 'ee6a1c', r2=0.03)
    box(x - 0.2, x + 0.2, 0, 0.03, z - 0.2, z + 0.2, '2a2a2a')
sx, sz = 7.8, 4.2                                                           # the stool, the jacket, the bottle
cyl(sx, sz, 0.18, 0.62, 0.66, '2a2c2e')
for a in (30, 150, 270):
    rod((sx, 0.62, sz), (sx + 0.22 * math.cos(math.radians(a)), 0, sz + 0.22 * math.sin(math.radians(a))), 0.015, '8d9296')
blob(sx, 0.7, sz + 0.05, 0.2, 0.06, 0.16, '2b3a52')
box(sx - 0.15, sx + 0.1, 0.4, 0.66, sz + 0.12, sz + 0.2, '2b3a52')
cyl(sx - 0.45, sz - 0.1, 0.035, 0, 0.24, 'a9d0e0')
cyl(-8.2, 3.9, 0.3, 0, 0.9, '3a5a3a')                                       # the waste bin

# ---------------------------------------------------------------------------------------------------------------------
THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('suitcase-heave', 'up'), beat
FOOT = Vector((0.0, 0, 0.55))                 # on the floor, a step back from the lip, between the carousel and the carts
FACE = Vector((-0.3, 0, -1)).normalized()     # towards the carousel
LEFT = Vector((-FACE.z, 0, FACE.x))
CW, CH, CT = 0.5, 0.75, 0.3                   # the case, on end: a large check-in case, 50 wide, 75 tall, 30 thick
CASE = FOOT + LEFT * 0.5 + FACE * 0.05        # hauled off the plates over the lip, hanging at his left, broadside on
CASE.y = 0.22                                 # clear of the floor, low and heavy
HANDLE = CASE + Vector((0, CH + 0.03, 0))     # its carry handle, on top, running across him
AIM = FOOT + Vector((0.12, 1.05, -0.12))      # his middle, between his head and hands
EYE, DOWN, YAW, F = 4.1, 30, 35, 1500         # the walkway: eye height, the look down at him, the turn, the lens
DH = (EYE - AIM.y) / math.tan(math.radians(DOWN))                          # how far out he stands, level
CAM = Cam(pos=(AIM.x - DH * math.sin(math.radians(YAW)), EYE, AIM.z - DH * math.cos(math.radians(YAW))), yaw=YAW,
          f=F, cy=round(383 - F * math.tan(math.radians(DOWN))))


def clerk(foot, face, handle, along, look):
    """The kit's wooden mannequin as a young man of average build: feet planted wide, knees bent, leaning forward
    over the carousel's edge, both hands on a suitcase's handle at `handle` (running `along`), head tipped up to `look`
    (a world direction); short hair, ear defenders round his neck."""
    W = k.WOOD
    f = Vector((face.x, 0, face.z)).normalized()
    left = Vector((-f.z, 0, f.x))
    lean = math.radians(24)

    def p(lx, y, ahead):
        v = Vector(foot) + left * lx + f * ahead
        return (v.x, y, v.z)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def spine(d, lx=0.0):
        return p(lx, 0.88 + d * math.cos(lean), -0.06 + d * math.sin(lean))

    for sd in (-1, 1):                                                     # legs apart, knees bent
        limb(p(sd * 0.1, 0.88, -0.06), p(sd * 0.17, 0.48, 0.1), 0.066)
        limb(p(sd * 0.17, 0.48, 0.1), p(sd * 0.2, 0.08, -0.02), 0.05)
        blob(*p(sd * 0.2, 0.045, 0.03), 0.045, 0.045, 0.11, W)
    blob(*spine(0.05), 0.17, 0.1, 0.12, W)                                 # pelvis, belly, chest
    blob(*spine(0.2), 0.17, 0.14, 0.13, W)
    blob(*spine(0.37), 0.22, 0.19, 0.14, W)
    limb(spine(0.52), spine(0.6), 0.036)
    for sd in (-1, 1):
        sh = spine(0.49, sd * 0.22)
        hand = tuple(Vector(handle) + along * (0.06 if sd < 0 else -0.06) + Vector((0, 0.02, 0)))
        el = tuple((Vector(sh) + Vector(hand)) / 2 + (left * 0.08 if sd > 0 else f * 0.16))   # the right crosses in front
        limb(sh, el, 0.046)
        limb(el, hand, 0.038)
        blob(*hand, 0.045, 0.05, 0.04, W)
    hx, hy, hz = spine(0.7)
    lk = Vector(look).normalized()
    blob(hx, hy, hz, 0.08, 0.105, 0.088, W)
    blob(hx + lk.x * 0.09, hy + lk.y * 0.09 - 0.015, hz + lk.z * 0.09, 0.022, 0.03, 0.022, W)
    h = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        cc, ss = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * cc - lk.z * ss) / h, (lk.x * ss + lk.z * cc) / h
        blob(hx + ex * h * 0.082, hy + lk.y * 0.082 + 0.015, hz + ez * h * 0.082, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lk.x * 0.035, hy + 0.045 - lk.y * 0.03, hz - lk.z * 0.035, 0.083, 0.075, 0.086, '1e1712')   # short hair
    nx, ny, nz = spine(0.55)
    for sd in (-1, 1):                                                     # the ear defenders' cups, band behind
        cx_, _, cz_ = spine(0.55, sd * 0.1)
        blob(cx_, ny + 0.01, cz_, 0.04, 0.05, 0.045, 'c43a2a')
    back = spine(0.55)
    blob(back[0] - f.x * 0.07, ny + 0.03, back[2] - f.z * 0.07, 0.1, 0.02, 0.03, '2a2a2a')


if not EMPTY:
    look = Vector(CAM.pos) - Vector(AIM) - Vector((0, 0.45, 0))
    clerk(FOOT, FACE, HANDLE, -LEFT, look)
    case(CASE.x, CASE.z, CASE.y, CW, CH, CT, '8a2f34', turn=math.degrees(math.atan2(LEFT.z, LEFT.x)), upright=True)
    light('AREA', (CAM.pos[0], 3.5, CAM.pos[2] + 1), 40, 'f2f4ff', aim=tuple(AIM), size=2.0)   # a soft fill

# the high bays, on a 9 x 6 m grid: one over the carousel in front of him, the next ones along out of the picture,
# so the floor between the pools, under the carts and out along the run to the right, stays dark
for x, z in ((0.3, -1.0), (-8.7, -1.0), (9.3, -1.0), (0.3, 5.0), (-8.7, 5.0), (9.3, 5.0)):
    light('SPOT', (x, ROOF - 0.95, z), 2600, 'eef2ff', aim=(x, 0, z), size=0.4, spot=55, shadow=True)
    cyl(x, z, 0.3, ROOF - 0.9, ROOF - 0.6, '8d9296', r2=0.12)
    rod((x, ROOF - 0.6, z), (x, ROOF, z), 0.01, '444444')


def glow(scene, *_):
    """Just before the shaded pass: the sky outside lit from within, a dim hall, the sun warm and low, every surface
    fully matte so nothing reads as polished."""
    scene.camera.data.clip_end = 200
    if bpy.context.view_layer.material_override:
        return
    bsdf = bpy.data.materials['colour'].node_tree.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value, bsdf.inputs['Specular IOR Level'].default_value = 1.0, 0.0
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.053, 0.056, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 6, k.rgb('ffcf94')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.5, 0.5, 0.7))
