"""Foreign ministry, records room: the under secretary pulling a file from a stack on an open rack, in the sunbeam from
the one tall window, looking up at the visitor over her reading glasses.

A woman in her sixties in a sari stands at the open steel rack on the window wall, between the window and the grey
steel cupboard in the corner. She is half turned from the shelf towards the room: her right hand holds down the stack
on the shelf at her right, her left draws a buff file out of it towards her. Her head is lowered a little and turned
to the visitor, and she looks at him over the reading glasses low on her nose, their chain round her neck.

The room is laid out the way a ministry records room works. Grey steel two-door cupboards and open slotted-angle racks
stand against the walls, the racks stacked with files lying flat and tied in cloth tape, bundles wrapped in cloth
piled on the cupboard tops and heaped on the floor in the far corner. The clerk's worn wooden table stands with its
end against the window wall, just short of the window, the big register open on it, a steel chair pulled up. Walls
painted in two tones, a darker oil-painted dado below; a calendar over the table; a framed group photograph over
the corner rack, a wall clock and a switched-off tube light over the cupboards, a switchboard. A grey terrazzo floor. No
ceiling fan.

The camera is the visitor just inside the door in the front right of the room, eye 1.6 m, turned 40 degrees left into
the far left corner (corner): the window wall runs away on the left, the back wall on the right, meeting just behind
her. Her visible middle sits on the jig's middle line (horizon moved with frame.Cam's cy).

Light: one low, hard shaft of late afternoon sun from the upper left through the tall window, made visible by the dust
in the air. It falls across her, the file in her hands and the end of the rack, and lays the window's bars on the
floor. The rest of the room is dim, lit only by what the sun bounces.

Run for the south-asia theme by layout.py: its own set. EMPTY=1 in the environment renders the room without her, the
file pushed home in its stack.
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
SLABS = {}                                    # colour: boxes, built as one object each (hundreds of files)

k.start(23)
ZB, XR, ZF, TOP = 6.0, 7.0, -0.5, 3.6         # the back wall, right wall, front wall (the door's, behind us), ceiling
# the window wall is x 0; the window in it, and the sun through it: low, from the upper left and a little in front
W0, W1, SILL, HEAD = 2.9, 3.8, 0.8, 3.2
SUN = (-0.64, 0.42, -0.64)
FLOOR, UPPER, DADO, CEIL = '9c9a92', 'ddd8c6', '8fa294', 'e2ded2'
STEEL, STEEL2, RACK, WOOD = '8e9492', '9aa09a', '6f7470', '7a5a3a'
FOLDERS = ['c8b48a', 'd4c49a', 'bfa878', 'c9a8a0', 'a8b4bc', 'b4b48c', 'd8ccb0']
TAPES = ['e8e0cc', 'b8453a', 'e8e0cc', 'd8c8a8']
CLOTHS = ['a8453a', 'd8d0c0', '8a3a32', 'c8bca0']


def light(kind, at, energy, col='ffe0b0', aim=None, size=0.1, shadow=True):
    """A light at world point `at`; areas aim at a point."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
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


def put(wall, u0, u1, y0, y1, v0, v1, col, one=False):
    """A box against a wall: u along the wall (x on the back wall, z on the left wall), v out from it into the room."""
    x0, x1, z0, z1 = (u0, u1, ZB - v1, ZB - v0) if wall == 'back' else (v0, v1, u0, u1)
    return box(x0, x1, y0, y1, z0, z1, col) if one else slab(x0, x1, y0, y1, z0, z1, col)


# ---------------------------------------------------------------------------------------------------------------------
# the room: terrazzo floor in 0.6 m squares, a plain ceiling, walls in two tones with a dark line between
box(-0.2, XR, -0.05, 0, ZF, ZB, FLOOR)
for i in range(1, 12):
    slab(0, XR, 0, 0.002, i * 0.6 - 0.006 + ZF, i * 0.6 + 0.006 + ZF, '8a8880')
    slab(i * 0.6 - 0.006, i * 0.6 + 0.006, 0, 0.002, ZF, ZB, '8a8880')
box(-0.2, XR, TOP, TOP + 0.15, ZF, ZB, CEIL)
left = box(-0.14, 0, 0, TOP, ZF, ZB, UPPER)                          # thin, so the low sun gets through its window
box(-0.2, XR, 0, TOP, ZB, ZB + 0.14, UPPER)
box(XR, XR + 0.14, 0, TOP, ZF, ZB, UPPER)
for wall, spans in (('back', ((0, XR),)), ('left', ((ZF, W0 - 0.08), (W1 + 0.08, ZB)))):
    for u0, u1 in spans:
        put(wall, u0, u1, 0.1, 1.2, 0, 0.004, DADO)                  # the oil-painted dado, stopping at the window
        put(wall, u0, u1, 1.2, 1.225, 0, 0.006, '5e6e62')           # its edge line
    put(wall, spans[0][0], spans[-1][1], 0, 0.1, 0, 0.012, '5a5a54')  # a dark skirting
put('left', W0 - 0.08, W1 + 0.08, 0.1, SILL - 0.05, 0, 0.004, DADO)                # the dado under the sill

# the tall window: an opening in the left wall, a painted wooden frame with a mullion and transoms, iron bars inside it
cutter = box(-0.5, 0.3, SILL, HEAD, W0, W1, '000000')
m = left.modifiers.new('cut', 'BOOLEAN')
m.object, m.operation = cutter, 'DIFFERENCE'
cutter.hide_render = True
FRAME = 'd8d4c4'
for a, b in ((W0, W0 + 0.06), (W1 - 0.06, W1), ((W0 + W1) / 2 - 0.025, (W0 + W1) / 2 + 0.025)):
    box(-0.1, -0.04, SILL, HEAD, a, b, FRAME)
for y in (SILL, 1.55, 2.35, HEAD - 0.06):
    box(-0.1, -0.04, y, y + 0.05, W0, W1, FRAME)
box(-0.12, 0.08, SILL - 0.05, SILL, W0 - 0.08, W1 + 0.08, FRAME)                   # sill
for i in range(1, 6):                                                              # the bars, just inside the frame
    z = W0 + i * (W1 - W0) / 6
    rod((-0.02, SILL, z), (-0.02, HEAD, z), 0.009, '3a3c3a')
for y in (1.3, 2.6):
    rod((-0.02, y, W0 + 0.03), (-0.02, y, W1 - 0.03), 0.009, '3a3c3a')
sky = box(-3.0, -2.95, -1, 6, W0 - 3, W1 + 3, 'fff0d0')                            # sunlit haze beyond the glass
sky.visible_shadow = False
GLOW.append((sky, 'fff0d0', 2.2))


# ---------------------------------------------------------------------------------------------------------------------
def cupboard(wall, u0, u1, col, height=1.95, rng=None):
    """A grey steel two-door cupboard against a wall: a body, two doors with a seam, a handle and lock, a plinth, and
    cloth-wrapped bundles piled on top."""
    put(wall, u0, u1, 0.06, height, 0.02, 0.5, col, one=True)
    put(wall, u0 + 0.03, u1 - 0.03, 0, 0.06, 0.05, 0.47, '3e403e', one=True)       # plinth
    c = (u0 + u1) / 2
    put(wall, c - 0.004, c + 0.004, 0.1, height - 0.05, 0.5, 0.505, '5a5e5c')      # the doors' seam
    put(wall, u0 + 0.01, u1 - 0.01, height - 0.02, height, 0.02, 0.51, col)          # the top's lip
    put(wall, c + 0.02, c + 0.05, 0.95, 1.2, 0.5, 0.525, '4a4c4a')                  # the handle
    put(wall, c - 0.05, c - 0.02, 1.05, 1.1, 0.5, 0.515, 'b8a060')                  # the lock
    for v in (0.12, 0.35):                                                          # a louvre at the foot of each door
        put(wall, u0 + 0.08, c - 0.06, 0.2 + v * 0.3, 0.21 + v * 0.3, 0.5, 0.505, '6a6e6c')
        put(wall, c + 0.06, u1 - 0.08, 0.2 + v * 0.3, 0.21 + v * 0.3, 0.5, 0.505, '6a6e6c')
    y, u = height, u0 + 0.02
    while rng and u < u1 - 0.3:                                                    # bundles piled on top
        w = rng.uniform(0.25, 0.42)
        if u + w > u1:
            break
        yy = y
        for _ in range(rng.randint(1, 3)):
            h = rng.uniform(0.1, 0.18)
            d = rng.uniform(0.28, 0.4)
            bundle(wall, u + rng.uniform(-0.02, 0.02), u + w, yy, yy + h, 0.06, 0.06 + d, rng)
            yy += h
        u += w + rng.uniform(0.02, 0.12)


def bundle(wall, u0, u1, y0, y1, v0, v1, rng):
    """A bundle of files wrapped in cloth and tied across with tape."""
    col = rng.choice(CLOTHS)
    put(wall, u0, u1, y0, y1, v0, v1, col)
    c = (u0 + u1) / 2 + rng.uniform(-0.05, 0.05)
    put(wall, c - 0.012, c + 0.012, y0 - 0.002, y1 + 0.004, v0 - 0.004, v1 + 0.004, 'e8e0cc')
    put(wall, u0 - 0.003, u1 + 0.003, y0 + (y1 - y0) * 0.45, y0 + (y1 - y0) * 0.55, v0 - 0.004, v1 + 0.004, 'e8e0cc')


def stack(wall, u0, u1, y0, top, v0, v1, rng):
    """Files lying flat in a stack, their edges uneven, tied with cloth tape round the middle. Returns its top."""
    y = y0
    for _ in range(rng.randint(4, 16)):
        t = rng.uniform(0.012, 0.035)
        if y + t > top:
            break
        e = rng.uniform(0, 0.025)
        put(wall, u0 + e, u1 - rng.uniform(0, 0.025), y, y + t, v0 + rng.uniform(0, 0.02), v1 - rng.uniform(0, 0.02),
            rng.choice(FOLDERS))
        y += t
    if y > y0 + 0.05:
        c = (u0 + u1) / 2 + rng.uniform(-0.04, 0.04)
        put(wall, c - 0.01, c + 0.01, y0, y + 0.003, v0 - 0.003, v1 + 0.003, rng.choice(TAPES))
    return y


def rack(wall, u0, u1, rng, height=2.1, depth=0.42, levels=(0.08, 0.5, 0.9, 1.3, 1.7, 2.08), skip=()):
    """An open slotted-angle steel rack against a wall: four angle uprights, sheet shelves, and on each shelf stacks of
    tied files and cloth bundles, packed unevenly with gaps. `skip` holds (level, u0, u1) spans left bare."""
    for u in (u0, u1 - 0.04):
        for v in (0.02, depth - 0.02):
            put(wall, u, u + 0.04, 0, height, v, v + 0.035, RACK)
            put(wall, u + 0.012, u + 0.028, 0.1, height - 0.1, v + 0.034, v + 0.036, '4a4e4a')   # the slots
    for y in levels:
        put(wall, u0, u1, y - 0.02, y, 0.02, depth + 0.02, RACK)
        put(wall, u0, u1, y - 0.045, y, depth + 0.01, depth + 0.022, '7c827e')         # the shelf's folded lip
    for lo, hi in zip(levels, levels[1:]):
        u = u0 + 0.05
        while u < u1 - 0.12:
            kind = rng.choices(('stack', 'bundle', 'gap'), (6, 2, 1.2))[0]
            w = rng.uniform(0.25, 0.36)
            if u + w > u1 - 0.05:
                break
            if any(lv == lo and u + w > a and u < b for lv, a, b in skip):
                u += w + 0.02
            elif kind == 'gap':
                u += rng.uniform(0.08, 0.2)
            elif kind == 'stack':
                stack(wall, u, u + w, lo, hi - rng.uniform(0.02, 0.15), 0.05, depth - 0.02, rng)
                u += w + rng.uniform(0.01, 0.04)
            else:
                bundle(wall, u, u + w, lo, lo + rng.uniform(0.12, min(0.3, hi - lo - 0.04)), 0.05, depth - 0.03, rng)
                u += w + rng.uniform(0.01, 0.04)
    y = levels[-1]                                                                  # bundles piled on the top shelf
    u = u0 + 0.05
    while u < u1 - 0.3:
        w = rng.uniform(0.28, 0.4)
        if u + w > u1:
            break
        h = rng.uniform(0.12, 0.22)
        bundle(wall, u, u + w, y, y + h, 0.05, depth - 0.02, rng)
        if rng.random() < 0.4:
            bundle(wall, u + 0.03, u + w - 0.04, y + h, y + h + rng.uniform(0.08, 0.14), 0.08, depth - 0.06, rng)
        u += w + rng.uniform(0.03, 0.15)


rng = random.Random(5)
# the window wall, from the corner: a cupboard, then her rack by the window. Her stack sits on the third shelf, at
# her waist, at the rack's near end, where the sun falls
FILE_LEVEL, FU0, FU1 = 0.9, 4.07, 4.4
cupboard('left', 5.08, 5.98, STEEL, rng=rng)
rack('left', 3.98, 4.98, rng, skip=((FILE_LEVEL, FU0 - 0.05, FU1 + 0.05),))
# the back wall, from the corner: an open rack, two cupboards (the second older and shorter), a rack, a floor heap
rack('back', 0.56, 1.8, rng)
cupboard('back', 1.95, 2.85, STEEL2, rng=rng)
cupboard('back', 2.97, 3.8, '868c88', height=1.8, rng=rng)
rack('back', 3.95, 5.15, rng)
fr = random.Random(9)
y = 0
for i in range(4):                                                                  # bundles heaped on the floor
    u = 5.35 + fr.uniform(-0.05, 0.1)
    h = fr.uniform(0.14, 0.24)
    bundle('back', u, u + fr.uniform(0.35, 0.5), y, y + h, 0.05, fr.uniform(0.35, 0.5), fr)
    y += h
for u, w, h in ((6.0, 0.45, 0.4), (6.05, 0.38, 0.3)):                              # two cartons
    put('back', u, u + w, 0 if h > 0.35 else 0.4, (0 if h > 0.35 else 0.4) + h, 0.1, 0.5, 'a8845a', one=True)

# her stack and the file in it: pushed home in the empty room, drawn out towards her when she is there
fs = random.Random(3)
STACK_TOP = stack('left', FU0, FU1, FILE_LEVEL, FILE_LEVEL + 0.3, 0.06, 0.4, fs)
FILE_Y = FILE_LEVEL + 0.11
pull = 0 if EMPTY else 0.2
put('left', FU0 + 0.01, FU1 - 0.01, FILE_Y, FILE_Y + 0.02, 0.08 + pull, 0.38 + pull, 'c8a870', one=True)

# the walls' dressing: over the table a calendar on a nail and a framed group photograph; over the cupboards a wall
# clock and a tube light, switched off; a switchboard by the rack
put('left', 1.95, 2.35, 1.45, 2.05, 0, 0.006, 'efe9da', one=True)                  # the calendar: a picture above,
put('left', 2.0, 2.3, 1.75, 2.0, 0.006, 0.008, '6f8a9a', one=True)                 # the month's grid below
for i in range(5):
    put('left', 2.0, 2.3, 1.5 + i * 0.045, 1.505 + i * 0.045, 0.006, 0.008, 'b0a898', one=True)
put('back', 0.95, 1.4, 2.5, 2.8, 0, 0.03, '4a3424', one=True)                    # the group photograph's frame
put('back', 0.98, 1.37, 2.53, 2.77, 0.03, 0.034, '8a8474', one=True)
put('back', 2.25, 2.55, 2.28, 2.58, 0, 0.04, '2a2a2a', one=True)                   # the clock, a square wall clock
put('back', 2.28, 2.52, 2.31, 2.55, 0.04, 0.045, 'ece8dc', one=True)
put('back', 2.39, 2.41, 2.43, 2.53, 0.045, 0.05, '2a2a2a', one=True)
put('back', 2.4, 2.47, 2.42, 2.44, 0.045, 0.05, '2a2a2a', one=True)
put('back', 2.9, 4.1, 2.8, 2.86, 0, 0.08, 'd8d8d0', one=True)                     # the tube light's batten, off
rod((3.0, 2.83, ZB - 0.1), (4.0, 2.83, ZB - 0.1), 0.014, 'cfd4d4')
put('back', 5.35, 5.6, 1.3, 1.5, 0, 0.03, 'e4e0d4', one=True)                     # the switchboard
for i in range(3):
    put('back', 5.39 + i * 0.07, 5.43 + i * 0.07, 1.38, 1.43, 0.03, 0.04, '2a2a2a', one=True)
rod((5.47, 1.5, ZB - 0.015), (5.47, TOP, ZB - 0.015), 0.012, 'd4d0c4')               # its conduit to the ceiling

# the clerk's worn table, its end against the window wall short of the window: the register open on it, a pen, a
# steel tumbler, a tied stack of files; a steel chair pulled up on its room side
T0, T1, TX, TT = 1.95, 2.8, 0.78, 0.76
box(0.02, TX, TT - 0.04, TT, T0, T1, WOOD)
box(0.06, TX - 0.04, TT - 0.14, TT - 0.04, T0 + 0.04, T1 - 0.04, '6a4a2e')           # the apron, a drawer
for x, z in ((0.07, T0 + 0.05), (TX - 0.05, T0 + 0.05), (0.07, T1 - 0.05), (TX - 0.05, T1 - 0.05)):
    box(x - 0.025, x + 0.025, 0, TT - 0.04, z - 0.025, z + 0.025, '5a3e26')
box(0.2, 0.62, TT, TT + 0.025, 2.1, 2.66, '6a2a24')                                 # the register, open:
box(0.22, 0.6, TT + 0.025, TT + 0.035, 2.12, 2.38, 'efe8d4', turn=0)                # its two pages
box(0.22, 0.6, TT + 0.025, TT + 0.035, 2.4, 2.64, 'e8e0c8')
rod((0.5, TT + 0.04, 2.2), (0.6, TT + 0.04, 2.3), 0.005, '2a3a6a')                  # a pen on it
cyl(0.62, 2.72, 0.035, TT, TT + 0.11, 'b8bcbc', r2=0.04)                             # a steel tumbler
stack('left', 1.98, 2.08 + 0.2, TT, TT + 0.2, 0.08, 0.36, random.Random(4))
cx, cz = TX + 0.16, 2.35                                                            # the steel chair, facing the table
for dx, dz in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
    rod((cx + dx, 0, cz + dz), (cx + dx, 0.45, cz + dz), 0.014, '5a6060')
box(cx - 0.22, cx + 0.22, 0.44, 0.48, cz - 0.22, cz + 0.22, '6e7672')
for dz in (-0.2, 0.2):
    rod((cx + 0.2, 0.45, cz + dz), (cx + 0.22, 0.9, cz + dz), 0.014, '5a6060')
box(cx + 0.19, cx + 0.24, 0.62, 0.88, cz - 0.22, cz + 0.22, '6e7672')

# ---------------------------------------------------------------------------------------------------------------------
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
FOOT = Vector((0.93, 0, 4.3))                 # in front of her rack's near end, the stack at her right
FACE = Vector((-0.34, 0, -0.94)).normalized()  # half turned from the shelf, towards the window and the room
D, YAW, EYE, F = 3.9, -45, 1.6, 1150
MID = 0.98                                    # what shows of her, head to knee, is centred on the jig's middle line
CAM = Cam(pos=(FOOT.x - D * math.sin(math.radians(YAW)), EYE, FOOT.z - D * math.cos(math.radians(YAW))), yaw=YAW, f=F,
          cy=round(395 + F * (MID - EYE) / D))



def under_secretary(look):
    """The kit's wooden mannequin as the under secretary, standing at FOOT facing FACE: her right hand flat on the
    stack at her right, her left drawing the file out towards her, her head lowered a little and turned towards
    `look`; grey hair in a bun, reading glasses low on her nose on a chain round her neck."""
    W = k.WOOD
    f = Vector(FACE)
    lft = Vector((-f.z, 0, f.x))                                                    # her left

    def p(side, up, ahead):
        return tuple(FOOT + lft * side + Vector((0, up, 0)) + f * ahead)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def part(c, across, up, deep):
        """A blob `across` wide side to side and `deep` front to back, turned to her facing."""
        o = blob(*c, deep, up, across, W)
        m = Matrix.Translation((c[0], c[2], c[1]))
        o.data.transform(m @ Matrix.Rotation(math.atan2(f.z, f.x), 4, 'Z') @ m.inverted())

    for sd in (-1, 1):                                                              # legs, feet flat on the floor
        limb(p(sd * 0.1, 0.92, 0), p(sd * 0.1, 0.5, 0.02), 0.065)
        limb(p(sd * 0.1, 0.5, 0.02), p(sd * 0.1, 0.08, 0), 0.05)
        part(p(sd * 0.1, 0.045, 0.04), 0.045, 0.045, 0.1)
    part(p(0, 0.97, 0), 0.17, 0.1, 0.11)                                            # pelvis, belly, chest
    part(p(0, 1.08, 0.01), 0.16, 0.14, 0.11)
    part(p(0, 1.24, 0.02), 0.2, 0.2, 0.12)
    on_stack = (0.3, STACK_TOP + 0.02, FU0 + 0.2)                                   # her right hand, flat on the stack
    on_file = (0.08 + pull + 0.3 + 0.02, FILE_Y + 0.01, (FU0 + FU1) / 2 + 0.02)      # her left, gripping the file's end
    for sd, hand, bulk in ((-1, on_stack, (0.07, 0.025, 0.045)), (1, on_file, (0.045, 0.05, 0.035))):
        sh = p(sd * 0.2, 1.4, 0.02)
        mid = (Vector(sh) + Vector(hand)) / 2
        el = tuple(mid + lft * sd * 0.06 + Vector((0, -0.12, 0)))
        limb(sh, el, 0.045)
        limb(el, hand, 0.038)
        blob(*hand, *bulk, W)
    limb(p(0, 1.44, 0.02), p(0, 1.52, 0.03), 0.035)                                 # neck
    h = Vector(p(0, 1.62, 0.04))
    lk = Vector(look).normalized()
    blob(*h, 0.075, 0.105, 0.085, W)                                                # head, nose and eyes towards look
    blob(*(h + lk * 0.085 + Vector((0, -0.015, 0))), 0.02, 0.028, 0.02, W)
    hz = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s_ = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s_) / hz, (lk.x * s_ + lk.z * c) / hz
        blob(h.x + ex * hz * 0.078, h.y + lk.y * 0.078 + 0.015, h.z + ez * hz * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    back = Vector((lk.x, 0, lk.z)).normalized()
    blob(*(h - back * 0.03 + Vector((0, 0.035, 0))), 0.082, 0.085, 0.086, 'a8a8a2')   # grey hair, drawn back
    blob(*(h - back * 0.1 + Vector((0, 0.0, 0))), 0.05, 0.05, 0.045, 'a8a8a2')         # in a bun at the nape
    side = Vector((-back.z, 0, back.x))
    for sd in (-1, 1):                                                              # the glasses, low on her nose
        g = h + back * 0.093 + side * sd * 0.03 + Vector((0, -0.045, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.004, location=(g.x, g.z, g.y),
                                         rotation=(math.pi / 2, 0, math.atan2(back.z, back.x) + math.pi / 2))
        o = bpy.context.active_object
        o.color = k.rgb('3a2a1e')
        ear = h + side * sd * 0.075 + Vector((0, -0.02, 0))
        rod(tuple(g), tuple(ear), 0.003, '3a2a1e')                                  # the arm back to the ear
        rod(tuple(ear), p(sd * 0.1, 1.3, 0.1), 0.003, 'b8923a')                      # the chain down to her chest
    rod(p(-0.1, 1.3, 0.1), p(0.1, 1.3, 0.1), 0.003, 'b8923a')


if not EMPTY:
    assert (beat['pose'], beat['look']) == ('file-pull', 'camera'), beat
    hd = FOOT + Vector((0, 1.62, 0))
    tocam = Vector((CAM.pos[0] - hd.x, 0, CAM.pos[2] - hd.z)).normalized()
    under_secretary((tocam.x, -0.2, tocam.z))                                      # chin down, eyes over the glasses

build_slabs()


def shaft():
    """The dust the sun shows up in: the window's opening swept along the sunlight, far enough to reach the floor."""
    d = -Vector(SUN).normalized() * 7
    bm = bmesh.new()
    near = [Vector((0, y, z)) for y, z in ((SILL, W0), (SILL, W1), (HEAD, W1), (HEAD, W0))]
    vs = [bm.verts.new((p.x, p.z, p.y)) for p in near] + [bm.verts.new((p.x + d.x, p.z + d.z, p.y + d.y)) for p in near]
    bm.faces.new(vs[:4])
    bm.faces.new(vs[4:][::-1])
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs[i], vs[j], vs[j + 4], vs[i + 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, 'ffffff')


VOL = shaft()
light('AREA', (CAM.pos[0], 2.4, CAM.pos[2]), 60, 'd8dce4', aim=(1.5, 1.2, 4.5), size=2.5, shadow=False)   # faint fill


def glow(scene, *_):
    """Just before the shaded pass: the haze lit from within, the sun low, warm and hard, the room dim, dust in the air.
    Before the line-art pass: the dust hidden."""
    if bpy.context.view_layer.material_override:
        VOL.hide_render = True
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    m = bpy.data.materials.new('dust')
    nodes = m.node_tree.nodes
    nodes.remove(nodes['Principled BSDF'])
    vol = nodes.new('ShaderNodeVolumePrincipled')                                 # glowing dust, lit by nothing else
    vol.inputs['Density'].default_value = 0
    vol.inputs['Emission Color'].default_value, vol.inputs['Emission Strength'].default_value = k.rgb('ffd49a'), 0.12
    m.node_tree.links.new(vol.outputs[0], nodes['Material Output'].inputs['Volume'])
    VOL.data.materials.clear()
    VOL.data.materials.append(m)
    VOL.visible_shadow = False
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 7, k.rgb('ffcf8a')[:3]
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.05, 0.055, 1)
    scene.eevee.fast_gi_distance = 2
    scene.eevee.volumetric_tile_size, scene.eevee.volumetric_end = '2', 15


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=SUN)
