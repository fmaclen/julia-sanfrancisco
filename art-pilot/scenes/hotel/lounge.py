"""Hotel, lobby lounge: the house detective in a wing armchair, watching the entrance over the top of his newspaper.

The visitor walks into the lobby of an older grand hotel on a sunny afternoon and stops just inside the entrance.
Across the lobby, in the lounge, the house detective, a man in his fifties in a rumpled suit, sits in a wing armchair
turned towards the entrance. Both hands hold an open broadsheet up at chest height; his eyes and brow show above its
top edge, and they are on the visitor, suspicious.

The lobby is laid out the way one is used. Tall windows down the street wall on the left, heavy drapes tied back at
their sides, pale sheers drawn across the glass; the far wall carries the reception desk on the right, the wall
behind it panelled in dark wood with a key board, pigeonholes, the back-office door, and a wall clock among small
framed photographs over them; left of it an arched opening into the dim corridor to the lifts, a big landscape
painting over a sofa left of that. Two rows of square columns carry the ceiling; big potted palms stand at the
desk's end and between the windows. The lounge is clusters of leather armchairs and low tables, each on its own rug, a shaded
table lamp or a standing lamp at each. His cluster: his wing chair with a side table at his left hand (the lamp, a cup
and saucer), a low table before him with an ashtray, a club chair at its one end and a sofa at the other, all on
one rug laid square to the floor tiles. Nearest the entrance, another cluster the visitor stands behind: the back of
one of its armchairs, and a potted palm whose fronds hang across the view.

The camera is the visitor, standing, eye 1.6 m, just inside the entrance, looking across the lobby into the corner
where the window wall meets the far wall (corner: the window wall runs away on the left, the far wall away to the
right). He sits 5.5 m off, in front of the arched opening, so his head is seen against the chair's wings and the
dim corridor. The near palm's fronds and the armchair back frame the picture from the edges, clear of his face.

Warm afternoon sun from the upper left pours through the tall windows and lays long barred shafts across the stone
floor, the rugs and the chairs, up to his feet. Shaded table lamps and a standing lamp glow at the clusters; the lamp
at his side lights his face a little more than the lobby around him.

Run for the latin-america theme by layout.py: this is its own set. EMPTY=1 in the environment renders the lobby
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
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

THEME = os.environ['THEME']
EMPTY = bool(os.environ.get('EMPTY'))
k.start(11)

# the lobby: x right along the entrance wall, z away from it, y up; the window wall at x 0, the far wall at z ZA
ZA, XR, TOP = 16.0, 17.0, 5.2
FLOOR, JOINT_, WALL, PANEL, TRIM, CORNICE = 'd9ccb4', 'b3a58a', 'e8dcc4', '6a4a30', '4e3522', 'f0e8d6'
LEATHER, VELVET, RUG, RUG2, BORDER, BRASS = '6e2e24', '4f5e3c', '7a2e2a', '2f4a5a', 'c8a86a', 'c9a227'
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


def mesh(faces, col):
    """One object from faces given as lists of world points."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return k.obj(bm, col)


def slab(pts, x0, x1, col):
    """A flat piece standing in a y-z plane: the outline `pts` of (z, y) points, from x0 to x1 thick (a wing)."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x0, z, y)) for z, y in pts])
    top = bmesh.ops.extrude_face_region(bm, geom=[face])['geom']
    bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=[v for v in top if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, col)


def cut(target, *cutters):
    """Cut the cutters out of `target` (an arch); the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def place(before, x, z, heading):
    """Set everything made since `before`, built facing -z round the origin, at (x, z) facing `heading` degrees
    (0: away from the entrance, 90: towards +x, 180: towards the entrance)."""
    a = math.radians(heading)
    hx, hz = math.sin(a), math.cos(a)                    # the facing direction; local -z maps onto it
    m = Matrix(((-hz, -hx, 0, x), (hx, -hz, 0, z), (0, 0, 1, 0), (0, 0, 0, 1)))
    for o in set(k.scene.objects) - before:
        if o.type == 'MESH':
            o.data.transform(m)
        else:
            o.location = m @ o.location


# ---------------------------------------------------------------------------------------------------------------------
# furniture, each built facing -z round the origin and then placed
def club_chair(col=LEATHER, w=0.42):
    """A leather club armchair: a deep seat, low rolled arms, a low back, on short legs."""
    for x in (-w + 0.05, w - 0.05):
        for z in (-0.35, 0.35):
            cyl(x, z, 0.025, 0, 0.1, '2a1a12', seg=8)
    box(-w, w, 0.1, 0.42, -0.4, 0.4, col)
    box(-w + 0.12, w - 0.12, 0.42, 0.5, -0.42, 0.25, col)            # the seat cushion
    for sd in (-1, 1):
        box(min(sd * w, sd * (w - 0.12)), max(sd * w, sd * (w - 0.12)), 0.1, 0.62, -0.42, 0.4, col)
        rod((sd * (w - 0.06), 0.62, -0.42), (sd * (w - 0.06), 0.62, 0.4), 0.06, col)
    box(-w, w, 0.1, 0.82, 0.25, 0.42, col)                          # the back
    rod((-w, 0.82, 0.335), (w, 0.82, 0.335), 0.085, col)


def wing_chair(col=VELVET):
    """A wing armchair: a tall back with a rounded top, wings forward either side of the head, rolled arms, short
    turned legs."""
    for x in (-0.35, 0.35):
        for z in (-0.3, 0.3):
            cyl(x, z, 0.03, 0, 0.12, '3a2616', r2=0.02, seg=8)
    box(-0.4, 0.4, 0.12, 0.42, -0.34, 0.36, col)
    box(-0.28, 0.28, 0.42, 0.5, -0.36, 0.22, col)                    # the seat cushion
    for sd in (-1, 1):
        box(min(sd * 0.28, sd * 0.4), max(sd * 0.28, sd * 0.4), 0.12, 0.6, -0.34, 0.36, col)
        rod((sd * 0.34, 0.62, -0.36), (sd * 0.34, 0.62, 0.3), 0.065, col)
        slab([(0.34, 0.6), (-0.1, 0.62), (-0.16, 0.78), (-0.09, 1.02), (0.06, 1.16), (0.34, 1.2)],
             min(sd * 0.34, sd * 0.41), max(sd * 0.34, sd * 0.41), col)   # the wing
    box(-0.4, 0.4, 0.12, 1.18, 0.22, 0.38, col)                       # the back
    rod((-0.4, 1.18, 0.3), (0.4, 1.18, 0.3), 0.08, col)


def sofa(col=LEATHER, w=0.95):
    """A three-seat leather sofa, rolled arms and a low back."""
    for x in (-w + 0.05, w - 0.05):
        for z in (-0.33, 0.33):
            cyl(x, z, 0.025, 0, 0.1, '2a1a12', seg=8)
    box(-w, w, 0.1, 0.42, -0.4, 0.4, col)
    for i in range(3):
        x0 = -w + 0.14 + i * (2 * w - 0.28) / 3
        box(x0 + 0.01, x0 + (2 * w - 0.28) / 3 - 0.01, 0.42, 0.5, -0.42, 0.25, col)
    for sd in (-1, 1):
        box(min(sd * w, sd * (w - 0.14)), max(sd * w, sd * (w - 0.14)), 0.1, 0.62, -0.42, 0.4, col)
        rod((sd * (w - 0.07), 0.62, -0.42), (sd * (w - 0.07), 0.62, 0.4), 0.065, col)
    box(-w, w, 0.1, 0.82, 0.25, 0.42, col)
    rod((-w, 0.82, 0.335), (w, 0.82, 0.335), 0.085, col)


def low_table(w=0.5, d=0.3, h=0.42, top='3a2618'):
    """A low table: a dark wooden top on four legs."""
    box(-w, w, h - 0.05, h, -d, d, top)
    box(-w + 0.04, w - 0.04, h - 0.12, h - 0.05, -d + 0.04, d - 0.04, '4a3220')
    for x in (-w + 0.06, w - 0.06):
        for z in (-d + 0.06, d - 0.06):
            box(x - 0.025, x + 0.025, 0, h - 0.05, z - 0.025, z + 0.025, '2e1e12')


def side_table(r=0.24, h=0.6):
    """A round side table on a pedestal and a round foot."""
    cyl(0, 0, r, h - 0.035, h, '4a3220', seg=32)
    cyl(0, 0, 0.035, 0.05, h - 0.035, '3a2618', seg=12)
    cyl(0, 0, 0.18, 0, 0.05, '3a2618', seg=24)


def table_lamp(y0, shade='f2e2bc', base='b8a078', energy=35):
    """A table lamp standing at the origin on a surface at y0: a turned base, a stem and a pleated drum shade, lit."""
    cyl(0, 0, 0.07, y0, y0 + 0.02, BRASS, seg=16)
    blob(0, y0 + 0.13, 0, 0.075, 0.11, 0.075, base)
    rod((0, y0 + 0.2, 0), (0, y0 + 0.36, 0), 0.012, BRASS)
    GLOW.append((cyl(0, 0, 0.17, y0 + 0.3, y0 + 0.52, shade, r2=0.12, seg=24), shade, 1.6))
    light('POINT', (0, y0 + 0.4, 0), energy, size=0.1)


def floor_lamp(energy=45):
    """A standing lamp: a round foot, a brass pole and a drum shade at head height, lit."""
    cyl(0, 0, 0.16, 0, 0.03, '3a3a36', seg=24)
    rod((0, 0.03, 0), (0, 1.45, 0), 0.015, BRASS)
    GLOW.append((cyl(0, 0, 0.23, 1.35, 1.65, 'f2e2bc', r2=0.18, seg=24), 'f2e2bc', 1.6))
    light('POINT', (0, 1.5, 0), energy, size=0.12)


def rug(w, d, col, border=BORDER):
    """A rug on the floor: a field inside a border."""
    box(-w, w, 0, 0.012, -d, d, border)
    box(-w + 0.12, w - 0.12, 0.012, 0.016, -d + 0.12, d - 0.12, col)


def palm(x, z, height, rng, fronds=9, pot='8a5a3a', pot_h=0.55, pot_r=0.32):
    """A kentia palm in a big pot: slender stems rise from the pot and arch over, leaflets hanging from both sides."""
    cyl(x, z, pot_r * 0.75, 0, pot_h, pot, r2=pot_r, seg=24)
    cyl(x, z, pot_r + 0.02, pot_h - 0.05, pot_h, pot, seg=24)
    cyl(x, z, pot_r - 0.02, pot_h, pot_h + 0.01, '3a2a1e', seg=24)          # the soil
    leaf = []
    for i in range(fronds):
        ang = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / fronds
        rise = math.radians(rng.uniform(52, 75))
        L = height * rng.uniform(0.7, 1.0)
        dx, dz = math.cos(ang), math.sin(ang)
        pts = []
        for j in range(13):
            t = j / 12
            h = L * t * math.cos(rise)
            y = pot_h + L * t * math.sin(rise) - L * 0.55 * t * t
            pts.append((x + dx * h, y, z + dz * h))
        for a, b in zip(pts, pts[1:]):
            rod(a, b, 0.008, '5a6a2a', seg=6)
        for j in range(4, 12):                                      # leaflets hanging from both sides of the midrib
            p, q = Vector(pts[j]), Vector(pts[j + 1])
            along = (q - p).normalized()
            side = Vector((-dz, 0, dx))
            n = 0.3 * (1 - abs(j - 7.5) / 6)
            for sd in (-1, 1):
                tip = p + side * sd * n * 0.9 + Vector((0, -n * 0.8, 0)) + along * 0.05
                leaf.append((tuple(p), tuple(p + along * 0.07), tuple(tip)))
    mesh(leaf, '3f6a2e')


def frame_picture(x0, x1, y0, y1, z, face, col, blocks):
    """A painting in a gilt frame hung flat on a wall at z, facing `face` (-1: towards -z), with a few blocks of
    colour for a landscape: nothing readable."""
    box(x0, x1, y0, y1, z + face * 0.05, z, 'b08a3a')
    box(x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, z + face * 0.055, z + face * 0.05, col)
    for a0, a1, b0, b1, c in blocks:
        box(x0 + (x1 - x0) * a0, x0 + (x1 - x0) * a1, y0 + (y1 - y0) * b0, y0 + (y1 - y0) * b1, z + face * 0.06, z + face * 0.055, c)


# ---------------------------------------------------------------------------------------------------------------------
# the floor: pale stone slabs, 80 cm, a dark border round the room; the ceiling and its cornice
box(-0.5, XR, -0.05, 0, -1, ZA + 0.5, FLOOR)
for i in range(0, int(ZA / 0.8) + 1):
    box(0, XR, 0, 0.002, i * 0.8 - 0.006, i * 0.8 + 0.006, JOINT_)
for i in range(0, int(XR / 0.8) + 1):
    box(i * 0.8 - 0.006, i * 0.8 + 0.006, 0, 0.002, -1, ZA, JOINT_)
box(0, XR, 0.002, 0.003, ZA - 0.5, ZA, '6a5a48')
box(0, 0.5, 0.002, 0.003, -1, ZA, '6a5a48')
box(-0.5, XR, TOP, TOP + 0.2, -1, ZA + 0.5, CORNICE)

# the window wall on the left: tall windows between piers, each glazed with sash bars and a pale sheer across it,
# heavy drapes tied back at its sides under a pelmet
WINZ, WW, SILL, HEAD = (2.5, 5.6, 8.7, 11.8, 14.6), 0.8, 0.55, 4.3
box(-0.5, 0, 0, SILL, -1, ZA, WALL)
box(-0.5, 0, HEAD, TOP, -1, ZA, WALL)
edges = [-1] + [z for c in WINZ for z in (c - WW, c + WW)] + [ZA]
for z0, z1 in zip(edges[::2], edges[1::2]):
    box(-0.5, 0, SILL, HEAD, z0, z1, WALL)
for c in WINZ:
    GLOW.append((box(-0.46, -0.44, SILL, HEAD, c - WW, c + WW, 'fbf2e0'), 'fbf2e0', 1.5))
    GLOW[-1][0].visible_shadow = False                                   # the sheer lets the sun through
    box(-0.34, -0.3, SILL, HEAD, c - 0.03, c + 0.03, 'efe8da')           # the sash bars cast the barred patches
    for y in (1.5, 2.45, 3.4):
        box(-0.34, -0.3, y - 0.03, y + 0.03, c - WW, c + WW, 'efe8da')
    box(-0.5, 0.06, SILL - 0.06, SILL, c - WW - 0.05, c + WW + 0.05, CORNICE)   # the sill
    box(0, 0.22, HEAD, HEAD + 0.35, c - WW - 0.4, c + WW + 0.4, '5a2226')        # the pelmet
    for sd in (-1, 1):                                                   # a drape tied back each side
        zc = c + sd * (WW + 0.2)
        for f in range(3):
            cyl(0.1, zc + sd * (f - 1) * 0.1, 0.08, 0, HEAD + 0.05, '6e2a2e', seg=10)
        box(0.02, 0.2, 1.1, 1.16, zc - 0.2, zc + 0.2, BRASS)              # its tie-back

# the far wall: panelled below a dado, a cornice; an arched opening into the corridor to the lifts
far = box(-0.5, XR, 0, TOP, ZA, ZA + 0.4, WALL)
ARCH = (3.7, 5.7)
cut(far, box(ARCH[0], ARCH[1], -0.1, 2.9, ZA - 0.1, ZA + 0.5, '000000'),
    rod(((ARCH[0] + ARCH[1]) / 2, 2.9, ZA - 0.1), ((ARCH[0] + ARCH[1]) / 2, 2.9, ZA + 0.5), (ARCH[1] - ARCH[0]) / 2,
        '000000', seg=48))
box(ARCH[0] - 0.4, ARCH[1] + 0.4, 0, TOP, ZA + 3.0, ZA + 3.3, 'a89c86')     # the corridor: its far wall, dim
box(ARCH[0] - 0.4, ARCH[0] - 0.1, 0, TOP, ZA + 0.4, ZA + 3.0, 'b3a78f')
box(ARCH[1] + 0.1, ARCH[1] + 0.4, 0, TOP, ZA + 0.4, ZA + 3.0, 'b3a78f')
box(ARCH[0] - 0.1, ARCH[1] + 0.1, TOP - 0.3, TOP, ZA + 0.4, ZA + 3.0, 'b3a78f')
box(ARCH[0] - 0.4, ARCH[1] + 0.4, -0.05, 0.001, ZA, ZA + 3.3, '9a8c74')
for x in (ARCH[0] - 0.15, ARCH[1]):                                      # the arch's moulded jambs
    box(x, x + 0.15, 0, 2.9, ZA - 0.05, ZA, CORNICE)
far_panels = [(0, ARCH[0] - 0.15), (ARCH[1] + 0.15, XR)]
for x0, x1 in far_panels:
    box(x0, x1, 0, 1.05, ZA - 0.04, ZA, PANEL)                          # wainscot
    box(x0, x1, 1.05, 1.1, ZA - 0.06, ZA, TRIM)                          # dado rail
    x = x0 + 0.6
    while x < x1 - 0.8:
        box(x, x + 0.9, 0.2, 0.9, ZA - 0.05, ZA - 0.04, '7a5638')      # raised panels
        x += 1.2
    box(x0, x1, TOP - 0.35, TOP, ZA - 0.2, ZA, CORNICE)
box(0, 0.04, 0, 0.15, -1, ZA, TRIM)                                       # skirting under the windows
box(-0.5, XR + 0.4, 0, TOP, -1.4, -1, WALL)                                # the entrance wall and the right wall,
box(XR, XR + 0.4, 0, TOP, -1, ZA, WALL)                                    # both out of frame

# square columns in two rows, each on a plinth under a moulded capital, carrying beams across the ceiling
COLS = [(4.5, z) for z in (4.2, 8.4, 12.6)] + [(12.5, z) for z in (4.2, 8.4, 12.6)]
for x, z in COLS:
    box(x - 0.4, x + 0.4, 0, 0.35, z - 0.4, z + 0.4, 'c8bca4')
    box(x - 0.3, x + 0.3, 0.35, TOP - 0.45, z - 0.3, z + 0.3, 'e6dcc6')
    box(x - 0.42, x + 0.42, TOP - 0.45, TOP - 0.3, z - 0.42, z + 0.42, CORNICE)
    box(x - 0.36, x + 0.36, TOP - 0.3, TOP, z - 0.36, z + 0.36, CORNICE)
for x in (4.5, 12.5):
    box(x - 0.3, x + 0.3, TOP - 0.45, TOP, -1, ZA, CORNICE)

# the reception desk across the far wall on the right: a panelled counter with a marble top, a brass bell, a small
# shaded lamp; a palm at its right end
D0, D1, DZ = 7.2, 11.0, ZA - 1.6                                         # its ends, and its front
box(D0, D1, 0, 0.1, DZ + 0.08, DZ + 0.7, '2e1e12')
box(D0, D1, 0.1, 1.05, DZ, DZ + 0.7, '5a3a24')
box(D0 - 0.03, D1 + 0.03, 1.05, 1.1, DZ - 0.05, DZ + 0.72, 'e8e2d6')
for x in [D0 + 0.1 + i * (D1 - D0 - 0.2) / 6 for i in range(6)]:
    box(x + 0.06, x + (D1 - D0 - 0.2) / 6 - 0.06, 0.22, 0.92, DZ - 0.01, DZ, '6e4a2e')
for x in (D0, D1 - 0.08):                                                # its returns to the wall
    box(x, x + 0.08, 0.1, 1.05, DZ + 0.7, ZA, '5a3a24')
cyl(D0 + 1.1, DZ + 0.2, 0.05, 1.1, 1.112, '4a4a4a', seg=16)
blob(D0 + 1.1, 1.112, DZ + 0.2, 0.045, 0.04, 0.045, 'd8b04a')
before = set(k.scene.objects)
table_lamp(1.1, energy=25)
place(before, D1 - 0.5, DZ + 0.3, 180)

# behind the desk the wall is panelled in dark wood to the height of the doors. On it, left to right: a board of keys
# on hooks, pigeonholes for the post, the door to the back office; above them, on one line, small framed photographs
# of the hotel either side of a wall clock
P0, P1, PT, PZ = D0 - 0.25, D1 + 0.25, 3.45, ZA - 0.08                     # the panelling, and its face
box(P0, P1, 0, PT, PZ, ZA, '5e3e26')
box(P0 - 0.05, P1 + 0.05, PT, PT + 0.15, PZ - 0.06, ZA, TRIM)             # its cornice
x = P0 + 0.12
while x < P1 - 0.3:                                                       # tall raised panels
    box(x, x + 0.5, 1.15, PT - 0.12, PZ - 0.01, PZ, '6e4a2e')
    x += 0.62
box(7.2, 7.95, 1.45, 2.35, PZ - 0.03, PZ, '3a2616')                       # the key board: two rows of hooks, keys
for j, n in ((0, 6), (1, 5)):
    for i in range(n):
        hx, hy = 7.3 + i * 0.11 + j * 0.055, 2.25 - j * 0.42
        rod((hx, hy, PZ - 0.03), (hx, hy + 0.01, PZ - 0.07), 0.007, BRASS)
        if (i * 3 + j) % 4 != 1:
            rod((hx, hy - 0.005, PZ - 0.06), (hx, hy - 0.08, PZ - 0.06), 0.005, BRASS)
            blob(hx, hy - 0.16, PZ - 0.06, 0.02, 0.07, 0.014, '8a2f2a')
x0, x1, y0, y1, cols, rows = 8.2, 9.9, 1.3, 2.5, 7, 4                    # the pigeonholes, a few with post in
box(x0, x1, y0, y1, PZ - 0.02, PZ, '3a2616')
for i in range(cols + 1):
    xx = x0 + i * (x1 - x0) / cols
    box(xx - 0.015, xx + 0.015, y0, y1, PZ - 0.28, PZ - 0.02, '7a5232')
for j in range(rows + 1):
    yy = y0 + j * (y1 - y0) / rows
    box(x0 - 0.015, x1 + 0.015, yy - 0.015, yy + 0.015, PZ - 0.28, PZ - 0.02, '7a5232')
for i, j in ((0, 2), (1, 0), (2, 3), (3, 1), (4, 1), (5, 3), (6, 0), (2, 1)):
    xx, yy = x0 + (i + 0.5) * (x1 - x0) / cols, y0 + j * (y1 - y0) / rows + 0.015
    box(xx - 0.08, xx + 0.08, yy, yy + 0.03, PZ - 0.24, PZ - 0.08, 'f4f1ea')
box(10.15, 11.05, 0, 2.3, PZ - 0.03, PZ, TRIM)                             # the office door in its frame
box(10.22, 10.98, 0, 2.23, PZ - 0.05, PZ - 0.03, '7a5232')
for y in (0.25, 1.3):
    box(10.32, 10.88, y, y + 0.8, PZ - 0.06, PZ - 0.05, '8a6040')
blob(10.3, 1.05, PZ - 0.08, 0.03, 0.03, 0.03, BRASS)
cx, cy_ = (x0 + x1) / 2, 2.95                                             # the wall clock: a brass rim, a pale face,
rod((cx, cy_, PZ), (cx, cy_, PZ - 0.07), 0.24, BRASS, seg=32)             # two hands and no numerals
rod((cx, cy_, PZ - 0.07), (cx, cy_, PZ - 0.08), 0.2, 'f2ead6', seg=32)
rod((cx, cy_, PZ - 0.085), (cx - 0.07, cy_ + 0.1, PZ - 0.085), 0.01, '1e1a16')
rod((cx, cy_, PZ - 0.09), (cx + 0.15, cy_ - 0.03, PZ - 0.09), 0.007, '1e1a16')
for fx0, fx1, fy0, fy1, pic in ((7.25, 7.7, 2.7, 3.2, 'b8a888'), (7.85, 8.35, 2.78, 3.12, '9a9a90'),
                                (9.85, 10.2, 2.72, 3.18, 'a89878'), (10.35, 10.95, 2.76, 3.14, 'b0a890')):
    box(fx0, fx1, fy0, fy1, PZ - 0.03, PZ, '2a1a10')                      # photographs: a dark frame, a pale mount,
    box(fx0 + 0.04, fx1 - 0.04, fy0 + 0.04, fy1 - 0.04, PZ - 0.035, PZ - 0.03, 'e8e0cc')   # a faded print
    box(fx0 + 0.09, fx1 - 0.09, fy0 + 0.09, fy1 - 0.09, PZ - 0.04, PZ - 0.035, pic)
for x in (6.6, 13.2):                                                    # wall lights either side of the desk
    box(x - 0.06, x + 0.06, 2.2, 2.4, ZA - 0.03, ZA, BRASS)
    rod((x, 2.3, ZA - 0.03), (x, 2.36, ZA - 0.18), 0.012, BRASS)
    GLOW.append((cyl(x, ZA - 0.2, 0.06, 2.34, 2.52, 'f2e2bc', r2=0.1, seg=16), 'f2e2bc', 1.6))
    light('POINT', (x, 2.45, ZA - 0.25), 15, size=0.1)

# left of the arch: a sofa against the far wall under a big landscape, a palm at the arch, a standing lamp
frame_picture(0.9, 3.1, 1.6, 3.2, ZA, -1, 'b8a078',
              [(0, 1, 0, 0.4, '8a6a3a'), (0, 1, 0.4, 0.55, '6a7a5a'), (0.55, 0.9, 0.3, 0.6, '5a4a3a'), (0, 1, 0.55, 1, 'd8c8a0')])
before = set(k.scene.objects)
sofa()
place(before, 2.0, ZA - 0.5, 180)
before = set(k.scene.objects)
low_table(0.55, 0.3)
place(before, 2.0, ZA - 1.5, 180)
before = set(k.scene.objects)
floor_lamp()
place(before, 3.3, ZA - 0.45, 180)
rp = random.Random(4)
palm(D1 + 0.75, ZA - 0.7, 2.4, rp)                                        # at the desk's end
palm(0.7, 4.05, 2.6, rp)                                                  # between two windows

# by the windows: two armchairs face to face across a low table on a rug, a table lamp on the table between them
before = set(k.scene.objects)
rug(1.3, 1.1, RUG2)
place(before, 1.9, 10.2, 0)
for hz, hd in ((9.4, 0), (11.0, 180)):
    before = set(k.scene.objects)
    club_chair('7a3a28')
    place(before, 1.9, hz, hd)
before = set(k.scene.objects)
low_table(0.35, 0.3, h=0.5)
place(before, 1.9, 10.2, 90)
before = set(k.scene.objects)
table_lamp(0.5, energy=25)
place(before, 1.75, 10.25, 90)

# his cluster, in the lounge between the column rows, laid out square to the room and facing the entrance: a rug,
# a low table with an ashtray, his wing chair at its head (turned a little towards the entrance), a side table at
# its left hand with a table lamp, a cup and saucer; a club chair at the table's one end and a sofa at the other,
# facing each other across it
SEAT, HEAD_ = (8.9, 7.9), 172                                             # the wing chair, and the way it faces
a = math.radians(HEAD_)
FX, FZ = math.sin(a), math.cos(a)                                        # facing
LX, LZ = -FZ, FX                                                         # to its left hand


def local(u, v):
    """The world (x, z) u metres to the chair's left and v metres ahead of it."""
    return SEAT[0] + u * LX + v * FX, SEAT[1] + u * LZ + v * FZ


def grid(u, v):
    """The world (x, z) u metres towards +x of his seat and v metres towards the entrance: the group's square frame."""
    return SEAT[0] + u, SEAT[1] - v


before = set(k.scene.objects)
rug(1.65, 1.3, RUG)
place(before, *grid(0.1, 0.85), 180)
before = set(k.scene.objects)
wing_chair()
place(before, *SEAT, HEAD_)
before = set(k.scene.objects)
side_table(0.2)
cyl(0.08, 0.1, 0.07, 0.6, 0.61, 'f4f1ea', seg=20)                           # saucer and cup
cyl(0.08, 0.1, 0.04, 0.61, 0.67, 'f4f1ea', r2=0.045, seg=16)
place(before, *local(0.66, 0.05), HEAD_)
before = set(k.scene.objects)
table_lamp(0.6, energy=40)
place(before, *local(0.62, -0.08), HEAD_)
before = set(k.scene.objects)
low_table(0.38, 0.3)
cyl(0.15, 0.05, 0.08, 0.42, 0.45, '8a8f94', r2=0.07, seg=20)                 # a heavy glass ashtray
place(before, *grid(0.1, 1.05), 180)
before = set(k.scene.objects)
club_chair()
place(before, *grid(-1.3, 1.1), 90)
before = set(k.scene.objects)
sofa()
place(before, *grid(1.5, 1.05), 270)

# nearest the entrance, the cluster the visitor stands behind: an armchair with its back to him, a palm beside it
CAM_AT = (11.5, 3.0)                                                      # where the visitor stands, just inside


# ---------------------------------------------------------------------------------------------------------------------
def detective(look):
    """The kit's mannequin seated in the wing chair (built facing -z at the origin), both hands holding an open
    newspaper up at chest height, its top edge just under his eyes; his head faces `look` (local direction)."""
    W, J = k.WOOD, k.JOINT

    def limb(p, q, r):
        rod(p, q, r, W, r2=r * 0.85)
        blob(*p, r * 1.3, r * 1.3, r * 1.3, J)

    blob(0, 0.58, 0.08, 0.17, 0.1, 0.13, W)                                 # pelvis, belly, chest: sitting back
    blob(0, 0.74, 0.1, 0.16, 0.13, 0.11, W)
    blob(0, 0.9, 0.12, 0.2, 0.18, 0.12, W)
    for sd in (-1, 1):
        limb((sd * 0.1, 0.55, 0.05), (sd * 0.13, 0.55, -0.36), 0.068)      # thighs along the seat
        limb((sd * 0.13, 0.55, -0.36), (sd * 0.14, 0.1, -0.42), 0.052)      # shins down to the floor
        rod((sd * 0.14, 0.045, -0.4), (sd * 0.15, 0.045, -0.55), 0.045, W)
    limb((0, 1.06, 0.14), (0, 1.13, 0.13), 0.035)                           # neck
    hx, hy, hz = 0, 1.24, 0.12
    blob(hx, hy, hz, 0.075, 0.105, 0.085, W)
    lk = Vector(look).normalized()
    blob(hx + lk.x * 0.085, hy - 0.015, hz + lk.z * 0.085, 0.02, 0.028, 0.02, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = lk.x * c - lk.z * s, lk.x * s + lk.z * c
        blob(hx + ex * 0.078, hy + 0.015, hz + ez * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lk.x * 0.03, hy + 0.035, hz - lk.z * 0.03, 0.08, 0.08, 0.088, '7a746c')   # short greying hair

    # the newspaper: a broadsheet opened out, its fold standing towards the visitor, the pages angled back to
    # his hands; its top edge under his eyes, its foot on his knees
    top, foot, zf, ze, hw = hy - 0.035, 0.6, -0.34, -0.22, 0.4
    pts = [(-hw, ze), (0, zf), (hw, ze)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        mesh([[(x0, foot, z0), (x1, foot, z1), (x1, top, z1 + 0.04), (x0, top, z0 + 0.04)]], 'e8e2d0')
    for (u0, u1, v0, v1) in ((0.12, 0.8, 0.62, 0.9), (0.15, 0.55, 0.3, 0.55), (0.62, 0.85, 0.1, 0.55)):   # a photo,
        for side in (-1, 1):                                                                             # columns
            def q(u, v):
                x = side * hw * u
                z = zf + (ze - zf) * u - 0.004
                return (x, foot + (top - foot) * v, z + 0.04 * v)
            mesh([[q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)]], '9a968c' if v1 > 0.8 else 'b8b4a8')
    for sd in (-1, 1):                                                      # arms: elbows on the chair's arms, hands
        sh, el = (sd * 0.2, 1.0, 0.12), (sd * 0.33, 0.72, -0.02)           # gripping the paper's outer edges
        wr = (sd * 0.37, 0.93, ze - 0.02)
        limb(sh, el, 0.045)
        limb(el, wr, 0.038)
        blob(sd * (hw - 0.01), 0.95, ze - 0.03, 0.035, 0.055, 0.045, W)


cam_dx, cam_dz = CAM_AT[0] - SEAT[0], CAM_AT[1] - SEAT[1]
if not EMPTY:
    assert (json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]['look']) == 'camera'
    before = set(k.scene.objects)
    # his look, turned from the chair's facing onto the visitor, in the chair's own frame (x to its left, -z ahead)
    lx = cam_dx * LX + cam_dz * LZ
    lz = -(cam_dx * FX + cam_dz * FZ)
    detective((lx, 0, lz))
    place(before, *SEAT, HEAD_)

# the camera: the visitor just inside the entrance, looking at the middle of him
D = math.hypot(cam_dx, cam_dz)
YAW = math.degrees(math.atan2(-cam_dx, -cam_dz))
MID = 0.98                                                                 # his visible middle: head top to paper foot
CAM = Cam(pos=(CAM_AT[0], 1.6, CAM_AT[1]), yaw=YAW, f=1300, cy=round(385 - 1300 * (1.6 - MID) / D))
C, S = math.cos(CAM.yaw), math.sin(CAM.yaw)


def at(u, v):
    """The world (x, z) u metres right of and v metres ahead of the visitor."""
    return CAM_AT[0] + u * C + v * S, CAM_AT[1] - u * S + v * C


before = set(k.scene.objects)
club_chair()
place(before, *at(1.3, 2.0), YAW + 10)
palm(*at(-1.9, 2.4), 2.7, random.Random(8), fronds=11, pot='3a3a36', pot_h=0.7, pot_r=0.38)

light('AREA', (SEAT[0] + 1.5, 2.6, SEAT[1] - 2.0), 12, aim=(SEAT[0], 1.0, SEAT[1]), size=1.5)   # soft fill


def glow(scene, *_):
    """Just before the shaded pass: shades and sheers lit from within, the stone floor polished, the sun warm, low."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.09, 0.085, 0.08, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5, k.rgb('ffd49a')[:3]


bpy.app.handlers.render_pre.append(glow)
sx, sz = -math.cos(math.radians(22)), -math.sin(math.radians(22))       # low: the shafts reach across the lobby
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(sx * 0.94, 0.34, sz * 0.94))
