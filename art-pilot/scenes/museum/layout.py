"""Museum: the curator at the work table in the collection store, seen side-on by a visitor looking out from the stacks.

This is the back room, where the collection is kept and handled. The curator stands in profile at a sturdy work
table, lifting a small clay pot off its grey foam pad in white-gloved hands, head bowed over it; she does not look up.
On the table: a magnifier on its stand, a notebook and pencil, tie-on tags, a small brush and a spare pair of gloves,
under a lit lamp hanging low over it. Grey steel shelving runs along the back wall, loaded with archive boxes,
objects wrapped in tissue and bubble wrap, a few pots and baskets waiting, rolled textiles on the lowest shelves;
behind her head the wall is left clear for a pinboard of photos and notes.

The camera is the visitor, standing at eye height in a storage aisle between two rows of the same shelving, close to
the left row, looking straight down it (frontal) into the open work area where she stands. The rows end a little
over a metre short of her; their near ends run out of the frame at the sides and top, a dark foreground either side
of her. She is seen perfectly side-on and whole, head to feet, with the table beside her, her middle on the jig's
middle line (horizon moved with frame.Cam's cy).

Warm afternoon sun falls through a skylight in soft patches across the floor; the lamp over the table lights it and
her hands, and a soft fill keeps her a little brighter than the room.

Rendered per theme by ../../kit/storyboard.py: the theme's acting beat in scene.json picks the pose.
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
from frame import DESK, PHONE, SE, W, Cam  # noqa: E402

if os.environ['THEME'] == 'mediterranean':    # the guard out in the galleries: another room, built by gallery.py
    import runpy
    runpy.run_path(str(Path(__file__).with_name('gallery.py')))
    sys.exit()
if os.environ['THEME'] == 'northern-europe':  # the docent under the whale in the great hall: built by hall.py
    import runpy
    runpy.run_path(str(Path(__file__).with_name('hall.py')))
    sys.exit()

CAM = Cam(yaw=0, cy=155)                      # horizon high: she is seen whole, feet just above the subtitle
k.start(13)

WX, WZ = CAM.ahead(4.5)                       # the curator: far enough that her feet clear the desktop subtitle
ZB, XS = WZ + 1.9, 2.9                        # the back wall; the side walls at x = +-XS
TOP = 3.6
FLOOR, JOINT, WALL, DADO, TRIM = 'cdbfa6', '8f8068', 'ece4d4', 'b09a7a', '8a7458'
WOOD, DARK, GLASS = '6b4a2e', '3a2a1c', 'fff4dc'
STEEL, SHELF, CARD = '7a7e84', '9a9ea4', 'fbfaf6'
GLOW = []                                     # (object, colour, strength): lit from within at render time


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1):
    """A lamp's light at world point `at`, casting no shadow; areas and spots aim at a point."""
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


LEVELS = (0.12, 0.54, 0.96, 1.38, 1.8, 2.1)


def shelving(x0, x1, seed, strips=True):
    """A grey steel shelving unit against the back wall, x0..x1: rolled textiles on the lowest shelf, above it archive
    boxes with blank white label cards, objects wrapped in tissue or bubble wrap, a few pots and baskets. With
    `strips`, nothing on a shelf straddles a phone strip edge."""
    rng = random.Random(seed)
    z0, z1 = ZB - 0.5, ZB - 0.04
    edges = [(px - W / 2) * z0 / CAM.f for px in (*SE, *PHONE, *DESK)] if strips else []

    def straddles(a, b):
        return next((e for e in edges if a < e < b), None)
    for x in (x0, x1):
        for z in (z0, z1):
            box(x - 0.02, x + 0.02, 0, LEVELS[-1] + 0.02, z - 0.02, z + 0.02, STEEL)
    for y in LEVELS:
        box(x0, x1, y - 0.025, y, z0, z1, SHELF)
        box(x0, x1, y - 0.06, y, z0 - 0.005, z0, STEEL)                               # the shelf's front lip
    lo = LEVELS[0]
    for i, (z, n) in enumerate(((z0 + 0.12, 0), (z0 + 0.3, 0), (z0 + 0.21, 1))):      # rolled textiles, two and one on top
        r = rng.uniform(0.055, 0.075)
        a, b = x0 + rng.uniform(0.03, 0.12), x1 - rng.uniform(0.03, 0.12)
        rod((a, lo + r + n * 0.13, z), (b, lo + r + n * 0.13, z), r,
            rng.choice(['a8552e', '2e3a5a', 'd8b870', 'efece4', '6b3a22', '8a2e2a']))
    for lo, hi in zip(LEVELS[1:-1], LEVELS[2:]):
        x = x0 + rng.uniform(0.03, 0.1)
        while True:
            pick = rng.random()
            if pick < 0.05:                                                           # a gap
                x += rng.uniform(0.06, 0.14)
                continue
            if pick < 0.64:                                                           # an archive box, its blank label
                w, h = rng.uniform(0.24, 0.4), rng.uniform(0.18, hi - lo - 0.06)
                if x + w > x1 - 0.03:
                    break
                if e := straddles(x, x + w):
                    x = e + 0.02
                    continue
                d = rng.uniform(0.3, 0.4)
                box(x, x + w, lo, lo + h, z0 + 0.03, z0 + 0.03 + d, rng.choice(['c8b48c', 'ddd4c0', 'b0aa9e', 'e8e2d4', 'bca47a']))
                ly = lo + h * rng.uniform(0.4, 0.6)
                box(x + w / 2 - 0.05, x + w / 2 + 0.05, ly, ly + 0.055, z0 + 0.024, z0 + 0.03, CARD)
                if h < 0.2 and rng.random() < 0.6:                                    # a flat box stacked on it
                    box(x + 0.02, x + w - 0.03, lo + h, lo + h + 0.1, z0 + 0.05, z0 + 0.05 + d * 0.9, rng.choice(['ddd4c0', 'e8e2d4']))
                x += w + rng.uniform(0.005, 0.025)
                continue
            if pick < 0.78:                                                           # wrapped in tissue or bubble wrap
                w = rng.uniform(0.1, 0.17)
                if x + 2 * w > x1 - 0.03:
                    break
                if e := straddles(x, x + 2 * w):
                    x = e + 0.02
                    continue
                blob(x + w, lo + w * 0.9, z0 + 0.22, w, w * 0.9, 0.14, rng.choice(['f4f1ea', 'dce4e8']))
                x += 2 * w + 0.03
                continue
            r = rng.uniform(0.07, 0.11)
            if x + 2 * r > x1 - 0.03:
                break
            if e := straddles(x, x + 2 * r):
                x = e + 0.02
                continue
            if pick < 0.9:                                                            # a pot waiting to be packed
                h = rng.uniform(0.16, min(0.3, hi - lo - 0.08))
                cyl(x + r, z0 + 0.2, r * 0.7, lo, lo + h * 0.6, rng.choice(['a8552e', '5a3a22', '8a4a2a', '3a2a1c']), r2=r)
                cyl(x + r, z0 + 0.2, r, lo + h * 0.6, lo + h, rng.choice(['a8552e', '5a3a22', '8a4a2a']), r2=r * 0.55)
            else:                                                                     # a basket
                cyl(x + r, z0 + 0.2, r * 0.8, lo, lo + rng.uniform(0.09, 0.15), rng.choice(['c8a060', 'a8844a']), r2=r * 1.15)
            x += 2 * r + 0.04


def aisle_row(side, x, z0, z1, seed):
    """A row of shelving units from z0 to z1 on one side of the aisle (side -1 left, 1 right), its open face at x,
    turned to face the aisle: a back-wall unit built in place, then swung round and moved over."""
    before = set(k.scene.objects)
    shelving(z0, z1, seed, strips=False) if side < 0 else shelving(-z1, -z0, seed, strips=False)
    m = Matrix.Translation((-side * (ZB - 0.5) + x, 0, 0)) @ Matrix.Rotation(math.radians(-side * 90), 4, 'Z')
    for o in set(k.scene.objects) - before:
        o.data.transform(m)


# the store: stone floor in big squares, walls with a dado, a ceiling with a skylight over the room's middle
box(-XS, XS, -0.05, 0, -1.0, ZB, FLOOR)
for i in range(-6, 7):
    box(i * 0.6 - 0.005, i * 0.6 + 0.005, 0, 0.002, -1.0, ZB, JOINT)
for i in range(-2, 12):
    box(-XS, XS, 0, 0.002, i * 0.6 - 0.005, i * 0.6 + 0.005, JOINT)
ceiling = box(-XS, XS, TOP, TOP + 0.2, -1.0, ZB, WALL)
cut(ceiling, box(-1.4, 1.0, TOP - 0.1, TOP + 0.4, WZ - 1.6, ZB - 0.4, '000000'))
GLOW.append((box(-4.0, 4.0, TOP + 3.0, TOP + 3.05, WZ - 5, ZB + 5, GLASS), GLASS, 0.9))     # sky light far above the glass
for x in (-1.4, -0.2, 1.0):
    box(x - 0.03, x + 0.03, TOP - 0.05, TOP, WZ - 1.6, ZB - 0.4, 'f4f1ea')                   # skylight glazing bars
box(-XS, XS, 0, TOP, ZB, ZB + 0.2, WALL)
for sd in (-1, 1):
    box(sd * XS - (0.2 if sd < 0 else 0), sd * XS + (0.2 if sd > 0 else 0), 0, TOP, -1.0, ZB, WALL)   # outside the room
    box(min(sd * XS, sd * (XS - 0.02)), max(sd * XS, sd * (XS - 0.02)), 0, 0.9, -1.0, ZB, DADO)       # dado
    box(min(sd * XS, sd * (XS - 0.05)), max(sd * XS, sd * (XS - 0.05)), TOP - 0.2, TOP, -1.0, ZB, TRIM)
box(-XS, XS, 0, 0.9, ZB - 0.02, ZB, DADO)
box(-XS, XS, TOP - 0.2, TOP, ZB - 0.05, ZB, TRIM)

# the shelving along the back wall, broken only behind her head, where a pinboard hangs on the clear wall
shelving(-XS + 0.02, -1.95, 1)
shelving(-1.95, -1.0, 2)
shelving(0.7, 1.8, 3)
shelving(1.8, XS - 0.02, 4)
P0, P1, PY0, PY1 = -0.85, 0.5, 1.35, 1.98
box(P0, P1, PY0, PY1, ZB - 0.03, ZB - 0.01, 'b9bcb0')                                    # the board
for a, b, c, d in ((P0, P1, PY0 - 0.02, PY0), (P0, P1, PY1, PY1 + 0.02), (P0 - 0.02, P0, PY0, PY1), (P1, P1 + 0.02, PY0, PY1)):
    box(a, b, c, d, ZB - 0.035, ZB - 0.01, 'a8acb0')                                     # its aluminium frame
for x, y, w, h, col in ((-0.8, 1.72, 0.12, 0.09, '8a7a62'), (-0.65, 1.8, 0.08, 0.1, CARD), (-0.76, 1.47, 0.09, 0.11, 'f2e6a8'),
                        (-0.6, 1.56, 0.13, 0.1, '6a7a70'), (0.12, 1.78, 0.12, 0.09, '7a6a5a'), (0.28, 1.84, 0.09, 0.1, CARD),
                        (0.4, 1.66, 0.08, 0.1, 'f2e6a8'), (0.16, 1.5, 0.13, 0.1, '9a8a70'), (0.33, 1.44, 0.08, 0.09, CARD)):
    if col not in (CARD, 'f2e6a8'):                                                      # a photo, white-bordered
        box(x - 0.01, x + w + 0.01, y - 0.01, y + h + 0.01, ZB - 0.036, ZB - 0.03, CARD)
    box(x, x + w, y, y + h, ZB - 0.04, ZB - 0.034, col)

# the aisle the visitor looks out from: two rows of the same shelving running from behind the camera, ending short of
# her; the left row close at the visitor's shoulder, the right one clear of the table
AL, AR, AE = -0.4, 1.15, WZ - 1.2
for side, x in ((-1, AL), (1, AR)):
    for i, (z0, z1) in enumerate(((-0.8, 0.5), (0.5, 1.9), (1.9, AE))):
        aisle_row(side, x, z0, z1, 10 + i + (side > 0) * 5)

# the work table beside her, where the pot came from: a thick top on four square steel legs, a stretcher low down
T0, T1, TF, TB, TT = 0.08, 1.35, WZ - 0.35, WZ + 0.4, 0.9
box(T0, T1, TT - 0.05, TT, TF, TB, 'd8cdb4')
for x in (T0 + 0.04, T1 - 0.04):
    for z in (TF + 0.04, TB - 0.04):
        box(x - 0.025, x + 0.025, 0, TT - 0.05, z - 0.025, z + 0.025, STEEL)
    box(x - 0.015, x + 0.015, 0.15, 0.18, TF + 0.04, TB - 0.04, STEEL)
box(T0 + 0.04, T1 - 0.04, 0.15, 0.18, TB - 0.055, TB - 0.025, STEEL)
box(0.12, 0.5, TT, TT + 0.04, WZ - 0.22, WZ + 0.2, '8f9496')                              # the grey foam pad
mx, mz = 0.58, WZ + 0.28                                                                 # the magnifier on its stand
cyl(mx, mz, 0.06, TT, TT + 0.02, '2a2a2a')
rod((mx, TT + 0.02, mz), (mx, TT + 0.3, mz), 0.008, '8a8d93')
rod((mx, TT + 0.3, mz), (0.4, TT + 0.24, WZ + 0.1), 0.007, '8a8d93')
rod((0.4, TT + 0.24, WZ + 0.1), (0.4, TT + 0.25, WZ + 0.1), 0.07, '2a2a2a')
rod((0.4, TT + 0.25, WZ + 0.1), (0.4, TT + 0.252, WZ + 0.1), 0.06, 'c8dce4')                # its lens
box(0.86, 1.1, TT, TT + 0.015, WZ - 0.2, WZ + 0.12, '2e3a4a', turn=-8)                   # the notebook
box(0.87, 1.09, TT + 0.015, TT + 0.02, WZ - 0.18, WZ + 0.1, CARD, turn=-8)
rod((1.14, TT + 0.01, WZ - 0.15), (1.16, TT + 0.01, WZ + 0.05), 0.005, 'c8a040')        # its pencil
for dx, dz, t in ((0.0, 0.0, 10), (0.05, 0.03, -15), (0.02, 0.08, 30)):
    box(1.22 + dx, 1.26 + dx, TT, TT + 0.004, WZ + 0.15 + dz, WZ + 0.21 + dz, 'efe6cf', turn=t)   # tie-on tags
rod((1.18, TT + 0.012, WZ - 0.28), (1.3, TT + 0.012, WZ - 0.24), 0.01, '6b4a2e')         # the small brush
blob(1.31, TT + 0.015, WZ - 0.235, 0.025, 0.012, 0.015, 'd8c8a0')
for dz in (0.0, 0.05):
    blob(1.0 + dz, TT + 0.012, WZ + 0.26 + dz, 0.07, 0.012, 0.035, 'f4f1ea')              # the spare gloves
GLOW.append((cyl(0.3, WZ, 0.15, 1.82, 1.83, 'fff0c8'), 'fff0c8', 4))                     # the lamp over the table
rod((0.3, TOP, WZ), (0.3, 1.97, WZ), 0.008, DARK)
cyl(0.3, WZ, 0.16, 1.82, 1.97, '3a4a48', r2=0.05)
light('POINT', (0.3, 1.7, WZ - 0.1), 20)

def curator(x, z, turn=0):
    """The witness stand-in for the 'hold' beat: standing, elbows at her sides, a small pot held in both gloved
    hands at her chest, head bowed over it. Turned `turn` degrees to the viewer's right."""
    before = set(k.scene.objects)

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(x, 1.24, z - 0.02, 0.2, 0.2, 0.12, k.WOOD)
    blob(x, 1.08, z, 0.16, 0.14, 0.11, k.WOOD)
    blob(x, 0.97, z, 0.17, 0.1, 0.11, k.WOOD)
    for sd in (-1, 1):
        limb((x + sd * 0.1, 0.92, z), (x + sd * 0.1, 0.5, z - 0.02), 0.065)
        limb((x + sd * 0.1, 0.5, z - 0.02), (x + sd * 0.1, 0.07, z), 0.05)
        blob(x + sd * 0.11, 0.035, z - 0.06, 0.05, 0.035, 0.11, k.WOOD)
        sh, el, wr = (x + sd * 0.2, 1.4, z), (x + sd * 0.23, 1.12, z - 0.06), (x + sd * 0.08, 1.2, z - 0.25)
        limb(sh, el, 0.045)
        limb(el, wr, 0.038)
        blob(x + sd * 0.05, 1.22, z - 0.28, 0.035, 0.05, 0.045, 'f4f1ea')                      # gloved hand
    blob(x, 1.3, z - 0.29, 0.05, 0.045, 0.05, 'b5562f')                                         # the pot
    cyl(x, z - 0.29, 0.022, 1.33, 1.37, 'b5562f', r2=0.028)
    limb((x, 1.44, z - 0.01), (x, 1.5, z - 0.06), 0.035)                                        # neck, bent forward
    hx, hy, hz = x, 1.575, z - 0.11
    head = blob(hx, hy, hz, 0.075, 0.105, 0.085, k.WOOD)
    c = Matrix.Translation((hx, hz, hy))
    head.data.transform(c @ Matrix.Rotation(math.radians(45), 4, 'X') @ c.inverted())          # tipped forward
    f, u = (0, -0.84, -0.55), (0, 0.55, -0.84)
    blob(hx + f[0] * 0.09, hy + f[1] * 0.09, hz + f[2] * 0.09, 0.02, 0.028, 0.02, k.WOOD)
    for sd in (-1, 1):
        blob(hx + sd * 0.032, hy + f[1] * 0.06 + u[1] * 0.04, hz + f[2] * 0.06 + u[2] * 0.04, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx, hy + 0.04, hz + 0.04, 0.085, 0.09, 0.09, '6a6a6a')                                   # short greying hair, on top and behind
    r = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    for o in set(k.scene.objects) - before:
        o.data.transform(r)


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('hold', 'down'), beat
curator(WX - 0.25, WZ, turn=90)                                                                # in profile, facing the table
light('AREA', (0.3, 2.3, WZ - 1.1), 16, aim=(WX, 1.3, WZ), size=1.0)                         # soft fill from the aisle's end


def glow(scene, *_):
    """Just before the shaded pass: the lamps, and the sky above the skylight lit from within."""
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
    sun.energy, sun.color = 4, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.45, 0.85, 0.25))
