"""Stock exchange: the trader at her place on the trading floor of an old exchange hall, seen by the visitor who has
just walked up behind her mid-afternoon.

The room is laid out the way a trading floor works. Long double-sided trading benches stand in parallel rows, two
blocks deep with a cross aisle between, every one pointing the same way at the quote board on the end wall: a dark
board of coloured price bars in rows. Each bench is one desk top with traders' places on both sides, facing each
other across a spine of screens stacked two high; every place has its keyboard, mouse, desk phone and chair, some a
mug or papers, a jacket over the odd chair back, chairs at the desk or pushed back and swivelled as if just left.

She sits at the first place of the leftmost bench, on its outer side, her back to the wide aisle along it: facing her
bank of six screens, her left hand on the keyboard and her right on the mouse. Her shoulders twist a little and her
head turns over her right shoulder to glance back at the visitor, face in three-quarter view. Her chair is swivelled
a little to her right, so its back leaves her back and right shoulder clear; her hair, gathered in a bun, shows the
back of her head.

The camera is the visitor, standing at eye height just behind her and off her right shoulder, 2.7 m away and 40
degrees off her back, looking down past her shoulder onto her desk and screens: her bench runs away diagonally to
the left, the next benches' ends line up to the right, and the end wall with a long low quote board and the windows
close the view (the ticker runs round the walls above the frame). The subtitle cuts her at the seat, as the desk cuts
the ambassador: her middle, head top to seat, sits on the jig's middle line (horizon moved with frame.Cam's cy).

The hall is old: stone columns set into the walls, tall arched windows of frosted glass that glow with nothing
outside, and just below the cornice a dark ticker strip of glowing coloured segments running round every wall.

Warm afternoon sun from the upper left comes through the windows of the left wall (behind the camera, out of view) and
lays barred patches across the aisle floor; the screens glow, and a soft fill keeps her a little brighter than the room.

Rendered per theme by ../../kit/storyboard.py: the theme's acting beat in scene.json picks the pose and gaze. The
east-asia theme is its own set, the messenger in the back-of-house corridor: corridor.py; so is south-asia, the analyst
working late in a brokerage office: desk.py.
"""
import json
import math
import os
import random
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import PHONE, SE, Cam, W  # noqa: E402

if os.environ['THEME'] == 'east-asia':        # the messenger in the back-of-house corridor: its own set
    runpy.run_path(str(Path(__file__).with_name('corridor.py')))
    sys.exit()
if os.environ['THEME'] == 'south-asia':       # the analyst working late in a brokerage office: its own set
    runpy.run_path(str(Path(__file__).with_name('desk.py')))
    sys.exit()

CAM = Cam(pos=(0, 1.6, 0), yaw=50, cy=74)
k.start(23)

WX, WZ = CAM.ahead(2.7)                       # the trader's seat, close enough to read her face on a phone
WX, WZ = WX - 0.14 * math.cos(CAM.yaw), WZ + 0.14 * math.sin(CAM.yaw)   # a little left: her arms reach right, so she and her chair sit centred
DT, BW, BL, AISLE = 0.75, 1.6, 5.6, 1.4       # desk height, bench width and length, aisle between benches
E = WX + 0.45                                 # the left edge of her bench, her chair drawn up to it
Z0 = WZ - 0.7                                 # the near end of the benches: she sits at the first place
BLOCKS = (Z0, Z0 + BL + 2.6)                  # two blocks of benches, a cross aisle between
NB = 7                                        # benches side by side
XL, XR = -1.2, E + (NB - 1) * (BW + AISLE) + BW + 1.8
ZF, ZB = -2.0, BLOCKS[-1] + BL + 2.2           # the wall behind us, the end wall with the quote board
TOP = 4.8
BAY = 3.3                                     # column spacing along the walls
STONE, SLAB, WALL, DARK = 'cbbd9f', '9a8e78', 'e4dccb', '1a1b20'
TOP_WOOD, FRAME, SEAT = 'a57a4e', '3a3d44', '2e3440'
GLOW = []                                     # (object, colour, strength): lit from within at render time
SHADOWLESS = []                               # glowing panes the sun shines through
LONG = set()                                  # floor, walls, ceiling, bench tops and runs along them: may leave frame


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


def turned(x, z, turn, make):
    """Build with make() facing the camera (-z) round (x, z), then turn it `turn` degrees (as the chair's heading)."""
    before = set(k.scene.objects)
    make()
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(-math.radians(turn), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    new = set(k.scene.objects) - before
    for o in new:
        o.data.transform(m)
    return new


def facing(x, z, tx, tz):
    """The heading (degrees) that turns a thing at (x, z) to face the point (tx, tz)."""
    return math.degrees(math.atan2(x - tx, z - tz))


def on_wall(wall, u0, u1, y0, y1, v0, v1, col):
    """A box on a wall: u along it (x on the end wall, z on the side walls), v out from its face into the room."""
    if wall == 'back':
        return box(u0, u1, y0, y1, ZB - v1, ZB - v0, col)
    if wall == 'left':
        return box(XL + v0, XL + v1, y0, y1, u0, u1, col)
    return box(XR - v1, XR - v0, y0, y1, u0, u1, col)


def wall_pt(wall, u, y, v):
    return {'back': (u, y, ZB - v), 'left': (XL + v, y, u), 'right': (XR - v, y, u)}[wall]


# the hall: stone slab floor, ceiling, the end wall ahead, the right wall; the left wall and the way in behind us
before = set(k.scene.objects)
box(XL, XR, -0.05, 0, ZF, ZB, 'd6ccb6')
for i in range(int((XR - XL) / 1.2) + 1):
    box(XL + i * 1.2 - 0.008, XL + i * 1.2 + 0.008, 0, 0.002, ZF, ZB, SLAB)
for i in range(int((ZB - ZF) / 1.2) + 1):
    box(XL, XR, 0, 0.002, ZF + i * 1.2 - 0.008, ZF + i * 1.2 + 0.008, SLAB)
box(XL, XR + 0.15, TOP, TOP + 0.2, ZF, ZB + 0.15, WALL)
back = box(XL, XR + 0.15, 0, TOP, ZB, ZB + 0.15, WALL)               # thin, so the sun gets through its windows
right = box(XR, XR + 0.15, 0, TOP, ZF, ZB, WALL)
left = box(XL - 0.15, XL, 0, TOP, ZF, ZB, WALL)
box(XL, XR, 0, TOP, ZF - 0.15, ZF, WALL)
SPAN = {'back': (XL, XR), 'right': (ZF, ZB), 'left': (ZF, ZB)}
for wall, (u0, u1) in SPAN.items():
    on_wall(wall, u0, u1, 0, 0.38, 0, 0.06, STONE)                      # stone plinth
    on_wall(wall, u0, u1, 3.25, 3.4, 0, 0.4, STONE)                     # architrave over the columns
    on_wall(wall, u0, u1, 3.4, 3.65, 0, 0.36, DARK)                     # the ticker's dark band
    on_wall(wall, u0, u1, 3.65, 3.75, 0, 0.5, STONE)                    # cornice, stepping out
    on_wall(wall, u0, u1, 3.75, 3.9, 0, 0.62, STONE)
LONG |= set(k.scene.objects) - before

# the ticker: glowing coloured segments of uneven length along the dark band, all the way round, no figures
rng = random.Random(12)
for wall, (u0, u1) in SPAN.items():
    u = u0
    while u < u1:
        n = rng.uniform(0.25, 0.9)
        col = rng.choice(['3ddc84', '3ddc84', 'ff5a4e', 'ffc53d', 'e8f0ff'])
        o = on_wall(wall, u, min(u + n, u1), 3.47, 3.58, 0.36, 0.37, col)
        GLOW.append((o, col, 3))
        LONG.add(o)
        u += n + rng.uniform(0.06, 0.3)


def column(wall, u):
    """A stone column set into the wall: square base, round moulded foot, tapering shaft, flared capital, abacus."""
    x, _, z = wall_pt(wall, u, 0, 0.1)
    on_wall(wall, u - 0.4, u + 0.4, 0, 0.26, 0, 0.5, STONE)
    cyl(x, z, 0.36, 0.26, 0.36, STONE)
    cyl(x, z, 0.29, 0.36, 2.98, STONE, r2=0.26, seg=24)
    cyl(x, z, 0.26, 2.98, 3.15, STONE, r2=0.36, seg=24)
    on_wall(wall, u - 0.42, u + 0.42, 3.15, 3.25, 0, 0.52, STONE)


def window(wall, target, u):
    """A tall arched window: an opening cut through the wall, iron bars, frosted glass that glows with nothing beyond."""
    w, sill, spring = 1.44, 0.85, 2.5
    r = w / 2
    cut(target, on_wall(wall, u - r, u + r, sill, spring, -0.3, 0.3, '000000'),
        rod(wall_pt(wall, u, spring, -0.3), wall_pt(wall, u, spring, 0.3), r, '000000', seg=32))
    SHADOWLESS.append(on_wall(wall, u - r, u + r, sill, spring, -0.1, -0.09, 'eef0ea'))      # the frosted glass
    SHADOWLESS.append(rod(wall_pt(wall, u, spring, -0.12), wall_pt(wall, u, spring, -0.11), r, 'eef0ea', seg=32))
    for o in SHADOWLESS[-2:]:
        o.visible_shadow = False
        GLOW.append((o, 'f4f2ea', 1.3))
    for du in (-r / 3, r / 3):                                                              # mullions up into the arch
        top = spring + math.sqrt(r * r - du * du)
        on_wall(wall, u + du - 0.025, u + du + 0.025, sill, top, -0.05, 0.0, '3a3630')
    for y in (sill + 0.55, sill + 1.1, spring):                                             # transoms
        on_wall(wall, u - r, u + r, y - 0.025, y + 0.025, -0.05, 0.0, '3a3630')
    on_wall(wall, u - r - 0.1, u + r + 0.1, sill - 0.07, sill, 0, 0.14, STONE)              # sill
    on_wall(wall, u - 0.1, u + 0.1, spring + r - 0.05, spring + r + 0.16, 0, 0.06, STONE)   # keystone


# the end wall: the quote board centred on the benches between two columns, a window in every bay beside it
BC = (E + XR - 1.8) / 2                       # the middle of the benches, where the board hangs
BW2, BY0, BY1 = 3.6, 1.55, 2.45               # the board's half width, foot and head: low, so it clears the frame top
for sd in (-1, 1):
    for i in range(4):
        u = BC + sd * (BW2 + 0.5 + i * BAY)
        if XL + 0.5 < u < XR - 0.5:
            column('back', u)
        if XL + 1.0 < u + sd * BAY / 2 < XR - 1.0:
            window('back', back, u + sd * BAY / 2)
# the side walls: columns in bays, a window in each; the left wall's are out of view, the sun comes in through them
for i in range(6):
    column('right', ZB - 0.6 - i * BAY)
    column('left', ZB - 0.6 - i * BAY)
for i in range(5):
    window('right', right, ZB - 0.6 - BAY / 2 - i * BAY)
    window('left', left, ZB - 0.6 - BAY / 2 - i * BAY)

# the quote board: a dark panel in a stone frame, rows of glowing price bars in green, red and amber, no figures
on_wall('back', BC - BW2 - 0.12, BC + BW2 + 0.12, BY0 - 0.12, BY1 + 0.12, 0, 0.1, STONE)
on_wall('back', BC - BW2, BC + BW2, BY0, BY1, 0, 0.14, '15171c')
rng = random.Random(12)
for r_ in range(4):
    y = BY1 - 0.15 - r_ * 0.2
    for c in range(4):
        u0 = BC - BW2 + 0.12 + c * (2 * BW2 - 0.24) / 4
        GLOW.append((on_wall('back', u0, u0 + 0.35, y - 0.07, y + 0.07, 0.14, 0.15, '9aa3b0'), '9aa3b0', 1.2))
        n = rng.uniform(0.6, 1.3)
        col = rng.choice(['3ddc84', '3ddc84', 'ff5a4e', 'ffc53d'])
        GLOW.append((on_wall('back', u0 + 0.45, u0 + 0.45 + n, y - 0.07, y + 0.07, 0.14, 0.15, col), col, 3))


def monitor(x, z, turn, yc, rng, w=0.56, h=0.34, foot=None):
    """A flat screen turned `turn` degrees (0 faces the camera), centred at height yc: a candlestick chart or a
    quote list on a dark ground, its text only light strokes. On a foot standing at height `foot`, or bare for a pole arm."""
    def make():
        box(x - w / 2, x + w / 2, yc - h / 2, yc + h / 2, z, z + 0.035, '18191d')           # bezel
        box(x - w / 2 + 0.02, x + w / 2 - 0.02, yc - h / 2 + 0.02, yc + h / 2 - 0.02, z + 0.035, z + 0.05, '4a4d55')   # the back
        box(x - w / 5, x + w / 5, yc - h / 5, yc + h / 5, z + 0.05, z + 0.08, '3a3d44')
        GLOW.append((box(x - w / 2 + 0.018, x + w / 2 - 0.018, yc - h / 2 + 0.018, yc + h / 2 - 0.018,
                         z - 0.003, z, '0d1a2c'), '0d1a2c', 1))
        x0, x1, y0, y1 = x - w / 2 + 0.035, x + w / 2 - 0.035, yc - h / 2 + 0.03, yc + h / 2 - 0.03

        def lit(a, b, c, d, col, s=2.5):
            GLOW.append((box(a, b, c, d, z - 0.006, z - 0.003, col), col, s))

        if rng.random() < 0.3:                                      # a quote list: rows of names and prices
            rows = 7
            for r in range(rows):
                ry = y1 - (r + 0.5) * (y1 - y0) / rows
                lit(x0, x0 + (x1 - x0) * rng.uniform(0.18, 0.3), ry - 0.006, ry + 0.006, 'd8dde6', 2)
                col = rng.choice(['3ddc84', 'ff5a4e'])
                lit(x0 + (x1 - x0) * 0.42, x0 + (x1 - x0) * rng.uniform(0.6, 0.7), ry - 0.006, ry + 0.006, col)
                lit(x1 - (x1 - x0) * rng.uniform(0.15, 0.22), x1, ry - 0.006, ry + 0.006, col)
        else:                                                       # a candlestick chart with volume below
            n = rng.randint(10, 16)
            cw = (x1 - x0) / n
            vol = y0 + (y1 - y0) * 0.18
            p = rng.uniform(0.35, 0.65)
            for i in range(n):
                q = min(0.92, max(0.08, p + rng.gauss(0, 0.09)))
                lo, hi = min(p, q) - rng.uniform(0, 0.06), max(p, q) + rng.uniform(0, 0.06)
                col = '3ddc84' if q >= p else 'ff5a4e'
                Y = lambda f: vol + 0.01 + f * (y1 - vol - 0.01)
                cx = x0 + (i + 0.5) * cw
                lit(cx - 0.0015, cx + 0.0015, Y(max(0, lo)), Y(min(1, hi)), col)
                lit(cx - cw * 0.3, cx + cw * 0.3, Y(min(p, q)), max(Y(max(p, q)), Y(min(p, q)) + 0.004), col)
                lit(cx - cw * 0.3, cx + cw * 0.3, y0, y0 + rng.uniform(0.01, vol - y0 - 0.005), col, 1.5)
                p = q
        if foot is not None:
            rod((x, foot, z + 0.09), (x, yc, z + 0.06), 0.02, '26272c')
            box(x - 0.11, x + 0.11, foot, foot + 0.015, z, z + 0.18, '26272c')
    return turned(x, z, turn, make)


def office_chair(x, z, turn, jacket=None):
    """An office chair facing `turn` degrees (0 faces the camera): five-spoke base, gas column, seat, backrest, arms,
    a jacket over the back if `jacket` gives its colour."""
    def make():
        for a in range(5):
            t = math.radians(a * 72 + 18)
            ex, ez = x + 0.3 * math.cos(t), z + 0.3 * math.sin(t)
            rod((x, 0.09, z), (ex, 0.06, ez), 0.018, '1e1f24')
            blob(ex, 0.03, ez, 0.03, 0.03, 0.03, '1e1f24')
        rod((x, 0.09, z), (x, 0.45, z), 0.025, '8a8d93')
        box(x - 0.25, x + 0.25, 0.45, 0.53, z - 0.24, z + 0.22, SEAT)
        rod((x, 0.5, z + 0.2), (x, 0.66, z + 0.27), 0.02, '1e1f24')
        box(x - 0.23, x + 0.23, 0.62, 1.08, z + 0.24, z + 0.3, SEAT)
        for sd in (-1, 1):
            rod((x + sd * 0.25, 0.53, z + 0.05), (x + sd * 0.25, 0.7, z + 0.05), 0.015, '1e1f24')
            box(x + sd * 0.25 - 0.03, x + sd * 0.25 + 0.03, 0.7, 0.73, z - 0.12, z + 0.14, '1e1f24')
        if jacket:
            box(x - 0.25, x + 0.25, 0.7, 1.12, z + 0.3, z + 0.34, jacket)                  # hanging down the back
            box(x - 0.25, x + 0.25, 1.08, 1.13, z + 0.22, z + 0.34, jacket)                 # over the top
            box(x - 0.24, x + 0.24, 0.85, 1.1, z + 0.2, z + 0.23, jacket)                   # and down the front
    return turned(x, z, turn, make)


JACKETS = ['2b3a55', '5a5a5e', '8a6a48', '1f2a38']
HERS = (0, 0, 0, -1)                          # her place: bench, block, place, side


def bench(b, blk, z0, rng):
    """A trading bench from (x0, z0) running away from us: one desk top on panel legs, a low cable spine down the
    middle with a pole at every place carrying its screens two high, back to back with the place opposite. Four places
    a side, each with keyboard, mouse, desk phone and chair, some with a mug or papers."""
    x0 = E + b * (BW + AISLE)
    xc = x0 + BW / 2
    LONG.add(box(x0, x0 + BW, DT - 0.035, DT, z0, z0 + BL, TOP_WOOD))
    for lz in (z0 + 0.06, z0 + BL / 2, z0 + BL - 0.06):                               # end and middle panels
        box(x0 + 0.1, x0 + BW - 0.1, 0, DT - 0.035, lz - 0.025, lz + 0.025, FRAME)
    LONG.add(box(xc - 0.07, xc + 0.07, DT, DT + 0.1, z0 + 0.1, z0 + BL - 0.1, FRAME))   # the cable spine
    for j in range(4):
        pz = z0 + 0.7 + j * 1.4
        cyl(xc, pz, 0.025, DT + 0.1, 1.5, '8a8d93')
        for s in (-1, 1):
            ex = x0 + (BW if s > 0 else 0)                                              # this side's desk edge
            sx = ex + s * 0.45                                                          # where its trader sits
            mine = (b, blk, j, s) == HERS
            cols = 3 if mine else 2
            for c in range(cols):
                mz = pz + (c - (cols - 1) / 2) * 0.46
                for row, yc in enumerate((1.0, 1.3)):
                    if row and not mine and rng.random() < 0.12:
                        continue                                                        # a gap in the stack
                    monitor(xc + s * 0.12, mz, facing(xc + s * 0.12, mz, sx, pz), yc, rng, w=0.44, h=0.28)
            if mine:
                continue

            def at(d):
                return ex - s * d                                                       # d metres in from the edge
            kx = sorted((at(0.2), at(0.36)))
            box(kx[0], kx[1], DT, DT + 0.02, pz - 0.22, pz + 0.22, '26272c')            # keyboard
            blob(at(0.28), DT + 0.012, pz + s * 0.34, 0.05, 0.015, 0.035, '26272c')     # mouse, at the right hand
            px, pz2 = at(0.5), pz - s * 0.45                                            # desk phone, at the left
            box(px - 0.1, px + 0.1, DT, DT + 0.05, pz2 - 0.1, pz2 + 0.1, '2a2a2e', turn=rng.uniform(-15, 15))
            rod((px, DT + 0.07, pz2 - 0.09), (px, DT + 0.07, pz2 + 0.09), 0.022, '2a2a2e')   # its handset
            r = rng.random()
            if r < 0.35:
                cyl(at(0.55), pz + s * 0.5, 0.04, DT, DT + 0.1, rng.choice(['f4f1ea', 'c23a3a', '2e4a6b']))
            elif r < 0.6:
                px = at(0.45)
                box(px - 0.15, px + 0.15, DT, DT + rng.uniform(0.01, 0.04), pz + s * 0.45 - 0.11,
                    pz + s * 0.45 + 0.11, 'f4f1ea', turn=rng.uniform(-20, 20))
            gone = rng.random() < 0.35                                                  # a chair just left
            office_chair(ex + s * (rng.uniform(0.75, 0.95) if gone else 0.5), pz + rng.uniform(-0.15, 0.15),
                         90 * s + (rng.uniform(25, 60) * rng.choice((-1, 1)) if gone else rng.uniform(-10, 10)),
                         jacket={(0, 0, 1, -1): '8a6a48'}.get((b, blk, j, s),                # her neighbour's
                                                              rng.choice(JACKETS) if rng.random() < 0.15 else None))


rng = random.Random(12)
for blk, z0 in enumerate(BLOCKS):
    for b in range(NB):
        bench(b, blk, z0, rng)

# her place, on the outer side of the first bench: keyboard drawn close, mouse at her right, phone, mug and
# papers at her left
HX = E                                        # her desk edge
box(HX + 0.08, HX + 0.24, DT, DT + 0.02, WZ - 0.24, WZ + 0.22, '26272c')                  # keyboard
blob(HX + 0.16, DT + 0.014, WZ - 0.36, 0.05, 0.016, 0.035, '26272c')                      # mouse
box(HX + 0.08, HX + 0.26, DT, DT + 0.004, WZ - 0.52, WZ - 0.3, '3a3d44')                  # mouse mat
box(HX + 0.4, HX + 0.6, DT, DT + 0.05, WZ + 0.42, WZ + 0.62, '2a2a2e', turn=-12)          # desk phone
rod((HX + 0.5, DT + 0.07, WZ + 0.43), (HX + 0.5, DT + 0.07, WZ + 0.61), 0.022, '2a2a2e')
box(HX + 0.3, HX + 0.62, DT, DT + 0.025, WZ + 0.02, WZ + 0.26, 'f4f1ea', turn=8)          # papers
box(HX + 0.34, HX + 0.6, DT + 0.025, DT + 0.03, WZ + 0.04, WZ + 0.24, 'ece6d6', turn=-6)
cyl(HX + 0.12, WZ + 0.42, 0.042, DT, DT + 0.11, 'f4f1ea')                                 # her coffee cup
cyl(HX + 0.12, WZ + 0.42, 0.036, DT + 0.1, DT + 0.105, '3a2414')
office_chair(WX, WZ, -60)                                            # her chair, swivelled a little to her right


def trader(x, z, turn, look_deg, twist):
    """The stand-in, seated at (x, z) facing `turn` degrees: left hand on the keyboard, right hand on the mouse, her
    shoulders twisted `twist` degrees and her head `look_deg` degrees over her right shoulder, both measured from her
    hips. Built facing -z (her right is -x), then turned."""
    a = math.radians(twist)

    def tw(p):
        """A point of her upper body, twisted round her spine."""
        u, v = p[0] - x, p[2] - z
        return x + u * math.cos(a) + v * math.sin(a), p[1], z - u * math.sin(a) + v * math.cos(a)

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(a[0], a[1], a[2], r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def make():
        blob(x, 0.62, z + 0.02, 0.17, 0.1, 0.11, k.WOOD)                            # pelvis, on the seat
        blob(x, 0.74, z - 0.02, 0.16, 0.14, 0.11, k.WOOD)                           # belly
        for sd in (-1, 1):
            limb((x + sd * 0.1, 0.58, z), (x + sd * 0.11, 0.56, z - 0.44), 0.065)     # thigh, under the desk
            limb((x + sd * 0.11, 0.56, z - 0.44), (x + sd * 0.11, 0.08, z - 0.48), 0.05)
            blob(x + sd * 0.11, 0.045, z - 0.54, 0.045, 0.045, 0.1, k.WOOD)
        # right arm (her right is -x): hand on the mouse; left arm: hand on the keyboard
        arms = (((x - 0.19, 1.03, z - 0.08), (x - 0.26, 0.85, z - 0.28), (x - 0.29, DT + 0.05, z - 0.52),
                 (x - 0.3, DT + 0.035, z - 0.58)),
                ((x + 0.19, 1.03, z - 0.08), (x + 0.23, 0.85, z - 0.3), (x + 0.1, DT + 0.05, z - 0.55),
                 (x + 0.07, DT + 0.03, z - 0.6)))
        before = set(k.scene.objects)                                                 # chest, upper arms and neck,
        blob(x, 0.9, z - 0.06, 0.2, 0.2, 0.12, k.WOOD)                              # built square, then twisted
        for sh, el, _, _ in arms:
            limb(sh, el, 0.045)
        limb((x, 1.07, z - 0.08), (x, 1.15, z - 0.09), 0.035)                         # neck
        m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((-x, -z, 0))
        for o in set(k.scene.objects) - before:
            o.data.transform(m)
        for _, el, wr, hand in arms:                                                  # forearms down to the hands
            limb(tw(el), wr, 0.038)
            blob(*hand, 0.045, 0.022, 0.07, k.WOOD)
        hx, hy, hz = tw((x, 1.25, z - 0.1))
        t = math.radians(look_deg)
        lx, lz = -math.sin(t), -math.cos(t)                                           # where her face points
        blob(hx, hy, hz, 0.075, 0.105, 0.085, k.WOOD)
        blob(hx + lx * 0.085, hy - 0.015, hz + lz * 0.085, 0.02, 0.028, 0.02, k.WOOD)   # nose
        for e in (-28, 28):
            c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
            ex, ez = lx * c - lz * s, lx * s + lz * c
            blob(hx + ex * 0.078, hy + 0.015, hz + ez * 0.078, 0.013, 0.013, 0.013, '2a1f16')
        blob(hx - lx * 0.03, hy + 0.03, hz - lz * 0.03, 0.082, 0.1, 0.086, '4a3222')  # dark hair over the back
        blob(hx - lx * 0.1, hy + 0.0, hz - lz * 0.1, 0.05, 0.055, 0.05, '4a3222')     # gathered in a bun
    return turned(x, z, turn, make)


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert beat['pose'] == 'seated-over-shoulder' and beat['look'] == 'camera', beat
# she faces her screens (+x, heading -90), so her right is -z: shoulders a little and head well round over it
LOOK = 100
WITNESS = trader(WX, WZ, -90, LOOK, 20)
light('AREA', (WX - 2.0, 2.6, WZ - 1.6), 60, aim=(WX, 1.1, WZ), size=2.0)          # soft fill from the way in


def check():
    """Print solid things cut by the frame edge or straddling a phone strip edge, and her head top, seat and middle."""
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        if min((v.co.x - CAM.pos[0]) * math.sin(CAM.yaw) + (v.co.y - CAM.pos[2]) * math.cos(CAM.yaw)
               for v in o.data.vertices) < 0.1:
            continue                                                                    # behind us
        p = [CAM.p2(v.co.x, v.co.z, v.co.y) for v in o.data.vertices]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        c = [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in range(3)]
        near = math.hypot(c[0] - WX, c[1] - WZ) < 1.5
        if edges or (strips and near and o not in WITNESS):
            print('CUT' if edges else 'strip', '(%.1f, %.1f, %.1f)' % (c[0], c[2], c[1]), edges or strips,
                  '%.0f-%.0f' % (min(xs), max(xs)))
    ys = [CAM.p2(v.co.x, v.co.z, v.co.y)[1] for o in WITNESS for v in o.data.vertices]
    seat = CAM.p2(WX, 0.53, WZ)[1]
    print('head top %.0f, seat %.0f, middle %.0f' % (min(ys), seat, (min(ys) + seat) / 2))


check()


def glow(scene, *_):
    """Just before the shaded pass: screens, ticker, board, shades and frosted glass lit from within, the sun warm."""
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
    for o in SHADOWLESS:
        o.visible_shadow = False
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.8, 0.45, 0.25))
