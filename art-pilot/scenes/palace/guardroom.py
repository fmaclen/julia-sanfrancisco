"""Palace, guardroom: the young soldier on his break, eating instant noodles, caught mid-bite as the visitor looks in.

The palace guard's off-duty room: small, windowless, plain, two-tone painted walls over a vinyl tile floor. Along
the far wall a low cabinet carries the electric kettle on a tray, mugs, a tea tin and a stack of spare noodle cups, a
small TV above it on a swing arm turned towards the bench; then four grey steel lockers, a box and a sports bag on
top; in the far right corner a coat hook with his dress jacket and, hung over it, his peaked cap. A bench runs along
the right wall with a sturdy break-room table in front of it, 120 x 70 cm on square steel legs, and a stool pushed
back on its open side. Over the bench a hat shelf runs to the far corner (folded caps, two helmets, a box, the
first-aid box), a coat rail under its far end with two more jackets; nearer the door the duty roster board, the
wall phone beside it, then a cork notice board and a plain clock. The wall straight behind where people sit stays
bare below the shelf, so his head reads against plain paint.

The soldier, a thin conscript of about nineteen with a close-cropped haircut, in his plain dress uniform shirt, sits
on the bench at the table, square to it, facing across the room towards the TV. His left hand holds the noodle cup
at his chest, his right has just lifted a mouthful on the chopsticks over it, and he has looked up at the door: head
turned three-quarters to the visitor, the noodles still hanging. The table is open underneath, so his legs show.

The camera is the visitor in the doorway at the near left of the room, eye a little high (1.8 m), looking across into
the far right corner (corner: the far wall runs away to the left, the right wall towards us on the right). The jig's
middle line falls between his visible middle and the noodle cup (horizon moved with frame.Cam's cy).

Light: one bare fluorescent tube on the ceiling straight over the table throws a wide pool on the table, him and the
wall behind him; the TV adds a cool glow from across the room. No window: the corners fall dim, and a faint spill
from the corridor behind the visitor keeps the near side readable.

Run for the east-asia theme by layout.py: its own set. EMPTY=1 in the environment renders the room without him.
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

k.start(13)
EMPTY = bool(os.environ.get('EMPTY'))
RW, RD, TOP = 3.6, 6.0, 2.7                   # the room: x 0 to RW, z 0 (the door wall) to RD, the ceiling
LOWER, UPPER, STRIPE = '8e9a8e', 'd6d3c8', '5f6b60'   # institutional two-tone paint
STEEL, DARK = 'a3a8ac', '2a2c2e'
BX0, BX1, SEAT_Y = RW - 0.42, RW, 0.45        # the bench along the right wall
T0, T1, TZ0, TZ1, TT = RW - 1.15, RW - 0.45, 3.6, 4.8, 0.74    # the table in front of it: 70 x 120 cm
GLOW = []                                     # (object, colour, strength): lit from within at render time


def light(kind, at, energy, col='ffffff', aim=None, size=0.1, shadow=True, spot=None):
    """A light at world point `at`; spots and areas aim at a point, or straight down without one."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
    if spot:
        data.spot_size, data.spot_blend = math.radians(spot), 1.0
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


# ---------------------------------------------------------------------------------------------------------------------
# the room: vinyl tile floor, ceiling, four walls; the door wall with its opening is behind the visitor
box(-0.1, RW + 0.1, -0.05, 0, -0.1, RD + 0.1, '8e8d86')
for i in range(1, int(RW / 0.3) + 1):
    box(i * 0.3 - 0.004, i * 0.3 + 0.004, 0, 0.002, 0, RD, '74736c')
for i in range(1, int(RD / 0.3) + 1):
    box(0, RW, 0, 0.002, i * 0.3 - 0.004, i * 0.3 + 0.004, '74736c')
box(-0.1, RW + 0.1, TOP, TOP + 0.1, -0.1, RD + 0.1, 'cfccc2')
box(-0.1, RW + 0.1, 0, TOP, RD, RD + 0.1, UPPER)
box(RW, RW + 0.1, 0, TOP, 0, RD, UPPER)
box(-0.1, 0, 0, TOP, 0, RD, UPPER)
box(1.0, RW, 0, TOP, -0.1, 0, UPPER)                                      # the door wall, the doorway at x 0.2-1.0
box(-0.1, 0.2, 0, TOP, -0.1, 0, UPPER)
box(0.2, 1.0, 2.1, TOP, -0.1, 0, UPPER)
for wall in ('far', 'right', 'left'):                                     # lower paint, a dark stripe, skirting
    for y0, y1, d, col in ((0, 1.2, 0.004, LOWER), (1.2, 1.23, 0.006, STRIPE), (0, 0.1, 0.012, '4f5550')):
        if wall == 'far':
            box(0, RW, y0, y1, RD - d, RD, col)
        elif wall == 'right':
            box(RW - d, RW, y0, y1, 0, RD, col)
        else:
            box(0, d, y0, y1, 0, RD, col)

# along the far wall, left to right: the tea cabinet under the TV, four steel lockers, a coat hook
CX0, CX1, CD = 0.2, 1.0, 0.45
box(CX0, CX1, 0.08, 0.84, RD - CD, RD, 'b9b4a6')                          # a low steel-and-laminate cabinet
box(CX0 - 0.01, CX1 + 0.01, 0.84, 0.87, RD - CD - 0.02, RD, '8a857a')
box(CX0 + 0.03, CX1 - 0.03, 0, 0.08, RD - CD + 0.04, RD, '4f5550')
box((CX0 + CX1) / 2 - 0.004, (CX0 + CX1) / 2 + 0.004, 0.12, 0.8, RD - CD - 0.004, RD - CD, '7a756a')   # its doors
for sd in (-1, 1):
    box((CX0 + CX1) / 2 + sd * 0.05 - 0.01, (CX0 + CX1) / 2 + sd * 0.05 + 0.01, 0.6, 0.72, RD - CD - 0.02, RD - CD, DARK)
TOPC = 0.87
box(0.5, 0.94, TOPC, TOPC + 0.01, RD - 0.4, RD - 0.12, '6e6a62')                     # a tray: kettle, mugs
KX = 0.64
cyl(KX, RD - 0.26, 0.085, TOPC + 0.01, TOPC + 0.03, '3a3a3a')                         # the kettle's base
cyl(KX, RD - 0.26, 0.08, TOPC + 0.03, TOPC + 0.24, 'e8e6e0', r2=0.07)                 # a jug kettle
cyl(KX, RD - 0.26, 0.072, TOPC + 0.24, TOPC + 0.26, 'd0cec6')
rod((KX + 0.08, TOPC + 0.22, RD - 0.26), (KX + 0.12, TOPC + 0.1, RD - 0.26), 0.014, '3a3a3a')   # its handle
rod((KX - 0.08, TOPC + 0.2, RD - 0.3), (KX - 0.12, TOPC + 0.23, RD - 0.33), 0.018, 'e8e6e0', r2=0.01)   # spout
for x, z, col in ((0.82, RD - 0.33, 'f2f0ea'), (0.86, RD - 0.2, '5a7a9a')):
    cyl(x, z, 0.04, TOPC + 0.01, TOPC + 0.11, col)                                     # two mugs
for i, col in enumerate(('e8dcc0', 'efe6d2', 'e2d4b4')):                               # spare noodle cups, stacked
    cyl(0.36, RD - 0.25, 0.045, TOPC + i * 0.03, TOPC + i * 0.03 + 0.1, col, r2=0.05)
cyl(0.27, RD - 0.13, 0.05, TOPC, TOPC + 0.16, 'b8923a')                                 # a tea tin

# the TV above it on a swing arm, turned towards the bench
TVX, TVY, TVZ, TURN = 0.76, 2.0, RD - 0.28, 50
nx, nz = math.sin(math.radians(TURN)), -math.cos(math.radians(TURN))                   # its screen's facing
box(TVX - 0.07, TVX + 0.07, TVY - 0.1, TVY + 0.1, RD - 0.02, RD, DARK)                  # wall plate
rod((TVX, TVY, RD - 0.02), (TVX - nx * 0.04, TVY, TVZ - nz * 0.04), 0.025, DARK)        # arm
box(TVX - 0.34, TVX + 0.34, TVY - 0.2, TVY + 0.2, TVZ - 0.025, TVZ + 0.025, '1c1d20', turn=TURN)   # a small set
sx, sz = TVX + nx * 0.028, TVZ + nz * 0.028
screen = box(sx - 0.315, sx + 0.315, TVY - 0.175, TVY + 0.175, sz - 0.003, sz + 0.003, '8fb4e8', turn=TURN)
GLOW.append((screen, '9cc0f0', 1.3))
light('AREA', (sx + nx * 0.05, TVY, sz + nz * 0.05), 20, 'a8c4ff', aim=(RW - 0.25, 1.1, (TZ0 + TZ1) / 2), size=0.6)

LX0, LW, LH = 1.0, 0.4, 1.85                                                           # four lockers
for i in range(4):
    x0, x1 = LX0 + i * LW, LX0 + (i + 1) * LW
    box(x0, x1, 0.1, LH, RD - 0.5, RD, STEEL)
    box(x0 + 0.015, x1 - 0.015, 0.14, LH - 0.03, RD - 0.505, RD - 0.5, 'b2b7ba')       # the door, a shade lighter
    box(x0, x1, 0, 0.1, RD - 0.47, RD, '5c6166')                                        # plinth
    for y in (LH - 0.2, LH - 0.16, LH - 0.12, 0.3, 0.34, 0.38):                         # vent slits
        box(x0 + 0.1, x1 - 0.1, y, y + 0.015, RD - 0.51, RD - 0.5, '6e7478')
    box(x1 - 0.08, x1 - 0.05, 0.92, 1.1, RD - 0.53, RD - 0.505, DARK)                   # handle
box(LX0 + 0.1, LX0 + 0.62, LH, LH + 0.26, RD - 0.45, RD - 0.08, 'a88a5a', turn=4)       # a box on top
blob(LX0 + 1.2, LH + 0.12, RD - 0.25, 0.26, 0.12, 0.17, '2e3a52')                       # a sports bag

# a coat hook in the far right corner: his dress jacket hanging on it, his peaked cap hung over the same hook
HX, HY = 3.34, 1.8
box(HX - 0.12, HX + 0.12, HY - 0.03, HY + 0.03, RD - 0.025, RD, '6b4a2e')
rod((HX, HY, RD - 0.025), (HX, HY + 0.04, RD - 0.09), 0.008, 'c8ccd0')
JACKET = '4a5238'
blob(HX, HY - 0.14, RD - 0.09, 0.18, 0.09, 0.07, JACKET)                                  # shoulders on the hook
box(HX - 0.18, HX + 0.18, HY - 0.78, HY - 0.14, RD - 0.14, RD - 0.03, JACKET)             # body, hanging
box(HX - 0.01, HX + 0.01, HY - 0.78, HY - 0.2, RD - 0.145, RD - 0.14, '3a4028')          # its front edge
for sd in (-1, 1):
    rod((HX + sd * 0.18, HY - 0.16, RD - 0.09), (HX + sd * 0.19, HY - 0.74, RD - 0.09), 0.045, JACKET)   # sleeves
rod((HX, HY, RD - 0.1), (HX, HY - 0.02, RD - 0.19), 0.1, JACKET, r2=0.125)                 # the cap: crown facing
rod((HX, HY - 0.02, RD - 0.19), (HX, HY - 0.022, RD - 0.205), 0.126, JACKET)              # the room
rod((HX - 0.1, HY - 0.02, RD - 0.14), (HX + 0.1, HY - 0.02, RD - 0.14), 0.006, 'b8923a')  # a plain gold cord
box(HX - 0.09, HX + 0.09, HY - 0.2, HY - 0.09, RD - 0.13, RD - 0.115, '151515')          # its peak, hanging down

# the bench along the right wall and the small table in front of it
box(BX0, BX1, SEAT_Y - 0.04, SEAT_Y, 2.4, 5.5, '8a6a48')                               # a wooden slat seat
for i in range(1, 4):
    x = BX0 + i * (BX1 - BX0) / 4
    box(x - 0.004, x + 0.004, SEAT_Y, SEAT_Y + 0.001, 2.4, 5.5, '5e4630')
for z in (2.5, 3.95, 5.4):
    box(BX0 + 0.04, BX1, 0, SEAT_Y - 0.04, z - 0.03, z + 0.03, '5c6166')                # steel legs
box(T0, T1, TT - 0.04, TT, TZ0, TZ1, 'd8d2c0')                                          # a thick laminate top
box(T0 - 0.003, T1 + 0.003, TT - 0.04, TT - 0.01, TZ0 - 0.003, TZ1 + 0.003, '6e6a62')   # its dark edge band
box(T0 + 0.05, T1 - 0.05, TT - 0.12, TT - 0.04, TZ0 + 0.05, TZ1 - 0.05, '5c6166')        # a steel apron
for x in (T0 + 0.05, T1 - 0.05):
    for z in (TZ0 + 0.05, TZ1 - 0.05):
        box(x - 0.025, x + 0.025, 0, TT - 0.04, z - 0.025, z + 0.025, '5c6166')         # square steel legs
        box(x - 0.03, x + 0.03, 0, 0.02, z - 0.03, z + 0.03, '2a2c2e')                  # rubber feet


def stool(x, z, turn):
    """A plain stool: a square wooden seat on four splayed steel legs joined by a footrest ring."""
    box(x - 0.17, x + 0.17, 0.43, 0.46, z - 0.17, z + 0.17, '8a6a48', turn=turn)
    t = math.radians(turn)
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a, b = u * 0.13, v * 0.13
        top = (x + a * math.cos(t) - b * math.sin(t), 0.43, z + a * math.sin(t) + b * math.cos(t))
        foot = (x + 1.3 * (a * math.cos(t) - b * math.sin(t)), 0, z + 1.3 * (a * math.sin(t) + b * math.cos(t)))
        rod(foot, top, 0.012, '5c6166', seg=8)
    for (u0, v0), (u1, v1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        pa = [(x + w * 0.15 * math.cos(t) - q * 0.15 * math.sin(t), 0.18, z + w * 0.15 * math.sin(t) + q * 0.15 * math.cos(t))
              for w, q in ((u0, v0), (u1, v1))]
        rod(*pa, 0.008, '5c6166', seg=6)


# a stool on the table's open side, pushed back where someone got up from it
stool(1.92, 4.5, 20)
# on the table: the cup's peeled lid, a water bottle, his phone face down, the TV remote
cyl(T0 + 0.22, TZ0 + 0.33, 0.05, TT, TT + 0.003, 'd8d8d0')
cyl(T0 + 0.12, TZ1 - 0.25, 0.035, TT, TT + 0.2, 'd4e4ea')
cyl(T0 + 0.12, TZ1 - 0.25, 0.015, TT + 0.2, TT + 0.23, '2f5ea8')
box(T0 + 0.33, T0 + 0.41, TT, TT + 0.01, TZ0 + 0.12, TZ0 + 0.28, DARK, turn=12)
box(T0 + 0.25, T0 + 0.3, TT, TT + 0.02, TZ1 - 0.5, TZ1 - 0.32, '3a3a3a', turn=-20)

# the notice board over the bench's near end: cork, blank sheets pinned up unevenly
NZ0, NZ1, NY0, NY1 = 2.2, 2.9, 1.35, 1.9
box(RW - 0.03, RW, NY0, NY1, NZ0, NZ1, 'd0cfc8')
box(RW - 0.035, RW, NY0 + 0.03, NY1 - 0.03, NZ0 + 0.03, NZ1 - 0.03, 'b08a5a')
for z, y, w, h, col in ((2.28, 1.62, 0.21, 0.28, 'f4f1ea'), (2.51, 1.66, 0.21, 0.15, 'f2e6a0'),
                        (2.75, 1.55, 0.18, 0.25, 'f4f1ea'), (2.45, 1.43, 0.3, 0.1, 'e8eef2')):
    box(RW - 0.04, RW - 0.035, y - h / 2, y + h / 2, z - w / 2, z + w / 2, col)

# the wall behind the bench, as a guardroom uses it: a hat shelf with a coat rail under it running to the far corner,
# the duty roster board and the phone. The stretch of wall straight behind where people sit stays bare below the
# shelf, so heads read against plain paint
SY, SZ0, SZ1 = 1.98, 3.3, RD - 0.05                                                      # the shelf: its top, its run
box(RW - 0.26, RW, SY - 0.025, SY, SZ0, SZ1, 'b9b4a6')
for z in (SZ0 + 0.1, (SZ0 + SZ1) / 2, SZ1 - 0.1):
    box(RW - 0.2, RW, SY - 0.2, SY - 0.025, z - 0.012, z + 0.012, '5c6166')              # its brackets
rs = __import__('random').Random(21)
for z, col in ((4.35, '3f4a36'), (4.78, '46503a')):                                    # two helmets, crown up
    blob(RW - 0.14, SY + 0.07, z, 0.13, 0.11, 0.15, col)
    box(RW - 0.26, RW - 0.02, SY, SY + 0.02, z - 0.16, z + 0.16, col)                   # its brim
for i, z in enumerate((5.22, 5.48)):                                                    # folded caps, stacked
    for j in range(rs.randint(2, 3)):
        box(RW - 0.22, RW - 0.04, SY + j * 0.045, SY + j * 0.045 + 0.04, z - 0.11, z + 0.11, JACKET, turn=rs.uniform(-8, 8))
box(RW - 0.24, RW - 0.03, SY, SY + 0.16, 3.45, 3.78, 'f2f0ea')                          # the first-aid box,
box(RW - 0.245, RW - 0.24, SY + 0.05, SY + 0.11, 3.59, 3.64, '2f8a4a')                  # a plain green cross
box(RW - 0.245, RW - 0.24, SY + 0.075, SY + 0.085, 3.56, 3.67, '2f8a4a')
box(RW - 0.25, RW - 0.02, SY, SY + 0.12, 3.9, 4.12, 'a88a5a', turn=3)                    # and a box of odds
box(RW - 0.06, RW, 1.74, 1.78, 5.25, SZ1, '6b4a2e')                                     # the coat rail under it
for z, col, long in ((5.38, '4a5238', 0.72), (5.66, '3e4632', 0.66)):                    # others' jackets
    rod((RW - 0.03, 1.76, z), (RW - 0.07, 1.79, z), 0.008, 'c8ccd0')
    blob(RW - 0.1, 1.64, z, 0.07, 0.08, 0.16, col)
    box(RW - 0.15, RW - 0.03, 1.76 - long, 1.64, z - 0.15, z + 0.15, col)
    box(RW - 0.155, RW - 0.15, 1.76 - long, 1.6, z - 0.006, z + 0.006, '30362a')

# the duty roster board: a white board ruled into a grid, sheets pinned over it
RZ0, RZ1, RY0, RY1 = 3.38, 3.88, 1.3, 1.86
box(RW - 0.03, RW, RY0, RY1, RZ0, RZ1, 'b8bcc0')
box(RW - 0.035, RW, RY0 + 0.025, RY1 - 0.025, RZ0 + 0.025, RZ1 - 0.025, 'eef0f0')
for i in range(1, 5):
    y = RY0 + 0.025 + i * (RY1 - RY0 - 0.05) / 5
    box(RW - 0.037, RW - 0.035, y - 0.002, y + 0.002, RZ0 + 0.03, RZ1 - 0.03, '8a9096')
for z0, z1, y0, y1, col in ((3.42, 3.58, 1.5, 1.72, 'f4f1ea'), (3.64, 3.84, 1.36, 1.52, 'f2e6a0'),
                            (3.66, 3.8, 1.62, 1.8, 'f4f1ea')):
    box(RW - 0.041, RW - 0.037, y0, y1, z0, z1, col)
# the wall phone beside it: a grey set, its handset on the hook, the coiled cord hanging
PZ, PY = 4.0, 1.5
box(RW - 0.06, RW, PY - 0.11, PY + 0.11, PZ - 0.045, PZ + 0.045, '8a8d90')
rod((RW - 0.08, PY + 0.09, PZ + 0.02), (RW - 0.08, PY - 0.09, PZ + 0.02), 0.018, '6e7478')
rod((RW - 0.08, PY - 0.1, PZ + 0.02), (RW - 0.07, PY - 0.3, PZ + 0.01), 0.008, '3a3a3a')

# a plain wall clock near the door end of the right wall: hands and ticks, no numbers
KZ, KY = 1.7, 1.95
rod((RW, KY, KZ), (RW - 0.04, KY, KZ), 0.16, 'e8e6e0')
rod((RW - 0.04, KY, KZ), (RW - 0.045, KY, KZ), 0.14, 'f6f4ee')
for i in range(12):
    a = math.radians(i * 30)
    box(RW - 0.048, RW - 0.045, KY + 0.12 * math.cos(a) - 0.008, KY + 0.12 * math.cos(a) + 0.008,
        KZ + 0.12 * math.sin(a) - 0.008, KZ + 0.12 * math.sin(a) + 0.008, '2a2a2a')
rod((RW - 0.05, KY, KZ), (RW - 0.05, KY + 0.06, KZ - 0.04), 0.006, '2a2a2a')
rod((RW - 0.05, KY, KZ), (RW - 0.05, KY - 0.03, KZ + 0.09), 0.004, '2a2a2a')

# the fluorescent tube straight over the table: a white batten on the ceiling, the bare tube lit under it
FX, FZ = (T0 + T1) / 2, (TZ0 + TZ1) / 2
box(FX - 0.05, FX + 0.05, TOP - 0.05, TOP, FZ - 0.65, FZ + 0.65, 'e8e8e2')
GLOW.append((rod((FX, TOP - 0.075, FZ - 0.6), (FX, TOP - 0.075, FZ + 0.6), 0.016, 'ffffff'), 'f4fbff', 2.5))
light('SPOT', (FX, TOP - 0.1, FZ), 150, 'eef6ff', size=0.3, spot=170)       # its light: a wide pool, the walls fading
light('AREA', (0.6, 2.3, -0.4), 3, 'ffe8c8', aim=(2.0, 0.9, 3.5), size=1.0, shadow=False)   # corridor spill

# ---------------------------------------------------------------------------------------------------------------------
X0, Z0 = BX0 + 0.2, (TZ0 + TZ1) / 2 - 0.02    # where he sits: his hips on the bench, square to the table
CAM_AT = (0.6, 1.8, 0.05)                     # the visitor in the doorway, eye a little high
MID = (X0 - 0.12, 0.82, Z0)                   # what the camera centres: between his visible middle and the cup


def soldier(look):
    """The kit's mannequin seated on the bench facing -x across the table, thin: his left hand holds the noodle cup
    at his chest, his right the chopsticks over it with a mouthful lifted. His head faces `look` (world direction);
    close-cropped dark hair on the back of it shows which way that is."""
    W = k.WOOD

    def at(s, y, a):                          # s towards his right (+z), a ahead of him (-x)
        return X0 - a, y, Z0 + s

    def limb(p, q, r):
        rod(at(*p), at(*q), r, W, r2=r * 0.85)
        blob(*at(*p), r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    for (s, y, a), (rx, ry, rz) in (((0, 0.56, 0), (0.1, 0.17, 0.1)), ((0, 0.74, 0.03), (0.1, 0.14, 0.14)),
                                    ((0, 0.92, 0.06), (0.11, 0.17, 0.18))):
        blob(*at(s, y, a), rx, ry, rz, W)                                  # pelvis, belly, chest: a thin frame
    for sd in (-1, 1):
        limb((sd * 0.1, 0.53, 0.02), (sd * 0.12, 0.54, 0.44), 0.062)      # thighs along the bench
        limb((sd * 0.12, 0.54, 0.44), (sd * 0.13, 0.1, 0.48), 0.048)      # shins down
        rod(at(sd * 0.13, 0.045, 0.46), at(sd * 0.13, 0.045, 0.62), 0.042, W)
    limb((-0.19, 1.04, 0.06), (-0.23, 0.82, 0.2), 0.042)                  # left arm: the cup at his chest
    limb((-0.23, 0.82, 0.2), (-0.06, 0.93, 0.32), 0.036)
    blob(*at(-0.05, 0.94, 0.33), 0.04, 0.045, 0.04, W)
    cx, cy, cz = at(-0.03, 0.9, 0.36)
    cyl(cx, cz, 0.036, cy, cy + 0.105, 'efe6d2', r2=0.048)               # the noodle cup
    cyl(cx, cz, 0.044, cy + 0.08, cy + 0.1, 'c8703a', r2=0.047)           # a plain coloured band
    cyl(cx, cz, 0.046, cy + 0.105, cy + 0.107, 'd8b870')                  # the noodles inside
    limb((0.19, 1.04, 0.06), (0.25, 0.86, 0.22), 0.042)                   # right arm: the chopsticks lifted
    limb((0.25, 0.86, 0.22), (0.1, 1.06, 0.3), 0.036)
    blob(*at(0.09, 1.07, 0.31), 0.035, 0.045, 0.04, W)
    tip = (-0.02, 1.1, 0.38)
    for ds in (-0.012, 0.012):
        rod(at(0.1 + ds, 1.1, 0.26), at(tip[0] + ds, tip[1], tip[2]), 0.004, 'd8c090')
    for ds, da in ((-0.01, 0), (0.005, 0.01), (0.015, -0.008), (-0.018, 0.006)):   # the mouthful, hanging
        rod(at(tip[0] + ds, tip[1] - 0.005, tip[2] + da), at(-0.03 + ds * 1.5, 0.99, 0.36 + da), 0.005, 'e0c078')
    limb((0, 1.07, 0.07), (0, 1.13, 0.08), 0.032)                         # neck
    hx, hy, hz = at(0, 1.23, 0.08)
    lk = Vector(look).normalized()
    blob(hx, hy, hz, 0.072, 0.1, 0.082, W)                                # head
    blob(hx + lk.x * 0.082, hy + lk.y * 0.082 - 0.015, hz + lk.z * 0.082, 0.02, 0.027, 0.02, W)   # nose
    h = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s) / h, (lk.x * s + lk.z * c) / h
        blob(hx + ex * h * 0.075, hy + lk.y * 0.075 + 0.015, hz + ez * h * 0.075, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lk.x * 0.028, hy + 0.035, hz - lk.z * 0.028, 0.075, 0.072, 0.084, '221c18')   # close-cropped hair
    return Vector((hx, hy, hz))


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('noodles', 'camera'), beat
if not EMPTY:
    soldier(Vector(CAM_AT) - Vector((X0 - 0.08, 1.23, Z0)))

# the camera: the visitor in the doorway, turned to centre his visible middle
dx, dz = MID[0] - CAM_AT[0], MID[2] - CAM_AT[2]
D = math.hypot(dx, dz)
F = 1150
CAM = Cam(pos=CAM_AT, yaw=math.degrees(math.atan2(dx, dz)), f=F, cy=round(390 - F * (CAM_AT[1] - MID[1]) / D))


def glow(scene, *_):
    """Just before the shaded pass: the tube and the screen lit from within, a dim windowless room, no sun."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.03, 0.032, 0.035, 1)
    bpy.data.lights['sun'].energy = 0


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.5, 0.6, -0.4))
