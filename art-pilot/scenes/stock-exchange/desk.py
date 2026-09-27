"""Stock exchange, a brokerage's open-plan office at night: the analyst working late at her desk, alone.

The office is laid out the way an open-plan floor is used. Long desk benches stand in parallel rows, every one
pointing at the end wall and its windows: each bench is one desk top with places on both sides, facing each other
across a low fabric divider, two screens, keyboard and chair at every place, a drawer pedestal under each, some a mug,
papers, a desk plant or a photo frame, chairs tucked in or pushed back as they were left. Along the end wall run low
storage cabinets under the windows, box files and plants on top; between the windows hang a pinboard of notices,
framed photos on one line and a clock. A printer stands against the wall at the end of the aisle.

She sits at the first place of her bench, on its left side, facing her bank of four screens (two by two on one arm)
showing charts. Her right hand is still on the mouse and her left on the keyboard; her chair has swivelled a little
towards the aisle, her shoulders twist and her head turns over her right shoulder to look at the visitor. On her
desk: takeaway containers pushed to one corner, a mug, her phone; her office jacket hangs over her chair back, she
wears a hoodie.

The camera is the visitor who has walked up the aisle behind her and stopped at the end of her desk, off her right
shoulder, 2.8 m away (yaw 15), eye a little low: her bench runs away to the left, the screens face her past her
shoulder, the rows of dark desks run to the far windows. Her screens' faces show only from behind her side, and her
face is lit only when it turns towards them, so the visitor stands just behind her side: the screens light the half of
her face towards them. Her middle, head top to seat, sits on the jig's middle line.

Light: night, and her screens are the only real light. They light her face, hands and desk in a cool glow; the empty
desks and dark screens fall away into darkness, and the far windows hold nothing but a dull night sky.

Run for the south-asia theme by layout.py: this is its own set.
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

k.start(41)

WX, WZ = 0.0, 0.0                             # her seat, at the first place of her bench
DT, BW, PL, NP, AISLE = 0.74, 1.6, 1.4, 4, 1.6   # desk height, bench width, place width, places a side, aisle
E, Z0 = WX + 0.45, WZ - PL / 2                # the left edge of her bench, its near end
XL, XR = E - (BW + AISLE) - 1.6, E + 2 * (BW + AISLE) + BW + 1.6
ZF, ZB = Z0 - 4.0, Z0 + NP * PL + 2.4         # the way in behind us, the end wall with the windows
TOP = 2.8
WALL, CARPET, TOP_WOOD, FRAME, SEAT = 'cfcabd', '3e434c', 'b89a74', '4a4d55', '2e3440'
SKY = '27324a'                                # the night in the windows: no city, only a dull sky
GLOW = []                                     # (object, colour, strength): lit from within at render time
LONG = set()                                  # floor, walls and bench tops: may leave frame


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col, aim=None, size=0.1, shadow=True):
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


def monitor(x, z, turn, yc, rng, w=0.54, h=0.32, on=False):
    """A flat screen turned `turn` degrees (0 faces the camera), centred at height yc, on a bare arm. Switched off it
    is dark glass; on, a candlestick chart or a quote list on a dark ground, its text only light strokes."""
    def make():
        box(x - w / 2, x + w / 2, yc - h / 2, yc + h / 2, z, z + 0.03, '18191d')             # bezel
        box(x - w / 2 + 0.02, x + w / 2 - 0.02, yc - h / 2 + 0.02, yc + h / 2 - 0.02, z + 0.03, z + 0.045, '3a3d44')
        glass = box(x - w / 2 + 0.015, x + w / 2 - 0.015, yc - h / 2 + 0.015, yc + h / 2 - 0.015, z - 0.003, z,
                    '0d1a2c' if on else '1c1e24')
        if not on:
            return
        GLOW.append((glass, '0d1a2c', 1))
        x0, x1, y0, y1 = x - w / 2 + 0.035, x + w / 2 - 0.035, yc - h / 2 + 0.03, yc + h / 2 - 0.03

        def lit(a, b, c, d, col, s=2.5):
            GLOW.append((box(a, b, c, d, z - 0.006, z - 0.003, col), col, s))

        if rng.random() < 0.3:                                      # a quote list: rows of names and prices
            for r in range(7):
                ry = y1 - (r + 0.5) * (y1 - y0) / 7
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


# the office: carpet tiles, the end wall with its windows, the side walls and the way in; the ceiling is above frame
before = set(k.scene.objects)
box(XL, XR, -0.05, 0, ZF, ZB, CARPET)
for i in range(int((XR - XL) / 0.6) + 1):
    box(XL + i * 0.6 - 0.004, XL + i * 0.6 + 0.004, 0, 0.002, ZF, ZB, '353941')
for i in range(int((ZB - ZF) / 0.6) + 1):
    box(XL, XR, 0, 0.002, ZF + i * 0.6 - 0.004, ZF + i * 0.6 + 0.004, '353941')
box(XL, XR, TOP, TOP + 0.1, ZF, ZB, 'e6e4de')
back = box(XL, XR, 0, TOP, ZB, ZB + 0.2, WALL)
box(XL - 0.2, XL, 0, TOP, ZF, ZB, WALL)
box(XR, XR + 0.2, 0, TOP, ZF, ZB, WALL)
box(XL, XR, 0, TOP, ZF - 0.2, ZF, WALL)
box(XL, XR, 0, 0.1, ZB - 0.015, ZB, '55575c')                                            # skirting
LONG |= set(k.scene.objects) - before

# the windows in the end wall: openings with aluminium frames, a mullion and a transom, glass with only night in it;
# a venetian blind half down in one
SILL, HEAD = 0.95, 2.45
WINS = (-2.3, 2.85, 8.05)                     # over the aisles, clear of the cabinets' plants
for wx in WINS:
    cut(back, box(wx - 1.0, wx + 1.0, SILL, HEAD, ZB - 0.1, ZB + 0.3, '000000'))
    GLOW.append((box(wx - 1.0, wx + 1.0, SILL, HEAD, ZB + 0.12, ZB + 0.13, SKY), SKY, 0.5))
    for a, b in ((wx - 1.0, wx - 0.96), (wx - 0.02, wx + 0.02), (wx + 0.96, wx + 1.0)):
        box(a, b, SILL, HEAD, ZB + 0.06, ZB + 0.11, '9a9ea4')
    for y in (SILL, 2.0, HEAD - 0.04):
        box(wx - 1.0, wx + 1.0, y, y + 0.04, ZB + 0.06, ZB + 0.11, '9a9ea4')
    box(wx - 1.06, wx + 1.06, SILL - 0.03, SILL, ZB - 0.08, ZB, 'e2e0da')                  # sill
blind = WINS[2]
box(blind - 0.98, blind + 0.98, 2.4, 2.47, ZB - 0.02, ZB + 0.04, 'd8d8d4')             # its head rail
for i in range(16):                                                                      # slats down to mid-window
    y = 2.38 - i * 0.045
    box(blind - 0.97, blind + 0.97, y - 0.012, y, ZB - 0.03, ZB + 0.03, 'dcdcd8')

# along the end wall, under the windows: low storage cabinets, box files, plants and a stack of archive boxes on top
rng = random.Random(7)
CAB = 0.8
for x0 in range(int(XL + 0.3), int(XR - 0.5)):
    box(x0 + 0.01, x0 + 0.99, 0, CAB, ZB - 0.48, ZB, 'b8b4aa')
    box(x0 + 0.47, x0 + 0.53, 0.3, 0.33, ZB - 0.5, ZB - 0.48, '6a6c70')                    # handles
box(int(XL + 0.3), int(XR - 0.5), CAB, CAB + 0.03, ZB - 0.5, ZB, '9c9890')                # the top
x = XL + 0.6
while x < XR - 1.0:
    r = rng.random()
    if r < 0.3:                                                                          # a row of box files
        for i in range(rng.randint(3, 6)):
            box(x + i * 0.085, x + i * 0.085 + 0.075, CAB + 0.03, CAB + 0.35, ZB - 0.38, ZB - 0.06,
                rng.choice(['2e4a6b', '7a2f2f', '3a5a3a', 'd8d0b8', '444448']))
        x += 0.6
    elif r < 0.5:                                                                        # a potted plant
        cyl(x + 0.15, ZB - 0.24, 0.13, CAB + 0.03, CAB + 0.28, rng.choice(['e8e4da', '6a5a4a', '3a3c40']), r2=0.16)
        for _ in range(rng.randint(3, 5)):
            blob(x + 0.15 + rng.uniform(-0.12, 0.12), CAB + 0.42 + rng.uniform(0, 0.25), ZB - 0.24 + rng.uniform(-0.08, 0.08),
                 rng.uniform(0.1, 0.16), rng.uniform(0.1, 0.18), rng.uniform(0.08, 0.12), rng.choice(['2f6a36', '3f7a3a']))
        x += 0.5
    elif r < 0.62:                                                                       # archive boxes, stacked
        for i in range(rng.randint(1, 2)):
            box(x, x + 0.42, CAB + 0.03 + i * 0.26, CAB + 0.29 + i * 0.26, ZB - 0.4, ZB - 0.08, 'c4a878',
                turn=rng.uniform(-6, 6))
        x += 0.6
    else:
        x += rng.uniform(0.4, 1.1)                                                       # a bare stretch

# between the windows: a pinboard of notices, framed photos on one hanging line, a clock
PB = (WINS[0] + WINS[1]) / 2
box(PB - 0.6, PB + 0.6, 1.2, 1.95, ZB - 0.03, ZB, '8a6a4a')                               # the pinboard
box(PB - 0.56, PB + 0.56, 1.24, 1.91, ZB - 0.035, ZB - 0.03, 'b89a6a')
for _ in range(9):
    nx, ny = rng.uniform(PB - 0.5, PB + 0.38), rng.uniform(1.3, 1.72)
    box(nx, nx + rng.uniform(0.1, 0.2), ny, ny + rng.uniform(0.12, 0.2), ZB - 0.04, ZB - 0.035,
        rng.choice(['f4f1ea', 'f4f1ea', 'f2e27a', 'bfe0f0', 'f0c0c0']), turn=0)
FR = (WINS[1] + WINS[2]) / 2
for dx, w, h, col in ((-0.75, 0.4, 0.3, '2a2a2a'), (-0.2, 0.3, 0.4, 'd8d0c0'), (0.3, 0.5, 0.36, '5a3a22')):
    box(FR + dx - w / 2, FR + dx + w / 2, 1.75 - h / 2, 1.75 + h / 2, ZB - 0.03, ZB, col)       # frame
    box(FR + dx - w / 2 + 0.04, FR + dx + w / 2 - 0.04, 1.75 - h / 2 + 0.04, 1.75 + h / 2 - 0.04, ZB - 0.035, ZB - 0.03,
        rng.choice(['6a7a8a', '8a7a5a', '5a6a4a']))                                           # the photo
rod((FR + 0.95, 1.85, ZB - 0.04), (FR + 0.95, 1.85, ZB), 0.16, '2a2a2e', seg=24)          # the clock: rim,
rod((FR + 0.95, 1.85, ZB - 0.045), (FR + 0.95, 1.85, ZB - 0.04), 0.145, 'f4f1ea', seg=24)  # face, hands
box(FR + 0.945, FR + 0.955, 1.85, 1.95, ZB - 0.05, ZB - 0.045, '1a1a1a')
box(FR + 0.95, FR + 1.02, 1.845, 1.855, ZB - 0.05, ZB - 0.045, '1a1a1a')


# the printer against the end wall's cabinets, at the head of the aisle beside her bench
def printer(x, z):
    box(x - 0.3, x + 0.3, 0, 0.55, z - 0.25, z + 0.25, '5a5c60')                              # its stand
    box(x - 0.28, x + 0.28, 0.55, 0.95, z - 0.24, z + 0.24, 'd4d2cc')
    box(x - 0.2, x + 0.2, 0.95, 1.0, z - 0.16, z + 0.2, 'bcbab4')
    box(x - 0.18, x + 0.18, 0.72, 0.74, z - 0.3, z - 0.24, 'f4f1ea')                         # a sheet in the tray


def bench(b, rng):
    """A desk bench running away from us: one top on panel legs, a low fabric divider down the middle, four places
    a side, each with two dark screens, keyboard and chair, a drawer pedestal under it, some with a mug, papers, a
    desk plant or a photo frame."""
    x0 = E + b * (BW + AISLE)
    xc = x0 + BW / 2
    LONG.add(box(x0, x0 + BW, DT - 0.03, DT, Z0, Z0 + NP * PL, TOP_WOOD))
    for lz in (Z0 + 0.05, Z0 + NP * PL / 2, Z0 + NP * PL - 0.05):
        box(x0 + 0.08, x0 + BW - 0.08, 0, DT - 0.03, lz - 0.025, lz + 0.025, FRAME)
    LONG.add(box(xc - 0.015, xc + 0.015, DT, DT + 0.38, Z0 + 0.02, Z0 + NP * PL - 0.02, '5a6474'))   # fabric divider
    for j in range(NP):
        pz = Z0 + PL / 2 + j * PL
        for s in (-1, 1):
            ex = x0 + (BW if s > 0 else 0)
            mine = (b, j, s) == (0, 0, -1)
            if not mine:
                for dz in (-0.28, 0.28):
                    mx = xc + s * 0.18
                    monitor(mx, pz + dz, -90 * s, DT + 0.3, rng)
                    rod((mx + s * 0.04, DT, pz + dz), (mx + s * 0.04, DT + 0.2, pz + dz), 0.02, '26272c')
                    box(mx - 0.1, mx + 0.1, DT, DT + 0.012, pz + dz - 0.1, pz + dz + 0.1, '26272c')
            px = ex - s * 0.25                                                        # the drawer pedestal
            box(min(px, ex - s * 0.65), max(px, ex - s * 0.65), 0, 0.6, pz + 0.2, pz + 0.62, '8a8e94')
            if mine:
                continue

            def at(d):
                return ex - s * d                                                    # d metres in from the edge
            kx = sorted((at(0.12), at(0.28)))
            box(kx[0], kx[1], DT, DT + 0.02, pz - 0.22, pz + 0.22, '26272c')         # keyboard
            blob(at(0.2), DT + 0.012, pz + s * 0.34, 0.035, 0.015, 0.05, '26272c')   # mouse, at the right hand
            r = rng.random()
            if r < 0.3:
                cyl(at(0.35), pz - s * 0.5, 0.04, DT, DT + 0.1, rng.choice(['f4f1ea', 'c23a3a', '2e4a6b']))
            elif r < 0.55:
                px = at(0.4)
                box(px - 0.15, px + 0.15, DT, DT + rng.uniform(0.01, 0.05), pz - s * 0.45 - 0.11,
                    pz - s * 0.45 + 0.11, 'f4f1ea', turn=rng.uniform(-20, 20))
            elif r < 0.7:                                                            # a desk plant
                cyl(at(0.55), pz - s * 0.55, 0.06, DT, DT + 0.11, 'e8e4da')
                blob(at(0.55), DT + 0.17, pz - s * 0.55, 0.08, 0.08, 0.08, '3f7a3a')
            elif r < 0.8:                                                            # a photo frame, turned to the seat
                box(at(0.6) - 0.01, at(0.6) + 0.01, DT, DT + 0.15, pz - s * 0.55 - 0.08, pz - s * 0.55 + 0.08, 'c8b89a')
            gone = rng.random() < 0.4                                                # a chair left pushed back
            office_chair(ex + s * (rng.uniform(0.7, 0.9) if gone else 0.42), pz + rng.uniform(-0.15, 0.15),
                         90 * s + (rng.uniform(20, 50) * rng.choice((-1, 1)) if gone else rng.uniform(-8, 8)),
                         jacket=rng.choice(['5a4a3a', '3a4a5a']) if rng.random() < 0.08 else None)


rng = random.Random(12)
for b in (-1, 0, 1, 2):
    bench(b, rng)
printer(E - AISLE / 2, ZB - 1.0)

# her place, on the left side of her bench, the first place: four screens two by two on one arm, keyboard, mouse at
# her right, her phone and mug, the takeaway containers pushed to the far corner, her jacket over her chair back
HX = E                                        # her desk edge
MX = HX + 0.45                                # the screens, pulled forward on their arm
srng = random.Random(3)
for dz in (-0.28, 0.28):
    for yc in (DT + 0.3, DT + 0.64):
        monitor(MX, WZ + dz, 90, yc, srng, on=True)
rod((MX + 0.08, DT, WZ), (MX + 0.08, DT + 0.8, WZ), 0.022, '26272c')                     # the arm's pole
rod((MX + 0.08, DT + 0.47, WZ - 0.3), (MX + 0.08, DT + 0.47, WZ + 0.3), 0.018, '26272c')
box(MX + 0.02, MX + 0.2, DT, DT + 0.02, WZ - 0.08, WZ + 0.08, '26272c')                  # its clamp
box(HX + 0.08, HX + 0.24, DT, DT + 0.02, WZ - 0.22, WZ + 0.22, '26272c')                  # keyboard
blob(HX + 0.16, DT + 0.014, WZ - 0.36, 0.05, 0.016, 0.035, '26272c')                      # mouse
box(HX + 0.06, HX + 0.28, DT, DT + 0.004, WZ - 0.5, WZ - 0.26, '3a3d44')                  # mouse mat
cyl(HX + 0.18, WZ - 0.6, 0.042, DT, DT + 0.1, 'd8d2c4')                                   # her mug
box(HX + 0.36, HX + 0.44, DT, DT + 0.01, WZ - 0.62, WZ - 0.46, '1a1b1f', turn=15)         # her phone, face down
for tx, tz, ty, turn in ((0.2, 0.58, 0, 8), (0.21, 0.59, 0.065, -4), (0.4, 0.64, 0, 20)):  # takeaway containers
    box(HX + tx - 0.1, HX + tx + 0.1, DT + ty, DT + ty + 0.06, WZ + tz - 0.08, WZ + tz + 0.08, 'c8ccd0', turn=turn)
box(HX + 0.3, HX + 0.5, DT, DT + 0.012, WZ + 0.4, WZ + 0.56, 'b8bcc0', turn=35)           # a lid, off
box(HX + 0.08, HX + 0.3, DT, DT + 0.14, WZ + 0.58, WZ + 0.68, 'a8845a', turn=-10)          # the paper bag
office_chair(WX, WZ, -70, jacket='8a7c64')                    # her chair, swivelled a little towards the aisle



def analyst(x, z, turn, look_deg, twist):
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
        arms = (((x - 0.19, 1.03, z - 0.08), (x - 0.26, 0.85, z - 0.28), (x - 0.34, DT + 0.05, z - 0.55),
                 (x - 0.36, DT + 0.035, z - 0.61)),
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
        blob(hx - lx * 0.03, hy + 0.03, hz - lz * 0.03, 0.082, 0.1, 0.086, '2a1f18')  # black hair over the back
        blob(hx - lx * 0.1, hy - 0.01, hz - lz * 0.1, 0.05, 0.055, 0.05, '2a1f18')    # tied back
    return turned(x, z, turn, make)


# the visitor stands in the aisle at the end of her desk, off her right shoulder, centred on her from her back to her
# hands; eye a little low, so the far windows show above the rows of screens
YAW, DIST = 15, 2.8
FX = WX + 0.25                                # her visible middle, between her back and her hands
CAM = Cam(pos=(FX - DIST * math.sin(math.radians(YAW)), 1.5, WZ - DIST * math.cos(math.radians(YAW))), yaw=YAW, cy=128)

THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('turn-from-screens', 'camera'), beat
TURN = -90                                    # facing her screens (+x): her right, towards us, is -z
WITNESS = analyst(WX, WZ, TURN, facing(WX, WZ, CAM.pos[0], CAM.pos[2]) - TURN, 25)


def check():
    """Print solid things cut by the frame edge or straddling a phone strip edge near her, and her extent."""
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        if min((v.co.x - CAM.pos[0]) * math.sin(CAM.yaw) + (v.co.y - CAM.pos[2]) * math.cos(CAM.yaw)
               for v in o.data.vertices) < 0.1:
            continue                                                                    # behind us
        p = [CAM.p2(v.co.x, v.co.z, v.co.y) for v in o.data.vertices]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890 or max(ys) < 0:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        c = [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in range(3)]
        near = math.hypot(c[0] - WX, c[1] - WZ) < 1.2
        if (edges and near) or (strips and near and o not in WITNESS):
            print('CUT' if edges else 'strip', '(%.2f, %.2f, %.2f)' % (c[0], c[2], c[1]), edges or strips,
                  '%.0f-%.0f' % (min(xs), max(xs)))
    p = [CAM.p2(v.co.x, v.co.z, v.co.y) for o in WITNESS for v in o.data.vertices]
    top, seat = min(q[1] for q in p), CAM.p2(WX, 0.53, WZ)[1]
    print('head top %.0f, seat %.0f, middle %.0f, x %.0f-%.0f' % (top, seat, (top + seat) / 2,
                                                                  min(q[0] for q in p), max(q[0] for q in p)))


check()


def glow(scene, *_):
    """Just before the shaded pass: the screens and the night windows lit from within, no sun, a dark room."""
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
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.012, 0.014, 0.02, 1)
    bpy.data.lights['sun'].energy = 0


# the screens' glow: one soft cool panel the size of the bank, facing her; the night's faint glow through the windows
light('AREA', (MX - 0.02, DT + 0.47, WZ), 22, 'bcd4ff', aim=(WX, 1.0, WZ), size=0.9)
for wx in WINS:
    light('AREA', (wx, 1.7, ZB - 0.1), 6, '8a9ac0', aim=(wx, 0.5, ZB - 4), size=2.0, shadow=False)

bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=(0, 1, 0))
