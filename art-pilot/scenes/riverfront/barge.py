"""Riverfront, barge: the stevedore on the deck of a moored river barge, a sack on his shoulder, looking up at the quay.

The visitor walks along a river quay late on a sunny afternoon and stops at the edge, above a working steel barge
moored alongside, low in the water with her deck cargo of sacks. Her deck lies 1 m below the quay: worn grey steel
plating, a low bulwark along her far side and double bitts on it, a closed square hatch with its
steel cover and a folded tarpaulin on it, a spare line coiled on the deck by the bitts. The sacks stand stacked on
dunnage along her far side, seven high, a tarpaulin half pulled back off them, the near end taken down in steps as
the gang carries them ashore. A plank runs from her deck up to the quay edge, cleats across it. By the hatch: a
plastic water can, a tin cup and a broom. Past her far bulwark only river, and far off the plain face of the other
bank's embankment, its top out of frame: no skyline, no buildings.

The stevedore, a tall, lean man in his forties with a shaved head and a short black beard, has taken a sack off the
stack and is carrying it on his left shoulder, steadied by his left hand, towards the plank. He has paused mid-deck,
turned towards the quay, and looks up at the visitor.

The camera is the visitor on the quay, eye 1.6 m above its top, 2.6 m above the deck, looking out and along the barge
(right: turned 35 degrees, her bulwark runs away diagonally to the right) and down onto her deck: level,
with the horizon shifted just above the frame. He stands 5 m out; the middle of him and his sack sits on the jig's
middle line (horizon moved with frame.Cam's cy).

Low golden late-afternoon sun from the left, 18 degrees up, along the quay and a little from behind the visitor: it
lights the deck where he stands and his upturned face, and everything on deck throws a long hard shadow away to the
right. The quay's own shadow covers only the strip of deck along her near side, out of frame below.

Run for the mediterranean theme by layout.py: its own set. EMPTY=1 in the environment renders the barge without him.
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

k.start(17)
DK, QUAY = 0.9, 1.9                           # the barge's deck and the quay's top, above the water (y 0)
NEAR, FAR = 0.35, 6.85                        # her near side (against the quay's fenders, z 0) and far side
STEEL = '5a6660'
SACK = ['d8ccb0', 'cfc2a4', 'e0d6bc', 'c8bb9c']   # woven sacks, off-white and dusty
ROPE = 'b8a47a'
SUN = (-0.88, 0.31, -0.36)                    # towards the sun: low from the left, along the quay, a little behind us


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1, only=None):
    """A light at world point `at`, casting no shadow; areas aim at a point. `only`: a collection, the one thing it lights."""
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
    if only:
        o.light_linking.receiver_collection = only
    k.scene.collection.objects.link(o)


def mesh(faces, col):
    """One object from faces given as lists of world points."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return k.obj(bm, col)


def line(pts, r, col=ROPE):
    """A rope or rail through world points."""
    for a, b in zip(pts, pts[1:]):
        rod(a, b, r, col, seg=8)


def placed(m, before):
    """Move everything made since `before` by the matrix `m` (Blender space)."""
    for o in set(k.scene.objects) - before:
        o.data.transform(m)


def sack(x, y, z, turn, col, lx=0.4, ly=0.11, lz=0.23):
    """A filled woven sack lying flat, its centre at (x, y, z), its length turned `turn` degrees from x: a pillow,
    rounded at the edges and thinning to its stitched ends."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(2 * lx, 2 * lz, 2 * ly), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(ly, lz) * 0.8, segments=3, affect='EDGES', profile=0.5)
    for v in bm.verts:
        v.co.z *= 1 - 0.45 * (v.co.x / lx) ** 2
        v.co.y *= 1 - 0.12 * (v.co.x / lx) ** 2
    bmesh.ops.transform(bm, verts=bm.verts, matrix=Matrix.Translation((x, z, y)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'))
    return k.obj(bm, col)


# ---------------------------------------------------------------------------------------------------------------------
BANK = 55                                                         # the far bank: a plain, high stone embankment wall,
                                                                  # its top above the frame
# the river: a flat brown-green sheet under short ripples, out to the plain embankment of the far bank
zs = [FAR - 0.5 + i * 1.0 for i in range(30)] + [36 + i * 4 for i in range(6)] + [BANK]    # tiled: one huge face confuses the line art
xs = list(range(-120, 121, 6)) + list(range(160, 401, 40))
mesh([((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)) for x0, x1 in zip(xs, xs[1:]) for z0, z1 in zip(zs, zs[1:])],
     '4f6a5c')
rr = random.Random(21)
ripples = {'466052': [], '5a7566': [], '6c8674': [], 'e8c890': []}
for _ in range(1400):
    z = FAR + 0.5 + (BANK - FAR - 2) * rr.random() ** 1.5
    x = rr.uniform(-10, 40) + z * 0.4
    w, d = rr.uniform(0.25, 1.1) * (0.5 + z / 12), rr.uniform(0.03, 0.08) * (0.6 + z / 10)
    col = rr.choices(list(ripples), (4, 4, 2, 0.8))[0]
    ripples[col].append(((x - w, 0.003, z - d), (x + w, 0.003, z - d), (x + w, 0.003, z + d), (x - w, 0.003, z + d)))
RIPPLES = [mesh(faces, col) for col, faces in ripples.items()]    # left out of the line art, where they only scribble
mesh([((-400, 0, BANK), (400, 0, BANK), (400, 14, BANK + 2), (-400, 14, BANK + 2))], '8e887a')
box(-400, 400, -0.2, 0.5, BANK - 0.5, BANK + 0.1, '6a6452')      # its wet foot at the waterline

# ---------------------------------------------------------------------------------------------------------------------
# the barge: a long steel box, low in the water, her deck plating worn in patches, a low bulwark
# along her far side on brackets, capped with a flat bar
X0, X1 = -14, 30
box(X0, X1, -1.2, DK - 0.002, NEAR, FAR, STEEL)                     # the hull
dx_, dz_ = [X0 + i for i in range(X1 - X0 + 1)], [NEAR + i * (FAR - NEAR) / 6 for i in range(7)]
mesh([((x0, DK, z0), (x1, DK, z0), (x1, DK, z1), (x0, DK, z1)) for x0, x1 in zip(dx_, dx_[1:])
      for z0, z1 in zip(dz_, dz_[1:])], STEEL)                     # her deck, tiled: one huge face confuses the line art
rd = random.Random(5)
RUST = []                                                           # left out of the line art, where they read as lids
for _ in range(22):                                                 # worn rust and scuffs on the plating
    rx, rz = rd.uniform(-4, 12), rd.uniform(NEAR + 0.3, FAR - 0.4)
    w, d = rd.uniform(0.06, 0.2), rd.uniform(0.04, 0.12)
    RUST.append(blob(rx, DK, rz, w, 0.004, d, rd.choice(['645a4c', '5e564a', '625e54', '6a6a60'])))
BH = DK + 0.5                                                       # the bulwark's top
for z0, z1 in ((FAR - 0.06, FAR), (NEAR, NEAR + 0.06)):
    box(X0, X1, DK, BH, z0, z1, STEEL)
    box(X0, X1, BH, BH + 0.02, z0 - 0.05, z1 + 0.05, '3e4642')      # the flat-bar cap
x = X0 + 0.4
while x < X1:                                                       # brackets inside the bulwarks
    for zb, sd in ((FAR - 0.06, -1), (NEAR + 0.06, 1)):
        mesh([((x, DK, zb), (x, BH - 0.02, zb), (x, DK, zb + sd * 0.25))], '4a524e')
    x += 1.2
box(X0, X1, DK - 0.35, DK - 0.2, FAR, FAR + 0.08, '2e3430')         # the rubbing strake outside
for bx in (-7.5, 9.2):                                              # double bitts on her far side
    for dx in (-0.22, 0.22):
        cyl(bx + dx, FAR - 0.45, 0.09, DK, DK + 0.42, '3a403c')
        cyl(bx + dx, FAR - 0.45, 0.12, DK + 0.42, DK + 0.46, '3a403c')
    box(bx - 0.4, bx + 0.4, DK, DK + 0.03, FAR - 0.62, FAR - 0.28, '3a403c')

# the hatch: a raised steel coaming with its cover closed, a folded tarpaulin laid on it
HX0, HX1, HZ0, HZ1, HT = 7.4, 10.4, 2.2, 4.5, DK + 0.55
box(HX0, HX1, DK, HT, HZ0, HZ1, '4c5852')
box(HX0 - 0.04, HX1 + 0.04, HT - 0.08, HT - 0.04, HZ0 - 0.04, HZ1 + 0.04, '3e4842')      # the coaming's lip
for i in range(3):                                                  # the cover in three panels, each with lifting lugs
    x0 = HX0 + i * (HX1 - HX0) / 3
    box(x0 + 0.01, x0 + (HX1 - HX0) / 3 - 0.01, HT, HT + 0.05, HZ0 + 0.01, HZ1 - 0.01, '56625a')
    for z in (HZ0 + 0.3, HZ1 - 0.3):
        box(x0 + 0.45, x0 + 0.55, HT + 0.05, HT + 0.09, z - 0.02, z + 0.02, '3a403c')
box(8.3, 9.5, HT + 0.05, HT + 0.2, 2.8, 3.8, '3f5a6a', turn=6)      # the folded tarpaulin
box(8.32, 9.48, HT + 0.2, HT + 0.23, 2.82, 3.78, '4a6878', turn=6)

# the sacks: stacked on dunnage along her far side, seven layers, bonded crosswise, the near end stepped down where
# the gang is taking them off; a tarpaulin half pulled back over the far end
SX0, SX1, SZ0, SZ1 = -5.6, 1.6, 4.9, FAR - 0.9
for x in (SX0, SX0 + 1.8, SX0 + 3.6, SX0 + 5.4, SX1 - 0.1):         # the dunnage: timber baulks under the stack
    box(x - 0.05, x + 0.05, DK, DK + 0.1, SZ0 - 0.1, SZ1 + 0.1, '6a5038')
rs = random.Random(9)
for layer in range(7):
    y = DK + 0.1 + 0.11 + layer * 0.21
    end = SX1 - max(0, layer - 2) * 0.5 - (0.8 if layer >= 5 else 0)   # stepped down at the end towards the plank
    if layer % 2 == 0:                                              # lengthwise along her, two rows
        x = SX0
        while x + 0.85 < end:
            for z in (SZ0 + 0.24, SZ0 + 0.73):
                sack(x + 0.42 + rs.uniform(-0.03, 0.03), y, z, rs.uniform(-3, 3), rs.choice(SACK))
            x += 0.86
    else:                                                           # across her
        x = SX0 + 0.2
        while x + 0.45 < end:
            sack(x + 0.23, y, (SZ0 + SZ1) / 2, 90 + rs.uniform(-3, 3), rs.choice(SACK))
            x += 0.48
TY = DK + 0.1 + 7 * 0.21 + 0.1                                      # the tarpaulin over the far end, folded back on itself
box(SX0 - 0.05, SX0 + 2.8, TY - 0.02, TY + 0.02, SZ0 - 0.05, SZ1 + 0.05, '3f5a6a')
mesh([((SX0 - 0.05, TY, SZ0 - 0.05), (SX0 - 0.05, TY, SZ1 + 0.05), (SX0 - 0.08, DK + 0.4, SZ1 + 0.05),
       (SX0 - 0.08, DK + 0.4, SZ0 - 0.05))], '3f5a6a')              # hanging down its far end
box(SX0 + 2.75, SX0 + 3.2, TY, TY + 0.1, SZ0 - 0.05, SZ1 + 0.05, '4a6878')    # the folded edge

# a spare line coiled on the deck by the near bitts; by the hatch the gang's water can, a tin cup and a broom
for i, R in enumerate((0.34, 0.31, 0.28, 0.25, 0.22)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.025, major_segments=24, minor_segments=8,
                                     location=(8.3, FAR - 1.05, DK + 0.025 + i * 0.012))
    bpy.context.active_object.color = k.rgb(ROPE)
    bpy.context.active_object.data.transform(bpy.context.active_object.matrix_basis)
    bpy.context.active_object.matrix_basis = Matrix()
line([(8.62, DK + 0.03, FAR - 1.1), (8.75, DK + 0.4, FAR - 0.5), (8.98, DK + 0.44, FAR - 0.45)], 0.025)   # its end to the bitts
box(HX0 - 0.35, HX0 - 0.05, DK, DK + 0.42, 4.0, 4.2, 'd8d2c0', turn=-10)   # a white plastic water can, its cap and handle
cyl(HX0 - 0.27, 4.1, 0.03, DK + 0.42, DK + 0.46, '2f6a9a')
box(HX0 - 0.18, HX0 - 0.1, DK + 0.42, DK + 0.47, 4.04, 4.16, 'c8c2b0', turn=-10)
cyl(HX0 - 0.2, 3.7, 0.04, DK, DK + 0.09, 'a8acae')                   # the tin cup
rod((HX0 - 0.3, DK + 0.02, 2.9), (HX0 - 0.03, HT + 0.08, 3.0), 0.014, '8a6a42')   # the broom, leaning on the coaming
box(HX0 - 0.42, HX0 - 0.18, DK, DK + 0.08, 2.75, 3.05, '6a5a3a', turn=5)

# the plank from her deck up to the quay's edge: a heavy timber board with cleats across it
PX, PW = 5.5, 0.45
P0, P1 = (PX, DK + 0.02, 2.6), (PX, QUAY + 0.03, -0.1)
L = math.dist(P0, P1)
before = set(k.scene.objects)                                       # built running towards -z from its foot, then tipped up
box(-PW / 2, PW / 2, -0.03, 0.03, -L, 0, '8a6a48')
for t in (0.35, 0.8, 1.25, 1.7, 2.15, 2.6):
    box(-PW / 2 + 0.03, PW / 2 - 0.03, 0.03, 0.06, -t - 0.05, -t, '6e5236')
tip = -math.atan2(P1[1] - P0[1], P0[2] - P1[2])
placed(Matrix.Translation((P0[0], P0[2], P0[1])) @ Matrix.Rotation(tip, 4, 'X'), before)

# the quay: its stone coping and wall face along the barge's near side, tyre fenders hanging on it between them
box(X0, X1, QUAY - 0.25, QUAY, -3, 0, 'a89c86')
box(X0, X1, -0.5, QUAY - 0.25, -0.6, 0, '8a806c')
for fx in (3.2, 9.0):
    rod((fx, 0.5, 0.01), (fx, 0.5, 0.33), 0.34, '262626', seg=20)


# ---------------------------------------------------------------------------------------------------------------------
EYE = QUAY + 1.6
D, YAW = 5.0, 35
MID = DK + 0.85                                                       # the height put on the jig's middle line: his middle
CAM = Cam(pos=(0, EYE, -0.8), yaw=YAW, f=1200, cy=round(397 - 1200 * (EYE - MID) / D))
FOOT = (CAM.ahead(D)[0], DK, CAM.ahead(D)[1] - 0.8)


TALL = 1.88 / 1.75                            # the stevedore's height over the kit mannequin's


def stevedore(foot, facing, gaze):
    """The kit's wooden mannequin as a stevedore standing at `foot`, facing `facing` (world direction, level): tall
    (about 1.88 m), lean, broad in the shoulders and narrow in the waist; a sack across his left shoulder, steadied
    there by his left hand; his right arm hanging loose; his head, shaved and bare, turned and tipped up to look at
    `gaze`."""
    W = k.WOOD
    fx, fz = facing[0] / math.hypot(facing[0], facing[2]), facing[2] / math.hypot(facing[0], facing[2])
    lx, lz = -fz, fx

    def p(bx, by, bz):
        """A point in his own frame (x to his left, z ahead, y up from the deck, drawn for 1.75 m and stretched to his
        height), in the world."""
        return (foot[0] + bx * lx + bz * fx, foot[1] + by * TALL, foot[2] + bx * lz + bz * fz)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    for sd in (-1, 1):
        limb(p(sd * 0.09, 0.88, 0), p(sd * 0.11, 0.48, 0.02), 0.062)
        limb(p(sd * 0.11, 0.48, 0.02), p(sd * 0.12, 0.08, 0), 0.048)
        blob(*p(sd * 0.12, 0.045, 0.05), 0.048, 0.045, 0.11, W)
    blob(*p(0, 0.94, 0), 0.16, 0.1, 0.11, W)                               # narrow hips, a flat waist, a broad chest
    blob(*p(0, 1.08, 0.0), 0.14, 0.13, 0.1, W)
    blob(*p(0, 1.26, 0.01), 0.24, 0.17, 0.12, W)
    limb(p(0, 1.4, 0.0), p(-0.02, 1.48, 0.0), 0.05)
    sh = p(0.22, 1.37, 0)                                                   # the left arm up to the sack's front end
    el = p(0.3, 1.2, 0.2)
    hand = p(0.17, 1.52, 0.27)
    limb(sh, el, 0.055)
    limb(el, hand, 0.046)
    blob(*hand, 0.05, 0.055, 0.05, W)
    sh = p(-0.23, 1.37, 0)                                                  # the right arm hanging loose
    el = p(-0.28, 1.08, -0.02)
    hand = p(-0.29, 0.8, 0.04)
    limb(sh, el, 0.055)
    limb(el, hand, 0.046)
    blob(*hand, 0.045, 0.06, 0.05, W)
    c = p(0.25, 1.52, -0.1)                                                 # the sack, lengthwise over the shoulder,
    sack(c[0], c[1] + 0.02, c[2], math.degrees(math.atan2(fz, fx)), SACK[0], lx=0.46, ly=0.13, lz=0.25)   # drooping both ends
    hx, hy, hz = p(-0.09, 1.59, 0.03)                                        # the head leans off the sack a little
    lk = (Vector(gaze) - Vector((hx, hy, hz))).normalized()
    blob(hx, hy, hz, 0.082, 0.105, 0.09, W)                                 # head, nose and eyes towards `gaze`
    blob(hx + lk.x * 0.09, hy + lk.y * 0.09 - 0.015, hz + lk.z * 0.09, 0.022, 0.03, 0.022, W)
    h = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s) / h, (lk.x * s + lk.z * c) / h
        blob(hx + ex * 0.075 * h, hy + 0.015 + lk.y * 0.07, hz + ez * 0.075 * h, 0.013, 0.013, 0.013, '2a1f16')
    return hx, hy, hz


if not os.environ.get('EMPTY'):
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][os.environ['THEME']]
    assert (beat['pose'], beat['look']) == ('sack-shoulder', 'camera'), beat
    before = set(k.scene.objects)
    towards = Vector((CAM.pos[0] - FOOT[0], 0, CAM.pos[2] - FOOT[2])).normalized()
    plank = Vector((P0[0] - FOOT[0], 0, P0[2] - FOOT[2])).normalized()
    facing = (2 * towards + plank).normalized()                        # turned from the plank towards the quay above
    hx, hy, hz = stevedore(FOOT, (facing.x, 0, facing.z), CAM.pos)
    him = bpy.data.collections.new('him')
    for o in set(k.scene.objects) - before:
        him.objects.link(o)
        o.data.shade_smooth()                                             # a round head, not facets that read as pixels
    light('AREA', (hx - 1.5, hy + 2.0, hz - 2.5), 20, 'ffe0b8', aim=(hx, hy - 0.3, hz), size=1.5, only=him)   # a soft fill


def glow(scene, *_):
    """Just before each pass: the camera sees out to the far bank, and the ripples and worn patches show only in the shaded pass. Before
    the shaded pass: the sun low and golden, the shade filled by the sky."""
    scene.camera.data.clip_end = 400
    for o in RIPPLES + RUST:
        o.hide_render = bool(bpy.context.view_layer.material_override)
    if bpy.context.view_layer.material_override:
        return
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.2, 0.22, 0.27, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5.0, k.rgb('ffc88a')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=SUN)
