"""Harbor: the harbor master at the helm of his orange patrol launch, calling in on the radio.

The visitor comes down the harbor steps of a Latin American port on a sunny afternoon. The harbor master, a stocky man
in his fifties with short greying hair, stands at the helm of his launch, just off the steps: his left hand on the
wheel, his right holding a handheld radio up by his mouth as he calls in, his eyes on the water ahead of the bow, not
on the visitor. The launch is a fibreglass centre-console boat about 6.5 m long, its hull bright patrol orange: a
flared bow, a flat sheer with a dark stripe under the gunwale, a stainless grab rail on stanchions, the white console
with its wheel, a small clear windscreen and a dark louvred locker door on its side, a stainless T-top over it on
four legs, the aft pair set wide, carrying an amber light bar and a whip antenna, a cushioned cooler seat before the
console, a wooden bench and a grab handle aft, an outboard motor on the transom, a coiled line on the foredeck,
fenders over the side towards the steps and a yellow life jacket on the bench.

Behind him only open, rippled water out to a flat horizon, and clear sky: nothing ties it to one city.

The camera is the visitor on the bottom step, eye 1.6 m above the water and 7 m from him, looking straight out
through a long lens: the whole boat, T-top and antenna in frame with sky above. The launch lies three-quarter on, bow
to the left and turned 40 degrees towards us, so the hull sweeps away to the stern on the right; looking at the bow,
he shows his face in three-quarter. The console cuts him at the hips, as a desk would; no T-top leg stands behind or
before his head, and the middle of what shows of him sits on the jig's middle line (horizon moved with frame.Cam's
cy). The horizon runs across his chest, so his head is seen against plain sky.

Warm afternoon sun from the upper left, round towards the camera so the near side of the hull shows its orange. A
soft fill keeps him a little brighter than the boat around him.

Rendered per theme by ../../kit/storyboard.py: the pose is built here, since the kit's mannequin has no helm pose.
The other themes are their own sets: northern-europe the sailor under his boat in a boatyard (boatyard.py), east-asia
the customs officer in a shipping container (container.py).
"""
import json
import math
import os
import random
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

if os.environ['THEME'] == 'northern-europe':  # the sailor scraping the bottom of his boat, laid up in a boatyard: its own set
    runpy.run_path(str(Path(__file__).with_name('boatyard.py')))
    sys.exit()
if os.environ['THEME'] == 'east-asia':        # the customs officer inside an opened shipping container: its own set
    runpy.run_path(str(Path(__file__).with_name('container.py')))
    sys.exit()

CAM = Cam(pos=(0, 1.6, 0), yaw=0, f=1500, cy=394)   # the bottom step, eye 1.6 m over the water (y 0); a long lens
k.start(5)

WX, WZ = CAM.ahead(7.0)                       # the harbor master at the helm
TURN = 40                                     # the launch's bow comes towards us by this much
DECK = 0.3                                    # the cockpit sole, above the water
WHITE, NAVY, STEEL, TEAK, ORANGE = 'f2f1ec', '1f2f4f', 'c8ccd0', '9a6a3e', 'ee6a1c'
ROPE = 'e8e0c8'
GLOW = []                                     # (object, colour, strength): lit from within at render time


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


def mesh(faces, col):
    """One object from faces given as lists of world points."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return k.obj(bm, col)


def loft(rows, col, js=None):
    """A skin through rows of world points (stations), over the row segments `js` (all by default)."""
    js = range(len(rows[0]) - 1) if js is None else js
    return mesh([(a[j], a[j + 1], b[j + 1], b[j]) for a, b in zip(rows, rows[1:]) for j in js], col)


def line(pts, r, col=ROPE):
    """A rope, rail or wire through world points."""
    for a, b in zip(pts, pts[1:]):
        rod(a, b, r, col, seg=8)


def ring(at, R, r, col=ROPE, rot=(0, 0, 0)):
    """A torus centred on world point `at`, lying flat unless turned by `rot` (Blender euler)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=24, minor_segments=8,
                                     location=(at[0], at[2], at[1]), rotation=rot)
    o = bpy.context.active_object
    o.data.transform(o.matrix_basis)                                    # baked, so it moves like the rest
    o.matrix_basis = Matrix()
    o.color = k.rgb(col)
    return o


def placed(m, before):
    """Move everything made since `before` by the matrix `m` (Blender space)."""
    for o in set(k.scene.objects) - before:
        o.data.transform(m)


# ---------------------------------------------------------------------------------------------------------------------
# the water: a flat blue-green sheet under short ripples, darker and lighter, a few catching the sun
zs = [0.5 + i * 1.5 for i in range(30)] + [45 + i * 8 for i in range(72)]    # tiled: one huge face confuses the line art
xs = list(range(-300, 301, 6))
mesh([((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)) for x0, x1 in zip(xs, xs[1:]) for z0, z1 in zip(zs, zs[1:])], '3a7686')
rr = random.Random(21)
ripples = {'33697a': [], '4a8595': [], '5f9ca8': [], 'cfdcca': []}
for _ in range(1500):
    z = 3.2 + 120 * rr.random() ** 1.6
    x = rr.uniform(-0.5, 0.5) * z
    w, d = rr.uniform(0.25, 1.1) * (0.5 + z / 12), rr.uniform(0.03, 0.08) * (0.6 + z / 10)
    col = rr.choices(list(ripples), (4, 4, 2, 0.6 if x < 0 else 0.15))[0]
    ripples[col].append(((x - w, 0.003, z - d), (x + w, 0.003, z - d), (x + w, 0.003, z + d), (x - w, 0.003, z + d)))
RIPPLES = [mesh(faces, col) for col, faces in ripples.items()]    # left out of the line art, where they only scribble

# ---------------------------------------------------------------------------------------------------------------------
# the launch, built in its own frame (x along it with the bow at -x, z across it towards starboard, y up, its origin
# on the centreline where he stands) and then swung into place
B0 = set(k.scene.objects)
XT, XB = 3.1, -3.3                            # transom and stem


def station(u):
    """Half-beam, sheer, chine and keel height at fraction u of the length from the transom to the stem."""
    b = 1.2 * ((0.93 + 0.07 * u / 0.3) if u < 0.3 else math.cos(math.pi / 2 * ((u - 0.3) / 0.7) ** 1.4))
    v = min(1, max(0, (u - 0.55) / 0.45))
    return b, 0.95 + 0.18 * u ** 3, 0.1 + 0.85 * v * v, -0.3 + 1.15 * max(0, (u - 0.6) / 0.4) ** 2, v


def section(u, side):
    """Points down one side of the hull at u, sheer to keel: a flared topside, a hard chine, a deep-V bottom."""
    b, s, c, kl, v = station(u)
    x = XT + (XB - XT) * u
    f = 1 - 0.3 * v                           # the bow flares: the lower sections tuck in under the sheer
    pts = [(b, s), (b * 0.985, s - 0.13), (b * 0.95 * f, (s + c) / 2), (b * 0.9 * f, c), (b * 0.8 * f, c - 0.04),
           (b * 0.4 * f, c + (kl - c) * 0.6), (0, kl)]
    return [(x, y, side * w) for w, y in pts]


us = [i / 36 for i in range(37)]
rows = [section(u, -1) + section(u, 1)[-2::-1] for u in us]
n = len(rows[0])
loft(rows, NAVY, [0, n - 2])                                            # the dark stripe under the gunwale
loft(rows, ORANGE, range(1, n - 2))
mesh([rows[0]], ORANGE)                                                 # the transom
for side in (-1, 1):                                                    # the rubbing strake and the gunwale cap
    line([(x, y + 0.01, z + side * 0.03) for x, y, z in (section(u, side)[0] for u in us)], 0.035, '8a8d93')
    loft([[section(u, side)[0], (section(u, side)[0][0], section(u, side)[0][1], side * station(u)[0] * 0.9)]
          for u in us[:-1]], WHITE)


def deck_w(u):
    return station(u)[0] * 0.9


loft([[(XT + (XB - XT) * u, DECK, -deck_w(u)), (XT + (XB - XT) * u, DECK, deck_w(u))] for u in us if u <= 0.56], 'd8d6cf')
loft([[(XT + (XB - XT) * u, 0.62, -deck_w(u) * 0.95), (XT + (XB - XT) * u, 0.62, deck_w(u) * 0.95)]
      for u in us if 0.54 <= u <= 0.95], 'e4e2dc')                    # the raised foredeck
xs = XT + (XB - XT) * 0.555
box(xs - 0.02, xs + 0.02, DECK, 0.62, -deck_w(0.555), deck_w(0.555), 'e4e2dc')


def gunwale(x, side):
    """The top of the gunwale at x on one side."""
    u = (x - XT) / (XB - XT)
    b, s = station(u)[:2]
    return (x, s, side * b * 0.96)


# the stainless grab rail on stanchions along both gunwales, bow to cockpit
for side in (-1, 1):
    posts = [gunwale(x, side) for x in (-3.0, -2.2, -1.4, -0.4, 0.6, 1.6)]
    for x, y, z in posts:
        rod((x, y, z), (x, y + 0.3, z), 0.013, STEEL)
    line([(x, y + 0.3, z) for x, y, z in posts] + [(2.5, gunwale(2.5, side)[1] + 0.3, gunwale(2.5, side)[2])], 0.016, STEEL)

# the centre console: a white moulding with a louvred locker door on its side, the wheel on its aft face, a small
# clear windscreen; and the cooler seat before it
C0, C1, CW, CT = -0.85, -0.3, 0.42, DECK + 0.85
box(C0, C1, DECK, CT, -CW, CW, WHITE)
box(C0 - 0.05, C1 + 0.03, CT, CT + 0.05, -CW - 0.03, CW + 0.03, 'e6e4de')
box(C0 + 0.12, C1 - 0.12, DECK + 0.12, CT - 0.12, -CW - 0.012, -CW, '2a2d30')     # the locker door towards us
for i in range(7):
    y = DECK + 0.2 + i * 0.075
    box(C0 + 0.16, C1 - 0.16, y, y + 0.025, -CW - 0.02, -CW - 0.012, '4a4e52')
blob(C1 - 0.2, DECK + 0.45, -CW - 0.03, 0.02, 0.02, 0.02, STEEL)
bm = bmesh.new()                                                        # the windscreen, leaning back from the front edge
bm.faces.new([bm.verts.new(v) for v in ((C0 + 0.02, -CW + 0.02, CT + 0.05), (C0 + 0.02, CW - 0.02, CT + 0.05),
                                         (C0 + 0.24, CW - 0.04, CT + 0.4), (C0 + 0.24, -CW + 0.04, CT + 0.4))])
k.obj(bm, 'a8c4d0')
line([(C0 + 0.02, CT + 0.05, -CW + 0.02), (C0 + 0.24, CT + 0.4, -CW + 0.04), (C0 + 0.24, CT + 0.4, CW - 0.04),
      (C0 + 0.02, CT + 0.05, CW - 0.02)], 0.012, STEEL)
box(C0 + 0.3, C1 - 0.04, CT + 0.05, CT + 0.08, -0.3, 0.3, '2a2d30')    # the dash, and its plotter screen
box(C1 - 0.06, C1 - 0.04, CT - 0.2, CT + 0.02, -0.18, 0.1, '1a2a30')
ring((C1 + 0.04, CT - 0.12, 0.12), 0.19, 0.018, '2a2d30', rot=(0, math.radians(65), 0))    # the wheel
rod((C1, CT - 0.12, 0.12), (C1 + 0.05, CT - 0.1, 0.12), 0.03, '2a2d30')
rod((C1 - 0.02, CT - 0.05, 0.33), (C1 + 0.1, CT + 0.02, 0.33), 0.015, '2a2d30')              # the throttle
box(C0 - 0.55, C0 - 0.05, DECK, DECK + 0.48, -0.36, 0.36, WHITE)                            # the cooler seat
box(C0 - 0.57, C0 - 0.03, DECK + 0.48, DECK + 0.57, -0.38, 0.38, NAVY)
box(C0 - 0.06, C0 - 0.01, DECK + 0.52, DECK + 0.82, -0.3, 0.3, NAVY)                        # its backrest on the console

# the stainless T-top over the console: four legs, a hard top, the amber light bar and the whip antenna
TT = DECK + 2.05
LA = C1 + 0.55                                # the aft legs flank the helm, set wide so none stands behind his head
for x, w in ((C0 - 0.05, 0.5), (LA, 0.8)):
    for z in (-w, w):
        line([(x, DECK, z * 0.85), (x, DECK + 1.0, z), (x, TT, z)], 0.022, STEEL)
    rod((x, TT, -w), (x, TT, w), 0.022, STEEL)
for sd in (-1, 1):
    rod((C0 - 0.05, TT, sd * 0.5), (LA, TT, sd * 0.8), 0.022, STEEL)
box(C0 - 0.3, LA + 0.1, TT + 0.02, TT + 0.08, -0.9, 0.9, WHITE)
box(C0 - 0.28, LA + 0.08, TT - 0.02, TT + 0.02, -0.88, 0.88, NAVY)
box(C0 + 0.02, C1 - 0.08, TT + 0.08, TT + 0.12, -0.5, 0.5, '2a2d30')           # the light bar on its base
box(C0 + 0.05, C1 - 0.11, TT + 0.12, TT + 0.26, -0.47, 0.47, 'f2a01c')
for z in (-0.3, 0, 0.3):
    blob((C0 + C1) / 2 - 0.05, TT + 0.2, z, 0.1, 0.06, 0.08, 'ffc850')
rod((C1 + 0.3, TT + 0.08, 0.6), (C1 + 0.36, TT + 0.95, 0.6), 0.012, '2a2d30')              # the whip antenna
cyl(C1 + 0.3, 0.6, 0.03, TT + 0.08, TT + 0.2, '2a2d30')

A0 = set(k.scene.objects)
# aft: the wooden bench across the boat with a grab handle, the yellow life jacket on it, the outboard on the transom
box(1.85, 2.3, DECK + 0.4, DECK + 0.46, -0.95, 0.95, TEAK)
for z in (-0.8, 0.8):
    box(1.95, 2.2, DECK, DECK + 0.4, z - 0.05, z + 0.05, WHITE)
box(2.3, 2.36, DECK + 0.46, DECK + 0.8, -0.95, 0.95, TEAK)
line([(2.33, DECK + 0.8, -0.35), (2.33, DECK + 1.05, -0.3), (2.33, DECK + 1.05, 0.3), (2.33, DECK + 0.8, 0.35)], 0.02, STEEL)
box(1.92, 2.22, DECK + 0.46, DECK + 0.52, -0.62, -0.18, 'f2c418', turn=8)
box(1.95, 2.18, DECK + 0.52, DECK + 0.56, -0.55, -0.25, 'e0b010', turn=8)
box(2.8, 2.95, 0.55, 1.0, -0.2, 0.2, '3a3d40')                          # the bracket, the motor, its cowling
rod((3.1, 0.75, 0), (3.1, -0.45, 0), 0.07, '3a3d40')
box(2.95, 3.35, -0.12, -0.08, -0.15, 0.15, '3a3d40')
blob(3.12, 0.95, 0, 0.3, 0.28, 0.22, '2a2d30')
box(2.9, 3.35, 0.72, 0.8, -0.24, 0.24, '4a4e52')
blob(3.12, -0.35, 0, 0.14, 0.08, 0.07, '3a3d40')
placed(Matrix.Translation((0.3, 0, 0)), A0)

# the foredeck: the bow cleat, the line coiled by it; fenders over the near side
fd = 0.62
box(-2.7, -2.54, fd, fd + 0.05, -0.04, 0.04, STEEL)
for i, R in enumerate((0.22, 0.2, 0.18, 0.16)):
    ring((-2.25, fd + 0.03 + i * 0.035, 0.25), R, 0.022)
for x in (-1.9, 0.3):
    g = gunwale(x, -1)
    line([(x, g[1] + 0.3, g[2]), (x, 0.8, g[2] - 0.12)], 0.008, '2a2d30')
    cyl(x, g[2] - 0.12, 0.08, 0.42, 0.8, 'f4f4f0')
    cyl(x, g[2] - 0.12, 0.055, 0.4, 0.42, NAVY)
    cyl(x, g[2] - 0.12, 0.055, 0.8, 0.82, NAVY)
BOAT = Matrix.Translation((WX, WZ, 0)) @ Matrix.Rotation(math.radians(TURN), 4, 'Z') @ Matrix.Translation((0, -0.15, 0))
placed(BOAT, B0)


def at(x, y, z):
    """A point in the launch's frame, in the world."""
    v = BOAT @ Vector((x, z, y))
    return (v.x, v.z, v.y)


GLOW.append((box(-900, 900, -20, 500, 620, 625, 'bcdcf0'), 'bcdcf0', 1.0))   # the sky, past the water's edge: a drawn horizon


# ---------------------------------------------------------------------------------------------------------------------
def harbor_master(foot, heading, look, wheel):
    """The kit's wooden mannequin as a stocky man at the helm: body turned to face `heading` (world direction), his
    left hand on the wheel at `wheel`, his right holding a handheld radio up by his mouth, head towards `look`."""
    x, y0, z = foot
    before = set(k.scene.objects)
    W = k.WOOD

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(0, 1.24, 0, 0.23, 0.21, 0.14, W)                                   # a broad chest, a belly, the pelvis
    blob(0, 1.06, -0.02, 0.2, 0.16, 0.15, W)
    blob(0, 0.95, 0, 0.19, 0.1, 0.13, W)
    for sd in (-1, 1):
        limb((sd * 0.1, 0.9, 0), (sd * 0.11, 0.5, -0.02), 0.07)
        limb((sd * 0.11, 0.5, -0.02), (sd * 0.12, 0.08, 0), 0.055)
        blob(sd * 0.12, 0.045, -0.04, 0.05, 0.045, 0.11, W)
    limb((0, 1.42, 0), (0, 1.5, -0.01), 0.045)
    a = math.atan2(heading[0], -heading[2])
    m = Matrix.Translation((x, z, y0)) @ Matrix.Rotation(a, 4, 'Z')
    placed(m, before)

    def body(x, y, z):
        """A point in his own frame (x to his left, z ahead, y up from the deck), in the world."""
        v = m @ Vector((x, -z, y))
        return (v.x, v.z, v.y)

    sh = body(0.23, 1.4, 0)                                                 # the left arm, elbow out and down, to the wheel
    mid = [(sh[i] + wheel[i]) / 2 for i in range(3)]
    out = Vector(body(0.12, 0, 0)) - Vector(body(0, 0, 0))
    el = (mid[0] + out.x, mid[1] - 0.12, mid[2] + out.z)
    for a, b, r in ((sh, el, 0.05), (el, wheel, 0.042)):
        limb(a, b, r)
    blob(*wheel, 0.05, 0.055, 0.05, W)
    hand = body(-0.08, 1.47, 0.14)                                          # the right arm folded up, the radio by his mouth
    limb(body(-0.23, 1.4, 0), body(-0.24, 1.18, 0.17), 0.05)
    limb(body(-0.24, 1.18, 0.17), hand, 0.042)
    blob(*hand, 0.05, 0.055, 0.05, W)
    rod(body(-0.08, 1.42, 0.16), body(-0.08, 1.58, 0.15), 0.035, '1f2226', seg=4)
    rod(body(-0.08, 1.58, 0.15), body(-0.08, 1.66, 0.15), 0.009, '1f2226')
    hx, hy, hz = x, y0 + 1.6, z
    blob(hx, hy, hz, 0.08, 0.105, 0.088, W)                                # head, nose and eyes towards `look`
    blob(hx + look[0] * 0.09, hy - 0.015, hz + look[2] * 0.09, 0.022, 0.03, 0.022, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.082, hy + 0.015, hz + ez * 0.082, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - look[0] * 0.035, hy + 0.045, hz - look[2] * 0.035, 0.083, 0.075, 0.086, '5a5550')   # short greying hair


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('helm-radio', 'aside'), beat
foot = at(0, DECK, 0.15)
ahead = (Vector(at(-1, 0, 0)) - Vector(at(0, 0, 0))).normalized()          # where the boat is going
harbor_master(foot, (ahead.x, 0, ahead.z), (ahead.x, 0, ahead.z), at(C1 + 0.06, CT - 0.02, 0.2))
light('AREA', (foot[0] - 1.0, 2.8, foot[2] - 2.5), 30, aim=(foot[0], 1.6, foot[2]), size=1.5)   # a soft fill from the steps


def glow(scene, *_):
    """Just before each pass: the camera sees out to the sky, and the ripples show only in the shaded pass. Before
    the shaded pass: the sky lit from within, the sun warm and low."""
    scene.camera.data.clip_end = 800
    for o in RIPPLES:
        o.hide_render = bool(bpy.context.view_layer.material_override)
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 4.5, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.35, 0.5, -0.6))
