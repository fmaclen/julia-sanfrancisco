"""Foreign ministry: the ambassador in her office, seen by the visitor who has just come in.

The room is laid out the way an office works. Her desk stands square in the room facing the door, its back to the
tall window; she stands behind it facing the window, her back to the visitor and her hands clasped behind it, and
looks over her shoulder at the visitor. The desk cuts her at the waist and carries what she was working on: papers,
a folder, a telephone, a ceramic table lamp at its front corner. Her chair is pushed back beside her. Bookcases flank the window, the flag stands at her
shoulder, a floor globe stands on its own left of the left bookcase, a visitor chair waits at the desk's front corner, and on the right
wall a sideboard holds a tea tray under a plain portrait frame.

The camera is the visitor, standing just inside the door at eye height, a little to the left, turned 32 degrees to
the right: the desk's front and left side both show, and the back wall runs across the picture. Her visible middle
sits on the jig's middle line (horizon moved with frame.Cam's cy).

Late afternoon sun comes in low through the window behind her and lays the window's bars across the desk and the
floor in front of it. The window is the main light: the room is dim, she stands dark against the glass, rim-lit from
behind, her face in shade but readable. The desk lamp lights the desk only; a faint fill from the door side.

Rendered per theme by ../../kit/storyboard.py: the theme's acting beat in scene.json picks the gaze.
The other themes are their own sets: south-asia the under secretary in the records room (records.py), africa the
attache on the stairs (stair.py).
"""
import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import asset, blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

SETS = {'south-asia': 'records.py', 'africa': 'stair.py'}   # other themes are their own sets
if os.environ['THEME'] in SETS:
    import runpy
    runpy.run_path(str(Path(__file__).with_name(SETS[os.environ['THEME']])))
    sys.exit()

CAM = Cam(yaw=32, cy=268)
k.start(7)

WX, WZ = CAM.ahead(4.2)                       # the ambassador, close enough to fill the phone view
ZB = WZ + 1.35                                # the back wall, with the window behind her
XL, XR = WX - 3.6, WX + 3.0                   # side walls
TOP = 3.3
FLOOR, BOARD, WALL, TRIM, PANEL = 'b88a5a', '8a6440', 'e8e2d4', 'a89c84', 'd6cebc'
WOOD, DARK, CURTAIN, GLASS = '6b3e24', '4a2a18', '6f86a8', 'f2efe6'
GLOW = []                                     # (object, colour, strength): lit from within at render time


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
        data.spot_size, data.spot_blend = math.radians(spot), 0.6
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def panel(x0, x1, y0, y1, z, col=TRIM, w=0.035):
    """A moulded panel on a wall facing the camera (-z): a thin frame standing proud of it."""
    for a, b, c, d in ((x0, x1, y0, y0 + w), (x0, x1, y1 - w, y1), (x0, x0 + w, y0, y1), (x1 - w, x1, y0, y1)):
        box(a, b, c, d, z - 0.015, z, col)


def drape(x0, x1, y0, y1, z, folds=3):
    """A heavy curtain hanging straight: a few soft vertical folds side by side."""
    r = (x1 - x0) / folds / 2
    for i in range(folds):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=1, radius2=1, depth=y1 - y0)
        bmesh.ops.scale(bm, vec=(r * 1.05, 0.07, 1), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(x0 + r * (2 * i + 1), z, (y0 + y1) / 2), verts=bm.verts)
        k.obj(bm, CURTAIN)


def bookcase(x0, x1, z, height=2.3, depth=0.35, seed=0):
    """A tall open bookcase against the back wall, its shelves filled unevenly with books, a few ornaments."""
    rng = __import__('random').Random(seed)
    box(x0, x1, 0, height, z - 0.03, z, WOOD)                                          # back
    for a, b in ((x0, x0 + 0.04), (x1 - 0.04, x1)):
        box(a, b, 0, height, z - depth, z, WOOD)                                       # sides
    box(x0, x1, height - 0.08, height, z - depth - 0.02, z, WOOD)                      # top
    box(x0, x1, 0, 0.1, z - depth, z, WOOD)                                            # plinth
    box(x0 + 0.04, x1 - 0.04, 0.1, height - 0.06, z - 0.05, z - 0.03, DARK)            # the dark back inside
    shelves = [0.1 + i * (height - 0.2) / 5 for i in range(6)]
    for y in shelves:
        box(x0, x1, y - 0.025, y, z - depth, z, WOOD)
    for lo, hi in zip(shelves, shelves[1:]):
        x = x0 + 0.06
        while x < x1 - 0.1:
            if rng.random() < 0.12:                                       # a gap, or a lying stack
                x += rng.uniform(0.06, 0.16)
                continue
            w, h = rng.uniform(0.025, 0.05), rng.uniform(0.6, 0.88) * (hi - lo - 0.03)
            if x + w > x1 - 0.06:
                break
            box(x, x + w, lo, lo + h, z - depth + 0.04, z - 0.06, rng.choice(['7a2e2a', '2e4a6b', '3e5a3a', 'b89a5a', '5a3a52', 'd8cfb8']))
            x += w + 0.003


# the room: plank floor running away from the camera, ceiling, three walls; the fourth (with the door) is behind us
box(XL, XR, -0.05, 0, -1.0, ZB, FLOOR)
for i in range(int((XR - XL) / 0.18) + 1):
    x = XL + i * 0.18
    box(x - 0.004, x + 0.004, 0, 0.002, -1.0, ZB, BOARD)
box(XL, XR, TOP, TOP + 0.2, -1.0, ZB, WALL)
back = box(XL, XR, 0, TOP, ZB, ZB + 0.12, WALL)                       # thin, so the low sun gets through its window
box(XL - 0.12, XL, 0, TOP, -1.0, ZB, WALL)
box(XR, XR + 0.12, 0, TOP, -1.0, ZB, WALL)
for z0, z1, x0, x1 in ((ZB - 0.02, ZB, XL, XR),):
    box(x0, x1, 0, 0.14, z0 - 0.02, z1, TRIM)                          # skirting
    box(x0, x1, 0.95, 0.99, z0 - 0.02, z1, TRIM)                       # dado rail
    box(x0, x1, TOP - 0.18, TOP, z0 - 0.1, z1, TRIM)                   # cornice
box(XR - 0.02, XR, 0, 0.14, -1.0, ZB, TRIM)
box(XR - 0.02, XR, 0.95, 0.99, -1.0, ZB, TRIM)
box(XR - 0.1, XR, TOP - 0.18, TOP, -1.0, ZB, TRIM)

# the tall window behind her: an opening cut in the back wall, white bars, a glowing sheer beyond, heavy curtains
BX = WX + (ZB - WZ) * math.tan(CAM.yaw)                                               # the wall behind her, as seen
W0, W1, SILL, HEAD = BX - 0.7, BX + 0.7, 0.55, 2.65
cut(back, box(W0, W1, SILL, HEAD, ZB - 0.3, ZB + 0.4, '000000'))
for a, b in ((W0, W0 + 0.06), (W1 - 0.06, W1), (BX - 0.025, BX + 0.025)):
    box(a, b, SILL, HEAD, ZB + 0.04, ZB + 0.1, 'f4f1ea')
for y in (SILL, 1.25, 1.95, HEAD - 0.06):
    box(W0, W1, y, y + 0.05, ZB + 0.04, ZB + 0.1, 'f4f1ea')
box(W0 - 0.1, W1 + 0.1, SILL - 0.06, SILL, ZB - 0.12, ZB + 0.12, 'f4f1ea')          # sill
s = (ZB + 2.5) / ZB                                                                    # the lit sheer, well beyond
GLOW.append((box(W0 * s - 0.5, W1 * s + 0.5, 0, 4.2, ZB + 2.5, ZB + 2.55, GLASS), GLASS, 1.6))
drape(W0 - 0.42, W0 - 0.04, 0.02, 2.95, ZB - 0.12)
drape(W1 + 0.04, W1 + 0.42, 0.02, 2.95, ZB - 0.12)
box(W0 - 0.55, W1 + 0.55, 2.95, 3.12, ZB - 0.2, ZB, DARK)                            # pelmet

# bookcases flanking the window, wall panels either side of them
bookcase(W0 - 1.75, W0 - 0.55, ZB, seed=1)
bookcase(W1 + 0.55, W1 + 1.75, ZB, seed=2)
for x0, x1 in ((XL + 0.2, W0 - 1.95), (W1 + 1.95, XR - 0.2)):
    if x1 - x0 > 0.3:
        panel(x0, x1, 0.22, 0.85, ZB)
        panel(x0, x1, 1.1, 2.7, ZB)

# the flag at her shoulder, furled on its pole, in front of the right curtain
fx, fz = BX + 0.55, ZB - 0.45
for a in (0, 120, 240):
    c, s2 = math.cos(math.radians(a)), math.sin(math.radians(a))
    rod((fx, 0.0, fz), (fx + 0.22 * c, 0.02, fz + 0.22 * s2), 0.012, 'b8923a')
rod((fx, 0, fz), (fx, 2.45, fz), 0.016, DARK)
rod((fx, 2.45, fz), (fx, 2.6, fz), 0.03, 'c9a227', r2=0.002)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.05, radius2=0.1, depth=1.1)
bmesh.ops.translate(bm, vec=(fx, fz, 1.85), verts=bm.verts)
k.obj(bm, 'a8322a')                                                                    # the furled flag

# her desk, square in the room facing the door: panelled front, drawers on her side, a leather top
D0, D1, DF, DB, DT = WX - 1.05, WX + 0.75, WZ - 0.95, WZ - 0.2, 0.76
box(D0, D1, DT - 0.04, DT, DF - 0.03, DB + 0.03, DARK)                                 # the top
box(D0 + 0.05, D1 - 0.05, DT - 0.035, DT + 0.002, DF + 0.12, DB - 0.12, '3f5a3a')      # green leather inlay
for x0, x1 in ((D0, D0 + 0.5), (D1 - 0.5, D1)):
    box(x0, x1, 0.06, DT - 0.04, DF, DB, WOOD)                                         # pedestals
    box(x0 + 0.04, x1 - 0.04, 0.0, 0.06, DF + 0.03, DB - 0.03, DARK)                   # plinths
box(D0 + 0.5, D1 - 0.5, 0.35, DT - 0.04, DF + 0.02, DF + 0.05, WOOD)                   # modesty panel
for x0, x1 in ((D0, D0 + 0.5), (D1 - 0.5, D1), (D0 + 0.5, D1 - 0.5)):                  # raised panels on the front
    panel(x0 + 0.07, x1 - 0.07, 0.42 if x0 == D0 + 0.5 else 0.14, DT - 0.1, DF - 0.001, col='8a5a38', w=0.025)
# on the desk: papers, an open folder, the telephone, a pen stand, a teacup, the lamp at her left
box(WX - 0.45, WX - 0.12, DT, DT + 0.012, WZ - 0.62, WZ - 0.4, 'f4f1ea', turn=8)
box(WX - 0.4, WX - 0.08, DT + 0.012, DT + 0.02, WZ - 0.66, WZ - 0.44, 'ece6d6', turn=-5)
box(WX + 0.05, WX + 0.42, DT, DT + 0.015, WZ - 0.7, WZ - 0.44, '2e4a6b', turn=-10)       # the folder
box(WX + 0.08, WX + 0.38, DT + 0.015, DT + 0.02, WZ - 0.68, WZ - 0.47, 'f4f1ea', turn=-10)
box(D1 - 0.38, D1 - 0.16, DT, DT + 0.06, DB - 0.34, DB - 0.14, '2a2a2a')                # telephone body
rod((D1 - 0.36, DT + 0.08, DB - 0.24), (D1 - 0.18, DT + 0.08, DB - 0.24), 0.022, '2a2a2a')   # its handset
cyl(D0 + 0.62, DB - 0.2, 0.035, DT, DT + 0.11, 'b8923a')                                # pen stand
cyl(D1 - 0.1, DF + 0.25, 0.04, DT, DT + 0.06, 'f4f1ea')                                 # teacup
cyl(D1 - 0.1, DF + 0.25, 0.065, DT, DT + 0.008, 'f4f1ea')                               # its saucer
lx, lz = D0 + 0.22, DF + 0.22                                 # ceramic table lamp with a fabric drum shade
cyl(lx, lz, 0.07, DT, DT + 0.02, 'b8923a')                                              # brass foot
blob(lx, DT + 0.14, lz, 0.085, 0.12, 0.085, '8fa894')                                   # celadon vase body
cyl(lx, lz, 0.03, DT + 0.24, DT + 0.34, '8fa894', r2=0.02)                              # its neck
rod((lx, DT + 0.34, lz), (lx, DT + 0.42, lz), 0.008, 'b8923a')                          # brass stem into the shade
GLOW.append((cyl(lx, lz, 0.14, DT + 0.37, DT + 0.55, 'efe4c8', r2=0.1, seg=24), 'ffe2b0', 1.2))   # lit shade
light('SPOT', (lx, DT + 0.4, lz), 40, aim=(lx + 0.35, DT, lz - 0.12), size=0.05, spot=80)   # its pool on the desk

# her high-backed chair, pushed back and turned beside her
cx, cz = WX - 0.75, WZ + 0.2
box(cx - 0.3, cx + 0.3, 0.45, 0.55, cz - 0.28, cz + 0.28, '4a2a1e', turn=25)
box(cx - 0.3, cx + 0.3, 0.55, 1.25, cz + 0.2, cz + 0.3, '4a2a1e', turn=25)
for a in (-1, 1):
    box(cx + a * 0.32 - 0.04, cx + a * 0.32 + 0.04, 0.55, 0.75, cz - 0.25, cz + 0.25, DARK, turn=25)   # arms
cyl(cx, cz, 0.03, 0.06, 0.45, '2a2a2a')
for a in range(5):
    t = math.radians(a * 72)
    rod((cx, 0.06, cz), (cx + 0.28 * math.cos(t), 0.03, cz + 0.28 * math.sin(t)), 0.02, '2a2a2a')

# the right wall: a sideboard with a tea tray and a lamp under a plain gilt portrait frame; a plant in the corner
sz0, sz1 = ZB - 2.6, ZB - 1.1
box(XR - 0.5, XR, 0.08, 0.85, sz0, sz1, WOOD)
box(XR - 0.53, XR, 0.85, 0.89, sz0 - 0.03, sz1 + 0.03, DARK)
for z0, z1 in ((sz0 + 0.06, (sz0 + sz1) / 2 - 0.02), ((sz0 + sz1) / 2 + 0.02, sz1 - 0.06)):
    box(XR - 0.505, XR - 0.49, 0.18, 0.78, z0, z1, '8a5a38')                           # its doors
box(XR - 0.42, XR - 0.12, 0.89, 0.9, sz0 + 0.2, sz0 + 0.6, 'b8923a')                   # tray
cyl(XR - 0.27, sz0 + 0.32, 0.06, 0.9, 1.02, 'f4f1ea', r2=0.05)                         # teapot
for dz in (0.47, 0.55):
    cyl(XR - 0.3, sz0 + dz, 0.03, 0.9, 0.95, 'f4f1ea')
cyl(XR - 0.25, sz1 - 0.3, 0.07, 0.89, 1.2, 'b8923a', r2=0.04)                          # lamp base
GLOW.append((cyl(XR - 0.25, sz1 - 0.3, 0.17, 1.2, 1.45, 'fff0c8', r2=0.11), 'fff0c8', 1.5))
light('POINT', (XR - 0.3, 1.35, sz1 - 0.3), 4, size=0.1)
box(XR - 0.03, XR, 1.3, 2.3, sz0 + 0.3, sz1 - 0.3, 'b8923a')                          # portrait frame
box(XR - 0.035, XR - 0.03, 1.38, 2.22, sz0 + 0.38, sz1 - 0.38, '8a7a62')
asset('potted_plant_02', XR - 0.45, ZB - 0.45, 1.5, ['3e6b34', 'c8c2b4'])

# a visitor chair at the desk's front corner, angled in towards her, where a visitor would sit
def visitor_chair(x, z, turn):
    t = math.radians(turn)
    def at(u, v):                                                          # chair-local (u right, v back) to world
        return x + u * math.cos(t) + v * math.sin(t), z - u * math.sin(t) + v * math.cos(t)
    for u, v in ((-0.22, -0.22), (0.22, -0.22), (-0.22, 0.22), (0.22, 0.22)):
        px, pz = at(u, v)
        rod((px, 0, pz), (px, 0.44, pz), 0.02, DARK)
    for u, v in ((-0.22, -0.22), (0.22, -0.22)):                            # back legs rise into the back
        px, pz = at(u, v)
        rod((px, 0.44, pz), (px, 0.92, pz), 0.022, DARK)
    box(x - 0.25, x + 0.25, 0.42, 0.5, z - 0.25, z + 0.25, '7a2e2a', turn=turn)             # red leather seat
    bx, bz = at(0, -0.23)                                                  # the back towards us: it faces the desk
    box(bx - 0.23, bx + 0.23, 0.6, 0.88, bz - 0.03, bz + 0.03, '7a2e2a', turn=turn)         # upholstered back


visitor_chair(D1 + 0.4, DF - 0.6, 35)

# a floor globe on its tripod, standing on its own in front of the wall panel left of the bookcase
gbx, gbz = 0.4, ZB - 0.8
for a in (90, 210, 330):
    c, s2 = math.cos(math.radians(a)), math.sin(math.radians(a))
    rod((gbx + 0.22 * c, 0, gbz + 0.22 * s2), (gbx, 0.75, gbz), 0.02, DARK)
blob(gbx, 1.0, gbz, 0.24, 0.24, 0.24, '4a7a9a')                                           # the globe
rod((gbx, 0.72, gbz - 0.27), (gbx, 1.28, gbz + 0.27), 0.012, 'b8923a')                    # its meridian axis


# the witness
def ambassador(x, z, heading, look):
    """The stand-in, standing at (x, z), body facing `heading` (degrees, 0 = +z, 90 = +x), hands clasped behind the
    back, head facing `look` (world direction)."""
    before = set(k.scene.objects)

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(a[0], a[1], a[2], r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(x, 1.24, z - 0.02, 0.2, 0.2, 0.13, k.WOOD)
    blob(x, 1.08, z, 0.16, 0.14, 0.11, k.WOOD)
    blob(x, 0.97, z, 0.17, 0.1, 0.11, k.WOOD)
    for sd in (-1, 1):
        limb((x + sd * 0.1, 0.92, z), (x + sd * 0.11, 0.5, z - 0.02), 0.065)
        limb((x + sd * 0.11, 0.5, z - 0.02), (x + sd * 0.12, 0.08, z), 0.05)
        blob(x + sd * 0.12, 0.04, z - 0.08, 0.05, 0.04, 0.13, k.WOOD)
        limb((x + sd * 0.2, 1.4, z + 0.02), (x + sd * 0.2, 1.13, z + 0.27), 0.045)
        limb((x + sd * 0.2, 1.13, z + 0.27), (x + sd * 0.05, 0.99, z + 0.21), 0.038)
        blob(x + sd * 0.025, 0.98, z + 0.21, 0.045, 0.055, 0.035, k.WOOD)
    limb((x, 1.44, z), (x, 1.52, z - 0.01), 0.035)
    a = math.atan2(math.cos(math.radians(heading)), math.sin(math.radians(heading))) + math.pi / 2
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    for o in set(k.scene.objects) - before:
        o.data.transform(m)
    hx, hy, hz = x, 1.62, z
    blob(hx, hy, hz, 0.075, 0.105, 0.085, k.WOOD)
    blob(hx + look[0] * 0.085, hy - 0.015, hz + look[2] * 0.085, 0.02, 0.028, 0.02, k.WOOD)
    for e in (-28, 28):
        c, s3 = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s3, look[0] * s3 + look[2] * c
        blob(hx + ex * 0.078, hy + 0.015, hz + ez * 0.078, 0.013, 0.013, 0.013, '2a1f16')


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert beat['pose'] == 'hands-behind', beat
d = math.hypot(WX, WZ)
HEADING = 30                                  # facing the window, her back to the visitor
rx, rz = math.cos(math.radians(HEADING)), -math.sin(math.radians(HEADING))            # her right hand side
tx, tz = -WX / d + rx, -WZ / d + rz                                                    # over the right shoulder,
look = {'aside': (rx, 0, rz),                                                          # three-quarters to the visitor
        'camera': (tx / math.hypot(tx, tz), 0, tz / math.hypot(tx, tz))}[beat['look']]
ambassador(WX, WZ, HEADING, look)
blob(WX - look[0] * 0.03, 1.65, WZ - look[2] * 0.03, 0.082, 0.1, 0.088, '9a9a9a')      # short grey hair: which way she faces
light('AREA', (WX - 1.2, 2.4, WZ - 2.4), 3, aim=(WX, 1.4, WZ), size=2.0)    # faint fill from the door side
light('SPOT', (WX + 0.5, 2.2, ZB + 0.6), 600, 'fff4e0', aim=(WX, 1.45, WZ), size=0.6, spot=22)   # the window's rim on her


def glow(scene, *_):
    """Just before the shaded pass: shades and the window sheer lit from within, a dim room, the sun warm and low."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.06, 0.06, 0.07, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.3, 0.45, 0.85))
