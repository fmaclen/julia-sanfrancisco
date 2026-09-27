"""Airport, aft galley: the flight attendant leaning on the galley worktop by the aft door between flights.

The visitor walks down the aisle of an empty single-aisle airliner (an A320-class cabin, 3.7 m across) to its end,
where the aisle meets the aft door zone: a passage 1 m wide running across the aircraft from door to door. Aft of
the passage the galley fills the width of the aircraft, one wall of identical aluminium units on a regular grid: a
steel worktop 1.05 m up, full-height trolleys in their bays under it, each with the same red latch at its top; above
it a recess with the coffee maker, then two rows of standard containers and an oven, each container with the same
pair of red latches. Forward of the passage a cream partition (a lavatory wall) with the attendant's jump seat
folded against it, two placards, the fire extinguisher in its bracket and the interphone; across the aisle's
mouth the cabin-divider curtain on its ceiling track, drawn two-thirds across. At the passage's end the left aft
door, a plug door in the curved side wall: its window, the big operating lever, the slide pack at its foot. The
ceiling is low (2.1 m) and curves down into the side wall, two flush light panels in it.

The flight attendant, a woman in her thirties in a plain uniform with her hair in a bun, stands in the passage by
the galley, a step short of the door, her body turned three-quarters to the visitor, towards the galley. She leans
in and over onto the worktop, her left elbow on it and her chin resting on that hand, her right arm hanging loose,
her right knee bent in, and looks straight at the visitor: playful, flirting.

The camera is the visitor come out of the aisle into the passage, 1.45 m from her, his eye a touch below hers
(1.35 m up). Turned 25 degrees right: the galley wall runs away diagonally on the right, the door at the end.

Light: warm and soft from the ceiling panels (the one over her a little closer), the galley's work light in the
recess, and daylight through the door's window, secondary, laying a small warm patch.

Run for the south-asia theme by layout.py: its own set. EMPTY=1 in the environment renders the galley without her.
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
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

k.start(11)
EMPTY = bool(os.environ.get('EMPTY'))
# world: x across the passage (the galley's face at XG, the partition at XP), z along it towards the left aft door;
# the aircraft's centreline at z 0, so the side wall stands at z = the lining's half-width
XG, XP = 0.5, -0.5
WT = 1.05                                     # the worktop's top
DOOR = (-0.42, 0.38)                          # the door's opening, along x
WIN = (-0.12, 0.12, 1.38, 1.62)               # its window: x0, x1, y0, y1
CREAM, CEIL, FLOOR = 'e6dfcf', 'ece7da', '4e5256'
ALU, SEAM, TROLLEY, STEEL, RED = 'a3a9ae', '6f757a', '979ea4', 'b4b9bc', 'b8322b'
GLOW = []                                     # (object, colour, strength): lit from within at render time


def light(kind, at, energy, col='ffe6c4', aim=None, size=0.1, shadow=True):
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


def mesh(faces, col):
    """One object from faces given as lists of world points."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return k.obj(bm, col)


# ---------------------------------------------------------------------------------------------------------------------
# the fuselage: the lining's cross-section (half-width from the centreline, height), swept along x. Its flat top is the
# ceiling; near the side wall it curves down into the wall. The door is a panel of the lining; its window a hole
PROF = [(1.68, 0.0), (1.79, 0.3), (1.85, 0.8), (1.86, 1.1), (1.84, WIN[2]), (1.77, WIN[3]), (1.64, 1.84),
        (1.44, 1.97), (1.28, 2.05), (1.1, 2.1), (0.0, 2.1)]
RING = [(-z, y) for z, y in PROF] + [(z, y) for z, y in PROF[::-1]]
XS = [-3.2, XP, DOOR[0], WIN[0], WIN[1], DOOR[1], XG, 2.0]
cells = {}
for x0, x1 in zip(XS, XS[1:]):
    for (za, ya), (zb, yb) in zip(RING, RING[1:]):
        if za > 0 and ya == WIN[3] and x0 == WIN[0]:
            continue                                                      # the window
        door = za > 0 and DOOR[0] <= x0 and x1 <= DOOR[1] and max(ya, yb) <= 1.84
        col = 'd9d2c1' if door else CEIL if min(ya, yb) >= 2.1 else CREAM
        cells.setdefault(col, []).append(((x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)))
for col, faces in cells.items():
    mesh(faces, col)
box(-3.2, 2, -0.05, 0, -1.9, 1.9, FLOOR)

# the ceiling's two flush light panels over the passage
for z0, z1 in ((-0.6, -0.05), (0.5, 1.05)):
    GLOW.append((box(-0.3, 0.3, 2.092, 2.1, z0, z1, 'fff0d8'), 'fff0d8', 1.5))

# the door: its seam round the lining panel, the window's reveal, the operating lever, an assist handle on the
# frame, the slide pack at its foot
edge = [(z - 0.012, y) for z, y in PROF[:7]]
for x in DOOR:
    for (za, ya), (zb, yb) in zip(edge, edge[1:]):
        rod((x, ya, za), (x, yb, zb), 0.012, '8f8a7f')
rod((DOOR[0], 1.84, 1.63), (DOOR[1], 1.84, 1.63), 0.012, '8f8a7f')
for x0, x1, y0, y1 in ((WIN[0] - 0.04, WIN[1] + 0.04, WIN[2] - 0.04, WIN[2]), (WIN[0] - 0.04, WIN[1] + 0.04, WIN[3], WIN[3] + 0.04),
                       (WIN[0] - 0.04, WIN[0], WIN[2], WIN[3]), (WIN[1], WIN[1] + 0.04, WIN[2], WIN[3])):
    box(x0, x1, y0, y1, 1.72, 1.86, 'c9c1ae')
sky = box(-0.6, 0.6, 1.0, 2.2, 2.3, 2.35, 'fff0d6')                       # the daylight beyond the window
sky.visible_shadow = False
GLOW.append((sky, 'fff0d6', 2.5))
rod((0.24, 0.98, 1.8), (0.24, 1.3, 1.8), 0.025, '7d8185')                 # the lever, upright, with its arm
rod((0.24, 1.3, 1.8), (0.02, 1.3, 1.78), 0.022, '7d8185')
rod((-0.36, 1.05, 1.8), (-0.36, 1.5, 1.79), 0.016, '7d8185')              # the assist handle
box(-0.36, 0.32, 0.02, 0.36, 1.52, 1.76, 'cfc8b6')                        # the slide pack
box(-0.36, 0.32, 0.36, 0.39, 1.52, 1.66, 'b8b09c')

# forward of the passage the two lavatories' walls either side of the aisle's mouth (0.5 m wide), the last rows of
# seats beyond it; on the left wall the attendant's jump seat folded against it: its back cushion, the seat pan
# folded up, the harness
for z0, z1 in ((0.25, 1.8), (-1.8, -0.25)):
    box(XP - 1.0, XP, 0, 2.1, z0, z1, CREAM)
    box(XP, XP + 0.02, 0, 0.1, z0, z1, 'b9b2a2')                          # the kick strip
for x in (-1.75, -2.55):                                                  # the seat backs, 3 either side of the aisle
    for sd in (-1, 1):
        for i in range(3):
            za, zb = sorted((sd * (0.27 + 0.47 * i), sd * (0.27 + 0.47 * i + 0.45)))
            box(x, x + 0.1, 0.42, 1.12, za, zb, '384058')
            box(x + 0.1, x + 0.104, 0.86, 1.1, za + 0.04, zb - 0.04, 'eeeae0')
            box(x - 0.45, x, 0.38, 0.5, za, zb, '384058')
box(XP, XP + 0.05, 0.95, 1.5, 1.0, 1.44, '3d4150')
box(XP, XP + 0.1, 0.45, 0.93, 1.02, 1.42, '4a4f5f')
for z in (1.14, 1.3):
    box(XP + 0.1, XP + 0.11, 0.55, 1.46, z - 0.02, z + 0.02, '1f2226')
box(XP, XP + 0.04, 1.58, 1.76, 1.24, 1.36, '8a8d90')                      # the interphone
box(XP + 0.04, XP + 0.07, 1.6, 1.74, 1.27, 1.33, '2e3033')
# the cabin-divider curtain across the aisle's mouth on its ceiling track, drawn two-thirds across from the far side
box(XP - 0.07, XP - 0.03, 2.06, 2.1, -0.3, 0.3, '9a9d9f')
for i in range(6):
    cyl(XP - 0.05 + 0.02 * (i % 2), 0.22 - 0.035 * i, 0.028, 0.03, 2.06, '34405e' if i % 2 else '2b3550', seg=10)
# on the partition between the aisle and the jump seat: two placards, the fire extinguisher in its bracket
box(XP, XP + 0.006, 1.46, 1.7, 0.42, 0.6, 'f2efe6')
box(XP + 0.006, XP + 0.008, 1.52, 1.62, 0.46, 0.56, '3f8f5a')
box(XP, XP + 0.006, 1.1, 1.22, 0.74, 0.88, 'f2efe6')
box(XP + 0.006, XP + 0.008, 1.14, 1.18, 0.77, 0.85, 'b8322b')
rod((XP + 0.07, 0.3, 0.62), (XP + 0.07, 0.72, 0.62), 0.055, 'b8322b')    # the extinguisher, its head and the bracket
cyl(XP + 0.07, 0.62, 0.03, 0.72, 0.8, '2e3033')
for y in (0.4, 0.62):
    box(XP, XP + 0.13, y, y + 0.03, 0.55, 0.69, '4a4e52')

# ---------------------------------------------------------------------------------------------------------------------
# the galley: one wall of identical units on two grids, trolley bays below (0.31 pitch), containers above (0.42 pitch)
END = 1.3                                     # its end, short of the side wall
BACK = XG + 0.9
box(XG, BACK, 0, 2.1, END, END + 0.04, ALU)                               # the end panel
box(XG + 0.02, BACK, 0, 0.05, -1.9, END, '55595e')                        # the toe kick
box(XG - 0.03, BACK, WT - 0.035, WT, -1.9, END, STEEL)                    # the worktop and its lip
box(XG + 0.45, BACK, WT, 1.42, -1.9, END, 'aab0b4')                       # the recess's back wall
box(XG, BACK, 1.4, 1.42, -1.9, END, SEAM)                                 # the upper row's soffit
box(XG + 0.1, BACK, 2.0, 2.2, -1.9, END, CREAM)                           # the fascia up to the ceiling
GLOW.append((box(XG + 0.05, XG + 0.12, 1.395, 1.4, -1.9, END - 0.05, 'fff4e0'), 'fff4e0', 3.0))   # the work light

B0 = END - 0.06
box(XG, BACK, 0.05, WT - 0.035, B0, END, ALU)                            # the post at the galley's end
for i in range(10):                                                       # the trolley bays, each with its trolley
    z1 = B0 - 0.31 * i
    z0 = z1 - 0.31
    box(XG, XG + 0.02, 0.05, WT - 0.035, z0, z0 + 0.012, SEAM)            # the divider
    box(XG + 0.01, XG + 0.82, 0.07, 0.98, z0 + 0.012, z1, TROLLEY)        # the trolley's end
    box(XG - 0.004, XG + 0.01, 0.1, 0.94, z0 + 0.04, z1 - 0.03, 'b6bbbf')  # its door panel
    box(XG - 0.01, XG, 0.84, 0.88, z0 + 0.08, z1 - 0.07, '4a4e52')        # its handle recess
    box(XG - 0.015, XG, 0.975, 1.005, (z0 + z1) / 2 - 0.015, (z0 + z1) / 2 + 0.015, RED)   # the bay's latch

for j in range(6):                                                        # the containers and the oven
    z1 = B0 - 0.42 * j
    z0 = z1 - 0.42
    box(XG + 0.02, XG + 0.45, 1.42, 2.0, z0, z0 + 0.012, SEAM)
    rows = ((1.42, 2.0),) if j == 2 else ((1.42, 1.71), (1.71, 2.0))
    for y0, y1 in rows:
        box(XG + 0.02, XG + 0.45, y0, y0 + 0.01, z0, z1, SEAM)
        box(XG, XG + 0.02, y0 + 0.012, y1 - 0.004, z0 + 0.016, z1 - 0.004, ALU)
        if j == 2:                                                        # the oven: its dark window and handle
            box(XG - 0.005, XG, y0 + 0.08, y1 - 0.16, z0 + 0.05, z1 - 0.05, '32363a')
            box(XG - 0.03, XG, y1 - 0.11, y1 - 0.08, z0 + 0.05, z1 - 0.05, 'd4d7d9')
        else:
            box(XG - 0.01, XG, y0 + 0.12, y0 + 0.16, z0 + 0.13, z1 - 0.13, '5b6064')   # the pull
        for zl in (z0 + 0.06, z1 - 0.06):                                 # the pair of latches at its foot
            box(XG - 0.015, XG, y0 + 0.02, y0 + 0.05, zl - 0.012, zl + 0.012, RED)

# the coffee maker in the recess: its body against the back wall, the brew head over the jug on its warming plate
CZ = B0 - 0.42 * 3 - 0.21
box(XG + 0.28, XG + 0.45, WT, 1.4, CZ - 0.15, CZ + 0.15, 'c9cdd0')
box(XG + 0.1, XG + 0.28, 1.25, 1.4, CZ - 0.15, CZ + 0.15, 'c9cdd0')
box(XG + 0.095, XG + 0.1, 1.29, 1.36, CZ - 0.1, CZ + 0.1, '2e3033')
box(XG + 0.1, XG + 0.28, WT, WT + 0.015, CZ - 0.12, CZ + 0.12, '5b6064')
cyl(XG + 0.19, CZ, 0.065, WT + 0.015, WT + 0.09, '4a2c1c')              # the glass jug: coffee in its lower half,
cyl(XG + 0.19, CZ, 0.065, WT + 0.09, WT + 0.17, 'cdd8db', r2=0.05)        # clear glass above, the black lid and handle
cyl(XG + 0.19, CZ, 0.045, WT + 0.17, WT + 0.19, '1f2124')
box(XG + 0.17, XG + 0.21, WT + 0.05, WT + 0.16, CZ - 0.1, CZ - 0.07, '1f2124')

# lived in: a sleeve of cups and a water bottle on the worktop, catering seals tucked on two containers
cyl(XG + 0.25, CZ - 0.42, 0.04, WT, WT + 0.22, 'f2eee4')
cyl(XG + 0.3, CZ + 0.62, 0.035, WT, WT + 0.24, 'b8d4e0')
for j, row in ((1, 1), (4, 0)):
    z0 = B0 - 0.42 * j - 0.35
    y0 = 1.42 + 0.29 * row
    box(XG - 0.006, XG - 0.002, y0 + 0.08, y0 + 0.24, z0, z0 + 0.12, 'f4f0e2')

# ---------------------------------------------------------------------------------------------------------------------
THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('chin-on-hand', 'camera'), beat
# she stands in the passage by the galley, a step short of the door; the visitor at the aisle's end
# she faces the galley on the diagonal, three-quarters to the visitor, her left side towards it; her joints in the world
FACE = Vector((0.58, 0, -0.82)).normalized()
LEFT = Vector((-FACE.z, 0, FACE.x))
UP = Vector((0, 1, 0))
FOOT = Vector((0.117, 0, 0.8))
PELVIS = FOOT + UP * 0.92
NECK = PELVIS + UP * 0.39 + LEFT * 0.12 + FACE * 0.12                   # leaning in and over to her left
SHOULDER = NECK + LEFT * 0.14 - UP * 0.05
ELBOW = SHOULDER + FACE * 0.2 + LEFT * 0.02
ELBOW.y = WT + 0.045                                                      # on the worktop
HAND = ELBOW + UP * 0.23 - LEFT * 0.1 - FACE * 0.03                      # the forearm up, the hand under her chin
HEAD = HAND + UP * 0.115 - LEFT * 0.02 - FACE * 0.03
AIM = (HEAD + ELBOW + (NECK + PELVIS) / 2) / 3   # her middle: head, chest and the elbow on the worktop
AIM.y = (HEAD.y + ELBOW.y) / 2
D, YAW, EYE = 1.45, 25, 1.35
F = 640
CAM = Cam(pos=(AIM.x - D * math.sin(math.radians(YAW)), EYE, AIM.z - D * math.cos(math.radians(YAW))), yaw=YAW,
          f=F, cy=round(390 - F * (EYE - AIM.y) / D))   # 390: between the phones' band middles


def ell(a, b, w, t, side):
    """A wooden ellipsoid from world point a to b (a torso's pelvis to its chest), `w` wide along `side`, `t` thick."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    s = (Vector(side) - u * Vector(side).dot(u)).normalized()
    n = u.cross(s)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1)
    m = Matrix((s * w, n * t, u * (b - a).length / 2)).transposed()
    c = (a + b) / 2
    for v in bm.verts:
        p = m @ v.co + c
        v.co = (p.x, p.z, p.y)
    return k.obj(bm, k.WOOD)


def attendant(cam):
    """The kit's wooden mannequin as a woman of slight build, turned three-quarters to `cam` and leaning sideways
    onto the worktop on her left elbow, her chin on that hand, her right arm hanging loose, her right knee bent in,
    looking straight at `cam`; her hair in a bun."""
    W = k.WOOD
    f, left, up = FACE, LEFT, UP

    def limb(a, b, r):
        rod(tuple(a), tuple(b), r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    # legs: her weight on the left, the right knee bent in, its foot on its toes
    for sd, foot, bend in ((1, FOOT + left * 0.07, 0.0), (-1, FOOT - left * 0.05 + f * 0.08, 0.07)):
        hip = PELVIS + left * sd * 0.085 - up * 0.04
        knee = (hip + foot) / 2 + up * 0.04 + f * bend + left * bend * 0.6
        limb(hip, knee, 0.056)
        limb(knee, foot + up * (0.08 + bend), 0.043)
        blob(*(foot + up * (0.04 + bend * 0.5) + f * 0.06), 0.04, 0.04 + bend * 0.3, 0.07, W)
    ell(PELVIS - up * 0.08, PELVIS + (NECK - PELVIS) * 0.32, 0.13, 0.09, left)   # hips and waist, then the chest
    ell(PELVIS + (NECK - PELVIS) * 0.36, NECK + (NECK - PELVIS) * 0.02, 0.14, 0.09, left)
    limb(NECK, HEAD - up * 0.08, 0.03)
    limb(SHOULDER, ELBOW, 0.038)                                          # her left arm, up to her chin
    limb(ELBOW, HAND, 0.032)
    blob(*HAND, 0.045, 0.035, 0.045, W)
    sh = NECK - left * 0.14 - up * 0.03                                   # her right arm, hanging by her side
    elbow = sh - up * 0.27 - left * 0.02 + f * 0.02
    hand = elbow - up * 0.24 + f * 0.05
    limb(sh, elbow, 0.038)
    limb(elbow, hand, 0.032)
    blob(*(hand - up * 0.04), 0.035, 0.05, 0.04, W)
    # the head, looking straight at the visitor, her hair and the bun
    lk = (Vector(cam) - HEAD).normalized()
    hx, hy, hz = HEAD
    blob(hx, hy, hz, 0.072, 0.1, 0.08, W)
    blob(hx + lk.x * 0.08, hy - 0.015 + lk.y * 0.08, hz + lk.z * 0.08, 0.019, 0.027, 0.019, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = lk.x * c - lk.z * s, lk.x * s + lk.z * c
        blob(hx + ex * 0.072, hy + 0.015, hz + ez * 0.072, 0.012, 0.012, 0.012, '2a1f16')
    blob(hx - lk.x * 0.03, hy + 0.035, hz - lk.z * 0.03, 0.077, 0.082, 0.082, '1e1712')
    blob(hx - lk.x * 0.1, hy + 0.02, hz - lk.z * 0.1, 0.045, 0.045, 0.045, '1e1712')


if not EMPTY:
    attendant(CAM.pos)

for z in (-0.3, 0.8):                                                     # the ceiling panels' warm light
    light('AREA', (0, 2.08, z), 14 if z > 0 else 9, 'ffe2bc', aim=(0, 0, z), size=0.7)
light('AREA', (XG - 0.05, 1.38, 0.0), 4, 'fff0d8', aim=(XG + 0.3, WT, 0.0), size=1.6, shadow=False)   # the work light
light('POINT', (0.0, 1.5, 1.5), 3, 'ffe8c8', size=0.2, shadow=False)      # the door window's glow


def glow(scene, *_):
    """Just before the shaded pass: panels, work light and window lit from within, the sun warm and low."""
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
    sun.energy, sun.color = 9, k.rgb('ffc27a')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.35, 0.4, 1.0))
