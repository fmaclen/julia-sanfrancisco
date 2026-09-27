"""Riverfront, wheelhouse: the old tug captain at his wheel, looking round at the visitor.

The visitor climbs into the wheelhouse of a river tug under way and stops by the chart table along its port side.
The wheelhouse is a small steel box, 3.2 m wide and 2.6 m deep, windows all round above waist height: four panes
across the front, three down each side, a wiper on the middle front pane. Under the front windows the console runs
the full width, its top the window ledge: a small compass binnacle, twin throttle levers, the VHF radio with its
handset on a hook, binoculars and a thermos, and a glass of tea by the wheel. The wheel, a spoked wooden ship's wheel
with handles, stands on the console face in the middle. The chart table has a chart spread on it with a pencil,
dividers and the log book. A small fan hangs on a bracket over the starboard windows, a small framed photo and a
calendar on the bulkhead below them: nothing readable. Plank floor, a rubber mat behind the wheel, a white-painted
ceiling with a dome light. Through the windows only river and sky: no shore.

The captain, an old man in his sixties with a white beard and a cap, stands at the wheel, his left hand on its rim,
his body half turned towards the visitor behind him and his head turned round to look at them.

The camera is the visitor standing beside the chart table, eye 1.65 m up, 1.3 m behind and to the left of him,
looking forward and to the right past him into the front starboard corner (corner: the front windows run away to
the left, the starboard windows to the right). The middle of him from face to wheel hand sits on the jig's middle
line (horizon moved with frame.Cam's cy): the horizon, seen through the windows, falls behind his cap.

Light: the wheelhouse is lit by its windows. Warm afternoon sun from ahead and up to the left comes in through the
front and port windows and lays a patch across the console top, the wheel and the floor where he stands: it rims his
cap, shoulders and back. His face, turned back into the room, is lit softly by light thrown up off the river onto
the white ceiling and back off the pale bulkheads. The corners and the ceiling's edges stay dark.

Run for the south-asia theme by layout.py: its own set. EMPTY=1 in the environment renders the wheelhouse without
him.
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

k.start(23)
HW, FRONT, TOP = 1.6, 2.6, 2.15               # half width, the front bulkhead (the aft one at z 0), the ceiling
SILL, HEAD = 1.0, 1.95                        # the windows' sill (the console top) and head
WATER = -2.6                                  # the river, below the wheelhouse floor
PAINT, DARK, TRIM = 'd8d2c2', '3e4a48', 'e6e0d0'   # pale bulkheads, the console's dark panels, the white ceiling
SUN = (-0.3, 0.45, 0.84)                      # towards the sun: ahead of her and a little to port, 27 degrees up
GLOW = []                                     # (object, colour, strength): lit from within at render time


def light(kind, at, energy, col='ffffff', aim=None, size=0.1, only=None):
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


def ring(at, R, r, col, rot=(0, 0, 0)):
    """A torus centred on world point `at`, lying flat unless turned by `rot` (Blender euler)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=8,
                                     location=(at[0], at[2], at[1]), rotation=rot)
    o = bpy.context.active_object
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix()
    o.color = k.rgb(col)
    return o


# ---------------------------------------------------------------------------------------------------------------------
# outside: the river out to a flat horizon, short ripples with the sun's glitter ahead, clear hazy sky
zs = [-40 + i * 2 for i in range(40)] + [40 + i * 8 for i in range(73)]
xs = list(range(-300, 301, 10))
mesh([((x0, WATER, z0), (x1, WATER, z0), (x1, WATER, z1), (x0, WATER, z1)) for x0, x1 in zip(xs, xs[1:])
      for z0, z1 in zip(zs, zs[1:]) if not (-3 < x0 < 3 and -6 < z0 < 6)], '5a7468')
rr = random.Random(21)
ripples = {'4e675c': [], '66806f': [], '7a927e': [], 'f2e2b8': []}
for _ in range(1800):
    z = 6 + 300 * rr.random() ** 1.8
    x = rr.uniform(-0.9, 0.9) * z
    w, d = rr.uniform(0.3, 1.2) * (0.5 + z / 12), rr.uniform(0.04, 0.1) * (0.6 + z / 10)
    glitter = abs(x / z + 0.25) < 0.2                               # the sun's path on the water, ahead and to port
    col = rr.choices(list(ripples), (4, 4, 2, 3 if glitter else 0.1))[0]
    ripples[col].append(((x - w, WATER + 0.01, z - d), (x + w, WATER + 0.01, z - d), (x + w, WATER + 0.01, z + d),
                         (x - w, WATER + 0.01, z + d)))
RIPPLES = [mesh(faces, col) for col, faces in ripples.items()]    # left out of the line art, where they only scribble
for x0, x1, z0, z1 in ((-900, 900, 620, 625), (900, 905, -900, 900), (-905, -900, -900, 900)):
    sky = box(x0, x1, WATER - 20, 500, z0, z1, 'c8dae6')                        # the sky round her, which the low
    sky.visible_shadow = False                                                   # sun shines through
    GLOW.append((sky, 'c8dae6', 1.3))

# the tug round the wheelhouse: the deckhouse it stands on and the foredeck, hidden below the sills; the roof
box(-HW - 0.5, HW + 0.5, -2.0, -0.05, -1, FRONT + 0.3, '3a4442')             # the deckhouse below
box(-2.6, 2.6, -2.1, -2.0, FRONT + 0.3, FRONT + 4, '5a4a3e')                 # the foredeck
box(-HW - 0.15, HW + 0.15, TOP + 0.05, TOP + 0.15, -0.15, FRONT + 0.35, '2e3634')   # the roof, its visor over the front

# ---------------------------------------------------------------------------------------------------------------------
# the wheelhouse: plank floor, bulkheads to the sill, windows above between posts, a white ceiling with beams
rf = random.Random(4)
x = -HW
while x < HW - 1e-6:
    box(x + 0.004, x + 0.14 - 0.004, -0.03, 0, 0, FRONT, rf.choice(['7a5a3e', '72543a', '805e40']))
    x += 0.14
box(-0.55, 0.65, 0, 0.012, 1.25, 2.05, '262a2a')                       # the rubber mat behind the wheel
box(-HW, HW, TOP, TOP + 0.05, 0, FRONT, TRIM)                           # the ceiling
for z in (0.7, 1.4, 2.1):
    box(-HW, HW, TOP - 0.08, TOP, z - 0.04, z + 0.04, 'cfc8b6')
cyl(0.1, 1.0, 0.1, TOP - 0.06, TOP, 'efeae0')                          # the dome light, off
box(-HW, HW, 0, SILL, -0.06, 0, PAINT)                                  # the aft bulkhead, all but its door's window
box(-HW, HW, HEAD, TOP, -0.06, 0, PAINT)
box(-HW, 0.3, SILL, HEAD, -0.06, 0, PAINT)
box(1.0, HW, SILL, HEAD, -0.06, 0, PAINT)
for sd in (-1, 1):                                                      # the side bulkheads and window posts
    box(sd * HW - 0.03, sd * HW + 0.03, 0, SILL, 0, FRONT, PAINT)
    box(sd * HW - 0.03, sd * HW + 0.03, HEAD, TOP, 0, FRONT, PAINT)
    box(sd * HW - 0.06, sd * HW + 0.06, SILL - 0.04, SILL + 0.02, 0, FRONT, 'bdb5a2')     # the sill
    for z in (0.0, 0.85, 1.75, FRONT):
        box(sd * HW - 0.04, sd * HW + 0.04, SILL, HEAD, z - 0.05, z + 0.05, PAINT)
box(-HW, HW, HEAD, TOP, FRONT, FRONT + 0.06, PAINT)                     # the front: its header and window posts
for x in (-HW, -0.8, 0.0, 0.8, HW):
    box(x - 0.045, x + 0.045, SILL, HEAD, FRONT - 0.02, FRONT + 0.06, PAINT)
rod((0.05, HEAD - 0.08, FRONT - 0.03), (0.52, SILL + 0.3, FRONT - 0.03), 0.01, '1e2222')    # the wiper on the middle pane
rod((0.05, HEAD - 0.08, FRONT - 0.03), (0.05, HEAD - 0.02, FRONT - 0.03), 0.02, '1e2222')

# the console under the front windows, its top the ledge; the wheel on its face, instruments and what lives on it
box(-HW, HW, 0, SILL - 0.05, 2.2, FRONT, DARK)
box(-HW, HW, SILL - 0.05, SILL, 2.14, FRONT, '4a5654')
for x0 in (-1.45, -0.95, 0.45, 0.95):                                   # panel doors on its face
    box(x0, x0 + 0.42, 0.1, 0.8, 2.195, 2.2, '36413f')
for x, y in ((-0.72, 0.86), (-0.55, 0.86), (0.72, 0.86)):               # gauges on the face, over the wheel's shoulders
    cyl(x, 2.19, 0.045, y - 0.001, y + 0.001, 'e8e4d8')
for g in ((-0.72, 0.86), (-0.55, 0.86), (0.72, 0.86)):
    rod((g[0], g[1], 2.195), (g[0], g[1], 2.19), 0.05, '222826')
HUB = (0.05, 1.12, 2.08)                                                # the wheel: rim, spokes with handles, hub, shaft
R = 0.33
ring(HUB, R, 0.022, '7a4a2a', rot=(math.radians(90), 0, 0))
for i in range(8):
    a = math.radians(22.5 + i * 45)
    c, s = math.cos(a), math.sin(a)
    rod((HUB[0], HUB[1], HUB[2]), (HUB[0] + c * (R + 0.13), HUB[1] + s * (R + 0.13), HUB[2]), 0.014, '7a4a2a')
    rod((HUB[0] + c * (R + 0.02), HUB[1] + s * (R + 0.02), HUB[2]),
        (HUB[0] + c * (R + 0.15), HUB[1] + s * (R + 0.15), HUB[2]), 0.02, '6a3e22', r2=0.014)
cyl(HUB[0], HUB[2], 0.07, HUB[1] - 0.04, HUB[1] + 0.04, 'b89040')
rod((HUB[0], HUB[1], HUB[2]), (HUB[0], HUB[1], 2.2), 0.03, '888c88')
cyl(0.05, 2.4, 0.08, SILL, SILL + 0.1, '2a3030')                        # the compass binnacle, its glass dome
blob(0.05, SILL + 0.12, 2.4, 0.075, 0.05, 0.075, 'c8d4d8')
for x in (0.52, 0.64):                                                  # twin throttle levers in their quadrant
    box(x - 0.05, x + 0.05, SILL, SILL + 0.06, 2.25, 2.45, '2a3030')
    rod((x, SILL + 0.05, 2.35), (x, SILL + 0.26, 2.28), 0.012, 'a8acaa')
    blob(x, SILL + 0.27, 2.28, 0.03, 0.03, 0.03, '1a1a1a')
box(0.9, 1.25, SILL, SILL + 0.1, 2.3, 2.52, '1e2222', turn=-8)         # the VHF radio, its handset on a hook
box(0.94, 1.2, SILL + 0.03, SILL + 0.075, 2.295, 2.3, '5a6a50', turn=-8)
box(0.8, 0.86, SILL, SILL + 0.16, 2.4, 2.46, '1e2222')
rod((0.83, SILL + 0.07, 2.4), (0.93, SILL + 0.02, 2.33), 0.006, '1e2222')
box(-0.72, -0.52, SILL, SILL + 0.07, 2.3, 2.42, '1e2222', turn=15)     # binoculars
cyl(-1.05, 2.38, 0.045, SILL, SILL + 0.3, '8a2a22')                     # a thermos, its cup cap
cyl(-1.05, 2.38, 0.05, SILL + 0.3, SILL + 0.36, 'c8ccc8')
TEA = (-0.2, 2.3)                                                       # the glass of tea on the ledge, by the wheel
cyl(TEA[0], TEA[1], 0.028, SILL, SILL + 0.09, 'd8e4e8', r2=0.032)
cyl(TEA[0], TEA[1], 0.026, SILL + 0.005, SILL + 0.065, 'a8521e', r2=0.029)

# the chart table along the port bulkhead, forward to the console: a sloped top with the chart, a pencil, dividers and
# the log book
CZ0, CZ1 = 0.95, 2.15
box(-HW, -1.05, 0, 0.88, CZ0, CZ1, '6a4a30')
mesh([((-HW, 0.9, CZ0), (-1.05, 0.95, CZ0), (-1.05, 0.95, CZ1), (-HW, 0.9, CZ1))], '7a5a3a')
mesh([((-1.55, 0.911, 1.15), (-1.1, 0.943, 1.15), (-1.1, 0.943, 1.95), (-1.55, 0.911, 1.95))], 'ece6d4')
rod((-1.3, 0.94, 1.4), (-1.2, 0.945, 1.52), 0.004, 'd8b030')
rod((-1.4, 0.935, 1.62), (-1.28, 0.942, 1.78), 0.003, 'a8acaa')
box(-1.5, -1.25, 0.95, 0.975, 1.0, 1.16, '2f3a5a', turn=8)

# lived-in: a fan on a bracket over the starboard windows, turned on the helm; a small photo and a calendar
rod((HW - 0.02, TOP - 0.1, 1.3), (HW - 0.18, TOP - 0.2, 1.3), 0.012, '4a4e4c')   # the fan's bracket, motor and guard
blob(HW - 0.22, TOP - 0.22, 1.3, 0.07, 0.07, 0.07, 'c8c4b8')
ring((HW - 0.3, TOP - 0.24, 1.33), 0.13, 0.008, 'a8acaa', rot=(math.radians(90), 0, math.radians(-105)))
blob(HW - 0.3, TOP - 0.24, 1.33, 0.1, 0.1, 0.1, 'b8bcb8')                  # the blades behind the guard
box(HW - 0.035, HW - 0.02, SILL - 0.5, SILL - 0.3, 1.35, 1.52, '5a3a22')  # a small framed photo
box(HW - 0.04, HW - 0.035, SILL - 0.48, SILL - 0.32, 1.37, 1.5, '8aa0a8')
box(HW - 0.035, HW - 0.028, SILL - 0.62, SILL - 0.1, 1.62, 1.92, 'ece8dc')  # a calendar, its picture on top
box(HW - 0.04, HW - 0.035, SILL - 0.3, SILL - 0.12, 1.65, 1.89, '6a9a7a')


# ---------------------------------------------------------------------------------------------------------------------
FOOT = (0.02, 0, 1.68)                         # where he stands at the wheel
EYE = 1.65                                     # the horizon falls behind his cap, not across his eyes
MIDP = Vector((-0.1, 1.42, 1.86))               # between his face and his wheel hand: the jig's centre
CAMX, CAMZ = -0.95, 0.85                         # the visitor, beside the chart table
YAW = math.degrees(math.atan2(MIDP.x - CAMX, MIDP.z - CAMZ))
D = math.hypot(MIDP.x - CAMX, MIDP.z - CAMZ)
F = 590                                          # wide enough to show the wheelhouse round him
CAM = Cam(pos=(CAMX, EYE, CAMZ), yaw=YAW, f=F, cy=round(397 - F * (EYE - MIDP.y) / D))


def captain(foot, facing, grip, gaze):
    """The kit's wooden mannequin as an old tug captain standing at `foot`, facing `facing` (world direction, level):
    his left hand on the wheel's rim at `grip`, his right hanging at his side; his head turned round to look at
    `gaze`; a white beard and a peaked cap."""
    W = k.WOOD
    fx, fz = facing[0] / math.hypot(facing[0], facing[2]), facing[2] / math.hypot(facing[0], facing[2])
    lx, lz = -fz, fx

    def p(bx, by, bz):
        """A point in his own frame (x to his left, z ahead, y up from the floor), in the world."""
        return (foot[0] + bx * lx + bz * fx, by, foot[2] + bx * lz + bz * fz)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def arm(sh, hand, out):
        """Upper arm and forearm, 0.31 m each, from the shoulder to the hand; the elbow bends towards `out`."""
        sh, hand = Vector(sh), Vector(hand)
        d = hand - sh
        assert d.length < 0.62, d.length
        bend = Vector(out) - sh
        bend = (bend - d * bend.dot(d) / d.length_squared).normalized()
        el = sh + d / 2 + bend * math.sqrt(max(0, 0.31 ** 2 - (d.length / 2) ** 2))
        limb(tuple(sh), tuple(el), 0.045)
        limb(tuple(el), tuple(hand), 0.038)
        blob(*hand, 0.042, 0.05, 0.045, W)

    for sd, dz in ((-1, 0.04), (1, -0.04)):
        limb(p(sd * 0.1, 0.9, 0), p(sd * 0.11, 0.48, dz), 0.065)
        limb(p(sd * 0.11, 0.48, dz), p(sd * 0.12, 0.08, dz), 0.05)
        blob(*p(sd * 0.12, 0.045, dz + 0.05), 0.045, 0.045, 0.105, W)
    blob(*p(0, 0.96, 0), 0.17, 0.1, 0.12, W)                               # pelvis, belly, chest: lean, a little stooped
    blob(*p(0, 1.08, 0.01), 0.145, 0.14, 0.11, W)
    blob(*p(0, 1.23, 0.03), 0.18, 0.17, 0.11, W)
    limb(p(0, 1.38, 0.04), p(0, 1.46, 0.06), 0.035)
    arm(p(0.2, 1.36, 0.04), grip, p(0.45, 1.0, 0.0))                       # the left hand out to the rim
    arm(p(-0.2, 1.36, 0.04), p(-0.23, 0.82, 0.06), p(-0.4, 1.1, -0.2))    # the right hanging
    hx, hy, hz = p(0, 1.56, 0.08)
    lk = (Vector(gaze) - Vector((hx, hy, hz))).normalized()
    h = math.hypot(lk.x, lk.z)
    blob(hx, hy, hz, 0.075, 0.1, 0.085, W)                                 # head, nose and eyes towards `gaze`
    blob(hx + lk.x * 0.085, hy + lk.y * 0.085 - 0.012, hz + lk.z * 0.085, 0.02, 0.028, 0.02, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s) / h, (lk.x * s + lk.z * c) / h
        blob(hx + ex * 0.072, hy + 0.012, hz + ez * 0.072, 0.012, 0.012, 0.012, '2a1f16')
    ux, uz = lk.x / h, lk.z / h
    blob(hx + ux * 0.05, hy - 0.07, hz + uz * 0.05, 0.07, 0.055, 0.07, 'eeeae2')   # the white beard round his jaw
    blob(hx + ux * 0.075, hy - 0.03, hz + uz * 0.075, 0.035, 0.012, 0.02, 'eeeae2')  # and moustache
    blob(hx - ux * 0.02, hy + 0.01, hz - uz * 0.02, 0.078, 0.07, 0.086, 'e4e0d8')   # white hair under the cap
    cyl(hx - ux * 0.01, hz - uz * 0.01, 0.083, hy + 0.05, hy + 0.1, '2a3446', r2=0.092)   # the peaked cap: crown and peak
    cyl(hx - ux * 0.01, hz - uz * 0.01, 0.094, hy + 0.1, hy + 0.12, '2a3446')
    blob(hx + ux * 0.1, hy + 0.06, hz + uz * 0.1, 0.06, 0.01, 0.06, '1a1e28')
    return hx, hy, hz


if not os.environ.get('EMPTY'):
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][os.environ['THEME']]
    assert (beat['pose'], beat['look']) == ('wheel-look-round', 'camera'), beat
    before = set(k.scene.objects)
    a = math.radians(-45)                                                # half turned from the wheel towards the visitor
    grip = (HUB[0] - R * math.cos(math.radians(30)), HUB[1] + R * math.sin(math.radians(30)), HUB[2] - 0.03)
    captain(FOOT, (math.sin(a), 0, math.cos(a)), grip, CAM.pos)
    him = bpy.data.collections.new('him')
    for o in set(k.scene.objects) - before:
        him.objects.link(o)
        o.data.shade_smooth()
    light('AREA', (CAMX + 0.3, 1.9, CAMZ + 0.1), 6, 'f4ece0', aim=(FOOT[0], 1.5, FOOT[2]), size=1.2, only=him)  # bounce off the pale aft bulkhead


def glow(scene, *_):
    """Just before each pass: the camera sees out to the horizon, and the ripples show only in the shaded pass.
    Before the shaded pass: the sky lit from within, a dim world so the corners stay dark, the sun warm."""
    scene.camera.data.clip_end = 3000
    scene.camera.data.clip_start = 0.05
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
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.022, 0.025, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 4.5, k.rgb('ffe0b4')[:3]


light('AREA', (0, SILL + 0.1, FRONT - 0.2), 8, 'dfe6ea', aim=(0, TOP, 0.9), size=2.6)     # the river's light, up onto the ceiling
light('AREA', (0, 1.5, FRONT + 0.1), 5, 'e8eef2', aim=(0, 0.8, 0.5), size=2.8)            # daylight in through the front
light('AREA', (HW + 0.1, 1.5, 1.3), 3, 'e8eef2', aim=(0, 0.8, 1.3), size=2.2)              # and the starboard windows
bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=SUN)
