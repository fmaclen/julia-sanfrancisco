"""Stock exchange, back of house: the messenger waiting in the service corridor, seen by the visitor who has come
round the corner behind him.

A young courier in a plain polo shirt, a delivery bag slung across his body, stands in the middle of the corridor
between the service lift and the mailroom hatch, both just behind him: the hatch's shutter is down and the lift has
not come. He clutches a stack of sealed envelopes to his chest with both arms and looks straight at the visitor,
nervous, caught somewhere he should not linger.

The corridor is laid out the way a service corridor is used. Narrow and plain: painted walls, a bumper rail along both
at trolley height, a vinyl floor, a cable tray up under the ceiling on the left and one line of fluorescent battens
down the middle of the ceiling. The service lift's steel doors and call buttons are in the left wall; opposite, in
the right wall, the mailroom hatch with its steel ledge and a roller shutter pulled down. The mail cart, a canvas bin
on castors, is parked along the left wall past the lift, out of the way. Further on, a plain steel door each side, a
fire extinguisher on its bracket, and at the far end a tall window of frosted glass.

The camera is the visitor at eye height in the middle of the corridor, looking straight down it (frontal): the walls,
rails, floor joints and battens all run to the far window behind his head, symmetric. He stands 4.4 m away, seen
whole; his middle, head top to feet, sits on the jig's middle line on an iPhone 18 (horizon moved with frame.Cam's
cy). The corridor is 1.7 m wide and the lift and hatch start 1.2 m behind him, so both show on a phone.

Light, as a back-of-house corridor is lit: fluorescent battens on a 2.4 m grid down the ceiling, each throwing a pool
of cool light on the floor under it, with dimmer stretches between. One hangs right over him, so he stands in its pool,
his feet in its brightest patch; the one nearer us lights the floor in front of him. The grid stops short of the end
wall, so the far end, the upper walls and the corners fall off into shade. The lift's call button glows where
someone pressed it, and warm light from the mailroom spills out under the shutter onto the ledge. Weak afternoon sun
from the upper left comes through the frosted far window: a glow, and a faint patch on the floor behind him.

Run for the east-asia theme by layout.py: this is its own set.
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

CAM = Cam(pos=(0, 1.6, 0), yaw=0, f=1300, cy=174)
k.start(31)

WX, WZ = CAM.ahead(4.4)                       # the messenger, close enough to read his face on a phone
XL, XR, TOP = -0.85, 0.85, 2.7                # the corridor's walls and ceiling
ZF, ZE = -1.5, 12.5                           # the corner behind us, the end wall with the window
WALL, LOW, RAIL, FLOOR, JOINT = 'd6d2c4', '98a295', '6f767c', '8f8d84', '74716a'
STEEL, DARK = 'b8bcc0', '3a3d42'
GLOW = []                                     # (object, colour, strength): lit from within at render time
SHADOWLESS = []                               # the frosted glass the sun shines through
LONG = set()                                  # floor, walls, ceiling and what runs along them: may leave frame


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1, spot=None, shadow=False):
    """A lamp's light at world point `at`; spots and areas aim at a point."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
    if spot:
        data.spot_size, data.spot_blend = math.radians(spot), 0.9
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def side(sd, v0, v1, y0, y1, z0, z1, col):
    """A box on a side wall (sd -1 left, 1 right), v measured out from the wall's face into the corridor."""
    if sd < 0:
        return box(XL + v0, XL + v1, y0, y1, z0, z1, col)
    return box(XR - v1, XR - v0, y0, y1, z0, z1, col)


# the corridor: vinyl floor with its joints, ceiling, both walls, the end wall and the corner behind us
before = set(k.scene.objects)
box(XL, XR, -0.05, 0, ZF, ZE, FLOOR)
for i in range(1, 6):
    x = XL + i * (XR - XL) / 6
    box(x - 0.006, x + 0.006, 0, 0.002, ZF, ZE, JOINT)
z = 0.0
while z < ZE:
    box(XL, XR, 0, 0.002, z - 0.006, z + 0.006, JOINT)
    z += 0.6
box(XL - 0.12, XR + 0.12, TOP, TOP + 0.15, ZF - 0.12, ZE + 0.12, 'dcdad0')
left = box(XL - 0.12, XL, 0, TOP, ZF, ZE, WALL)
right = box(XR, XR + 0.12, 0, TOP, ZF, ZE, WALL)
end = box(XL, XR, 0, TOP, ZE, ZE + 0.12, WALL)                      # thin, so the sun gets through its window
box(XL, XR, 0, TOP, ZF - 0.12, ZF, WALL)
for sd in (-1, 1):
    side(sd, 0, 0.012, 0.1, 0.9, ZF, ZE, LOW)                         # the scuffed lower half, painted darker
    side(sd, 0, 0.03, 0, 0.1, ZF, ZE, '5a5a56')                       # skirting
    side(sd, 0, 0.03, 0.86, 0.9, ZF, ZE, RAIL)                        # the bumper rail on its backing strip
    side(sd, 0.03, 0.07, 0.8, 0.95, ZF, ZE, RAIL)
box(XL, XR, 0, 0.1, ZE - 0.03, ZE, '5a5a56')
box(XL, XR, 0.1, 0.9, ZE - 0.012, ZE, LOW)
# the cable tray up under the ceiling on the left, a few cables in it, hung on rods
side(-1, 0.05, 0.4, 2.42, 2.44, ZF, ZE, '9a9ea2')
for sd, v in ((-1, 0.05), (-1, 0.4)):
    side(sd, v, v + 0.012, 2.44, 2.5, ZF, ZE, '9a9ea2')
for v, col in ((0.1, '2a2a2a'), (0.16, '3a4a6a'), (0.21, '2a2a2a'), (0.3, 'c8c4b0')):
    side(-1, v, v + 0.03, 2.44, 2.47, ZF, ZE, col)
LONG |= set(k.scene.objects) - before
z = 0.6
while z < ZE:
    LONG.add(rod((XL + 0.1, 2.5, z), (XL + 0.1, TOP, z), 0.006, '9a9ea2'))           # up into the ceiling
    LONG.add(rod((XL + 0.36, 2.5, z), (XL + 0.36, TOP, z), 0.006, '9a9ea2'))
    z += 1.5

# the fluorescent battens down the middle of the ceiling on a 2.4 m grid, every one on, each throwing its own pool;
# spaced so none is cut by the frame top, the last 2.1 m short of the end wall
for i in range(4):
    bz = 2.0 + i * 2.4
    box(-0.07, 0.07, TOP - 0.07, TOP, bz - 0.62, bz + 0.62, 'eceae4')
    GLOW.append((box(-0.05, 0.05, TOP - 0.085, TOP - 0.07, bz - 0.6, bz + 0.6, 'eef6ff'), 'eef6ff', 6))
    light('AREA', (0, TOP - 0.09, bz), 8, col='dcebff', aim=(0, 0, bz), size=1.2, shadow=True)      # the tube's spread
    light('SPOT', (0, TOP - 0.1, bz), 250, col='dcebff', aim=(0, 0, bz), size=0.6, spot=50, shadow=True)   # its pool

# the far window: an opening cut in the end wall, a frame, frosted glass that glows with nothing beyond
W0, W1, SILL, HEAD = -0.7, 0.7, 0.75, 2.45
cut(end, box(W0, W1, SILL, HEAD, ZE - 0.3, ZE + 0.4, '000000'))
glass = box(W0, W1, SILL, HEAD, ZE + 0.08, ZE + 0.09, 'fff4e0')
SHADOWLESS.append(glass)
GLOW.append((glass, 'fff1d8', 1.4))
for a, b in ((W0, W0 + 0.05), (W1 - 0.05, W1), (-0.025, 0.025)):
    box(a, b, SILL, HEAD, ZE + 0.02, ZE + 0.07, 'd8d6ce')
for y in (SILL, 1.55, HEAD - 0.05):
    box(W0, W1, y, y + 0.05, ZE + 0.02, ZE + 0.07, 'd8d6ce')
box(W0 - 0.05, W1 + 0.05, SILL - 0.04, SILL, ZE - 0.1, ZE + 0.02, 'd8d6ce')             # sill
light('AREA', (0, 1.6, ZE - 0.15), 12, col='ffcf8a', aim=(0, 0.8, ZE - 6), size=1.4)    # the daylight it lets in

# the service lift in the left wall: a steel frame, two steel doors shut on their centre seam, the call buttons
L0, L1, LH = 5.7, 6.9, 2.1
for z0, z1 in ((L0 - 0.12, L0), (L1, L1 + 0.12)):
    box(XL, XL + 0.08, 0, LH + 0.12, z0, z1, 'c4c8cc')                                 # the frame's jambs
box(XL, XL + 0.08, LH, LH + 0.12, L0, L1, 'c4c8cc')                                    # and head
box(XL, XL + 0.03, 0, LH, L0, L1, '7e858c')                                            # the doors, set back
box(XL + 0.03, XL + 0.035, 0.02, LH - 0.02, (L0 + L1) / 2 - 0.006, (L0 + L1) / 2 + 0.006, '3a3e42')   # the seam
box(XL, XL + 0.1, 0, 0.015, L0 - 0.12, L1 + 0.12, '8a8e92')                             # the sill plate
box(XL, XL + 0.015, 1.0, 1.3, L0 - 0.18, L0 - 0.06, STEEL)                             # the call plate, our side
for y in (1.1, 1.2):
    blob(XL + 0.02, y, L0 - 0.12, 0.012, 0.022, 0.022, '2a2d30')
GLOW.append((blob(XL + 0.025, 1.1, L0 - 0.12, 0.01, 0.016, 0.016, 'ffb347'), 'ffb347', 8))   # down: pressed, lit
light('POINT', (XL + 0.08, 1.12, L0 - 0.12), 0.4, col='ffb347', size=0.02)

# the mailroom hatch in the right wall: an opening with a steel ledge, its roller shutter pulled down, a bell push
H0, H1, HY0, HY1 = 5.6, 6.4, 0.98, 1.62
box(XR - 0.04, XR, HY0 - 0.06, HY1 + 0.14, H0 - 0.06, H1 + 0.06, 'c8ccd0')             # the frame
box(XR - 0.02, XR + 0.01, HY0 + 0.03, HY1, H0, H1, 'a0a4a8')                           # the shutter, not quite down:
GLOW.append((box(XR - 0.012, XR - 0.004, HY0, HY0 + 0.03, H0, H1, 'ffe2b0'), 'ffe2b0', 4))  # the lit mailroom shows under it
light('AREA', (XR - 0.03, HY0 + 0.05, (H0 + H1) / 2), 8, col='ffdca8', aim=(XR - 1.0, 0.3, (H0 + H1) / 2),
      size=0.7)                                                                         # and spills over the ledge
for i in range(1, 10):
    y = HY0 + i * (HY1 - HY0) / 10
    box(XR - 0.025, XR - 0.02, y - 0.006, y + 0.006, H0, H1, '80848a')
box(XR - 0.08, XR - 0.01, HY1, HY1 + 0.12, H0, H1, 'b0b4b8')                           # the shutter box
box(XR - 0.24, XR, HY0 - 0.04, HY0, H0 - 0.05, H1 + 0.05, STEEL)                       # the ledge
for zz in (H0 + 0.1, H1 - 0.1):
    rod((XR, HY0 - 0.2, zz), (XR - 0.2, HY0 - 0.04, zz), 0.012, STEEL)                  # its brackets
box(XR - 0.012, XR, 1.3, 1.38, H1 + 0.18, H1 + 0.26, 'e8e6de')
blob(XR - 0.014, 1.34, H1 + 0.22, 0.008, 0.018, 0.018, 'c23a3a')


def cart(x0, x1, z0, z1):
    """A mail cart parked along the wall: a canvas bin in a steel tube frame on four castors, a few bundles in it."""
    y0, y1 = 0.2, 0.9
    for x in (x0 + 0.04, x1 - 0.04):
        for z in (z0 + 0.05, z1 - 0.05):
            rod((x, 0.12, z), (x, y1, z), 0.014, STEEL)                                 # corner posts
            rod((x, 0.12, z), (x, 0.06, z), 0.01, '2a2a2a')
            k.wheel(x, z, 0.05, 0.03)
    for y in (y0, y1):
        for a, b in (((x0 + 0.04, z0 + 0.05), (x1 - 0.04, z0 + 0.05)), ((x0 + 0.04, z1 - 0.05), (x1 - 0.04, z1 - 0.05)),
                     ((x0 + 0.04, z0 + 0.05), (x0 + 0.04, z1 - 0.05)), ((x1 - 0.04, z0 + 0.05), (x1 - 0.04, z1 - 0.05))):
            rod((a[0], y, a[1]), (b[0], y, b[1]), 0.012, STEEL)
    box(x0 + 0.06, x1 - 0.06, y0 + 0.02, y1 - 0.06, z0 + 0.07, z1 - 0.07, '56657a')        # the canvas bin
    box(x0 + 0.09, x1 - 0.09, y1 - 0.06, y1 - 0.05, z0 + 0.1, z1 - 0.1, '2e3642')           # its dark inside
    rng = random.Random(4)
    for bx, bz, w, d, h, col in ((0.12, 0.15, 0.3, 0.22, 0.08, 'c8a46a'), (0.3, 0.45, 0.22, 0.3, 0.12, 'a8845a'),
                                 (0.1, 0.6, 0.26, 0.18, 0.05, 'f0ece0')):
        box(x0 + bx, x0 + bx + w, y1 - 0.05, y1 - 0.05 + h, z0 + bz, z0 + bz + d, col, turn=rng.uniform(-12, 12))
    rod((x0 + 0.04, y1, z0 + 0.05), (x0 + 0.04, y1 + 0.12, z0 - 0.02), 0.012, STEEL)      # the push handle
    rod((x1 - 0.04, y1, z0 + 0.05), (x1 - 0.04, y1 + 0.12, z0 - 0.02), 0.012, STEEL)
    rod((x0 + 0.04, y1 + 0.12, z0 - 0.02), (x1 - 0.04, y1 + 0.12, z0 - 0.02), 0.014, '2a2a2a')


cart(XL + 0.06, XL + 0.62, 7.3, 8.3)


def door(sd, z0, z1, col):
    """A plain steel door in a side wall: frame, leaf, kick plate, lever handle."""
    side(sd, -0.01, 0.03, 0, 2.15, z0 - 0.06, z1 + 0.06, 'c8ccd0')
    side(sd, 0.0, 0.035, 0, 2.08, z0, z1, col)
    side(sd, 0.035, 0.04, 0.02, 0.3, z0 + 0.04, z1 - 0.04, STEEL)
    hz = z0 + 0.08 if sd > 0 else z1 - 0.08
    x = XL + 0.06 if sd < 0 else XR - 0.06
    side(sd, 0.035, 0.05, 0.98, 1.1, hz - 0.02, hz + 0.02, STEEL)
    rod((x, 1.04, hz), (x, 1.04, hz + (0.12 if sd > 0 else -0.12)), 0.012, STEEL)


door(-1, 9.7, 10.6, '7a8690')
door(1, 8.3, 9.2, '8a8c80')
# a fire extinguisher on its bracket on the right wall
fz = 10.2
side(1, 0, 0.03, 0.9, 1.0, fz - 0.05, fz + 0.05, DARK)
cyl(XR - 0.12, fz, 0.08, 0.55, 1.08, 'c0302a')
cyl(XR - 0.12, fz, 0.035, 1.08, 1.16, DARK)
rod((XR - 0.12, 1.14, fz), (XR - 0.12, 1.14, fz - 0.12), 0.01, DARK)


def messenger(x, z, turn, look):
    """The stand-in: a slight young man standing at (x, z), his body turned `turn` degrees towards his right (the
    lift), clutching a stack of envelopes to his chest with both forearms, a delivery bag slung across him from his
    right shoulder to his left hip; head towards `look` (world direction). Built facing -z (his right is -x)."""
    before = set(k.scene.objects)

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(a[0], a[1], a[2], r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(x, 1.25, z, 0.19, 0.2, 0.11, k.WOOD)                                   # chest, belly, pelvis
    blob(x, 1.08, z + 0.01, 0.15, 0.14, 0.1, k.WOOD)
    blob(x, 0.97, z, 0.16, 0.1, 0.1, k.WOOD)
    for sd in (-1, 1):                                                          # legs, feet a little apart
        limb((x + sd * 0.1, 0.92, z), (x + sd * 0.12, 0.5, z - 0.02), 0.06)
        limb((x + sd * 0.12, 0.5, z - 0.02), (x + sd * 0.13, 0.08, z), 0.047)
        blob(x + sd * 0.14, 0.045, z - 0.05, 0.045, 0.045, 0.11, k.WOOD)
    # the envelopes, upright against his chest: a stack of uneven sizes and colours
    dz = z - 0.13
    for dx, y, w, h, t, col in ((0.0, 0.98, 0.26, 0.36, 0.012, 'b8905a'), (0.03, 1.0, 0.22, 0.3, 0.008, 'e8e2d2'),
                                (-0.02, 1.01, 0.25, 0.34, 0.01, 'a87a48'), (0.02, 1.02, 0.2, 0.28, 0.006, 'f2eee4'),
                                (0.0, 1.0, 0.23, 0.32, 0.008, 'f6f3ec')):
        box(x + dx - w / 2, x + dx + w / 2, y, y + h, dz - t, dz, col)
        dz -= t + 0.002
    box(x - 0.11, x + 0.11, 1.24, 1.25, dz - 0.002, dz, 'cfc8b8')                  # the front one's sealed flap
    # shoulders up a little; elbows in; forearms crossed over the stack, each hand at the far edge
    for sd, hy in ((-1, 1.22), (1, 1.1)):
        sh, el = (x + sd * 0.19, 1.42, z - 0.01), (x + sd * 0.23, 1.14, z - 0.1)
        hand = (x - sd * 0.12, hy, dz - 0.03)
        limb(sh, el, 0.043)
        limb(el, hand, 0.037)
        blob(*hand, 0.04, 0.05, 0.045, k.WOOD)
    # the delivery bag: a strap over his right shoulder, across his chest to the bag at his left hip
    rod((x - 0.14, 1.44, z + 0.02), (x - 0.16, 1.4, z - 0.12), 0.018, '23272e')
    rod((x - 0.16, 1.4, z - 0.12), (x - 0.1, 1.33, z - 0.14), 0.018, '23272e')
    rod((x + 0.12, 1.02, z - 0.13), (x + 0.24, 1.06, z - 0.06), 0.018, '23272e')
    box(x + 0.19, x + 0.3, 0.8, 1.07, z - 0.2, z + 0.08, '7a3a2c')              # the bag, flat against his hip,
    box(x + 0.295, x + 0.315, 0.88, 1.08, z - 0.21, z + 0.09, '6a3024')         # its flap over the outside
    box(x + 0.3, x + 0.32, 0.91, 0.95, z - 0.09, z - 0.03, '9a9ea2')            # and a buckle
    limb((x, 1.44, z - 0.01), (x, 1.52, z - 0.02), 0.034)                        # neck
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(-math.radians(turn), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    for o in set(k.scene.objects) - before:
        o.data.transform(m)
    hx, hy, hz = x, 1.62, z - 0.03
    blob(hx, hy, hz, 0.074, 0.103, 0.084, k.WOOD)                               # head, nose and eyes towards `look`
    blob(hx + look[0] * 0.084, hy - 0.015, hz + look[2] * 0.084, 0.019, 0.027, 0.019, k.WOOD)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.077, hy + 0.015, hz + ez * 0.077, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - look[0] * 0.03, hy + 0.04, hz - look[2] * 0.03, 0.08, 0.075, 0.085, '1e1a18')   # short black hair
    return set(k.scene.objects) - before


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('clutch', 'camera'), beat
d = math.hypot(WX, WZ)
WITNESS = messenger(WX, WZ, 14, (-WX / d, 0, -WZ / d))


def check():
    """Print solid things cut by the frame edge or straddling a phone strip edge, and his head top, feet and middle."""
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        if min(v.co.y for v in o.data.vertices) < 0.1:
            continue                                                                    # behind us
        p = [CAM.p2(v.co.x, v.co.z, v.co.y) for v in o.data.vertices]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890 or max(ys) < 0:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        if (edges or strips) and o not in WITNESS:
            c = [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in range(3)]
            print('CUT' if edges else 'strip', '(%.2f, %.2f, %.2f)' % (c[0], c[2], c[1]), edges or strips,
                  '%.0f-%.0f' % (min(xs), max(xs)))
    ys = [CAM.p2(v.co.x, v.co.z, v.co.y)[1] for o in WITNESS for v in o.data.vertices]
    xs = [CAM.p2(v.co.x, v.co.z, v.co.y)[0] for o in WITNESS for v in o.data.vertices]
    print('head top %.0f, feet %.0f, middle %.0f, x %.0f-%.0f' % (min(ys), max(ys), (min(ys) + max(ys)) / 2,
                                                                  min(xs), max(xs)))


check()


def glow(scene, *_):
    """Just before the shaded pass: the battens, the lift button, the hatch and the frosted glass lit from within, a
    dim corridor wherever the lamps do not reach, the sun warm and weak."""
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
    bpy.context.scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.053, 0.058, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 3.5, k.rgb('ffd49a')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.25, 0.4, 1.0))
