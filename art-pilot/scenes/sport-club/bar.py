"""Sport club, africa: the bartender of an old members' sports club, polishing a glass behind the bar.

Run by layout.py for this theme. The club bar is one long, plain room, rough at the edges: bare cinderblock walls
painted cream over a darker gloss band, scuffed and patched; a stained concrete floor; a ceiling of board sheets
with bare fluorescent tubes on battens, one a different tint, their cables clipped along the ceiling and down the
walls. The counter runs the length of it, painted plywood with a worn, chipped laminate top, mismatched vinyl-topped
steel stools drawn up along it; behind it a low plywood cupboard with glasses on its top and plain pine shelves on
steel brackets straight on the block wall, full of soft drinks, syrups, water and a few spirits. The back wall past
the shelves is bare but for a split air conditioner high up, its pipe run along the wall; the far end wall has a
louvred-shuttered window and one big flat-screen TV on a bracket, its power lead hanging to a socket and its aerial
cable run out by the window. The customer side has a few steel tables with plastic chairs; ceiling fans turn down
the middle of the room. The bartender, a man in his fifties in a white shirt and dark waistcoat, stands behind the
counter a few stools along, a glass in one hand and a cloth in the other, polishing it at his chest; he has turned
his head to the visitor who has just sat down, weighing him up.

The camera is the visitor sitting on a bar stool close to the counter, eye 1.2 m above the floor, turned about 60
degrees to the left down the bar towards him (left): the counter, its stools and the back-bar run away diagonally to
the left. The counter's near edge and the next stool's seat sit in the lower foreground. His visible middle, and the
glass, sit on the jig's middle line (horizon moved with frame.Cam's cy).

The fluorescent tubes light the room harshly and in patches. Afternoon sun from the upper left comes in through
louvred shutters in the wall behind the visitor and lays their slats across the counter, the bartender and the
back-bar. A soft fill from the visitor's side keeps him a little brighter than the room.

EMPTY=1 in the environment renders the bar without him.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

k.start(23)

TOP = 3.4                                     # the ceiling: an old building, high
XE, XR = -10.5, 1.6                           # the far end wall and the near end wall (behind us, right)
ZW, ZB = -3.6, 2.4                            # the shuttered window wall behind the visitor, the back wall
CF, CB, CH = 0.42, 1.02, 1.08                 # the counter: front edge of its top, back edge, height
CX0 = -6.2                                    # its far end: the gap round it lets the bartender in
FLOOR, WALL, LOW, JOINT, LOWJOINT = '7a7368', 'bfb393', '56695b', 'a89c7e', '48584c'   # concrete, painted block
PANEL, BATTEN, TOPC, CHIP = '44606b', '374d57', '9c937c', '6e5234'  # painted ply, cover strips, laminate, chipboard
PLY, PINE, STEEL, WHITE = '8e7050', 'a08058', '6e7276', 'd8d4c4'
GLASS = 'c8dce2'                              # glassware, at real sizes (metres): highball 0.07 x 0.15, rocks 0.08 x 0.09
GLOW = []                                     # (object, colour, strength): lit from within at render time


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


def run(x0, x1, seam, step, *rest, col=None, r=None):
    """A long box (or, given `r`, a rod at height rest[0], depth rest[1]) along x, in pieces joined at `seam` + k *
    `step`: one huge face confuses the line art, so the joins go where the real thing has them."""
    cuts = [x0] + [seam + i * step for i in range(-50, 50) if x0 < seam + i * step < x1] + [x1]
    for a, b in zip(cuts, cuts[1:]):
        if r:
            rod((a, rest[0], rest[1]), (b, rest[0], rest[1]), r, col)
        else:
            box(a, b, *rest, col)


def louvres(x0, x1, y0, y1, z0, z1):
    """A pair of closed louvred shutters filling a window: a frame, a middle stile and thin horizontal slats."""
    for a, b in ((x0, x0 + 0.06), (x1 - 0.06, x1), ((x0 + x1) / 2 - 0.03, (x0 + x1) / 2 + 0.03)):
        box(a, b, y0, y1, z0, z1, '4a6a5a')
    for y in (y0, y1 - 0.06):
        box(x0, x1, y, y + 0.06, z0, z1, '4a6a5a')
    y = y0 + 0.08
    while y < y1 - 0.08:
        box(x0, x1, y, y + 0.025, z0 + 0.01, z1 - 0.01, '4a6a5a')
        y += 0.07


def onwall(u0, u1, y0, y1, d0, d1, col, end=False):
    """A box on the back wall (u along x, d out from its face), or with `end` on the far end wall (u along z)."""
    if end:
        return box(XE + d0, XE + d1, y0, y1, u0, u1, col)
    return box(u0, u1, y0, y1, ZB - d1, ZB - d0, col)


def cable(pts, r=0.006, col='2a2a2a', clips=0.0):
    """A cable through world points (x, y, z); with `clips`, a small white clip about every that many metres."""
    for a, b in zip(pts, pts[1:]):
        rod(a, b, r, col, seg=6)
        n = int((Vector(b) - Vector(a)).length / clips) if clips else 0
        for i in range(1, n + 1):
            p = Vector(a).lerp(Vector(b), i / (n + 1))
            blob(p.x, p.y, p.z, r * 2.2, r * 2.2, r * 2.2, 'f0ede4')


def tube_batten(x0, z0, x1, z1, tint, wall_y=None):
    """A bare fluorescent tube on a white batten, on the ceiling from (x0, z0) to (x1, z1) along x or z, or with
    `wall_y` along x on the back wall at that height; it lights a harsh patch below it."""
    xa, xb, za, zb = min(x0, x1) - 0.04, max(x0, x1) + 0.04, min(z0, z1) - 0.04, max(z0, z1) + 0.04
    if wall_y:
        y = wall_y
        box(xa, xb, y - 0.04, y + 0.04, ZB - 0.06, ZB, WHITE)
        tube = rod((x0 + 0.05, y, ZB - 0.09), (x1 - 0.05, y, ZB - 0.09), 0.014, 'f4f8ff', seg=8)
        light('AREA', ((x0 + x1) / 2, y - 0.1, ZB - 0.2), 25, tint, aim=((x0 + x1) / 2, 0.6, ZB - 1.4), size=0.6)
    else:
        box(xa, xb, TOP - 0.05, TOP, za, zb, WHITE)
        tube = rod((x0, TOP - 0.08, z0), (x1, TOP - 0.08, z1), 0.014, 'f4f8ff', seg=8)
        light('AREA', ((x0 + x1) / 2, TOP - 0.15, (z0 + z1) / 2), 45, tint, aim=((x0 + x1) / 2, 0, (z0 + z1) / 2), size=0.6)
    GLOW.append((tube, tint, 6))


# ---------------------------------------------------------------------------------------------------------------------
# the room: a stained concrete floor, a ceiling of board sheets, walls of painted cinderblock with a darker gloss band
# to waist height; the window wall is behind us
rw = random.Random(31)
box(XE, XR, -0.05, 0, ZW, ZB, FLOOR)
for _ in range(9):                                              # stains and cracks in the screed
    x, z = rw.uniform(XE, XR), rw.uniform(ZW, ZB)
    if rw.random() < 0.5:
        box(x, x + rw.uniform(0.4, 1.2), 0, 0.001, z, z + rw.uniform(0.3, 0.8), '7c766c')
    else:
        box(x, x + rw.uniform(0.6, 1.8), 0, 0.0015, z, z + 0.012, '5a554e', turn=rw.uniform(-30, 30))
box(XE, XR, TOP, TOP + 0.2, ZW, ZB, 'c6bfac')
x = XE + 1.2
while x < XR:                                                   # the joins between the ceiling sheets
    box(x - 0.02, x + 0.02, TOP - 0.012, TOP, ZW, ZB, 'aaa390')
    x += 1.2
for z in (ZW + 1.2, ZW + 2.4, ZW + 3.6, ZW + 4.8):
    box(XE, XR, TOP - 0.012, TOP, z - 0.02, z + 0.02, 'aaa390')
back = box(XE, XR, 0, TOP, ZB, ZB + 0.12, WALL)
end = box(XE - 0.12, XE, 0, TOP, ZW, ZB, WALL)
box(XR, XR + 0.12, 0, TOP, ZW, ZB, WALL)
front = box(XE, XR, 0, TOP, ZW - 0.12, ZW, WALL)               # thin, so the low sun gets through its shutters
onwall(XE, XR, 0, 1.0, 0, 0.003, LOW)
WIN = (-0.6, 0.6, 0.9, 2.8)                                     # the end wall's window: z0, z1, y0, y1
for u0, u1 in ((ZW, WIN[0]), (WIN[1], ZB)):
    onwall(u0, u1, 0, 1.0, 0, 0.003, LOW, end=True)
onwall(WIN[0], WIN[1], 0, WIN[2], 0, 0.003, LOW, end=True)
for is_end, u0, u1 in ((False, XE, XR), (True, ZW, ZB)):       # block courses 0.2 m high, joints staggered 0.4 m
    y = 0.2
    while y < TOP:
        spans = ((u0, WIN[0]), (WIN[1], u1)) if is_end and WIN[2] < y < WIN[3] else ((u0, u1),)
        for a, b in spans:
            onwall(a, b, y - 0.006, y + 0.006, 0, 0.006, LOWJOINT if y <= 1.0 else JOINT, end=is_end)
        y += 0.2
    for c in range(int(TOP / 0.2)):
        y0 = c * 0.2
        u = u0 + (0.2 if c % 2 else 0.4)
        while u < u1:
            if not (is_end and WIN[0] - 0.02 < u < WIN[1] + 0.02 and WIN[2] - 0.2 < y0 < WIN[3]):
                onwall(u - 0.006, u + 0.006, y0, y0 + 0.2, 0, 0.006, LOWJOINT if y0 < 1.0 else JOINT, end=is_end)
            u += 0.4

# the shuttered windows behind the visitor: the sun comes through their slats; bright day beyond
for w0 in (-8.6, -6.2, -3.8):
    w1 = w0 + 1.2
    cut(front, box(w0, w1, 0.9, 3.0, ZW - 0.3, ZW + 0.3, '000000'))
    louvres(w0, w1, 0.9, 3.0, ZW - 0.08, ZW - 0.02)
# the far end wall: one shuttered window, a sliver of light through it
wz0, wz1 = WIN[:2]
cut(end, box(XE - 0.3, XE + 0.3, 0.9, 2.8, wz0, wz1, '000000'))
for a, b in ((wz0, wz0 + 0.06), (wz1 - 0.06, wz1), ((wz0 + wz1) / 2 - 0.03, (wz0 + wz1) / 2 + 0.03)):
    box(XE - 0.08, XE - 0.02, 0.9, 2.8, a, b, '4a6a5a')
for y in (0.9, 2.74):
    box(XE - 0.08, XE - 0.02, y, y + 0.06, wz0, wz1, '4a6a5a')
y = 0.98
while y < 2.72:
    box(XE - 0.07, XE - 0.03, y, y + 0.025, wz0, wz1, '4a6a5a')
    y += 0.07
GLOW.append((box(XE - 3.0, XE - 2.95, -1, 5, -4, 4, 'f4ead2'), 'f4ead2', 1.0))

# ---------------------------------------------------------------------------------------------------------------------
# the counter: painted plywood front in sheets with cover strips, a concrete plinth, a laminate top chipped along its
# edge (wear and scuffs are left to the painting: drawn here they read as mats and plaques)
J = CX0 + 0.115                                                                           # the sheets' joins
run(CX0, XR, J, 1.2, 0.1, CH - 0.035, CF + 0.03, CB - 0.1, col=PANEL)
run(CX0 + 0.02, XR, J, 1.2, 0, 0.1, CF + 0.08, CB - 0.12, col='6a655c')                    # the plinth
run(CX0 - 0.03, XR, J, 1.2, CH - 0.035, CH, CF, CB, col=TOPC)                              # the top
x = J
while x < XR:
    box(x - 0.03, x + 0.03, 0.1, CH - 0.035, CF + 0.01, CF + 0.03, BATTEN)                # cover strips over the joins
    x += 1.2
box(CX0, CX0 + 0.03, 0.1, CH - 0.035, CF + 0.03, CB - 0.1, PANEL)
rc = random.Random(4)
x = CX0
while x < XR - 0.2:                                                                       # chips along the front edge
    x += rc.uniform(0.25, 0.9)
    w = rc.uniform(0.02, 0.07)
    box(x, x + w, CH - rc.uniform(0.004, 0.01), CH + 0.0005, CF - 0.001, CF + rc.uniform(0.004, 0.01), CHIP)
# the bartender's side: a work shelf under the top
run(CX0, XR, J, 1.2, 0.78, 0.82, CB - 0.1, CB + 0.08, col=PLY)

# on the counter: a mug of beer on a beer mat, a bowl of groundnuts, a tray of glasses, a folded bar towel by him
for x, z in ((-3.9, 0.62),):
    box(x - 0.05, x + 0.05, CH, CH + 0.004, z - 0.05, z + 0.05, rc.choice(['d8cfb8', 'a8402c', '2e4a6b']))
cyl(-4.6, 0.68, 0.08, CH, CH + 0.05, 'e8e0cc', r2=0.1)                                    # the bowl
blob(-4.6, CH + 0.05, 0.68, 0.08, 0.025, 0.08, 'c09050')
cyl(-3.9, 0.62, 0.045, CH + 0.004, CH + 0.13, 'c98a2a')                                    # a pint mug of beer, 9 x 15
cyl(-3.9, 0.62, 0.045, CH + 0.13, CH + 0.145, 'f1ead6')                                    # its head
cyl(-3.9, 0.62, 0.046, CH + 0.145, CH + 0.154, GLASS)                                      # the rim above it
for a, b in (((0.045, 0.125), (0.085, 0.12)), ((0.085, 0.12), (0.085, 0.04)), ((0.085, 0.04), (0.045, 0.035))):
    rod((-3.9 + a[0], CH + a[1], 0.62), (-3.9 + b[0], CH + b[1], 0.62), 0.008, GLASS)      # its handle
cyl(-5.4, 0.8, 0.2, CH, CH + 0.015, 'a9adb3')                                              # a round tray
for dx, dz in ((-0.07, -0.05), (0.08, 0.02), (-0.02, 0.09)):
    cyl(-5.4 + dx, 0.8 + dz, 0.036, CH + 0.015, CH + 0.105, GLASS, r2=0.04)                  # rocks glasses
box(-2.0, -1.72, CH, CH + 0.025, 0.82, 0.96, 'f1ece0', turn=12)                            # a folded bar towel

# the stools along its front, irregular as people left them, bought at different times: steel legs, vinyl seats, one
# split to the foam
rs = random.Random(9)
for i, sx in enumerate((-0.72, -1.4, -2.1, -2.75, -3.5, -4.15, -4.85, -5.5)):
    sz = -0.02 + rs.uniform(-0.08, 0.08)
    legcol = rs.choice(['2a2a2a', 'a8acb0', '2a2a2a'])
    seat = rs.choice(['b8302a', 'b8302a', '2a2a2a', '3a4f7a', '8a2a24'])
    h = rs.uniform(0.7, 0.77)
    n = rs.choice([3, 4, 4])
    for j in range(n):
        a = math.radians(45 + j * 360 / n + rs.uniform(-8, 8))
        rod((sx + 0.1 * math.cos(a), h - 0.02, sz + 0.1 * math.sin(a)), (sx + 0.2 * math.cos(a), 0, sz + 0.2 * math.sin(a)),
            0.014, legcol, seg=8)
    for j in range(8):
        a0, a1 = j * math.pi / 4, (j + 1) * math.pi / 4
        rod((sx + 0.16 * math.cos(a0), 0.26, sz + 0.16 * math.sin(a0)), (sx + 0.16 * math.cos(a1), 0.26, sz + 0.16 * math.sin(a1)),
            0.009, legcol, seg=6)                                                            # the foot ring
    cyl(sx, sz, 0.13, h - 0.02, h, legcol)
    cyl(sx, sz, 0.18, h, h + 0.07, seat)                                                    # the padded vinyl seat
    if i == 2:
        blob(sx + 0.05, h + 0.07, sz - 0.03, 0.08, 0.008, 0.05, 'd8b85a')                  # split, the foam showing

# ---------------------------------------------------------------------------------------------------------------------
# the back-bar: a low plywood cupboard, glasses on its top; above it plain pine shelves on steel brackets straight on
# the block wall, bottles of everything a club bar sells: soft drinks, syrups, water, some spirits
BB0, BB1, BD = -5.7, XR, 0.5
run(BB0, BB1, BB0 + 0.64, 0.6, 0.08, 0.92, ZB - BD, ZB, col=PLY)
run(BB0, BB1, BB0 + 0.64, 0.6, 0.92, 0.95, ZB - BD - 0.03, ZB, col=TOPC)
run(BB0 + 0.02, BB1, BB0 + 0.64, 0.6, 0, 0.08, ZB - BD + 0.04, ZB, col='6a655c')
rd = random.Random(14)
x = BB0 + 0.08
while x < BB1 - 0.5:
    box(x, x + 0.52, 0.16, 0.84, ZB - BD - 0.012, ZB - BD, rd.choice([PLY, PLY, '8f7a5a', '6d7a74']))  # a door replaced
    box(x + 0.42, x + 0.46, 0.5, 0.56, ZB - BD - 0.03, ZB - BD - 0.012, STEEL)             # its knob
    x += 0.6
rg = random.Random(12)
x = BB0 + 0.15
while x < BB1 - 0.1:                                                                       # glasses upturned in rows
    if rg.random() < 0.3:
        x += rg.uniform(0.2, 0.5)
        continue
    high = rg.random() < 0.5                                                              # a column of highballs or of rocks glasses
    for dz in (0.14, 0.3):
        if high:
            cyl(x, ZB - dz, 0.035, 0.95, 1.1, GLASS, r2=0.031)                              # upturned: rim down, 7 x 15
        else:
            cyl(x, ZB - dz, 0.04, 0.95, 1.04, GLASS, r2=0.035)                              # 8 x 9
    x += 0.1
BAYS = [(BB0 + 0.1 + i * 1.5, BB0 + 1.5 + i * 1.5) for i in range(int((BB1 - BB0) / 1.5))]
for y in (1.32, 1.68, 2.02):
    run(BB0 + 0.1, BAYS[-1][1], BB0 + 1.55, 1.5, y - 0.005, y + 0.02, ZB - 0.26, ZB, col=PINE)  # plank shelves, butted
    for b0, _ in BAYS + [(BAYS[-1][1] - 0.05, 0)]:
        box(b0 + 0.025, b0 + 0.045, y - 0.16, y - 0.005, ZB - 0.012, ZB, STEEL)            # a steel L bracket under each
        box(b0 + 0.025, b0 + 0.045, y - 0.02, y - 0.005, ZB - 0.22, ZB, STEEL)
for b0, b1 in BAYS:
    for y in (1.32, 1.68, 2.02):
        xb = b0 + rg.uniform(0.04, 0.12)
        while xb < b1 - 0.08:
            if rg.random() < 0.18:
                xb += rg.uniform(0.1, 0.25)
                continue
            kind = rg.choice(['spirit', 'soda', 'soda', 'water', 'syrup'])
            y0 = y + 0.02
            if kind == 'water':                                                           # 1.5 l plastic, 9 x 32
                cyl(xb, ZB - 0.14, 0.045, y0, y0 + 0.24, 'b8d4e2')
                cyl(xb, ZB - 0.14, 0.045, y0 + 0.24, y0 + 0.3, 'b8d4e2', r2=0.015)
                cyl(xb, ZB - 0.14, 0.016, y0 + 0.3, y0 + 0.32, '2e5a9a')
                xb += rg.uniform(0.11, 0.15)
                continue
            h, r, col = {'spirit': (rg.uniform(0.27, 0.32), rg.uniform(0.04, 0.045), rg.choice(['2e5a2a', '6b2a1a', 'c9a227', 'd8d0b8', '7a4a1a'])),
                         'soda': (rg.uniform(0.22, 0.25), 0.03, rg.choice(['3a2418', '2e5a2a', 'c8d8d0', '3a2418'])),
                         'syrup': (rg.uniform(0.24, 0.28), 0.042, rg.choice(['b8302a', 'd88a2a', 'e0b83a', '6a2a4a']))}[kind]
            cyl(xb, ZB - 0.14, r, y0, y0 + h * 0.62, col)
            cyl(xb, ZB - 0.14, r, y0 + h * 0.62, y0 + h * 0.7, col, r2=0.015)             # the shoulder
            cyl(xb, ZB - 0.14, 0.014, y0 + h * 0.66, y0 + h, col)
            xb += rg.uniform(0.09, 0.15)

# ---------------------------------------------------------------------------------------------------------------------
# the light: bare fluorescent tubes on battens, on the ceiling over the bar and the tables and one on the wall over
# the shelves, one tube a different tint; their cables run exposed, clipped along the ceiling and down the walls
for x, z0, tint in ((-2.4, 0.2, 'eef4ff'), (-4.8, 0.2, 'eef4ff'), (-7.2, 0.2, 'e4ffe8'), (-9.6, 0.2, 'eef4ff'),
                    (-4.4, -2.6, 'eef4ff'), (-8.4, -2.6, 'eef4ff')):
    tube_batten(x, z0, x, z0 + 1.2, tint)                                                   # across the room
    cable([(x, TOP - 0.02, z0 + 1.24), (x, TOP - 0.02, ZB - 0.02)], clips=0.4)
tube_batten(-4.3, 0, -3.05, 0, 'fff0d8', wall_y=2.52)
cable([(-3.05, 2.52, ZB - 0.02), (-2.7, 2.55, ZB - 0.02), (-2.7, TOP - 0.03, ZB - 0.02)], clips=0.35)
cable([(XR, TOP - 0.03, ZB - 0.02), (XE + 0.02, TOP - 0.03, ZB - 0.02)], clips=0.45)       # the run along the back wall

# the back wall past the back-bar: bare block, a split air conditioner high up, its pipe and drain hose along the wall
AX = -8.4
onwall(AX, AX + 0.9, 2.78, 3.08, 0, 0.21, WHITE)
onwall(AX + 0.03, AX + 0.87, 2.8, 2.83, 0.21, 0.215, 'c8c4b4')                             # its louvre
onwall(AX + 0.72, AX + 0.8, 2.98, 3.01, 0.21, 0.212, '6aa86a')                             # the power light
cable([(AX, 2.86, ZB - 0.05), (-9.6, 2.86, ZB - 0.05), (-9.6, 2.1, ZB - 0.05)], r=0.028, col='cfcab8')   # taped pipe
blob(-9.6, 2.08, ZB - 0.01, 0.07, 0.07, 0.02, 'a8a088')                                    # the hole, patched
cable([(AX + 0.1, 2.78, ZB - 0.08), (AX + 0.12, 2.3, ZB - 0.03), (AX + 0.3, 1.2, ZB - 0.02)], r=0.008, col='9a9a92')   # drain
cable([(AX + 0.88, 3.02, ZB - 0.02), (AX + 1.0, TOP - 0.03, ZB - 0.02)], clips=0.2)

# the far end wall: one big flat screen on a bracket, its power lead hanging to a socket and the aerial cable run up
# the wall and out through the window's frame
TZ0, TZ1, TY0, TY1 = 0.9, 2.12, 1.92, 2.62                                                   # a 55-inch set
onwall(1.4, 1.62, 2.1, 2.44, 0, 0.09, '2a2a2a', end=True)                                    # the bracket
onwall(TZ0, TZ1, TY0, TY1, 0.09, 0.14, '161616', end=True)
GLOW.append((onwall(TZ0 + 0.02, TZ1 - 0.02, TY0 + 0.03, TY1 - 0.02, 0.14, 0.143, '3e7a3a', end=True), '3e7a3a', 1.0))
onwall(TZ0 + 0.02, TZ1 - 0.02, TY1 - 0.12, TY1 - 0.02, 0.143, 0.145, '4e5a4e', end=True)    # the far stand
onwall(2.24, 2.33, 1.28, 1.37, 0, 0.03, WHITE, end=True)                                     # the socket
onwall(2.27, 2.3, 1.36, TOP, 0, 0.02, WHITE, end=True)                                       # trunking up from it
onwall(2.265, 2.305, 1.29, 1.33, 0.03, 0.06, '2a2a2a', end=True)                            # the plug
cable([(XE + 0.1, TY0, 1.95), (XE + 0.07, 1.62, 2.02), (XE + 0.05, 1.45, 2.22), (XE + 0.05, 1.31, 2.285)])   # power
cable([(XE + 0.1, TY0, 1.8), (XE + 0.08, 1.72, 1.76), (XE + 0.06, 1.66, 1.86), (XE + 0.1, TY0, 1.9)])        # slack
cable([(XE + 0.1, TY1, 1.0), (XE + 0.02, TY1 + 0.12, 0.95), (XE + 0.02, 2.98, 0.95), (XE + 0.02, 2.98, 0.66),
       (XE - 0.04, 2.84, 0.62)], r=0.007, clips=0.25)                                       # aerial, out by the window

# ---------------------------------------------------------------------------------------------------------------------
# the customer side: a few plain steel tables with plastic chairs that do not match
rch = random.Random(17)


def chair(x, z, turn):
    """A moulded plastic chair facing `turn` degrees (0 faces -z)."""
    t = math.radians(turn)
    col = rch.choice(['e8e6dc', 'e8e6dc', 'e8e6dc', 'b8302a', '3a6a4a'])

    def at(u, v):
        return x + u * math.cos(t) + v * math.sin(t), z - u * math.sin(t) + v * math.cos(t)
    for u, v in ((-0.22, -0.2), (0.22, -0.2), (-0.2, 0.2), (0.2, 0.2)):
        px, pz = at(u, v)
        qx, qz = at(u * 0.9, v * 0.9)
        rod((qx, 0.43, qz), (px, 0, pz), 0.024, col, seg=8)
    box(x - 0.23, x + 0.23, 0.41, 0.45, z - 0.22, z + 0.22, col, turn=turn)
    bx, bz = at(0, 0.23)
    box(bx - 0.23, bx + 0.23, 0.45, 0.86, bz - 0.02, bz + 0.02, col, turn=turn)               # the back
    for u in (-0.24, 0.24):
        px, pz = at(u, 0.0)
        box(px - 0.025, px + 0.025, 0.62, 0.65, pz - 0.23, pz + 0.23, col, turn=turn)       # arms


def table(x, z, seats):
    for u, v in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):
        rod((x + u, 0, z + v), (x + u, 0.7, z + v), 0.015, STEEL, seg=8)
    box(x - 0.36, x + 0.36, 0.7, 0.73, z - 0.36, z + 0.36, rch.choice(['c8c4b0', 'a8b4b8']))
    for h in seats:
        a = math.radians(h)
        chair(x - 0.66 * math.sin(a), z + 0.66 * math.cos(a), h)


table(-5.2, -2.2, (0, 110, 220))
table(-8.0, -1.4, (30, 170, 280))
table(-2.6, -2.6, (60, 200))
cyl(-8.0, -1.4, 0.035, 0.73, 0.88, GLASS, r2=0.037)                                         # a highball left on the table

# ceiling fans in a row down the room over the bar, on downrods, sheet-metal blades caught mid-turn
for fx, fz, a0 in ((-0.2, 0.7, 10), (-3.4, 0.7, 35), (-6.8, 0.7, 60)):
    rod((fx, TOP, fz), (fx, 2.9, fz), 0.015, 'c8c4b8')
    cyl(fx, fz, 0.1, 2.78, 2.9, 'd8d4c8', r2=0.07)
    for i in range(3):
        a = a0 + i * 120
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        box(fx + 0.42 * c - 0.32, fx + 0.42 * c + 0.32, 2.82, 2.83, fz + 0.42 * s - 0.08, fz + 0.42 * s + 0.08, 'd8d4c8', turn=a)
    cable([(fx, TOP - 0.02, fz), (fx, TOP - 0.02, ZB - 0.02)], clips=0.4)

# ---------------------------------------------------------------------------------------------------------------------
# the bartender, where he works: behind the counter a few stools along, between it and the back-bar
WX, WZ = -2.55, 1.45
CAM = Cam(pos=(0, 1.2, 0), yaw=math.degrees(math.atan2(WX, WZ)), f=1300, cy=470)   # the visitor on his stool


def bartender(x, z, heading, look):
    """The kit's wooden mannequin as a bartender standing at (x, z), body facing `heading` (world direction):
    a glass held at his chest in his right hand, his left working a cloth round inside it; head towards `look`."""
    W = k.WOOD
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(math.atan2(heading[0], -heading[2]), 4, 'Z')

    def body(bx, by, bz):
        """A point in his own frame (x to his left, z ahead, y up), in the world."""
        v = m @ Vector((bx, -bz, by))
        return (v.x, v.z, v.y)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    before = set(k.scene.objects)
    blob(0, 1.24, 0, 0.2, 0.2, 0.12, W)                                     # chest, belly, pelvis
    blob(0, 1.08, 0, 0.17, 0.14, 0.11, W)
    blob(0, 0.97, 0, 0.17, 0.1, 0.11, W)
    for sd in (-1, 1):
        limb((sd * 0.1, 0.92, 0), (sd * 0.1, 0.5, -0.02), 0.065)
        limb((sd * 0.1, 0.5, -0.02), (sd * 0.1, 0.08, 0), 0.05)
        blob(sd * 0.1, 0.045, 0.04, 0.045, 0.045, 0.1, W)
    limb((0, 1.43, 0), (0, 1.52, -0.01), 0.037)
    for o in set(k.scene.objects) - before:
        o.data.transform(m)

    sh, el, hd = body(-0.19, 1.38, 0), body(-0.25, 1.12, 0.14), body(0.02, 1.24, 0.28)
    limb(sh, el, 0.046)
    limb(el, hd, 0.039)
    blob(*hd, 0.045, 0.05, 0.045, W)
    cyl(*body(0.07, 0, 0.29)[::2], 0.033, 1.22, 1.37, GLASS, r2=0.037)                    # the highball, at his chest
    sh, el, hd = body(0.19, 1.38, 0), body(0.25, 1.17, 0.2), body(0.08, 1.43, 0.29)
    limb(sh, el, 0.046)
    limb(el, hd, 0.039)
    blob(*hd, 0.045, 0.04, 0.045, W)
    blob(*body(0.07, 1.38, 0.29), 0.052, 0.035, 0.052, 'f4f1ea')                         # the cloth, bunched into it
    blob(*body(0.13, 1.27, 0.31), 0.03, 0.11, 0.015, 'f4f1ea')                           # and its tail hanging down

    hx, hy, hz = x, 1.63, z                                                 # head, nose and eyes towards `look`
    blob(hx, hy, hz, 0.078, 0.105, 0.088, W)
    blob(hx + look[0] * 0.088, hy - 0.015, hz + look[2] * 0.088, 0.02, 0.028, 0.02, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.08, hy + 0.015, hz + ez * 0.08, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - look[0] * 0.03, hy + 0.045, hz - look[2] * 0.03, 0.08, 0.07, 0.086, '1e1a16')   # close-cropped hair


if not os.environ.get('EMPTY'):
    THEME = os.environ['THEME']
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
    assert (beat['pose'], beat['look']) == ('polish', 'camera'), beat
    tocam = Vector((-WX, 0, -WZ)).normalized()
    face = (Vector((0, 0, -1)) * 0.35 + tocam * 0.65).normalized()         # from the counter, turned most of the way to us
    bartender(WX, WZ, (face.x, 0, face.z), (tocam.x, 0, tocam.z))
    light('AREA', (WX + 1.4, 2.2, WZ - 1.6), 12, aim=(WX, 1.4, WZ), size=1.5)   # a soft fill from the visitor's side


def glow(scene, *_):
    """Just before the shaded pass: the tubes, the TV and the day beyond the end window lit from within, the sun warm
    and low."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        mat = bpy.data.materials.new('glow')
        em = mat.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        mat.node_tree.links.new(em.outputs[0], mat.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(mat)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5, k.rgb('ffd49a')[:3]
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.08, 0.085, 0.09, 1)   # a dim room


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=(-0.5, 0.22, -0.8))
