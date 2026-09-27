"""Market, street food cart: the hawker at her stainless-steel cart on the pavement, turning sausages on the griddle.

A sturdy woman in her forties in a red cap and an apron stands behind her cart, between it and a brick wall: her right
hand turns a sausage on the griddle with tongs, her left holds a bun in a paper tray, and she looks up at the
customer. The cart is a stainless cabinet on two big wheels and a pair of casters, printed food pictures on its front
and end (texture, nothing readable). On its counter, from the far end: a drinks box with cans stacked two high and a
row of bottles on them, the griddle, a tray of corn, squeeze bottles, a tray of buns and a stack of flatbreads. A big
eight-panel umbrella in two colours stands in a socket at the back, tipped towards the sun. The cart stands about a
metre off the wall, her gas cylinder and a stack of drinks crates at the wall's foot; the wall carries a downpipe, a
meter box on its conduit and a patch of old posters. Nothing beyond the wall: no street, no skyline.

The camera is the customer at the front corner of the cart, eye 1.6 m, 2.6 m from her, turned 38 degrees to the left
(left: the cart and the wall run away diagonally to the left). It centres on the point between her and the sausages
she turns, so both sit in the modern phone's strip; the cart is cut by the bottom of the frame and the umbrella by
the top. Her middle sits on the jig's middle line (horizon moved with frame.Cam's cy).

Light: warm afternoon sun from the upper left, high enough that the umbrella's shade falls over her, the counter
and the wall behind her, while the far wall, the cart's front and the top right of the wall are in sun. The shade is
kept darker than looks natural, since the image model lifts shadows; a small soft fill from our side keeps her face a
little brighter than the shade round her.

Run for the latin-america theme by layout.py: its own set. EMPTY=1 in the environment renders the cart without her.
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
from frame import PHONE, SE, W, Cam  # noqa: E402

k.start(3)
EMPTY = bool(os.environ.get('EMPTY'))

X0, X1 = -0.95, 0.95                          # the cart's ends along the wall
Z0, Z1 = 0.0, 0.72                            # its front (the customers' side) and back (hers)
TOP = 0.92                                    # the counter
SUN = (-0.62, 0.72, -0.25)                    # towards the sun: afternoon, from the upper left
WALL = Z1 + 1.2                               # the brick wall behind her
STEEL, STEEL2, DARK = 'b8bcc0', '9a9ea4', '2e2e30'
LONG = set()                                  # wall, pavement and umbrella: may leave the frame


def light(kind, at, energy, col, aim=None, size=0.1):
    """A light at world point `at`, casting no shadow; areas aim at a point."""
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
    return k.obj(bm, col)


# ---------------------------------------------------------------------------------------------------------------------
# the pavement and the brick wall: weathered red brick in running bond, a downpipe, a meter box on its conduit, a
# patch of old posters pasted over each other (nothing readable)
LONG.add(box(-12, 12, -0.05, 0, -6, WALL, 'a8a49c'))
LONG.add(box(-12, 12, 0, 4.5, WALL, WALL + 0.3, 'b3a694'))                 # the mortar
rb = random.Random(1)
BRICKS = ['9a4e38', '8a4634', 'a85c40', '7a4030', '935a44', 'a0543c', '6e3a2c']
faces = {c: [] for c in BRICKS}
bw, bh, j = 0.215, 0.065, 0.012
for row in range(int(4.4 / (bh + j))):
    y = 0.01 + row * (bh + j)
    x = -12 - (bw + j) / 2 * (row % 2)
    while x < 12:
        c = rb.choices(BRICKS, (5, 5, 3, 2, 3, 4, 1))[0]
        z = WALL - 0.004
        faces[c].append(((x, y, z), (x + bw, y, z), (x + bw, y + bh, z), (x, y + bh, z)))
        x += bw + j
for c, f in faces.items():
    LONG.add(mesh(f, c))

wd = random.Random(2)                          # the wall's own things
PIPE = -5.2
LONG.add(cyl(PIPE, WALL - 0.08, 0.045, 0, 4.5, '6a6c6a'))                 # the downpipe, its brackets and shoe
for y in (0.6, 1.8, 3.0, 4.2):
    box(PIPE - 0.06, PIPE + 0.06, y, y + 0.04, WALL - 0.14, WALL - 0.01, '5a5c5a')
rod((PIPE, 0.12, WALL - 0.08), (PIPE, 0.03, WALL - 0.3), 0.045, '6a6c6a')
box(-4.6, -4.2, 1.75, 2.25, WALL - 0.16, WALL - 0.01, '8a8c80')           # the meter box, its conduit up the wall
box(-4.58, -4.22, 1.77, 2.23, WALL - 0.165, WALL - 0.16, '7a7c70')
LONG.add(cyl(-4.4, WALL - 0.03, 0.014, 2.25, 4.5, '4a4c4a'))
LONG.add(rod((-4.4, 2.62, WALL - 0.03), (3.5, 2.62, WALL - 0.03), 0.014, '4a4c4a'))
for i in range(7):                                                        # the posters, overlapping
    x, y = 0.75 + wd.uniform(0, 0.4), 1.0 + wd.uniform(0, 0.6)
    w, h = wd.uniform(0.22, 0.33), wd.uniform(0.35, 0.55)
    z = WALL - 0.005 - i * 0.001
    col = wd.choice(['d8cfb8', 'c8b89a', 'b8c4c8', 'd8b0a0', 'c8d0b0', 'e0d8c0', 'a8b8c8'])
    mesh([((x, y, z), (x + w, y, z), (x + w, y + h, z), (x, y + h, z))], col)

# at the foot of the wall, behind the cart: her gas cylinder with its hose to the griddle, a stack of drinks crates
cyl(-0.3, WALL - 0.25, 0.15, 0, 0.55, 'c8483a')
cyl(-0.3, WALL - 0.25, 0.1, 0.55, 0.62, 'c8483a')
cyl(-0.3, WALL - 0.25, 0.03, 0.62, 0.68, '8a8c80')
rod((-0.3, 0.66, WALL - 0.25), (-0.2, 0.4, Z1 + 0.3), 0.01, '2a2a2a')
rod((-0.2, 0.4, Z1 + 0.3), (-0.1, 0.35, Z1 - 0.02), 0.01, '2a2a2a')
for i in range(3):
    box(0.5, 0.9, i * 0.28, i * 0.28 + 0.26, WALL - 0.33, WALL - 0.03, ['c83a2a', 'c83a2a', '2f5fb0'][i],
        turn=wd.uniform(-4, 4))


# ---------------------------------------------------------------------------------------------------------------------
# the cart: a stainless cabinet on two big wheels and a pair of casters, its counter at TOP. On the counter, from the
# far end: the drinks box with cans and bottles stacked on it, the griddle, then a tray of corn, the condiments, a
# tray of buns and a stack of flatbreads at the near end. Food pictures on its front and near end.
rc = random.Random(4)
box(X0, X1, 0.3, TOP, Z0, Z1, STEEL)
box(X0 - 0.02, X1 + 0.02, TOP, TOP + 0.02, Z0 - 0.02, Z1 + 0.02, 'd0d4d8')
box(X0 - 0.01, X1 + 0.01, 0.3, 0.38, Z0 - 0.01, Z1 + 0.01, 'c8ccd0')        # the diamond-plate kick band
for x in (X0 + 0.63, X0 + 1.26):                                            # the cabinet's door seams
    box(x - 0.006, x + 0.006, 0.38, TOP - 0.02, Z0 - 0.012, Z0 - 0.002, STEEL2)
for z in (Z0 + 0.03, Z1 - 0.03):                                            # the wheels, the casters, the hitch
    k.wheel(0.3, z, 0.22, 0.09)
for z in (Z0 + 0.1, Z1 - 0.1):
    cyl(X0 + 0.12, z, 0.02, 0.1, 0.3, DARK)
    rod((X0 + 0.08, 0.06, z - 0.03), (X0 + 0.08, 0.06, z + 0.03), 0.06, DARK)
rod((X1, 0.4, (Z0 + Z1) / 2), (X1 + 0.45, 0.3, (Z0 + Z1) / 2), 0.025, DARK)


def picture(x0, x1, y0, y1, face, rng):
    """A printed food picture on a panel face (face: ('z', z) for the front, ('x', x) for an end): a bright ground,
    a sausage in a bun or a cob of corn or a heap of pastries across it, a band of drinks along its foot."""
    axis, at = face

    def quad(a0, a1, b0, b1, col, d):
        if axis == 'z':
            return mesh([((a0, b0, at - d), (a1, b0, at - d), (a1, b1, at - d), (a0, b1, at - d))], col)
        return mesh([((at + d, b0, a0), (at + d, b0, a1), (at + d, b1, a1), (at + d, b1, a0))], col)

    quad(x0, x1, y0, y1, rng.choice(['2f5fb0', 'c83a2a', 'e8a020', '2f8a4a']), 0.003)
    w, h = x1 - x0, y1 - y0
    kind = rng.choice(['dog', 'dog', 'corn', 'pastry'])
    cx, cy = x0 + w * rng.uniform(0.4, 0.6), y0 + h * 0.55
    if kind == 'dog':
        quad(cx - w * 0.38, cx + w * 0.38, cy - h * 0.16, cy + h * 0.14, 'e8b070', 0.005)
        quad(cx - w * 0.42, cx + w * 0.42, cy - h * 0.04, cy + h * 0.06, 'b0482a', 0.007)
        quad(cx - w * 0.3, cx + w * 0.3, cy + h * 0.0, cy + h * 0.025, 'f0d020', 0.009)
    elif kind == 'corn':
        quad(cx - w * 0.35, cx + w * 0.35, cy - h * 0.12, cy + h * 0.12, 'f0c830', 0.005)
        quad(cx + w * 0.25, cx + w * 0.42, cy - h * 0.18, cy + h * 0.18, '7a9a3a', 0.007)
    else:
        for i in range(3):
            quad(cx - w * (0.36 - i * 0.08), cx + w * (0.36 - i * 0.08), cy - h * 0.2 + i * h * 0.13,
                 cy - h * 0.08 + i * h * 0.13, rng.choice(['c8843a', 'd89a4a', 'b8702a']), 0.005 + i * 0.001)
    x = x0 + 0.02                                                           # the drinks band
    while x < x1 - 0.05:
        quad(x, x + 0.035, y0 + 0.02, y0 + h * 0.18, rng.choice(['c83a2a', '2f5fb0', 'e87a2a', '3a9a4a', 'e8e8e0']),
             0.005)
        x += 0.05


picture(X0 + 0.04, X0 + 0.6, 0.44, TOP - 0.05, ('z', Z0), rc)                # the cart's front, three panels
picture(X0 + 0.67, X0 + 1.22, 0.44, TOP - 0.05, ('z', Z0), rc)
picture(X0 + 1.3, X1 - 0.04, 0.44, TOP - 0.05, ('z', Z0), rc)
picture(Z0 + 0.05, Z1 - 0.05, 0.44, TOP - 0.05, ('x', X1), rc)               # and its near end

# the drinks box on the far end of the counter: a picture on its front, cans stacked two high on its lid and a row
# of bottles on the cans
DX0, DX1, DT = X0 + 0.02, X0 + 0.58, TOP + 0.48
box(DX0, DX1, TOP + 0.02, DT, Z0 + 0.04, Z1 - 0.04, STEEL)
box(DX0 - 0.01, DX1 + 0.01, DT, DT + 0.015, Z0 + 0.03, Z1 - 0.03, 'd0d4d8')
picture(DX0 + 0.03, DX1 - 0.03, TOP + 0.06, DT - 0.04, ('z', Z0 + 0.04), rc)
CANS = ['c8302a', '2a4a9a', 'b8bcc0', '3a8a3a', 'e87a2a', '8a2a6a', 'e8c030']
y = DT + 0.015
for layer in range(2):
    for i in range(7):
        for jz in range(2):
            cyl(DX0 + 0.05 + i * 0.075, Z0 + 0.2 + jz * 0.2, 0.033, y, y + 0.122, rc.choice(CANS), seg=10)
    y += 0.124
for i in range(6):
    x, z = DX0 + 0.07 + i * 0.085, Z0 + 0.22 + rc.uniform(-0.02, 0.02)
    h = rc.uniform(0.2, 0.25)
    col = rc.choice(['4a2a1a', '2a7ac8', 'e8a020', 'c83a2a', '3aa84a', 'e8e8e0', 'e86a2a'])
    cyl(x, z, 0.035, y, y + h * 0.7, col, seg=10)
    cyl(x, z, 0.014, y + h * 0.7, y + h, col, r2=0.012, seg=8)
    cyl(x, z, 0.015, y + h, y + h + 0.02, rc.choice(['e8e8e0', 'c83a2a', 'f0c020', '2a2a2a']), seg=8)

# the griddle in front of her: a black plate in a steel rim, sausages on it in two uneven rows (any that would
# straddle a phone strip edge are taken off once the camera is set)
GX0, GX1, GZ0, GZ1 = X0 + 0.66, X0 + 1.18, Z0 + 0.12, Z1 - 0.1
box(GX0 - 0.03, GX1 + 0.03, TOP + 0.02, TOP + 0.06, GZ0 - 0.03, GZ1 + 0.03, STEEL2)
box(GX0, GX1, TOP + 0.02, TOP + 0.065, GZ0, GZ1, DARK)
SAUSAGES = [rod((x, TOP + 0.08, z), (x + rc.uniform(-0.02, 0.02), TOP + 0.08, z + 0.14), 0.016,
                 rc.choice(['9a3a22', 'a8482a', '8a3220']))
            for x, z in ((GX0 + 0.05 + (i % 7) * 0.07 + rc.uniform(-0.012, 0.012),
                          GZ0 + 0.04 + (i // 7) * 0.2 + rc.uniform(0, 0.05)) for i in range(14)) if rc.random() < 0.85]

# the near end: a foil tray of corn cobs, squeeze bottles, a foil tray of buns, a stack of flatbreads
box(X0 + 1.22, X0 + 1.46, TOP + 0.02, TOP + 0.05, Z0 + 0.3, Z1 - 0.06, 'c8ccd0', turn=-3)
for i in range(3):
    x, z = X0 + 1.34 + rc.uniform(-0.01, 0.01), Z0 + 0.38 + i * 0.08
    blob(x, TOP + 0.08, z, 0.08, 0.035, 0.035, rc.choice(['f0c830', 'e8b828']))
    blob(x + 0.09, TOP + 0.08, z, 0.05, 0.03, 0.03, '9ab85a')                 # its husk, pulled back
for x, col in ((X0 + 1.48, 'd0301a'), (X0 + 1.54, 'f0c020'), (X0 + 1.44, '3a8a3a')):
    z = Z1 - 0.18 + rc.uniform(-0.05, 0.05)
    cyl(x, z, 0.03, TOP + 0.02, TOP + 0.2, col)
    cyl(x, z, 0.01, TOP + 0.2, TOP + 0.25, col, r2=0.003)
box(X0 + 1.47, X0 + 1.7, TOP + 0.02, TOP + 0.06, Z0 + 0.06, Z0 + 0.3, 'c8ccd0', turn=4)
for i in range(3):
    for jz in range(2):
        blob(X0 + 1.53 + i * 0.065, TOP + 0.08, Z0 + 0.12 + jz * 0.11, 0.04, 0.03, 0.05, 'e8b878')
for i in range(6):                                                          # the flatbreads, stacked a little askew
    cyl(X1 - 0.1 + rc.uniform(-0.008, 0.008), Z1 - 0.1 + rc.uniform(-0.008, 0.008), 0.065, TOP + 0.02 + i * 0.017,
        TOP + 0.036 + i * 0.017, rc.choice(['d89a4a', 'c8843a', 'e0aa5a']), seg=14)

# the umbrella: its pole in a socket at the back of the cart beside the griddle, a big eight-panel canopy in two colours
# with a valance, tipped towards the sun
UX, UZ, UH, UR = X0 + 0.6, Z1 + 0.04, 2.15, 1.1
LONG.add(cyl(UX, UZ, 0.02, 0.35, UH + 0.3, 'e8e8e8', seg=10))
U0 = set(k.scene.objects)
rim = [(UX + UR * math.cos(i * math.pi / 4 + math.pi / 8), UH, UZ + UR * math.sin(i * math.pi / 4 + math.pi / 8))
       for i in range(8)]
apex = (UX, UH + 0.4, UZ)
for i in range(8):
    a, b = rim[i], rim[(i + 1) % 8]
    col = 'f0c020' if i % 2 else '2f5fb0'
    mesh([(apex, a, b)], col)
    mesh([(a, b, (b[0], b[1] - 0.14, b[2]), (a[0], a[1] - 0.14, a[2]))], col)          # its valance
cyl(UX, UZ, 0.03, UH + 0.38, UH + 0.46, 'e8e8e8')
tip = Matrix.Rotation(math.radians(18), 4, Vector((-SUN[2], SUN[0], 0)).normalized())  # level axis
tilt = Matrix.Translation((UX, UZ, UH)) @ tip @ Matrix.Translation((-UX, -UZ, -UH))
for o in set(k.scene.objects) - U0:
    o.data.transform(tilt)
    LONG.add(o)


# ---------------------------------------------------------------------------------------------------------------------
def hawker(x, z, look):
    """The kit's wooden mannequin as a sturdy woman of about 1.62 m standing behind the griddle, facing -z, leaning
    a little over it: her right hand (the viewer's left) turning a sausage with tongs, her left holding a bun in a
    paper tray over the counter. Head towards `look`; a cap and an apron."""
    before = set(k.scene.objects)
    Wd = k.WOOD

    def limb(a, b, r):
        rod(a, b, r, Wd, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(x, 0.88, z, 0.18, 0.1, 0.12, Wd)                                      # pelvis, belly, chest, leaning in
    blob(x, 1.02, z - 0.02, 0.16, 0.14, 0.12, Wd)
    blob(x, 1.2, z - 0.06, 0.19, 0.17, 0.12, Wd)
    for sd in (-1, 1):
        limb((x + sd * 0.1, 0.86, z), (x + sd * 0.11, 0.46, z), 0.065)
        limb((x + sd * 0.11, 0.46, z), (x + sd * 0.12, 0.08, z + 0.01), 0.05)
        blob(x + sd * 0.12, 0.045, z - 0.04, 0.045, 0.04, 0.1, Wd)
    sh = (x - 0.19, 1.33, z - 0.08)                                            # right arm: tongs to the griddle
    hand = (x - 0.1, TOP + 0.17, Z1 + 0.02)
    el = (x - 0.28, 1.06, z - 0.16)
    limb(sh, el, 0.044)
    limb(el, hand, 0.036)
    blob(*hand, 0.042, 0.04, 0.05, Wd)
    for dx in (-0.012, 0.012):
        rod((hand[0] + dx, hand[1], hand[2] - 0.03), (hand[0] - 0.05 + dx, TOP + 0.085, Z1 - 0.2), 0.006, '9a9ea4')
    sh = (x + 0.19, 1.33, z - 0.08)                                            # left arm: the bun over the counter
    hand = (x + 0.24, TOP + 0.16, Z1 - 0.12)
    el = (x + 0.3, 1.07, z - 0.14)
    limb(sh, el, 0.044)
    limb(el, hand, 0.036)
    blob(*hand, 0.042, 0.04, 0.05, Wd)
    box(hand[0] - 0.05, hand[0] + 0.1, hand[1] + 0.03, hand[1] + 0.05, hand[2] - 0.12, hand[2] + 0.0, 'e8e0c8')
    blob(hand[0] + 0.025, hand[1] + 0.08, hand[2] - 0.06, 0.035, 0.03, 0.07, 'e8b878')
    blob(x, 1.1, z - 0.13, 0.13, 0.19, 0.035, '8aa4c0')                       # the apron's bib and skirt
    blob(x, 0.8, z - 0.1, 0.2, 0.3, 0.05, '8aa4c0')
    limb((x, 1.36, z - 0.08), (x, 1.44, z - 0.09), 0.034)                      # neck
    hx, hy, hz = x, 1.54, z - 0.1
    blob(hx, hy, hz, 0.072, 0.097, 0.082, Wd)                                  # head, nose and eyes towards `look`
    blob(hx + look[0] * 0.08, hy - 0.015, hz + look[2] * 0.08, 0.018, 0.026, 0.018, Wd)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.076, hy + 0.012, hz + ez * 0.076, 0.012, 0.012, 0.012, '2a1f16')
    blob(hx - look[0] * 0.03, hy + 0.05, hz - look[2] * 0.03, 0.077, 0.055, 0.085, 'c8483a')   # her cap
    blob(hx + look[0] * 0.09, hy + 0.055, hz + look[2] * 0.09, 0.055, 0.01, 0.055, 'c8483a')   # and its peak
    blob(hx - look[0] * 0.085, hy - 0.04, hz - look[2] * 0.085, 0.035, 0.06, 0.035, '2a1f16')   # her ponytail
    return set(k.scene.objects) - before


WX, WZ = (GX0 + GX1) / 2 + 0.05, Z1 + 0.34     # she stands at the griddle
AX, AZ = WX - 0.07, WZ - 0.18                 # the camera centres on her and the sausages she turns
YAW, DIST = -38, 2.6
CAM = Cam(pos=(AX - math.sin(math.radians(YAW)) * DIST, 1.6, AZ - math.cos(math.radians(YAW)) * DIST), yaw=YAW,
          f=1150, cy=237)
WITNESS = set()
THEME = os.environ['THEME']
if not EMPTY:
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
    assert (beat['pose'], beat['look']) == ('griddle-tongs', 'camera'), beat
    head = Vector((WX, 1.54, WZ - 0.1))
    look = (Vector((CAM.pos[0], 1.54, CAM.pos[2])) - head).normalized()
    WITNESS = hawker(WX, WZ, tuple(look))
    light('AREA', (WX + 0.9, 2.0, WZ - 1.8), 12, 'fff0e0', aim=(WX, 1.3, WZ), size=1.2)   # a soft fill from our side


def check():
    """Print solid things cut by the frame edge or straddling a phone strip edge, and her head top, hands and middle."""
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        p = [CAM.p2(v.co.x, v.co.z, v.co.y) for v in o.data.vertices]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890 or max(ys) < 0 or max(xs) - min(xs) < 6:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        if (edges or strips) and o not in WITNESS:
            cc = [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in range(3)]
            print('CUT' if edges else 'strip', '(%.2f, %.2f, %.2f)' % (cc[0], cc[2], cc[1]), edges or strips,
                  '%.0f-%.0f' % (min(xs), max(xs)))
    if WITNESS:
        p = [CAM.p2(v.co.x, v.co.z, v.co.y) for o in WITNESS for v in o.data.vertices]
        top, hands = min(q[1] for q in p), CAM.p2(WX, TOP, Z1 - 0.2)[1]
        print('head top %.0f, counter %.0f, middle %.0f, x %.0f' % (top, hands, (top + hands) / 2,
                                                                  CAM.p2(WX, 1.5, WZ)[0]))


def clear_strips(objs):
    """Take away the ones that would straddle a phone strip edge: each sits wholly inside a strip or outside it."""
    for o in objs:
        xs = [CAM.p2(v.co.x, v.co.z, v.co.y)[0] for v in o.data.vertices]
        if any(min(xs) < e < max(xs) for e in (*PHONE, *SE)):
            bpy.data.objects.remove(o)


clear_strips(SAUSAGES)
check()


def warm(scene, *_):
    """Just before the shaded pass: the sun warm, the shade a little cool."""
    if bpy.context.view_layer.material_override:
        return
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 4.5, k.rgb('ffd49a')[:3]
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.07, 0.075, 0.09, 1)


bpy.app.handlers.render_pre.append(warm)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=SUN)
