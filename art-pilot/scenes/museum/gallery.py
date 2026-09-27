"""Museum, mediterranean theme: the gallery guard in the doorway, bored with her phone, seen by a visitor coming through.

Run by layout.py when THEME is mediterranean. The room is hung first, as a curator would with nobody in it; the guard
and then the camera come after (EMPTY=1 in the environment renders the room without her).

An antiquities gallery: a long room of plain plaster walls and pale stone floor under a skylight, a doorway in its
long wall into the next gallery. Everything on the walls hangs on one line, centres 1.5 m up, spaced evenly. Right of
the doorway: the room's small blank name plaque, a weathered stone relief fragment on brackets, a framed painting,
then glass vitrines standing out from the wall with terracotta pots and amphorae inside, a painting on the bare wall
between them, nothing hung above a case. A visitors' bench stands out on the floor facing the first case. Left of the
doorway, on the same rhythm: a small glass wall case of clay oil lamps, then paintings, and the guard's plain chair
against the wall by the door. Through the doorway the next gallery: a broken, eroded stone head on a small block on a
plinth out on its floor, and its far wall hung symmetrically on the same line and rhythm: a geometric mosaic panel in
the middle, a painting either side, then a small stone relief fragment either side.

The guard, a heavy-set woman in her fifties, stands in the doorway leaning back against its right-hand jamb, facing
across the opening, head bowed over the phone in her hands, its screen lighting her face faintly; her chair stands
empty. The camera is the visitor, walking in at eye height, placed and turned 35 degrees to the right (camera `right`)
so she is in the middle of the picture: the wall, the relief and the vitrines run diagonally away to the right. She
is seen standing and whole, her middle on the jig's middle line (horizon moved with frame.Cam's cy).

Soft daylight falls from the skylight overhead, warm and a little from the upper left, laying a pale band across the
floor; small warm spots light the exhibits, and a soft fill from the visitor's side keeps her a little brighter than
the room.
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

k.start(21)

# the room, in its own frame: the gallery's long wall has its face at z 0 and is 0.3 thick, the next gallery beyond
T = 0.3                                       # the wall's thickness
XL, XR, ZF, TOP = -4.5, 13.0, -7.0, 3.8       # the gallery: its ends, the wall behind the visitor, the ceiling
D0, D1, DH = -0.7, 0.7, 2.55                  # the doorway
NL, NR, ZN = -1.2, 6.2, 7.3                   # the next gallery: its side walls and far wall
HANG = 1.5                                    # the hanging line: every wall piece is centred this high
FLOOR, JOINT, WALL, WALL2, SKIRT = 'd9d0bf', 'b3a790', 'e6dccb', 'd9c9ad', '9a8c76'
STONE, CLAY, CLAY2, CLAY3 = 'c9bda6', 'b5623a', '9a4a2c', 'c98a5a'
FRAME, DECK, BASE, CARD = '4a4038', 'e4dccb', 'cfc5b3', 'f2ece0'
GLOW, PANES = [], []                          # lit from within at render time; glass, left out of the line art


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1, spot=None):
    """A lamp's light at world point `at`, casting no shadow; spots and areas aim at a point."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, False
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


def spot(x, y, z):
    """A small warm ceiling spot aimed at world point (x, y, z), from above and in front of it."""
    light('SPOT', (x - 0.3, TOP - 0.2, z - 1.4), 60, col='ffcf8a', aim=(x, y, z), spot=26)


def slab(outline, z0, z1, col):
    """A flat slab standing on a wall: the polygon `outline` (x, y) extruded from z0 to z1."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, z0, y)) for x, y in outline])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, z1 - z0, 0), verts=[v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, col)


def wall():
    """The gallery's long wall with the doorway through it, as one mesh whose faces are tiled in half-metre squares:
    one huge face lets the line art see through it."""
    xs = sorted({*(XL + 0.5 * i for i in range(int((XR - XL) / 0.5) + 1)), D0, D1, XR})
    ys = sorted({*(0.5 * i for i in range(int(TOP / 0.5) + 1)), DH, TOP})
    faces = []
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            if D0 <= x0 and x1 <= D1 and y1 <= DH:
                continue                                                                  # the doorway
            for z, flip in ((0, False), (T, True)):
                q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
                faces.append(q[::-1] if flip else q)
    for x in (D0, D1):                                                                    # the reveals, the soffit
        faces.append([(x, 0, 0), (x, 0, T), (x, DH, T), (x, DH, 0)])
    faces.append([(D0, DH, 0), (D1, DH, 0), (D1, DH, T), (D0, DH, T)])
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, WALL)


# ---------------------------------------------------------------------------------------------------------------------
# pots, as they stand in the cases
def amphora(x, z, y0, h, col):
    """A tall two-handled jar with a pointed foot, standing in a small iron ring stand."""
    blob(x, y0 + 0.52 * h, z, 0.19 * h, 0.3 * h, 0.19 * h, col)                       # the body
    cyl(x, z, 0.02 * h, y0, y0 + 0.3 * h, col, r2=0.12 * h)                            # the pointed foot
    cyl(x, z, 0.06 * h, y0 + 0.78 * h, y0 + h, col)                                    # the neck and its rim
    cyl(x, z, 0.08 * h, y0 + 0.96 * h, y0 + h, col)
    for sd in (-1, 1):
        rod((x + sd * 0.05 * h, y0 + 0.93 * h, z), (x + sd * 0.15 * h, y0 + 0.92 * h, z), 0.012 * h, col)
        rod((x + sd * 0.15 * h, y0 + 0.92 * h, z), (x + sd * 0.15 * h, y0 + 0.74 * h, z), 0.012 * h, col)
    cyl(x, z, 0.14 * h, y0 + 0.22 * h, y0 + 0.24 * h, '3a3430', seg=20)               # the stand's ring
    for a in (30, 150, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rod((x + 0.14 * h * c, y0 + 0.23 * h, z + 0.14 * h * s), (x + 0.17 * h * c, y0, z + 0.17 * h * s), 0.004, '3a3430')


def jar(x, z, y0, h, col, handle=False):
    """A round-bellied jar or jug, `h` tall."""
    blob(x, y0 + 0.42 * h, z, 0.36 * h, 0.42 * h, 0.36 * h, col)
    cyl(x, z, 0.14 * h, y0 + 0.75 * h, y0 + h, col, r2=0.18 * h)
    if handle:
        rod((x + 0.15 * h, y0 + 0.9 * h, z), (x + 0.36 * h, y0 + 0.6 * h, z), 0.03 * h, col)


def bowl(x, z, y0, r, col):
    cyl(x, z, r * 0.5, y0, y0 + r * 0.6, col, r2=r)


def vitrine(x0, x1, z0, z1, deck, top):
    """A freestanding glass case: a plain base up to `deck`, a glass hood to `top` framed in thin bronze edges, blank
    label cards along the front of the deck."""
    box(x0 + 0.04, x1 - 0.04, 0, 0.06, z0 + 0.04, z1 - 0.04, '6a6058')                 # the recessed kick
    box(x0, x1, 0.06, deck, z0, z1, BASE)
    box(x0 + 0.02, x1 - 0.02, deck, deck + 0.01, z0 + 0.02, z1 - 0.02, DECK)
    PANES.append(box(x0 + 0.005, x1 - 0.005, deck, top, z0 + 0.005, z1 - 0.005, 'dce8ea'))
    e = 0.012
    for x in (x0, x1):
        for z in (z0, z1):
            box(x - e, x + e, deck, top, z - e, z + e, FRAME)
    for y in (deck, top):
        for z in (z0, z1):
            box(x0, x1, y - e, y + e, z - e, z + e, FRAME)
        for x in (x0, x1):
            box(x - e, x + e, y - e, y + e, z0, z1, FRAME)
    for cx in (x0 + 0.2, x1 - 0.32):
        box(cx, cx + 0.1, deck + 0.01, deck + 0.03, z0 + 0.04, z0 + 0.1, CARD)


def painting(x0, x1, h, z, bands, frame='6b4a2e'):
    """A framed painting `h` tall, centred on the hanging line, on a wall facing the camera whose face is at `z`: a
    moulded frame round a canvas of soft colour bands, bottom to top (a plain landscape, nothing readable)."""
    y0, y1 = HANG - h / 2, HANG + h / 2
    box(x0, x1, y0, y1, z - 0.04, z, frame)
    y, u = y0 + 0.05, (y1 - y0 - 0.1) / sum(w for w, _ in bands)
    for w, col in bands:
        box(x0 + 0.05, x1 - 0.05, y, y + w * u, z - 0.045, z - 0.04, col)
        y += w * u
    spot((x0 + x1) / 2, HANG, z)


def case_of_pots(x0, x1, z0, z1, tall):
    """A vitrine standing 0.25 out from the wall with its pots: a tall one holds two amphorae and a jug on a glass
    shelf; a low one a cluster of jars and a bowl, a gap, a small amphora."""
    deck, top = (0.3, 1.95) if tall else (0.85, 1.55)
    vitrine(x0, x1, z0, z1, deck, top)
    zc = (z0 + z1) / 2
    if tall:
        amphora(x0 + 0.25, zc + 0.05, deck + 0.01, 0.88, CLAY2)
        amphora(x1 - 0.28, zc - 0.05, deck + 0.01, 0.66, CLAY)
        box(x0 + 0.03, x1 - 0.03, deck + 1.05, deck + 1.07, z0 + 0.03, z1 - 0.03, 'f0ece4')
        jar(x0 + 0.5, zc, deck + 1.07, 0.26, CLAY2, handle=True)
    else:
        jar(x0 + 0.24, zc + 0.06, deck + 0.01, 0.34, CLAY2)
        jar(x0 + 0.44, zc - 0.1, deck + 0.01, 0.2, CLAY3, handle=True)
        bowl(x0 + 0.62, zc + 0.1, deck + 0.01, 0.09, CLAY)
        amphora(x1 - 0.2, zc, deck + 0.01, 0.55, CLAY)
    spot((x0 + x1) / 2, deck + 0.3, zc)


# ---------------------------------------------------------------------------------------------------------------------
# the gallery: pale stone floor in big slabs, plaster walls with a low skirting, a ceiling with a long skylight
box(XL, XR, -0.05, 0, ZF, ZN, FLOOR)
for i in range(-6, 17):
    box(i * 0.8 - 0.006, i * 0.8 + 0.006, 0, 0.002, ZF, ZN, JOINT)
for i in range(-9, 8):
    box(XL, XR, 0, 0.002, i * 0.8 - 0.006, i * 0.8 + 0.006, JOINT)
ceiling = box(XL, XR, TOP, TOP + 0.2, ZF, 0, WALL)
cut(ceiling, box(XL + 1.5, XR - 1.0, TOP - 0.1, TOP + 0.4, ZF + 2.5, -0.6, '000000'))
sky = box(-30, 30, TOP + 4, TOP + 4.05, -20, ZN + 20, 'fff6e4')                       # the sky above the glass,
sky.visible_shadow = False                                                             # letting the sun through
GLOW.append((sky, 'fff6e4', 0.9))
wall()
for a, b in ((XL, D0 - 0.12), (D1 + 0.12, XR)):
    box(a, b, 0, 0.12, -0.015, 0, SKIRT)
box(XL - 0.2, XL, 0, TOP, ZF, 0, WALL)
box(XR, XR + 0.2, 0, TOP, ZF, 0, WALL)
for a, b in ((D0 - 0.12, D0), (D1, D1 + 0.12)):                                       # the doorway's plain stone surround
    box(a, b, 0, DH + 0.12, -0.02, 0, 'cbbfa8')
box(D0 - 0.12, D1 + 0.12, DH, DH + 0.12, -0.02, 0, 'cbbfa8')

# right of the doorway, on the hanging line and spaced evenly: the room's small blank name plaque, the relief, a
# painting; then the cases standing out from the wall, a painting on the bare wall between them
box(0.95, 1.07, HANG - 0.07, HANG + 0.07, -0.012, 0, '8a7a5a')
box(0.96, 1.06, HANG - 0.06, HANG + 0.06, -0.014, -0.012, 'b8a878')
R0, R1, RY0, RY1 = 1.55, 2.05, HANG - 0.26, HANG + 0.26                                 # the weathered relief fragment:
slab([(R0, RY0 + 0.04), (R0 + 0.2, RY0), (R1 - 0.08, RY0 + 0.02), (R1, RY0 + 0.14), (R1 - 0.03, RY1 - 0.1),
      (R1 - 0.14, RY1), (R0 + 0.06, RY1 - 0.02), (R0 + 0.02, RY1 - 0.16)], -0.09, -0.02, STONE)
RC = 'bfb298'                                                                            # a broken slab on two brackets,
box(R0 + 0.06, R1 - 0.14, RY1 - 0.08, RY1 - 0.04, -0.11, -0.09, RC)                     # a worn border moulding along
box(R0 + 0.04, R1 - 0.05, RY0 + 0.05, RY0 + 0.07, -0.11, -0.09, RC)                     # its top, a ground line and
for fx, h, arm in ((R0 + 0.12, 0.3, 1), (R0 + 0.24, 0.32, 0), (R0 + 0.36, 0.28, 1)):  # three worn figures walking
    g = RY0 + 0.07
    blob(fx, g + h * 0.62, -0.1, 0.03, h * 0.2, 0.012, RC)
    blob(fx + 0.005, g + h * 0.9, -0.1, 0.022, 0.027, 0.012, RC)
    for dx in (-0.018, 0.02):
        rod((fx, g + h * 0.45, -0.1), (fx + dx, g, -0.1), 0.01, RC)
    rod((fx, g + h * 0.75, -0.1), (fx + 0.05, g + h * (0.85 if arm else 0.55), -0.1), 0.009, RC)
for bx in (R0 + 0.14, R1 - 0.18):
    box(bx - 0.03, bx + 0.03, RY0 - 0.04, RY0, -0.11, 0, FRAME)
spot((R0 + R1) / 2, HANG, 0)
painting(2.55, 3.15, 0.6, 0, ((1, '9a8a6a'), (1, 'c8a878'), (2, 'b8c4c8')), frame='b8923a')
case_of_pots(3.65, 4.75, -0.85, -0.25, tall=False)
painting(5.25, 5.85, 0.8, 0, ((2, '7a6a4a'), (1, 'a88a5a'), (2, 'c8ccc0')))
case_of_pots(6.35, 7.15, -0.85, -0.25, tall=True)
painting(7.65, 8.45, 0.6, 0, ((1, '8a8a60'), (1, 'b89868'), (2, 'a8b8c0')))

# left of the doorway, on the same line and rhythm running the other way: a small glass wall case of clay oil lamps
# and a little jug, then two paintings; and the guard's plain wooden chair against the wall by the door
W0, W1, WY0, WY1 = D0 - 0.12 - 1.0, D0 - 0.12 - 0.5, HANG - 0.25, HANG + 0.25
box(W0, W1, WY0, WY0 + 0.04, -0.14, 0, BASE)                                             # its floor, its back
box(W0, W1, WY0, WY1, -0.01, 0, DECK)
PANES.append(box(W0 + 0.005, W1 - 0.005, WY0 + 0.04, WY1, -0.135, -0.01, 'dce8ea'))
for x in (W0, W1):                                                                        # its bronze sides and top,
    box(x - 0.01, x + 0.01, WY0, WY1, -0.15, 0, FRAME)                                    # the front framed round
box(W0, W1, WY1 - 0.01, WY1 + 0.01, -0.15, 0, FRAME)
box(W0, W1, WY0 + 0.03, WY0 + 0.05, -0.15, -0.13, FRAME)
for lx, col in ((W0 + 0.1, CLAY3), (W0 + 0.24, CLAY)):                                   # the oil lamps: a round body,
    blob(lx, WY0 + 0.06, -0.07, 0.045, 0.02, 0.035, col)                                 # a spout, a filling hole
    blob(lx + 0.05, WY0 + 0.06, -0.07, 0.02, 0.012, 0.015, col)
jar(W1 - 0.1, -0.07, WY0 + 0.04, 0.14, CLAY2, handle=True)
spot((W0 + W1) / 2, HANG, 0)
painting(W0 - 1.1, W0 - 0.5, 0.6, 0, ((2, '8a7a5a'), (1, 'b8a070'), (2, 'b4c0c4')))
painting(W0 - 2.2, W0 - 1.6, 0.8, 0, ((1, '9a8a6a'), (2, 'c8a878'), (2, 'b8c4c8')), frame='b8923a')
cx, cz = -1.4, -0.23                                                                     # a clear step from the door
for sx in (-0.2, 0.2):
    for sz in (-0.19, 0.19):
        box(cx + sx - 0.018, cx + sx + 0.018, 0, 0.44, cz + sz - 0.018, cz + sz + 0.018, '5a3a24')
    box(cx + sx - 0.018, cx + sx + 0.018, 0.44, 0.9, cz + 0.17, cz + 0.206, '5a3a24')    # back posts
box(cx - 0.23, cx + 0.23, 0.44, 0.47, cz - 0.22, cz + 0.22, '6b4a2e')                    # the seat
box(cx - 0.2, cx + 0.2, 0.7, 0.86, cz + 0.18, cz + 0.2, '6b4a2e')                        # the back rail

# a backless visitors' bench out on the open floor, facing the low case from a step back: a dark leather top on two
# plain steel end frames
B0, B1, BF, BB = 3.6, 4.8, -2.4, -2.0
box(B0, B1, 0.38, 0.45, BF, BB, '4a3a30')
for x in (B0 + 0.08, B1 - 0.12):
    box(x, x + 0.04, 0, 0.38, BF + 0.03, BB - 0.03, '6a6a66')

# ---------------------------------------------------------------------------------------------------------------------
# the next gallery through the doorway: the same floor, a warmer wall, open to its own skylight. A stone head on a
# plinth out on its floor with room all round; its far wall hung symmetrically on the same line and rhythm, a
# geometric mosaic panel in the middle, a painting either side, and beyond them a small stone relief fragment either
# side
box(NL, NR, TOP, TOP + 0.2, T, T + 1.3, WALL2)
box(NL, NR, 0, TOP, ZN, ZN + 0.2, WALL2)
box(NL, NR, 0, 0.12, ZN - 0.015, ZN, SKIRT)
box(NR, NR + 0.2, 0, TOP, T, ZN, WALL2)
box(NL - 0.2, NL, 0, TOP, T, ZN, WALL2)
def fragment(x, z):
    """The stone head as a broken fragment is mounted: a small dark block on the plinth, a short steel pin, and on it
    the head, snapped off at the neck along a jagged, slanting line. Its face (towards -z) is worn down to soft lumps,
    the nose broken off flat, and a big chunk is gone from the upper left of the skull, the side the visitor sees."""
    rng = random.Random(3)
    box(x - 0.07, x + 0.07, 1.15, 1.21, z - 0.07, z + 0.07, '6a6058')                    # the block
    rod((x, 1.21, z), (x, 1.26, z), 0.008, FRAME)                                         # the pin
    bm, n = bmesh.new(), 10                                                               # the neck's stump, its
    top, bot = [], []                                                                     # break a jagged ring
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dz = 0.055 * math.cos(a), 0.06 * math.sin(a)
        top.append(bm.verts.new((x + dx, z + dz, 1.37)))
        bot.append(bm.verts.new((x + dx, z + dz, 1.26 + 0.015 * math.cos(a) + (0.03 if i % 2 else 0)
                                 + rng.uniform(-0.008, 0.008))))
    mid = bm.verts.new((x, z, 1.27))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
        bm.faces.new((bot[j], bot[i], mid))
    bm.faces.new(top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k.obj(bm, STONE)
    bm = bmesh.new()                                                                      # the head, eroded: a sphere
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)                 # pushed in and out by soft
    lumps = [(Vector([rng.uniform(-1, 1) for _ in 'xyz']).normalized(), rng.uniform(-0.25, 0.25)) for _ in range(8)]
    lumps += [(Vector(d).normalized(), a) for d, a in (((0, -1, 0), -0.1),                # lumps; the face worn flat,
              ((0, -0.9, 0.35), 0.09), ((-0.5, -0.8, -0.1), 0.06), ((0.5, -0.8, -0.1), 0.06),   # brow, cheeks and
              ((0, -0.8, -0.55), 0.05))]                                                  # chin left as soft masses
    for v in bm.verts:
        u = v.co.normalized()
        v.co = u * (1 + sum(a * math.exp(-((u - d).length / 0.6) ** 2) for d, a in lumps))
    bmesh.ops.scale(bm, vec=(0.1, 0.11, 0.125), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(x, z, 1.43), verts=bm.verts)
    head = k.obj(bm, STONE)
    bm = bmesh.new()                                                                      # the chunk broken away: a
    for _ in range(16):                                                                   # rough ball of flat fracture
        d = Vector([rng.uniform(-1, 1) for _ in 'xyz']).normalized() * rng.uniform(0.09, 0.11)   # faces, off the upper
        bm.verts.new((x - 0.08 + d.x, z - 0.01 + d.y, 1.53 + d.z))                            # back left of the skull
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    cut(head, k.obj(bm, STONE))
    rod((x, 1.42, z - 0.085), (x, 1.4, z - 0.13), 0.024, STONE, r2=0.02, seg=5)           # the nose, broken off flat


px, pz = 1.3, 3.4
box(px - 0.2, px + 0.2, 0, 1.15, pz - 0.2, pz + 0.2, 'ece6da')                          # the plinth
fragment(px, pz)
spot(px, 1.4, pz)
MC = (NL + NR) / 2                                                                       # the far wall's middle
painting(MC - 1.7, MC - 1.1, 0.6, ZN, ((2, '8a8a60'), (1, 'b89868'), (3, 'a8b8c0')))
painting(MC + 1.1, MC + 1.7, 0.6, ZN, ((1, '9a8a6a'), (2, 'b8a070'), (2, 'b4c0c4')))
M0, M1, MY0, MY1 = MC - 0.6, MC + 0.6, HANG - 0.5, HANG + 0.5                                     # the mosaic: a red-brown border,
MX, MY = (M0 + M1) / 2, HANG                                                             # a thin dark line, a pale
box(M0, M1, MY0, MY1, ZN - 0.03, ZN, '8a3a2a')                                           # field with a big ochre
box(M0 + 0.08, M1 - 0.08, MY0 + 0.08, MY1 - 0.08, ZN - 0.035, ZN, '2e4a5a')             # lozenge, a dark eight-sided
box(M0 + 0.11, M1 - 0.11, MY0 + 0.11, MY1 - 0.11, ZN - 0.04, ZN, 'e8dcc4')              # centre, a small square in
hw, hh = (M1 - M0) / 2 - 0.13, (MY1 - MY0) / 2 - 0.13                                    # each corner
slab(((MX - hw, MY), (MX, MY + hh), (MX + hw, MY), (MX, MY - hh)), ZN - 0.042, ZN - 0.04, 'c89a50')
slab([(MX + 0.16 * math.cos(a) * 1.4, MY + 0.16 * math.sin(a)) for a in
      [math.radians(22.5 + 45 * i) for i in range(8)]], ZN - 0.044, ZN - 0.042, '5a3a2a')
for sx in (-1, 1):
    for sy in (-1, 1):
        qx, qy = MX + sx * (hw - 0.08), MY + sy * (hh - 0.07)
        box(qx - 0.04, qx + 0.04, qy - 0.04, qy + 0.04, ZN - 0.043, ZN, '2e4a5a')
spot(MX, HANG, ZN)
for c in (MC - 2.5, MC + 2.5):                                                           # the small relief fragments:
    slab([(c - 0.3, HANG - 0.3), (c + 0.22, HANG - 0.3), (c + 0.3, HANG - 0.18), (c + 0.28, HANG + 0.3),   # broken
          (c - 0.2, HANG + 0.3), (c - 0.3, HANG + 0.2)], ZN - 0.08, ZN, STONE)                              # slabs,
    box(c - 0.24, c + 0.2, HANG + 0.17, HANG + 0.22, ZN - 0.1, ZN - 0.08, 'bfb298')     # a worn moulding and a
    box(c - 0.2, c + 0.2, HANG - 0.1, HANG + 0.08, ZN - 0.095, ZN - 0.08, 'bfb298')     # worn carved band
    spot(c, HANG, ZN)


# ---------------------------------------------------------------------------------------------------------------------
def guard(x, z, tip=45):
    """The kit's wooden mannequin as a heavy-set woman, built facing -z with her back against a wall 0.26 behind her
    (+z): feet a little out from it, shoulders leaning on it. Both hands hold a phone at chest height, screen up; her
    head is bowed `tip` degrees over it. Then turned a quarter so she faces -x, her back on a wall at x + 0.26."""
    before = set(k.scene.objects)
    W = k.WOOD
    lean = 0.13                                                                          # back per metre of height

    def P(dx, y, dz):
        return (x + dx, y, z + dz + (y - 0.95) * lean)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(*P(0, 0.97, 0), 0.21, 0.11, 0.15, W)                                            # the hips, belly, chest
    blob(*P(0, 1.1, -0.04), 0.21, 0.15, 0.17, W)
    blob(*P(0, 1.26, 0), 0.23, 0.18, 0.15, W)
    for sd in (-1, 1):
        limb(P(sd * 0.11, 0.92, 0), P(sd * 0.12, 0.5, -0.02), 0.075)
        limb(P(sd * 0.12, 0.5, -0.02), P(sd * 0.13, 0.08, 0), 0.056)
        blob(*P(sd * 0.13, 0.045, -0.08), 0.05, 0.045, 0.1, W)
        limb(P(sd * 0.24, 1.4, 0.02), P(sd * 0.27, 1.13, -0.07), 0.05)                   # elbows at her sides,
        limb(P(sd * 0.27, 1.13, -0.07), P(sd * 0.06, 1.19, -0.32), 0.042)                 # forearms in to the phone
        blob(*P(sd * 0.05, 1.2, -0.33), 0.045, 0.04, 0.05, W)
    ph = P(0, 1.23, -0.34)
    box(ph[0] - 0.038, ph[0] + 0.038, ph[1], ph[1] + 0.012, ph[2] - 0.075, ph[2] + 0.075, '1e1e22')   # the phone
    GLOW.append((box(ph[0] - 0.033, ph[0] + 0.033, ph[1] + 0.012, ph[1] + 0.014, ph[2] - 0.07, ph[2] + 0.07, 'cfe0ff'),
                 'cfe0ff', 1.5))
    nb = P(0, 1.44, 0.02)
    limb(nb, (nb[0], nb[1] + 0.07, nb[2] - 0.04), 0.048)                                 # the neck, bent forward
    hx, hy, hz = nb[0], nb[1] + 0.15, nb[2] - 0.09
    head = blob(hx, hy, hz, 0.08, 0.105, 0.088, W)
    c = Matrix.Translation((hx, hz, hy))
    head.data.transform(c @ Matrix.Rotation(math.radians(tip), 4, 'X') @ c.inverted())    # tipped forward
    t = math.radians(tip)
    f, u = (0, -math.sin(t), -math.cos(t)), (0, math.cos(t), -math.sin(t))               # face forward, and up
    blob(hx, hy + f[1] * 0.09, hz + f[2] * 0.09, 0.02, 0.028, 0.02, W)
    for sd in (-1, 1):
        blob(hx + sd * 0.032, hy + f[1] * 0.07 + u[1] * 0.03, hz + f[2] * 0.07 + u[2] * 0.03, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx, hy + u[1] * 0.03 - f[1] * 0.03, hz + u[2] * 0.03 - f[2] * 0.03, 0.085, 0.09, 0.09, '4a3c34')   # dark hair
    blob(hx, hy - 0.02, hz + 0.1, 0.045, 0.045, 0.045, '4a3c34')                       # pulled back into a bun
    turn = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    for o in set(k.scene.objects) - before:
        o.data.transform(turn)
    return (x + (ph[2] - z), ph[1], z - (ph[0] - x))                                     # where the phone ends up


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('wall-phone', 'down'), beat
GX, GZ = D1 - 0.26, 0.05                      # the guard in the doorway, her back on its right-hand jamb
D = 4.6                                       # the camera: this far from her, turned 35 degrees right, looking at her
CAM = Cam(pos=(GX - D * math.sin(math.radians(35)), 1.6, GZ - D * math.cos(math.radians(35))), yaw=35, cy=180)
if not os.environ.get('EMPTY'):
    phone = guard(GX, GZ)
    light('POINT', (phone[0] - 0.05, phone[1] + 0.2, phone[2]), 0.6, col='cfe0ff', size=0.03)   # its glow on her face
    light('AREA', (GX - 1.6, 2.6, GZ - 2.6), 60, aim=(GX, 1.1, GZ), size=1.5)            # soft fill from the visitor's side


def glow(scene, *_):
    """Just before each pass: the glass shows only in the shaded pass. Before the shaded pass: the sky lit from
    within, the glass see-through, the daylight soft."""
    for o in PANES:
        o.hide_render = bool(bpy.context.view_layer.material_override)
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    g = bpy.data.materials.new('glass')
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = k.rgb('dce8ea'), 0.05
    b.inputs['Alpha'].default_value = 0.12
    for o in PANES:
        o.data.materials.clear()
        o.data.materials.append(g)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color, sun.angle = 4, k.rgb('fff0d8')[:3], math.radians(4)


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.4, 0.88, -0.25))
