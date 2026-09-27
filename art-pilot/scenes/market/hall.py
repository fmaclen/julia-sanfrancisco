"""Market, covered hall: the urchin on the crates behind a fruit and vegetable stall, seen by the detective who has
come down the service aisle and crouched to his level.

A rough lad of fifteen or sixteen in a stained hoodie sits on a stack of two empty produce crates against the back
of the stall, vaping. One foot is up on the crate with his forearm slung over that knee, the other leg dangles, and
a slim vape pen is held at his lips. He looks straight at the detective: cheeky, sizing
him up.

The hall is laid out the way a market hall works. The stalls stand in a long row, each a full bay 3.6 m wide on four
steel posts, its back towards the service aisle and its striped awning over the front, towards the far aisle. A
stall's back is what that stall needs it to be: a boarded partition with its door, a roller shutter framed
by a pier of partition, pulled down on a stall that is closed today, or open shelving where crates of produce stand stacked in view. Bare
bulbs hang over the produce inside and show over the partitions further down the row. The back wall behind him
carries what a stall back really has: the stall's fuse box with its conduit and socket, and a hose reel. In the
aisle, what the stalls keep there: empty crates stacked unevenly against the partitions, flattened cardboard piled
out in the aisle for collection with a few boxes on it, and by his stall's door a crate of apples on an empty
crate, waiting to go in, and the hand truck parked beside it. Green cast-iron columns stand in the row between stalls
and rise out of the frame to the roof.

The camera is the detective, crouched in the service aisle at the lad's eye height, 4.3 m away, turned 35 degrees
to the left: the stall backs run away diagonally to the left. He is seen whole on his crates; his middle, head top
to feet, sits on the jig's middle line, which puts the horizon high (frame.Cam's cy) and the roof far out of frame.

Light: afternoon sun from the upper left comes down through the glass roof high above and lays bright barred patches
across the floor, the crates and the partitions, with the lad in the shade between them; the stall bulbs glow warm,
and his stall's bulb (above the frame) and a soft fill keep him a little brighter than the aisle.

Run for the northern-europe theme by layout.py: this is its own set.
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
from frame import PHONE, SE, Cam, W  # noqa: E402

EYE = 1.24                                    # the lad's eye height, seated on his crates
CAM = Cam(pos=(0, EYE, 0), yaw=-35, f=1300, cy=227)
k.start(31)
rnd = k.rnd

KX, KZ = CAM.ahead(4.3)                       # the lad, close enough to read his face on a phone
ZS = KZ + 0.45                                # the stall backs, the row running along x
BACK = 2.3                                    # the partitions' height
UNIT = 3.6                                    # one stall's width along the row
DEEP = 2.6                                    # a stall's depth, back to front
S0 = KX - 1.3                                 # his stall, from S0 to S0 + UNIT
CH = 0.254                                    # a plastic produce crate's height (0.51 x 0.41 m)
FLOOR, JOINT, PANEL, SHUTTER, SLAT = 'a8a296', '8a857a', 'c9c2b0', '9aa0a4', '7d8387'
IRON, DARK, CARD = '2f4a3c', '2a2d30', 'b08a5a'
PRODUCE = ['c23a3a', 'f08a1c', '4f9a3a', 'f2c230', 'a8744a', '8cc43c']
GLOW = []                                     # (object, colour, strength): lit from within at render time
LONG = set()                                  # floor, roof, partitions and rails: may leave frame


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


def quad(pts, col):
    """One flat face through four world points: a sloping awning."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in pts])
    return k.obj(bm, col)


def fruit(x, w, z, d, top, col, rng, r=0.035):
    """Loose round fruit heaped to the brim of a crate w by d whose rim is at `top`."""
    for _ in range(int(w * d / (r * r) * 0.35)):
        blob(x + rng.uniform(r, w - r), top - 0.01 + rng.uniform(0, r), z + rng.uniform(r, d - r), r, r * 0.95, r, col)


def crates(x, z, cols, turn=0, fill=None, rng=rnd, y0=0.0):
    """A stack of plastic crates, one per colour in `cols`, standing at y0 centred on (x, z), each a little askew on
    the one below; the top one heaped with `fill` if given."""
    for i, col in enumerate(cols):
        k.asset('plastic_crate_02', x + rng.uniform(-0.02, 0.02), z + rng.uniform(-0.02, 0.02), CH, [col],
                y0=y0 + i * CH, turn=turn + rng.uniform(-4, 4))
    if fill:
        fruit(x - 0.21, 0.42, z - 0.16, 0.32, y0 + len(cols) * CH, fill, rng)


# ---------------------------------------------------------------------------------------------------------------------
# the hall floor: worn concrete in big bays, joints running along the row and across it
before = set(k.scene.objects)
box(-40, 20, -0.05, 0, -4, ZS + 12, FLOOR)
for i in range(-14, 8):
    box(i * 3.0 - 0.01, i * 3.0 + 0.01, 0, 0.002, -4, ZS, JOINT)
for z in (ZS - 3.0, ZS - 6.0):
    box(-40, 20, 0, 0.002, z - 0.01, z + 0.01, JOINT)

# the glass roof, far above the frame: glazed bays running across the row between solid strips, glazing bars across
# each bay. It only shows as the sun's barred patches on everything below. Its phase puts a solid strip's shadow on
# the wall behind his head, so he sits in the shade between patches.
RY = 9.0
PH = (KX - 0.55 / 0.75 * (RY - 1.2) - 1.0 + 40) % 3.6
x = -40 + PH
while x < 20:
    box(x, x + 2.0, RY, RY + 0.15, -8, ZS + 14, '5a5e62')                   # the solid strip, then a glazed bay
    z = -8.0
    while z < ZS + 14:
        box(x + 2.0, x + 3.6, RY, RY + 0.1, z, z + 0.08, IRON)
        z += 0.7
    x += 3.6
LONG |= set(k.scene.objects) - before


# ---------------------------------------------------------------------------------------------------------------------
# the stall row: one stall per bay on four steel posts, its back towards us, its awning sloping over its front
def stall(a, kind, awning, rng):
    """The stall from x a to a + UNIT. `kind` is its back: 'board' (a painted boarded partition), 'shutter' (closed
    today, a full-width roller shutter down) or 'open' (open shelving, crates of produce stacked on it in view).
    `awning` is its two stripe colours."""
    b, zf = a + UNIT, ZS + DEEP
    before = set(k.scene.objects)
    if kind == 'shutter':
        # a pier of boarded partition at its left end, then the shutter filling the rest of the bay, running in a
        # guide rail up each side into the roll box
        s0 = a + 0.65
        box(a, b, 0, BACK, ZS + 0.02, ZS + 0.06, PANEL)
        box(a, s0 - 0.05, 0, BACK, ZS - 0.07, ZS + 0.02, PANEL)                      # the pier
        box(a, s0 - 0.05, 0, 0.12, ZS - 0.08, ZS - 0.07, '6f6a60')                   # its kick plate
        box(s0, b - 0.035, 0.02, BACK - 0.3, ZS - 0.03, ZS + 0.02, SHUTTER)
        y = 0.14
        while y < BACK - 0.35:
            box(s0, b - 0.035, y, y + 0.012, ZS - 0.035, ZS - 0.03, SLAT)
            y += 0.1
        box(s0, b - 0.035, 0.02, 0.07, ZS - 0.05, ZS, DARK)                          # its bottom rail
        for x in (s0, b):                                                             # the guide rails
            box(x - 0.05, x + 0.05, 0, BACK - 0.3, ZS - 0.07, ZS + 0.02, '8a8e90')
        box(s0 - 0.05, b + 0.05, BACK - 0.3, BACK + 0.05, ZS - 0.2, ZS + 0.04, 'b4b8ba')   # the roll box
    elif kind == 'open':
        box(a, b, 0, 0.9, ZS, ZS + 0.04, PANEL)
        for y in (0.9, 1.6):                                                          # two shelves of crates
            box(a, b, y - 0.04, y, ZS - 0.05, ZS + 0.5, '8a8d93')
            x = a + 0.1
            while x < b - 0.55:
                if rng.random() < 0.8:
                    crates(x + 0.26, ZS + 0.22, [rng.choice(['2f7a4a', '3a3a3a', '3f6fa8', 'c79a5a'])], y0=y,
                           fill=rng.choice(PRODUCE), rng=rng)
                x += rng.uniform(0.55, 0.75)
        box(a, b, BACK - 0.04, BACK, ZS - 0.03, ZS + 0.5, '8a8d93')
    else:
        box(a, b, 0, BACK, ZS, ZS + 0.04, PANEL)
        for i in range(3):                                                            # the boards' joints
            jx = a + 0.6 + i * UNIT / 3
            box(jx - 0.006, jx + 0.006, 0.12, BACK, ZS - 0.004, ZS, 'a8a090')
        box(a, b, 0, 0.12, ZS - 0.01, ZS, '6f6a60')                                  # kick plate
    box(a, b, BACK - 0.05, BACK, ZS - 0.03, ZS + 0.06, IRON)                         # the capping rail
    LONG.update(set(k.scene.objects) - before)
    for x in (a, b):                                                                  # four posts
        for z in (ZS + 0.02, zf):
            box(x - 0.035, x + 0.035, 0, 2.7, z - 0.035, z + 0.035, IRON)
    for z in (ZS + 0.02, ZS + 1.3, zf):                                               # top rails, bulbs on the middle one
        box(a, b, 2.64, 2.7, z - 0.03, z + 0.03, IRON)
    # the awning over the front, sloping down to the far aisle in stripes, a valance along its edge
    before = set(k.scene.objects)
    n = 12
    for i in range(n):
        x0, x1, col = a + i * UNIT / n, a + (i + 1) * UNIT / n, awning[i % 2]
        quad(((x0, 2.95, ZS + 1.2), (x1, 2.95, ZS + 1.2), (x1, 2.45, zf + 0.5), (x0, 2.45, zf + 0.5)), col)
        box(x0, x1, 2.25, 2.45, zf + 0.48, zf + 0.52, col)
    LONG.update(set(k.scene.objects) - before)
    # inside, over the produce: bare bulbs on cords from the middle rail
    for i in range(rng.choice([2, 3])):
        bx = a + (i + 0.5 + rng.uniform(-0.2, 0.2)) * UNIT / 3
        by = rng.uniform(2.2, 2.4)
        rod((bx, by + 0.05, ZS + 1.3), (bx, 2.64, ZS + 1.3), 0.006, DARK)
        cyl(bx, ZS + 1.3, 0.025, by + 0.04, by + 0.1, DARK)
        GLOW.append((blob(bx, by, ZS + 1.3, 0.05, 0.065, 0.05, 'fff0c0'), 'ffe2a0', 8))
        light('POINT', (bx, by - 0.1, ZS + 1.3), 60, col='ffc878', size=0.05)


# the hall's far wall beyond the stalls, plain brick-red, and the stalls: his, then down the row to the left
LONG.add(box(-40, 20, 0, 9, ZS + 11, ZS + 11.3, '8a4a3a'))
rs = random.Random(8)
AWNINGS = [('2f5a3c', 'e8e0cc'), ('a8322a', 'ece6d6'), ('2e4a6b', '2e4a6b'), ('c8862a', 'ece6d6')]
stall(S0, 'board', AWNINGS[0], rs)
stall(S0 + UNIT, 'shutter', AWNINGS[2], rs)
for i, kind in enumerate(['shutter', 'open', 'board', 'open', 'shutter', 'board', 'open', 'board']):
    stall(S0 - (i + 1) * UNIT, kind, AWNINGS[(i + 1) % 4], rs)


def column(x, z):
    """A cast-iron column: square plinth, moulded foot, fluted-looking shaft rising out of the frame to the roof."""
    box(x - 0.2, x + 0.2, 0, 0.3, z - 0.2, z + 0.2, IRON)
    cyl(x, z, 0.17, 0.3, 0.42, IRON, r2=0.13, seg=20)
    cyl(x, z, 0.11, 0.42, RY, IRON, seg=20)
    for y in (0.9, 2.6):
        cyl(x, z, 0.135, y, y + 0.06, IRON, seg=20)


for i in (1, 3, 5, 7):
    column(S0 - i * UNIT, ZS - 0.25)


# ---------------------------------------------------------------------------------------------------------------------
# the back of his stall: the fuse box with conduit up out of frame and down to a socket, the hose reel, the door
dx = KX + 1.25                                                                  # the door, right of him
box(dx, dx + 0.85, 0.02, 2.05, ZS - 0.03, ZS, '7d877a')
box(dx + 0.05, dx + 0.8, 0.05, 0.4, ZS - 0.035, ZS - 0.03, '6a7367')           # its kick plate
box(dx + 0.07, dx + 0.12, 0.98, 1.02, ZS - 0.07, ZS - 0.03, '2a2a2a')           # its handle
fx = KX + 0.33                                                                  # the fuse box, clear of his head
box(fx - 0.17, fx + 0.17, 1.3, 1.72, ZS - 0.12, ZS, 'b8bcb4')
box(fx - 0.15, fx + 0.15, 1.33, 1.69, ZS - 0.125, ZS - 0.12, 'a4a8a0')          # its lid
rod((fx - 0.08, 1.72, ZS - 0.03), (fx - 0.08, 2.3, ZS - 0.03), 0.013, '9a9e98')  # conduit up to the rail
rod((fx + 0.08, 1.72, ZS - 0.03), (fx + 0.08, 2.3, ZS - 0.03), 0.013, '9a9e98')
rod((fx, 1.3, ZS - 0.03), (fx, 0.98, ZS - 0.03), 0.013, '9a9e98')               # and down to a socket
box(fx - 0.09, fx + 0.09, 0.84, 0.98, ZS - 0.06, ZS, 'e4e2da')
hr, hy = KX + 1.0, 1.2                                                          # the hose reel, between them
rod((hr, hy, ZS - 0.06), (hr, hy, ZS), 0.05, '6f7470')                          # its wall bracket
rod((hr, hy, ZS - 0.18), (hr, hy, ZS - 0.06), 0.2, '2f6a3a', seg=20)             # the coiled green hose
rod((hr + 0.15, hy - 0.12, ZS - 0.12), (hr + 0.2, 0.55, ZS - 0.1), 0.012, '2f6a3a')   # its end hanging down

# the aisle: what each stall keeps there, uneven, with gaps
rc = random.Random(14)
HEADING = -15                                 # he sits turned a little down the aisle, away from us
t = math.radians(HEADING)
crates(KX + 0.15 * math.sin(t), KZ - 0.15 * math.cos(t), ['2f7a4a', '3a3a3a'], turn=HEADING - 90, rng=rc)   # his seat, long side under his legs
for x, cols in ((KX - 1.95, ['3a3a3a', '2f7a4a', '3f6fa8', '3a3a3a']), (KX - 2.5, ['b8452f', '3a3a3a', '2f7a4a']),
                (S0 - 1.4, ['3a3a3a', '3a3a3a', '2f7a4a']), (S0 - UNIT - 1.2, ['2f7a4a', '3f6fa8', '3a3a3a', '3a3a3a']),
                (S0 - 2 * UNIT - 0.8, ['b8452f', '3a3a3a']), (S0 - 3 * UNIT - 1.6, ['3a3a3a', '8a8d93', '2f7a4a']),
                (S0 - 4 * UNIT - 1.0, ['2f7a4a'])):
    crates(x, ZS - 0.27, cols, turn=rc.uniform(-6, 6), rng=rc)

# flattened cardboard piled for collection out from the partition, a few boxes on and beside it, some leant on the wall
px, pz = KX - 2.6, ZS - 1.8
for i in range(9):                                                                    # the pile of flat sheets
    box(px + rc.uniform(-0.06, 0.06), px + 0.95 + rc.uniform(-0.06, 0.06), i * 0.035, i * 0.035 + 0.033,
        pz + rc.uniform(-0.05, 0.05), pz + 0.7 + rc.uniform(-0.05, 0.05), rc.choice([CARD, 'a07a4c', 'c09a68']),
        turn=rc.uniform(-5, 5))
for bx, bz, by, w, h, turn in ((px + 0.1, pz + 0.1, 0.315, 0.5, 0.26, 8), (px + 0.2, pz + 0.12, 0.575, 0.45, 0.22, -6),
                               (px + 1.05, pz + 0.2, 0, 0.55, 0.3, 14), (px + 1.1, pz + 0.25, 0.3, 0.5, 0.28, 5)):
    box(bx, bx + w, by, by + h, bz, bz + 0.38, rc.choice([CARD, 'c09a68']), turn=turn)             # produce boxes
    box(bx - 0.01, bx + w + 0.01, by + h - 0.04, by + h, bz - 0.01, bz + 0.39, 'a07a4c', turn=turn)  # their lids
for i, (lx, w, tall) in enumerate(((KX - 3.8, 0.8, 1.1), (KX - 3.65, 0.7, 0.95), (KX - 3.45, 0.75, 0.8))):
    quad(((lx, 0, ZS - 0.32 + i * 0.05), (lx + w, 0, ZS - 0.32 + i * 0.05),       # flattened sheets leant on the wall
          (lx + w, tall, ZS - 0.02), (lx, tall, ZS - 0.02)), rc.choice([CARD, 'c09a68', 'a07a4c']))

# the delivery waiting to go in: an empty crate under a crate of apples on the floor, and beside it the hand truck by
# his stall's door, about 1.15 m tall, turned so its side shows: wheels, axle and toe plate
crates(KX + 1.2, ZS - 0.3, ['8a8d93', '2f7a4a'], turn=-3, fill='c23a3a', rng=rc)
before = set(k.scene.objects)
hx, hz, lean = KX + 1.75, ZS - 0.35, 0.2                                    # its foot, and how far it leans back
TOP = 1.15
for sd in (-1, 1):
    k.wheel(hx + sd * 0.2, hz + 0.08, 0.1, 0.06)
    rod((hx + sd * 0.15, 0.05, hz - 0.02), (hx + sd * 0.15, TOP, hz + lean), 0.014, 'c0392b')
rod((hx - 0.2, 0.1, hz + 0.08), (hx + 0.2, 0.1, hz + 0.08), 0.011, DARK)                    # axle
for y in (0.45, 0.8):
    rod((hx - 0.15, y, hz - 0.02 + lean * y / TOP), (hx + 0.15, y, hz - 0.02 + lean * y / TOP), 0.009, 'c0392b')
rod((hx - 0.15, TOP, hz + lean), (hx + 0.15, TOP, hz + lean), 0.014, DARK)                    # the handle grip
box(hx - 0.18, hx + 0.18, 0, 0.02, hz - 0.3, hz - 0.02, '8a8d93')                            # the toe plate
for o in set(k.scene.objects) - before:                                                      # its nose turned down the aisle
    o.data.transform(Matrix.Translation((hx, hz, 0)) @ Matrix.Rotation(math.radians(-28), 4, 'Z')
                     @ Matrix.Translation((-hx, -hz, 0)))


# ---------------------------------------------------------------------------------------------------------------------
def urchin(x, z, heading, look, grow=1.17):
    """The stand-in as a lad of fifteen or sixteen, about 1.7 m tall, seated on the crates at (x, z): body turned
    `heading` degrees from facing the aisle (-z) towards +x; his left foot up on the crate with that forearm over the
    knee, his right leg dangling, a slim vape pen in his right hand at his lips. Head towards `look` (world direction).
    Built facing -z (his right is -x) at a kid's size, then grown `grow` times about the seat and turned."""
    before = set(k.scene.objects)
    h = 2 * CH                                                              # the seat
    W = k.WOOD

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(0, h + 0.07, 0.04, 0.14, 0.085, 0.1, W)                            # pelvis, belly, chest, slouched forward
    blob(0, h + 0.2, 0.02, 0.13, 0.11, 0.09, W)
    blob(0, h + 0.33, -0.03, 0.165, 0.14, 0.1, W)
    limb((0.08, h + 0.06, 0.02), (0.1, h + 0.33, -0.19), 0.055)             # left leg: knee up, foot on the crate
    limb((0.1, h + 0.33, -0.19), (0.11, h + 0.06, -0.33), 0.042)
    blob(0.11, h + 0.035, -0.38, 0.04, 0.035, 0.085, W)
    limb((-0.08, h + 0.06, 0.02), (-0.1, h + 0.05, -0.38), 0.055)           # right leg: dangling over the edge
    limb((-0.1, h + 0.05, -0.38), (-0.11, h - 0.29, -0.41), 0.042)
    blob(-0.11, h - 0.32, -0.46, 0.04, 0.035, 0.085, W)
    limb((0.15, h + 0.42, -0.03), (0.13, h + 0.39, -0.25), 0.036)           # left arm: slung over the knee, the
    limb((0.13, h + 0.39, -0.25), (0.12, h + 0.2, -0.3), 0.03)              # forearm and hand hanging in front of
    blob(0.12, h + 0.15, -0.31, 0.035, 0.05, 0.03, W)                       # the shin
    limb((-0.15, h + 0.42, -0.03), (-0.22, h + 0.28, -0.14), 0.036)         # right arm: the vape at his lips
    limb((-0.22, h + 0.28, -0.14), (-0.08, h + 0.49, -0.17), 0.03)
    blob(-0.075, h + 0.505, -0.18, 0.03, 0.036, 0.03, W)
    rod((-0.07, h + 0.53, -0.19), (-0.03, h + 0.565, -0.12), 0.005, '2a2d30', seg=6)   # the vape: a slim pen
    limb((0, h + 0.44, 0), (0, h + 0.51, -0.02), 0.03)                      # neck
    blob(0, h + 0.45, 0.07, 0.12, 0.06, 0.06, '6a6e75')                     # the hoodie's hood, bunched at his nape
    m = (Matrix.Translation((x, z, 0)) @ Matrix.Rotation(math.radians(heading), 4, 'Z')
         @ Matrix.Translation((0, 0, h)) @ Matrix.Scale(grow, 4) @ Matrix.Translation((0, 0, -h)))
    for o in set(k.scene.objects) - before:
        o.data.transform(m)
    hc = m @ Vector((0, -0.03, h + 0.61))
    hx, hy, hz = hc.x, hc.z, hc.y
    blob(hx, hy, hz, 0.085, 0.108, 0.095, W)                                # head, nose and eyes towards `look`
    blob(hx + look[0] * 0.095, hy - 0.015, hz + look[2] * 0.095, 0.02, 0.027, 0.02, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.088, hy + 0.015, hz + ez * 0.088, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - look[0] * 0.03, hy + 0.03, hz - look[2] * 0.03, 0.087, 0.085, 0.093, '5a4a3a')   # a scruffy buzz cut
    return set(k.scene.objects) - before


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('crates-knee-up', 'camera'), beat
d = math.hypot(KX, KZ)
WITNESS = urchin(KX, KZ, HEADING, (-KX / d, 0, -KZ / d))
light('POINT', (KX + 0.3, 2.45, KZ + 0.5), 120, col='ffc878', size=0.05)          # his stall's bulb, above the frame
light('AREA', (KX + 1.2, 1.9, KZ - 2.0), 50, col='f4f0ea', aim=(KX, 0.9, KZ), size=1.5)   # soft fill from our side


def check():
    """Print solid things cut by the frame edge or straddling a phone strip edge, and his head top, feet and middle."""
    c, s = math.cos(CAM.yaw), math.sin(CAM.yaw)
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        if min(v.co.x * s + v.co.y * c for v in o.data.vertices) < 0.1:
            continue                                                                    # behind us
        p = [CAM.p2(v.co.x, v.co.z, v.co.y) for v in o.data.vertices]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890 or max(ys) < 0:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        if (edges or strips) and o not in WITNESS:
            cc = [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in range(3)]
            print('CUT' if edges else 'strip', '(%.2f, %.2f, %.2f)' % (cc[0], cc[2], cc[1]), edges or strips,
                  '%.0f-%.0f' % (min(xs), max(xs)))
    ys = [CAM.p2(v.co.x, v.co.z, v.co.y)[1] for o in WITNESS for v in o.data.vertices]
    xs = [CAM.p2(v.co.x, v.co.z, v.co.y)[0] for o in WITNESS for v in o.data.vertices]
    print('head top %.0f, feet %.0f, middle %.0f, x %.0f-%.0f' % (min(ys), max(ys), (min(ys) + max(ys)) / 2,
                                                                  min(xs), max(xs)))


check()


def glow(scene, *_):
    """Just before the shaded pass: the bulbs lit from within, the sun warm."""
    if bpy.context.view_layer.material_override:
        return
    mats = {}
    for o, col, strength in GLOW:
        if (col, strength) not in mats:
            m = mats[col, strength] = bpy.data.materials.new('glow')
            em = m.node_tree.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
            m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(mats[col, strength])
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.55, 0.75, -0.2))
