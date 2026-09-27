"""Library, archive basement: the archivist up her rolling ladder in the one open aisle of the compact shelving,
pulling a box off a high shelf, seen from the aisle's mouth.

A woman in her fifties in a cardigan and white cotton gloves stands on the third tread of a steel rolling ladder in
the open aisle. She faces the shelves on her right (the viewer's right), a grey record carton half pulled out of the
top compartment: her right glove grips its near end, her left is slid under it to take its weight. She looks down at
the visitor below, over her right shoulder.

The basement is laid out the way compact storage works. Double-sided shelving ranges, 5.4 m long, stand side by side
on wheeled carriages that roll sideways on steel rails set into the concrete floor; all are wound together but one
aisle, opened by turning the hand-wheels on the ranges' end panels. The open aisle's two faces are shelved seven high
with what an archive keeps: grey document boxes on end, bigger record cartons, bundles of files tied with tape and
tall ledgers, in uneven runs with gaps. Past the ranges' far ends, the basement's painted block wall with a conduit
and a humidity gauge. Bare concrete ceiling, a sprinkler pipe across it, and twin-tube fluorescent battens in rows
running with the ranges.

The camera is the visitor at the aisle's mouth, 1.0 m above the floor (a low eye, looking up at her), frontal down the
aisle (yaw 0): the aisle's two shelf faces run straight away to a vanishing point below her, the end panels with their
hand-wheels flank the mouth outside the phone strips. Her middle, head top to knee, sits on the jig's middle line
(horizon moved down with frame.Cam's cy, so the ceiling shows above her).

Light is the fluorescent battens only, cool: the one above her, a little to her left, is full on and lights her face
and the carton; the next one along the aisle is failing, one tube out and the other a dim glow. The shelves sit in
their own shadow under each shelf above, the far end of the aisle falls into gloom, and a soft fill from the visitor's
side keeps her face readable.

Run for the mediterranean theme by layout.py: this is its own set. EMPTY=1 in the environment renders the aisle
without her, the carton pushed home on its shelf.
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
GLOW = []                                     # (object, colour, strength): lit from within at render time
SLABS = {}                                    # colour: boxes, built as one object each (thousands of files)

k.start(41)
A = 0.475                                     # the open aisle: x from -A to A
RD, GAP = 0.6, 0.03                           # a double-sided range's depth, and the gap between wound-together ranges
ZL = 5.4                                      # the ranges run from their end panels at z 0 to z ZL, six 0.9 m bays
ZW, TOP = 6.0, 2.75                           # the back wall, the ceiling
LV = [0.14 + i * 0.31 for i in range(8)]      # shelf tops, bottom to the top cap: seven compartments
FLOOR, RAIL, CEIL, WALL = 'a3a29a', 'c4c8c8', 'b4b4ae', 'b9bdb2'
STEEL, PANEL, TRIM, DARK = '96938a', '6f7c78', '5e6664', '3a3c3c'
GREYS = ['8a8c88', '94968f', '7f827e', '9c9c96', '868983']
BUFF = ['b89c72', 'a88c64']
FOLDERS = ['d8c8a0', 'c8b48a', 'e0d4b4', 'b8a888', 'c4c8b8']
LEDGERS = ['5a2a22', '2e3a2e', '3a3228', '6b4a2a', '2a3040']


def light(kind, at, energy, col='e8f0ff', aim=None, size=0.1, size_y=None, shadow=True):
    """A light at world point `at`; areas aim at a point, rectangular when `size_y` is given (along the world z)."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
        if size_y:
            data.shape, data.size_y = 'RECTANGLE', size_y
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def slab(x0, x1, y0, y1, z0, z1, col):
    """A box added to its colour's object (see build_slabs)."""
    SLABS.setdefault(col, []).append((x0, x1, y0, y1, z0, z1))


def build_slabs():
    for col, boxes in SLABS.items():
        bm = bmesh.new()
        for x0, x1, y0, y1, z0, z1 in boxes:
            vs = bmesh.ops.create_cube(bm, size=1)['verts']
            bmesh.ops.scale(bm, vec=(x1 - x0, z1 - z0, y1 - y0), verts=vs)
            bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (z0 + z1) / 2, (y0 + y1) / 2), verts=vs)
        k.obj(bm, col)


# ---------------------------------------------------------------------------------------------------------------------
# the basement: sealed concrete floor with the carriage rails set across it, bare concrete ceiling, painted block walls
box(-8, 8, -0.05, 0, -4, ZW, FLOOR)
RAILS = (0.35, 1.95, 3.55, 5.05)              # under each range, square across the aisles
for z in RAILS:
    box(-8, 8, 0, 0.008, z - 0.03, z + 0.03, RAIL)
    box(-8, 8, 0, 0.003, z - 0.06, z + 0.06, '8a8a84')                               # its steel bed plate
box(-8, 8, TOP, TOP + 0.2, -4, ZW, CEIL)
box(-8, 8, 0, TOP, ZW, ZW + 0.2, WALL)
for i in range(int(TOP / 0.2)):                                                       # block courses
    slab(-8, 8, i * 0.2 - 0.004, i * 0.2 + 0.004, ZW - 0.002, ZW, 'a8aca2')
box(-8, 8, 0, 0.12, ZW - 0.01, ZW, '6e726c')                                         # a dark painted plinth
for x in (-8.2, 8):
    box(x, x + 0.2, 0, TOP, -4, ZW, WALL)
box(-8, 8, 0, TOP, -4.2, -4, WALL)

# overhead: a sprinkler main across the room, and the rows of twin-tube battens running with the ranges, every 2.4 m
# across; the one over the open aisle's far half is failing (one tube out, one dim)
for z in (1.2, 4.6):
    rod((-8, TOP - 0.12, z), (8, TOP - 0.12, z), 0.04, '8a8e90')
    for x in (-5.4, -3.0, -0.6, 1.8, 4.2):                                          # hangers
        rod((x, TOP - 0.12, z), (x, TOP, z), 0.008, '6a6e70')
rod((-8, TOP - 0.05, 3.0), (8, TOP - 0.05, 3.0), 0.012, '9a9c98')                    # conduit to the battens


def batten(x, z0, z1, state):
    """A ceiling batten along z with two bare tubes under it: state 'on', 'failing' or 'off'."""
    box(x - 0.05, x + 0.05, TOP - 0.06, TOP, z0, z1, 'e6e6e0')
    for sd in (-1, 1):
        tube = rod((x + sd * 0.025, TOP - 0.075, z0 + 0.04), (x + sd * 0.025, TOP - 0.075, z1 - 0.04), 0.013, 'dde4ea')
        if state == 'on':
            GLOW.append((tube, 'eef4ff', 6))
        elif state == 'failing' and sd < 0:
            GLOW.append((tube, 'c8d4e0', 0.8))
            for e in (z0 + 0.04, z1 - 0.12):                                          # blackened ends
                rod((x - 0.025, TOP - 0.075, e), (x - 0.025, TOP - 0.075, e + 0.08), 0.0135, '4a4c4e')


for x in (-2.85, -0.45, 1.95):
    for j, z0 in enumerate((-1.7, 0.3, 2.3, 4.3)):                                 # the first over the main aisle
        failing = x == -0.45 and j == 3
        batten(x, z0, z0 + 1.5, 'failing' if failing else 'on')
        energy = 6 if failing else 75 if (x, j) == (-0.45, 2) else 8
        light('AREA', (x, TOP - 0.1, z0 + 0.75), energy, aim=(x, 0, z0 + 0.75), size=0.12, size_y=1.4)

# the back wall past the ranges' far ends: a conduit down to a switch box, and the humidity gauge an archive keeps
rod((-1.3, TOP, ZW - 0.03), (-1.3, 1.35, ZW - 0.03), 0.014, '9a9c98')
box(-1.37, -1.23, 1.2, 1.35, ZW - 0.06, ZW, '9a9c98')
rod((0.62, 1.46, ZW), (0.62, 1.46, ZW - 0.03), 0.08, '5a5c5a', seg=24)
rod((0.62, 1.46, ZW - 0.03), (0.62, 1.46, ZW - 0.035), 0.068, 'e8e6de', seg=24)


# ---------------------------------------------------------------------------------------------------------------------
# the ranges, wound together but for the one open aisle: each a steel double-sided shelving run on its carriage,
# closed at the aisle end by a panel carrying its hand-wheel
def spans(side):
    """The x spans of the ranges on one side of the open aisle (side -1: left, 1: right), nearest first."""
    out = []
    for i in range(6):
        a = A + i * (RD + GAP)
        out.append((a, a + RD) if side > 0 else (-a - RD, -a))
    return out


def wheel(x, y, z, r):
    """A range's hand-wheel on its end panel, facing the aisle end: hub, three spokes, a rim and a spinner knob."""
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.014, major_segments=40, minor_segments=8,
                                     location=(x, z - 0.09, y), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.color = k.rgb('2e3032')
    rod((x, y, z), (x, y, z - 0.1), 0.035, '3a3c3e')                                 # the shaft and hub
    for a in (90, 210, 330):
        t = math.radians(a)
        rod((x, y, z - 0.09), (x + r * math.cos(t), y + r * math.sin(t), z - 0.09), 0.011, '3a3c3e')
    t = math.radians(30)
    kx, ky = x + r * math.cos(t), y + r * math.sin(t)
    rod((kx, ky, z - 0.09), (kx, ky, z - 0.19), 0.018, '1e2022')                     # the spinner knob


for side in (-1, 1):
    for i, (x0, x1) in enumerate(spans(side)):
        box(x0 + 0.03, x1 - 0.03, 0.01, 0.12, 0.02, ZL - 0.02, DARK)                  # the carriage
        b0, b1 = (x0, x1) if i else ((x0 + 0.3, x1) if side > 0 else (x0, x1 - 0.3))   # the open aisle's faces are
        box(b0, b1, 0.12, LV[-1] + 0.04, 0.02, ZL - 0.02, STEEL)                      # shelved below; the rest a block
        box(x0 - 0.01, x1 + 0.01, 0.03, LV[-1] + 0.08, -0.04, 0.02, PANEL)            # the end panel
        box(x0 - 0.012, x1 + 0.012, LV[-1] + 0.05, LV[-1] + 0.08, -0.045, 0.02, TRIM)
        box(x0 - 0.012, x1 + 0.012, 0.03, 0.1, -0.045, 0.02, TRIM)
        c = (x0 + x1) / 2
        box(c - 0.07, c + 0.07, 1.55, 1.64, -0.05, -0.04, 'e4e2d8')                   # a blank card in its holder
        box(c - 0.08, c + 0.08, 1.54, 1.545, -0.052, -0.04, TRIM)
        wheel(c, 1.05, -0.04, 0.17)

# the open aisle's two faces, shelved seven high, each bay filled on its own in uneven runs with gaps
ra = random.Random(7)
BZ = 3.05                                     # her carton: in the top compartment of the right face, bay four


def face(side, rng):
    """The shelved half of the range facing the open aisle, its shelf fronts at x = side * A."""
    def s(d0, d1, y0, y1, z0, z1, col):
        """A box d0..d1 deep from the shelf front, into the range."""
        a, b = side * (A + d0), side * (A + d1)
        slab(min(a, b), max(a, b), y0, y1, z0, z1, col)

    s(0.29, 0.3, LV[0], LV[-1], 0.02, ZL - 0.02, '6e6c64')                            # the divider down its middle
    for y in LV:
        s(0, 0.3, y - 0.02, y, 0.02, ZL - 0.02, STEEL)                                # shelves
        s(0, 0.005, y - 0.045, y, 0.02, ZL - 0.02, 'a4a096')                          # their folded front lips
    for i in range(7):
        z = 0.02 + i * 0.9
        s(0, 0.3, LV[0], LV[-1], max(0.02, z - 0.012), min(ZL - 0.02, z + 0.012), STEEL)   # uprights between bays
    for lo, hi in zip(LV, LV[1:]):
        room = hi - lo - 0.025
        for bay in range(6):
            z, end = 0.035 + bay * 0.9, 0.005 + (bay + 1) * 0.9
            while z < end - 0.05:
                kind = rng.choices(('box', 'carton', 'bundle', 'ledger', 'gap'), (8, 2, 2, 1.2, 1.1))[0]
                if kind == 'gap':
                    z += rng.uniform(0.1, 0.35)
                elif kind == 'box':                                                   # a run of document boxes on end
                    col = rng.choice(GREYS if rng.random() < 0.8 else BUFF)
                    h = min(room, rng.choice((0.25, 0.26, 0.27)))
                    for _ in range(rng.randint(2, 7)):
                        w = rng.choice((0.1, 0.12, 0.13))
                        if z + w > end:
                            break
                        s(0.02, 0.27, lo, lo + h, z, z + w - 0.004, col)
                        s(0.015, 0.02, lo + h - 0.07, lo + h - 0.045, z + w / 2 - 0.03, z + w / 2 + 0.03, '4a4a46')  # hand-hole
                        z += w
                    z += 0.005
                elif kind == 'carton':                                                # a record carton, lid on
                    w, h = 0.38, min(room, 0.25)
                    if z + w > end:
                        z += 0.05
                        continue
                    col = rng.choice(GREYS + BUFF)
                    s(0.02, 0.29, lo, lo + h - 0.03, z, z + w - 0.005, col)
                    s(0.012, 0.29, lo + h - 0.03, lo + h, z, z + w - 0.005, col)       # the lid, a shade proud
                    z += w + 0.01
                elif kind == 'bundle':                                                # files stacked flat, tied up
                    w = rng.uniform(0.24, 0.34)
                    if z + w > end:
                        z += 0.05
                        continue
                    y = lo
                    for _ in range(rng.randint(2, 5)):
                        t = rng.uniform(0.02, 0.05)
                        if y + t > lo + room:
                            break
                        s(0.03, 0.26, y, y + t, z + rng.uniform(0, 0.02), z + w - rng.uniform(0, 0.02), rng.choice(FOLDERS))
                        y += t
                    s(0.025, 0.265, lo, y + 0.003, z + w / 2 - 0.012, z + w / 2 + 0.012, rng.choice(('e8e0cc', 'a0392a', 'e8e0cc')))
                    z += w + 0.02
                else:                                                                 # tall ledgers on end
                    for _ in range(rng.randint(2, 6)):
                        w = rng.uniform(0.04, 0.07)
                        if z + w > end:
                            break
                        h = room - rng.uniform(0.0, 0.03)
                        s(0.03, 0.27, lo, lo + h, z, z + w - 0.003, rng.choice(LEDGERS))
                        s(0.028, 0.03, lo + h * 0.12, lo + h * 0.18, z, z + w - 0.003, 'c8b890')   # a leather band
                        z += w
                    z += 0.01


for side in (-1, 1):
    face(side, ra)
# her carton's slot in the top compartment of the right face, cleared of whatever the fill put there
for col, boxes in SLABS.items():
    boxes[:] = [b for b in boxes if not (b[0] > 0 and b[2] >= LV[6] - 0.001 and b[3] <= LV[7] - 0.02
                                        and b[5] > BZ - 0.21 and b[4] < BZ + 0.21)]

# her carton: a buff record carton in the top compartment; pulled half out into the aisle while she takes it down
CW, CD, CH = 0.38, 0.3, 0.25
pull = 0 if EMPTY else 0.16
cx0 = A + 0.01 - pull
box(cx0, cx0 + CD, LV[6], LV[6] + CH - 0.03, BZ - CW / 2, BZ + CW / 2, 'b89c72')
box(cx0 - 0.008, cx0 + CD, LV[6] + CH - 0.03, LV[6] + CH, BZ - CW / 2 - 0.004, BZ + CW / 2 + 0.004, 'b89c72')
box(cx0 - 0.004, cx0, LV[6] + 0.1, LV[6] + 0.14, BZ - 0.04, BZ + 0.04, '4a4a46')          # its hand-hole

# ---------------------------------------------------------------------------------------------------------------------
# her rolling ladder: a steel step ladder on casters, parked in the aisle, climbing away from the mouth; five
# perforated treads, the top one a platform, a handrail up each side
RISE, GO, LW = 0.24, 0.25, 0.52
LX, LZ0 = -0.08, BZ - 0.1 - 2.5 * GO           # centred in the aisle, its third tread abreast of her carton
TREADS = [(LZ0 + (i + 0.5) * GO, RISE * (i + 1)) for i in range(5)]
ZT = LZ0 + 5 * GO + 0.15                        # the platform's back edge
for i, (z, y) in enumerate(TREADS):
    z1 = ZT if i == 4 else z + GO / 2 + 0.02
    box(LX - LW / 2, LX + LW / 2, y - 0.03, y, z - GO / 2, z1, 'a8aca8')
    box(LX - LW / 2 + 0.02, LX + LW / 2 - 0.02, y - 0.002, y + 0.001, z - GO / 2 + 0.02, z1 - 0.02, '8a8e8c')  # perforated
for sd in (-1, 1):
    x = LX + sd * (LW / 2 + 0.015)
    rod((x, 0.08, LZ0), (x, TREADS[-1][1], ZT - 0.2), 0.02, '9a9e9c')               # the stringers
    rod((x, 0.08, ZT), (x, TREADS[-1][1], ZT), 0.02, '9a9e9c')                      # the back legs
    rod((x, 0.12, LZ0 + 0.05), (x, 0.12, ZT), 0.015, '9a9e9c')                      # the base rail
    rod((x, 0.95, LZ0 + 0.04), (x, TREADS[-1][1] + 0.95, ZT - 0.25), 0.017, 'b0b4b2')   # the handrail
    rod((x, TREADS[-1][1] + 0.95, ZT - 0.25), (x, TREADS[-1][1] + 0.95, ZT), 0.017, 'b0b4b2')
    rod((x, 0.12, LZ0 + 0.04), (x, 0.95, LZ0 + 0.04), 0.017, 'b0b4b2')
    rod((x, TREADS[-1][1], ZT), (x, TREADS[-1][1] + 0.95, ZT), 0.017, 'b0b4b2')
    for z in (LZ0 + 0.06, ZT - 0.04):
        rod((x, 0.12, z), (x, 0.07, z), 0.012, DARK)
        k.wheel(x, z, 0.04, 0.025, '2a2a2a')
rod((LX - LW / 2, TREADS[-1][1] + 0.95, ZT), (LX + LW / 2, TREADS[-1][1] + 0.95, ZT), 0.017, 'b0b4b2')   # the top rail


# ---------------------------------------------------------------------------------------------------------------------
def archivist(foot, facing, look):
    """The kit's wooden mannequin as the archivist standing on a tread at world point `foot`, body facing `facing`
    (a level world direction), head towards `look`. Her right glove grips the near end of her carton, her left is slid
    under its overhang; white cotton gloves, greying hair pinned up at the back."""
    W = k.WOOD
    f = Vector(facing).normalized()
    lft = Vector((-f.z, 0, f.x))                                                    # her left

    def p(side, up, ahead):
        return tuple(Vector(foot) + lft * side + Vector((0, up, 0)) + f * ahead)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def part(c, across, up, deep, col=W):
        """A blob `across` wide side to side and `deep` front to back, turned to her facing."""
        o = blob(*c, deep, up, across, col)
        m = Matrix.Translation((c[0], c[2], c[1]))
        o.data.transform(m @ Matrix.Rotation(math.atan2(f.z, f.x), 4, 'Z') @ m.inverted())
        return o

    for sd in (-1, 1):                                                              # legs, feet flat on the tread
        limb(p(sd * 0.1, 0.92, 0), p(sd * 0.1, 0.5, 0.02), 0.065)
        limb(p(sd * 0.1, 0.5, 0.02), p(sd * 0.1, 0.08, 0), 0.05)
        part(p(sd * 0.1, 0.045, 0.04), 0.045, 0.045, 0.1)
    part(p(0, 0.97, 0), 0.17, 0.1, 0.11)                                            # pelvis, belly, chest
    part(p(0, 1.08, 0.02), 0.16, 0.14, 0.11)
    part(p(0, 1.24, 0.05), 0.2, 0.2, 0.12)
    near, under = (cx0 + 0.05, LV[6] + 0.12, BZ - CW / 2 - 0.035), (cx0 + 0.08, LV[6] - 0.03, BZ + 0.06)
    for sd, hand, bulk in ((-1, near, (0.03, 0.05, 0.045)), (1, under, (0.05, 0.028, 0.045))):
        sh = p(sd * 0.2, 1.4, 0.05)
        mid = (Vector(sh) + Vector(hand)) / 2
        el = tuple(mid + lft * sd * 0.08 + Vector((0, -0.08, 0)))
        limb(sh, el, 0.045)
        limb(el, hand, 0.038)
        blob(*hand, *bulk, 'f2f0ea')                                                # cotton gloves
    limb(p(0, 1.44, 0.05), p(0, 1.52, 0.04), 0.035)                                 # neck
    h = Vector(p(0, 1.62, 0.03))
    lk = Vector(look).normalized()
    blob(*h, 0.075, 0.105, 0.085, W)                                                # head, nose and eyes towards look
    blob(*(h + lk * 0.085 + Vector((0, -0.015, 0))), 0.02, 0.028, 0.02, W)
    hz = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s_ = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s_) / hz, (lk.x * s_ + lk.z * c) / hz
        blob(h.x + ex * hz * 0.078, h.y + lk.y * 0.078 + 0.015, h.z + ez * hz * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    back = Vector((lk.x, 0, lk.z)).normalized()
    blob(*(h - back * 0.03 + Vector((0, 0.035, 0))), 0.082, 0.085, 0.086, '6e645c')   # greying hair, drawn back
    blob(*(h - back * 0.1 + Vector((0, 0.03, 0))), 0.05, 0.055, 0.045, '6e645c')      # pinned up at the back
    return h


beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('ladder-pull', 'down'), beat
FOOT = (LX + 0.02, TREADS[2][1], TREADS[2][0])   # on the third tread
TURN = 10                                     # facing the shelf, turned this far back towards the aisle mouth
FACE = (math.cos(math.radians(TURN)), 0, -math.sin(math.radians(TURN)))
D, EYE, MID, F = 5.0, 1.0, 1.9, 1250          # the camera: 5 m back, eye 1 m up; MID goes on the jig's middle line
AIM_X = 0.15                                  # between her face and the carton
CAM = Cam(pos=(AIM_X, EYE, FOOT[2] - D), yaw=0, f=F, cy=round(397 + F * (MID - EYE) / D))
if not EMPTY:
    hx, hy, hz = FOOT[0], FOOT[1] + 1.62, FOOT[2]
    tocam = Vector((CAM.pos[0] - hx, CAM.pos[1] - hy, CAM.pos[2] - hz)).normalized()
    level = Vector((tocam.x, 0, tocam.z)).normalized()
    head = (Vector(FACE) * 0.3 + level * 0.7).normalized()
    archivist(FOOT, FACE, (head.x, tocam.y, head.z))
    light('AREA', (AIM_X + 0.4, 1.4, FOOT[2] - 2.5), 18, col='f0f4ff', aim=(FOOT[0], 2.2, FOOT[2]), size=1.2,
          shadow=False)                                                              # a soft fill on her face

build_slabs()


def glow(scene, *_):
    """Just before the shaded pass: the tubes lit from within, no sun (a basement), a dim cool ambient."""
    if bpy.context.view_layer.material_override:
        return
    scene.eevee.fast_gi_distance = 1.2
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    bpy.data.lights['sun'].energy = 0
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.06, 0.07, 1)


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.5, 0.8, 0.2))
