"""Bank, africa: the guard at the branch's street entrance, sitting out his shift on a plastic chair by the doors.

A wiry man in his twenties, his security uniform a size too big, a radio clipped on his chest, sits slouched on a
white plastic chair out in the lobby beside the street doors, turned towards them to watch who comes in through the
metal detector. A clipboard log lies propped on his left knee under his left hand; his right forearm rests on the
chair's arm, a pen hanging from his fingers. He chews a toothpick and has turned his head to stare straight at the
visitor: bored.

The branch's entrance lobby is laid out the way it is used. Across it, the street front: aluminium-framed glass double
doors and a fixed glass sidelight on their left, a wall clock over them; outside only the pavement in sun and glare.
Just inside the doors, so that everyone coming in passes through it, a walk-through metal detector frame. Left of the
guard, on the same wall, the ATM lobby: two cash machines, each in its own surround of the bank's colour with a strip
of wall between them. In the far left corner the deposit counter, a rack of slips on the wall over it, pens on
chains, slips left lying, the waste bin at its end. On the left-hand wall a rate board of lit bars with nothing
legible, a framed bank poster of pictures only, and two chairs for waiting customers under it. Worn ceramic floor
tiles; cream walls over a darker painted dado. Nothing readable anywhere.

The camera is the visitor at the height of someone sitting, eye 1.2 m above the floor, in the middle of the lobby,
turned 25 degrees to the left (left): the street wall runs away to the left towards the ATMs and the waiting
corner. Wide (f 500), so that on a modern phone he sits towards the right of the strip with both cash machines
beside him on the left, and the detector clear of every strip. His visible middle sits near the jig's middle line
(horizon moved with frame.Cam's cy).

Light: hard, low afternoon sun from the right and a little behind the street wall comes in through the glass doors,
towards the visitor: a bright doorway, and a long slanted patch, barred by the door frames' shadows, across the floor
past the guard towards the waiting corner. He sits in it, turned to the doors, so it lights his front and the side of
his face. The ceiling's strip lights are secondary and cool; the lobby's near side falls dimmer.

Run for the africa theme by layout.py: this is its own set. EMPTY=1 in the environment renders the lobby without
him, his chair empty.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import PHONE, SE, Cam, W  # noqa: E402

k.start(61)

TOP = 3.6                                     # the ceiling: an older building, high
XL, XR = -3.6, 5.2                            # the side walls
ZF, ZB = -1.6, 3.8                            # the wall behind the visitor, the street front
TILE, GROUT, WALL, DADO = 'b4a88f', '968a73', 'd9cfb6', '6e7866'
ALU, PLASTIC = 'a4a8ac', 'e2ded2'
GLOW = []                                     # (object, colour, strength): lit from within at render time
SHADOWLESS = []                               # glowing planes the sun shines through
LONG = set()                                  # floor, walls, ceiling: may leave frame


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1):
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


def turned(x, z, turn, make):
    """Build with make() facing the camera (-z) round (x, z), then turn it `turn` degrees (negative turns to +x)."""
    before = set(k.scene.objects)
    make()
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(-math.radians(turn), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    new = set(k.scene.objects) - before
    for o in new:
        o.data.transform(m)
    return new


def back(u0, u1, y0, y1, d0, d1, col):
    """A box on the street wall's face: u along x, d out from the wall."""
    return box(u0, u1, y0, y1, ZB - d1, ZB - d0, col)


# ---------------------------------------------------------------------------------------------------------------------
# the lobby: worn ceramic tiles, cream walls over a darker dado, the ceiling
LONG.add(box(XL, XR, -0.05, 0, ZF, ZB, TILE))
x = XL + 0.5
while x < XR:
    LONG.add(box(x - 0.006, x + 0.006, 0, 0.001, ZF, ZB, GROUT))
    x += 0.5
z = ZF + 0.3
while z < ZB:
    LONG.add(box(XL, XR, 0, 0.001, z - 0.006, z + 0.006, GROUT))
    z += 0.5
rt = random.Random(8)
for _ in range(4):                                                  # replaced tiles, another shade
    tx, tz = XL + 0.5 * rt.randint(1, 12), ZF + 0.3 + 0.5 * rt.randint(4, 8)
    LONG.add(box(tx + 0.006, tx + 0.494, 0, 0.0012, tz + 0.006, tz + 0.494, rt.choice(['c2b79e', 'a89c84'])))
LONG.add(box(XL, XR, TOP, TOP + 0.2, ZF, ZB, 'e4e0d4'))
street = box(XL, XR, 0, TOP, ZB, ZB + 0.15, WALL)
front = box(XL, XR, 0, TOP, ZF - 0.15, ZF, WALL)
LONG.update((street, front, box(XL - 0.15, XL, 0, TOP, ZF, ZB, WALL), box(XR, XR + 0.15, 0, TOP, ZF, ZB, WALL)))
SL = 1.6                                                            # the sidelight's near edge
DOOR = (2.3, 4.5, 2.2)                                              # the street doors: x0, x1, head
for u0, u1 in ((XL, SL), (DOOR[1], XR)):                            # the dado, broken by the sidelight and doors
    LONG.add(back(u0, u1, 0, 1.05, 0, 0.004, DADO))
    LONG.add(back(u0, u1, 1.05, 1.07, 0, 0.006, '5a6254'))          # the dado's top line
for sx, d in ((XL, 1), (XR, -1)):
    LONG.add(box(min(sx, sx + d * 0.004), max(sx, sx + d * 0.004), 0, 1.05, ZF, ZB, DADO))

# ---------------------------------------------------------------------------------------------------------------------
# the street doors: an aluminium frame, two glass leaves with a frosted band and kick plates, a fixed glass sidelight
# on their left, by the guard; outside, only the glare of the day
cut(street, box(SL, DOOR[1], 0, DOOR[2], ZB - 0.2, ZB + 0.3, '000000'))
D0, D1, DH = DOOR
mid = (D0 + D1) / 2
for a, b in ((SL, SL + 0.06), (D0 - 0.03, D0 + 0.03), (D1 - 0.06, D1)):
    LONG.add(box(a, b, 0, DH, ZB - 0.02, ZB + 0.12, ALU))           # jambs, the sidelight's mullion
LONG.add(box(SL, D1, DH - 0.06, DH, ZB - 0.02, ZB + 0.12, ALU))     # head
LONG.add(box(SL + 0.06, D0 - 0.03, 0, 0.12, ZB + 0.03, ZB + 0.08, ALU))   # the sidelight's bottom rail
for a, b in ((D0 + 0.03, mid - 0.005), (mid + 0.005, D1 - 0.06)):
    zc = ZB + 0.05
    for u0, u1 in ((a, a + 0.05), (b - 0.05, b)):
        LONG.add(box(u0, u1, 0.02, DH - 0.06, zc - 0.022, zc + 0.022, ALU))   # the leaf's stiles
    LONG.add(box(a, b, 0.02, 0.28, zc - 0.022, zc + 0.022, ALU))              # its kick plate
    LONG.add(box(a, b, DH - 0.12, DH - 0.06, zc - 0.022, zc + 0.022, ALU))    # its top rail
    hx = b - 0.12 if a < mid else a + 0.12
    rod((hx, 0.85, zc - 0.07), (hx, 1.25, zc - 0.07), 0.014, 'c8ccd0')   # pull handles, standing off the glass
    for y in (0.9, 1.2):
        rod((hx, y, zc - 0.07), (hx, y, zc - 0.022), 0.01, 'c8ccd0')

# outside: the pavement in blazing sun, then only glare
LONG.add(box(SL - 2, D1 + 2, -0.05, 0, ZB + 0.15, ZB + 2.5, 'd8ccb4'))
SHADOWLESS.append(box(SL - 8, D1 + 8, -1, TOP + 6, ZB + 2.5, ZB + 2.52, 'fff6e6'))
GLOW.append((SHADOWLESS[-1], 'fff6e6', 2.2))
LONG.add(SHADOWLESS[-1])

# the walk-through metal detector, just inside the doors: two panels, a header with its control box, feet
DX, DZ0, DZ1 = mid, ZB - 0.62, ZB - 0.14
for a in (DX - 0.47, DX + 0.37):
    box(a, a + 0.1, 0.03, 1.86, DZ0, DZ1, 'bcc0c4')
    box(a - 0.03, a + 0.13, 0, 0.03, DZ0 - 0.04, DZ1 + 0.04, '4a4e52')   # its foot plate
box(DX - 0.49, DX + 0.49, 1.86, 2.0, DZ0 - 0.01, DZ1 + 0.01, 'a8acb0')
box(DX - 0.2, DX + 0.2, 1.88, 1.98, DZ0 - 0.03, DZ0 - 0.01, '3a3e42')     # the control panel on its front
GLOW.append((box(DX - 0.15, DX - 0.1, 1.91, 1.95, DZ0 - 0.035, DZ0 - 0.03, '6ad86a'), '6ad86a', 3))
for y in (0.4, 0.7, 1.0, 1.3, 1.6):                                  # the zone lights down the inside of a panel
    GLOW.append((box(DX - 0.375, DX - 0.37, y, y + 0.05, DZ0 + 0.04, DZ0 + 0.07, '6ad86a'), '6ad86a', 2))

# ---------------------------------------------------------------------------------------------------------------------
# the ATM lobby, left of the guard's post: two cash machines, each in its own surround of the bank's colour, a strip
# of wall between them
for ax in (-0.92, 0.05):
    LONG.add(back(ax - 0.44, ax + 0.44, 0, 2.05, 0, 0.05, '2f5a4e'))    # its surround, faded: wall cladding
    LONG.add(back(ax - 0.44, ax + 0.44, 1.93, 2.05, 0.05, 0.07, '3e6b5e'))
    back(ax - 0.36, ax + 0.36, 0, 0.92, 0.05, 0.3, 'b0b4b8')          # the machine's body
    back(ax - 0.36, ax + 0.36, 0.92, 1.0, 0.05, 0.4, '8a8e92')        # the keypad shelf
    back(ax - 0.12, ax + 0.06, 1.0, 1.005, 0.2, 0.36, '2a2c30')       # the keypad on it
    back(ax - 0.36, ax + 0.36, 1.0, 1.62, 0.05, 0.16, 'b0b4b8')       # the upper face
    GLOW.append((back(ax - 0.21, ax + 0.21, 1.16, 1.46, 0.16, 0.165, '9cc0e0'), '9cc0e0', 1.6))   # the screen
    back(ax + 0.24, ax + 0.31, 1.22, 1.24, 0.16, 0.18, '2a2c30')      # the card slot
    back(ax - 0.24, ax + 0.1, 1.05, 1.07, 0.16, 0.18, '2a2c30')       # the cash slot
    back(ax + 0.2, ax + 0.31, 1.07, 1.09, 0.16, 0.18, '2a2c30')       # the receipt slot
    back(ax - 0.38, ax + 0.38, 1.62, 1.7, 0.05, 0.34, '9a9ea2')       # the privacy hood
    for sd in (-1, 1):
        back(ax + sd * 0.36 - 0.015, ax + sd * 0.36 + 0.015, 1.0, 1.62, 0.16, 0.34, '9a9ea2')

# past them in the corner, the deposit counter: a standing-height counter on a panel base, a rack of slips on the
# wall over it, a pen on a chain, slips left lying; the waste bin at its end
C0, C1, CD, CH = -3.3, -1.95, 0.5, 1.05
back(C0, C1, 0.08, CH - 0.04, 0.03, CD - 0.04, '8a7658')
back(C0 + 0.03, C1 - 0.03, 0, 0.08, 0.05, CD - 0.08, '4a4034')             # its kick plinth
back(C0 - 0.02, C1 + 0.02, CH - 0.04, CH, 0, CD, 'c8b48e')                   # its worn top
back(C0 + 0.15, C1 - 0.15, 1.15, 1.55, 0, 0.1, 'a89878')                     # the slip rack: four pigeonholes
for i, col in enumerate(('f2efe4', 'efd8d8', 'f2efe4', 'e8e0b0')):
    u = C0 + 0.18 + i * 0.26
    back(u, u + 0.24, 1.17, 1.53, 0.1, 0.105, '6a5a44')
    back(u + 0.02, u + 0.22, 1.19, 1.38, 0.1, 0.11, col)                      # a stack of slips in it
rs = random.Random(3)
for _ in range(3):
    u = rs.uniform(C0 + 0.1, C1 - 0.2)
    box(u, u + 0.1, CH, CH + 0.002, ZB - 0.4, ZB - 0.2, 'f2efe4', turn=rs.uniform(-25, 25))   # loose slips
for px in (C0 + 0.45, C1 - 0.4):
    rod((px, CH + 0.01, ZB - 0.3), (px + 0.14, CH + 0.01, ZB - 0.36), 0.006, '1e3a8a')     # a pen
    rod((px, CH + 0.01, ZB - 0.3), (px - 0.03, CH + 0.03, ZB - 0.03), 0.003, 'c8ccd0')    # on its chain
BX = C1 + 0.26
cyl(BX, ZB - 0.2, 0.14, 0, 0.5, '5a5e62', r2=0.15)                                         # the bin
cyl(BX, ZB - 0.2, 0.15, 0.5, 0.53, '4a4e52')
blob(BX + 0.02, 0.54, ZB - 0.18, 0.07, 0.03, 0.06, 'f2efe4')                                 # a slip on top


def side(z0, z1, y0, y1, d0, d1, col):
    """A box on the left-hand wall's face: z along the wall, d out from it."""
    return box(XL + d0, XL + d1, y0, y1, z0, z1, col)


# on the left-hand wall: the rate board near the corner, dark with rows of lit bars and nothing legible; a framed bank
# poster of pictures only; under it, chairs for waiting customers
side(3.0, 3.7, 1.45, 2.25, 0, 0.05, '1e2024')
rr = random.Random(11)
for i in range(6):
    y = 2.12 - i * 0.12
    side(3.05, 3.3, y - 0.035, y, 0.05, 0.052, 'd8d0c0')                     # a row's label strip, blank
    GLOW.append((side(3.36, 3.36 + rr.uniform(0.12, 0.28), y - 0.035, y, 0.05, 0.052, 'e8a23a'), 'e8a23a', 2.2))
side(1.7, 2.6, 1.25, 2.0, 0, 0.02, '2a2a2a')
side(1.73, 2.57, 1.28, 1.97, 0.02, 0.025, 'c8d0c4')
side(1.73, 2.57, 1.28, 1.44, 0.025, 0.03, '3e6b5e')
blob(XL + 0.03, 1.7, 2.05, 0.004, 0.16, 0.14, '8a6a50')                          # a couple, smiling, blurred to shapes
blob(XL + 0.03, 1.66, 2.22, 0.004, 0.13, 0.09, '6a4a38')


def waiting_chair(z):
    """A steel-framed chair with a black vinyl seat and back, against the left-hand wall facing into the lobby."""
    x = XL + 0.3

    def make():
        for u, v in ((-0.21, -0.2), (0.21, -0.2), (-0.21, 0.2), (0.21, 0.2)):
            rod((x + u, 0, z + v), (x + u, 0.44, z + v), 0.013, '9a9ea2', seg=8)
        box(x - 0.23, x + 0.23, 0.44, 0.49, z - 0.22, z + 0.21, '2a2a2c')
        for u in (-0.21, 0.21):
            rod((x + u, 0.44, z + 0.2), (x + u, 0.86, z + 0.23), 0.013, '9a9ea2', seg=8)
        box(x - 0.22, x + 0.22, 0.58, 0.86, z + 0.21, z + 0.25, '2a2a2c')
    turned(x, z, -90, make)


for z in (1.75, 2.35):
    waiting_chair(z)

# over the street doors, a wall clock: ticks, no numerals
cx, cy, r = mid, 2.36, 0.13
rod((cx, cy, ZB), (cx, cy, ZB - 0.04), r, '2a2d30', seg=32)
rod((cx, cy, ZB - 0.04), (cx, cy, ZB - 0.045), r - 0.02, 'f4f4f0', seg=32)
for a in range(0, 360, 30):
    t = math.radians(a)
    blob(cx + 0.09 * math.sin(t), cy + 0.09 * math.cos(t), ZB - 0.047, 0.008, 0.008, 0.004, '2a2d30')
box(cx - 0.006, cx + 0.006, cy, cy + 0.075, ZB - 0.052, ZB - 0.047, '2a2d30')
box(cx - 0.055, cx, cy - 0.006, cy + 0.006, ZB - 0.052, ZB - 0.047, '2a2d30')

# the ceiling's strip lights: out of frame above us, cool and weak
for sx in (-1.5, 1.8):
    for sz in (0.8, 2.8):
        light('AREA', (sx, TOP - 0.05, sz), 30, col='eef4ff', aim=(sx, 0, sz), size=1.2)


# ---------------------------------------------------------------------------------------------------------------------
# the guard's post: his plastic chair out in the lobby beside the street doors and the detector's mouth, past the
# ATMs' end, turned towards the doors
GX, GZ, TURN = 1.0, ZB - 0.85, -95


def chair():
    """A white moulded plastic chair facing -z at (GX, GZ): splayed legs, a seat, a slatted back, arms."""
    x, z = GX, GZ
    for u, v in ((-0.22, -0.2), (0.22, -0.2), (-0.21, 0.2), (0.21, 0.2)):
        rod((x + u * 0.9, 0.42, z + v * 0.9), (x + u, 0, z + v), 0.024, PLASTIC, seg=8)
    box(x - 0.23, x + 0.23, 0.4, 0.44, z - 0.22, z + 0.2, PLASTIC)
    b = box(x - 0.23, x + 0.23, 0.44, 0.88, z + 0.19, z + 0.23, PLASTIC)                    # the back, reclined
    b.data.transform(Matrix.Translation((0, z + 0.21, 0.44)) @ Matrix.Rotation(-math.radians(12), 4, 'X')
                     @ Matrix.Translation((0, -(z + 0.21), -0.44)))
    for sd in (-1, 1):
        box(x + sd * 0.25 - 0.025, x + sd * 0.25 + 0.025, 0.62, 0.65, z - 0.2, z + 0.24, PLASTIC)   # arms
        rod((x + sd * 0.25, 0.44, z - 0.16), (x + sd * 0.25, 0.63, z - 0.18), 0.018, PLASTIC)


def guard():
    """The wiry guard slouched in the chair facing -z at (GX, GZ): clipboard on his left knee, pen in his right hand,
    a radio on his chest."""
    x, z = GX, GZ
    W = k.WOOD

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)
    blob(x, 0.54, z - 0.02, 0.16, 0.1, 0.11, W)                                  # pelvis, slid forward on the seat
    blob(x, 0.74, z + 0.04, 0.13, 0.12, 0.085, W)                                # a lean belly
    blob(x, 0.95, z + 0.1, 0.18, 0.16, 0.1, W)                                   # a narrow chest, back against the chair
    for sd in (-1, 1):                                                           # legs apart, feet flat
        hip, knee, ankle = (x + sd * 0.09, 0.53, z - 0.04), (x + sd * 0.2, 0.55, z - 0.48), (x + sd * 0.24, 0.08, z - 0.54)
        limb(hip, knee, 0.064)
        limb(knee, ankle, 0.05)
        blob(ankle[0], 0.045, z - 0.62, 0.045, 0.045, 0.1, W)
    limb((x, 1.07, z + 0.1), (x, 1.14, z + 0.08), 0.036)                         # neck
    # his right arm (the viewer's left) along the chair's arm, the hand over its end, a pen hanging from the fingers
    sh, el, wr = (x - 0.19, 1.03, z + 0.12), (x - 0.25, 0.7, z + 0.04), (x - 0.25, 0.69, z - 0.22)
    limb(sh, el, 0.044)
    limb(el, wr, 0.037)
    blob(x - 0.25, 0.66, z - 0.28, 0.04, 0.05, 0.045, W)
    rod((x - 0.25, 0.66, z - 0.3), (x - 0.22, 0.54, z - 0.34), 0.007, '1e3a8a')
    # the clipboard log propped on his left knee, his left hand holding its edge
    cx, cz = x + 0.19, z - 0.4
    parts = [box(cx - 0.12, cx + 0.12, 0.62, 0.63, cz - 0.16, cz + 0.16, '8a6440'),      # the board
             box(cx - 0.1, cx + 0.1, 0.63, 0.633, cz - 0.12, cz + 0.14, 'f2efe4'),       # the log sheet
             box(cx - 0.05, cx + 0.05, 0.63, 0.65, cz - 0.15, cz - 0.11, 'a8acb0')]      # the clip
    tilt = (Matrix.Translation((0, cz - 0.16, 0.62)) @ Matrix.Rotation(math.radians(15), 4, 'X')
            @ Matrix.Translation((0, -(cz - 0.16), -0.62)))
    for o in parts:
        o.data.transform(tilt)
    sh, el, wr = (x + 0.19, 1.03, z + 0.12), (x + 0.29, 0.76, z - 0.02), (x + 0.31, 0.7, z - 0.36)
    limb(sh, el, 0.044)
    limb(el, wr, 0.037)
    blob(x + 0.3, 0.71, z - 0.42, 0.035, 0.05, 0.05, W)                          # gripping the board's edge
    # the radio clipped on his left chest, its aerial up
    box(x + 0.06, x + 0.13, 0.88, 1.01, z - 0.04, z - 0.005, '1e1f24')
    rod((x + 0.11, 1.01, z - 0.02), (x + 0.11, 1.12, z - 0.02), 0.008, '1e1f24')


if os.environ.get('EMPTY'):
    turned(GX, GZ, TURN, chair)
    WITNESS, HEAD = set(), set()
else:
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][os.environ['THEME']]
    assert (beat['pose'], beat['look']) == ('slouch-toothpick', 'camera'), beat
    WITNESS = turned(GX, GZ, TURN, chair) | turned(GX, GZ, TURN, guard)

CAM = Cam(pos=(2.0, 1.2, 0.2), yaw=-25, f=500, cy=250)       # the visitor, seated height, turned left

if not os.environ.get('EMPTY'):
    # his head, turned from the body to stare straight at the visitor; a toothpick in the corner of his mouth
    t = math.radians(TURN)
    hx, hy, hz = GX + 0.1 * math.sin(t), 1.23, GZ + 0.07 * math.cos(t)
    d = math.hypot(CAM.pos[0] - hx, CAM.pos[2] - hz)
    lx, lz = (CAM.pos[0] - hx) / d, (CAM.pos[2] - hz) / d
    before = set(k.scene.objects)
    blob(hx, hy, hz, 0.075, 0.105, 0.085, k.WOOD)
    blob(hx + lx * 0.085, hy - 0.015, hz + lz * 0.085, 0.02, 0.028, 0.02, k.WOOD)          # nose
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = lx * c - lz * s, lx * s + lz * c
        blob(hx + ex * 0.078, hy + 0.015, hz + ez * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lx * 0.03, hy + 0.045, hz - lz * 0.03, 0.078, 0.07, 0.084, '1a1612')         # close-cropped hair
    mx, mz = hx + lx * 0.075 - lz * 0.025, hz + lz * 0.075 + lx * 0.025                     # the mouth's corner
    rod((mx, hy - 0.055, mz), (mx - 0.055, hy - 0.075, mz + lz * 0.035), 0.006, 'e8d8a8')     # the toothpick
    HEAD = set(k.scene.objects) - before
    WITNESS |= HEAD
    light('AREA', (GX + 0.4, 1.8, 0.6), 8, aim=(GX, 1.0, GZ), size=1.5)   # a faint fill from the visitor's side


def check():
    """Print solid things cut by the frame edge, things near him straddling a phone strip edge, and his head top."""
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        if min(v.y for v in vs) < 0.2:
            continue                                                             # behind us
        p = [CAM.p2(v.x, v.z, v.y) for v in vs]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890 or max(ys) < 0:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        c = [sum(v[i] for v in vs) / len(vs) for i in range(3)]
        near = math.hypot(c[0] - GX, c[1] - GZ) < 1.8
        if edges or (strips and near and o not in WITNESS and min(ys) < 587):
            print('CUT' if edges else 'strip', o.name, '(%.2f, %.2f, %.2f)' % (c[0], c[2], c[1]), '%.0f-%.0f' % (min(xs), max(xs)), edges or strips)
    if HEAD:
        top = min(CAM.p2(v.co.x, v.co.z, v.co.y)[1] for o in HEAD for v in o.data.vertices)
        print('head top %.0f, middle to the subtitle %.0f' % (top, (top + 587) / 2))


check()


def glow(scene, *_):
    """Just before the shaded pass: the screens and the day beyond the street doors lit from within, the sun hard and
    warm, the shade dim. The doors' glass is left out: against the glare it would not show, and it would stop the sun."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    for o in SHADOWLESS:
        o.visible_shadow = False
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 7, k.rgb('ffcf94')[:3]
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.052, 0.058, 1)


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=(0.856, 0.276, 0.436))
