"""Harbor, customs: the customs officer inside an opened 40 ft shipping container, checking its cartons by flashlight.

The container stands on the ground in the customs inspection yard, its doors swung wide. It is a consolidated load:
cardboard cartons floor-loaded tight from the doors back to the middle, stacked floor to a hand's width under the
roof along both walls, and past them, at the nose, pallet loads of cartons stacked two high. The inspection crew has
dug a narrow aisle by hand down the middle to the pallets, stepping each wall's face down towards the doors (the
right wall to a two-carton step), and left a few pulled cartons standing in the aisle. The officer, a heavy-set man
in his fifties with a moustache and short greying hair, in a plain uniform shirt with epaulettes, stands in that
aisle beside the step. He has cut one carton open on top of it: his left hand lifts its far flap, his right aims a
flashlight into it over the near edge, and his eyes are on what is inside, not on the visitor. A box cutter, a roll of
tape and a clipboard lie beside it on the step.

The camera is the visitor standing in the doorway on the container floor, eye 1.6 m up, looking straight in (frontal:
yaw 0, the walls, roof ribs and floor boards run to a vanishing point at the far end). He stands 3.5 m in, turned
three-quarters towards the doors, so his face shows as he looks down into the carton. The middle of him and the
carton sits on the jig's middle line (horizon moved with frame.Cam's cy); the subtitle cuts him about the knee.

Light: inside it is dark. His flashlight is the key: a hard beam into the open carton, which glows, its spill thrown
back off the cardboard onto his face. Daylight comes in through the doorway behind the camera and dies within the
first metres; the stacks, the roof and the far end fall into real shadow.

Run for the east-asia theme by layout.py: its own set. EMPTY=1 in the environment renders the container without him.
"""
import json
import math
import os
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

k.start(11)
HW, TOP, LEN = 1.175, 2.39, 12.03              # a 40 ft box inside: half width, height, length; the doors at z 0
WALL, RAIL, FLOOR = '8e9492', '6e7472', '9a7650'
KRAFT = ['b08a5a', 'a8804f', 'bf9a68', 'a37a48', 'b8925f']
TAPE = 'c9ab78'
GLOW = []                                     # (object, colour, strength): lit from within at render time
SPOT, BOUNCE, DAY, SUN = 90, 14, 30, 4.0     # watts: the flashlight is the key; the doorway's daylight fades by mid-box


def light(kind, at, energy, col='ffffff', aim=None, size=0.1, spot=None, shadow=False, only=None):
    """A light at world point `at`; spots and areas aim at a point. `only`: a collection, the one thing it lights."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
    if spot:
        data.spot_size, data.spot_blend = math.radians(spot), 0.25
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


def corrugated(a0, a1, pitch, depth, strip):
    """A trapezoid-corrugated steel sheet from a0 to a1 along its run: `strip(t0, t1, d)` gives one flat face across
    the run between positions t0 and t1, set back by d."""
    faces, t, q = [], a0, pitch / 6
    while t < a1 - 1e-6:
        prof = [(t, 0), (t + q, 0), (t + 1.5 * q, depth), (t + 4.5 * q, depth), (t + 5 * q, 0), (t + 6 * q, 0)]
        faces += [strip(p[0], n[0], p[1], n[1]) for p, n in zip(prof, prof[1:]) if p[0] < a1]
        t += pitch
    return faces


# ---------------------------------------------------------------------------------------------------------------------
# the box: corrugated side walls, a corrugated far end, a roof with its shallow ribs across, top and bottom side rails
# with lashing rings, a vent plate high on each wall near the ends, the hardwood plank floor
for sd in (-1, 1):
    mesh(corrugated(0, LEN, 0.278, 0.036, lambda t0, t1, d0, d1: (
        (sd * (HW + d0), 0, t0), (sd * (HW + d1), 0, t1), (sd * (HW + d1), TOP, t1), (sd * (HW + d0), TOP, t0))), WALL)
    box(sd * HW - 0.08, sd * HW + 0.08, 0, 0.1, 0, LEN, RAIL)             # the bottom side rail
    box(sd * HW - 0.06, sd * HW + 0.06, TOP - 0.1, TOP, 0, LEN, RAIL)     # the top side rail
    for z in (0.6, 2.9, 5.2, 7.5, 9.8):                                   # lashing rings
        box(sd * (HW - 0.09), sd * (HW - 0.07), 0.14, 0.2, z - 0.06, z + 0.06, '5a5f5e')
        box(sd * (HW - 0.09), sd * (HW - 0.07), TOP - 0.2, TOP - 0.14, z - 0.06, z + 0.06, '5a5f5e')
    for z in (0.5, LEN - 0.7):                                            # vent plates
        box(sd * (HW - 0.012), sd * (HW - 0.002), TOP - 0.34, TOP - 0.22, z, z + 0.2, '7a807e')
mesh(corrugated(-HW, HW, 0.3, 0.04, lambda t0, t1, d0, d1: (
    (t0, 0, LEN + d0), (t1, 0, LEN + d1), (t1, TOP, LEN + d1), (t0, TOP, LEN + d0))), WALL)
mesh(corrugated(0, LEN, 0.3, 0.02, lambda t0, t1, d0, d1: (
    (-HW, TOP + d0, t0), (HW, TOP + d0, t0), (HW, TOP + d1, t1), (-HW, TOP + d1, t1))), '858b89')
for sd in (-1, 1):                                                        # the far corner posts
    box(sd * HW - 0.1, sd * HW + 0.02 * sd, 0, TOP, LEN - 0.12, LEN, RAIL)
box(-HW - 0.1, HW + 0.1, TOP - 0.12, TOP + 0.04, LEN - 0.12, LEN, RAIL)   # the far end's header
rf = random.Random(4)
x = -HW
while x < HW - 1e-6:                                                      # floor planks, each in staggered lengths
    w = min(0.28, HW - x)
    z = -rf.uniform(0, 2.5)
    while z < LEN:
        z1 = min(LEN, z + rf.uniform(2.5, 4.5))
        box(x + 0.004, x + w - 0.004, -0.02, 0, max(0, z), z1, rf.choice(['9a7650', '8f6c48', 'a37e57', '8a6844']))
        z = z1 + 0.01
    x += w


# ---------------------------------------------------------------------------------------------------------------------
# the load: kraft cartons, taped, floor-loaded tight up to the nose's pallets. The hand-dug aisle runs down the middle,
# AL to AR; along the right wall a two-carton step from 2.6 m, full height from 3.6 m; along the left wall the face
# steps down towards the doors, full height from 3 m
rc = random.Random(8)
AL, AR, NOSE = -0.56, 0.02, 8.1               # the aisle's sides, and where the pallet loads begin


def stack(x0, x1, z0, z1, rows, y=0):
    """Cartons packed from x0 to x1 and z0 to z1, `rows` layers high from y, sizes and shades varied a little."""
    for _ in range(rows):
        h = rc.uniform(0.4, 0.46)
        z = z0
        while z < z1 - 0.1:
            d = min(rc.uniform(0.45, 0.6), z1 - z)
            x = x0
            while x < x1 - 0.1:
                w = min(rc.uniform(0.5, 0.62), x1 - x)
                g = 0.006
                box(x + g, x + w - g, y, y + h - g, z + g, z + d - g, rc.choice(KRAFT))
                box(x + w / 2 - 0.03, x + w / 2 + 0.03, y + h - g, y + h - g + 0.002, z + g, z + d - g, TAPE)
                x += w
            z += d
        y += h
    return y


STEP = stack(AR, HW - 0.01, 2.6, 3.6, 2)                                # the step's top, where he works
stack(AR, HW - 0.01, 3.6, NOSE, 5)
stack(-HW + 0.01, AL, 2.0, 2.5, 2)                                        # the left face, stepped down
stack(-HW + 0.01, AL, 2.5, 3.0, 4)
stack(-HW + 0.01, AL, 3.0, NOSE, 5)
stack(AL + 0.03, AL + 0.52, 5.3, 5.8, 2)                                  # pulled down into the aisle
stack(AL + 0.02, AL + 0.5, 6.6, 7.1, 1)
# at the nose, pallet loads two high: T11 pallets (1.1 m square, the East Asian standard) under cartons, two across
for z0 in (NOSE, NOSE + 1.12, NOSE + 2.24):
    for x0 in (-HW + 0.02, 0.04):
        y = 0
        for _ in range(2):
            for bx in (0, 0.5, 1.0):                                     # the pallet: three blocks, a deck on top
                box(x0 + bx, x0 + bx + 0.1, y, y + 0.1, z0, z0 + 1.1, '8a7050')
            box(x0, x0 + 1.1, y + 0.1, y + 0.14, z0, z0 + 1.1, '9c8058')
            y = stack(x0, x0 + 1.1, z0, z0 + 1.1, 2, y + 0.14) + 0.01

# the carton he has cut open, on top of the step: its tape slit, the far flap lifted nearly upright, the others
# folded out, and inside, small white boxes packed to the brim in rows
CX0, CX1, CZ0, CZ1, CH = 0.12, 0.58, 2.92, 3.34, 0.36
cb = STEP
box(CX0, CX1, cb, cb + 0.01, CZ0, CZ1, '8a6a42')
for x0, x1, z0, z1 in ((CX0, CX0 + 0.008, CZ0, CZ1), (CX1 - 0.008, CX1, CZ0, CZ1),
                       (CX0, CX1, CZ0, CZ0 + 0.008), (CX0, CX1, CZ1 - 0.008, CZ1)):
    box(x0, x1, cb, cb + CH, z0, z1, 'b89262')
INNER = []
for i in range(3):
    for j in range(2):
        x, z = CX0 + 0.015 + i * 0.145, CZ0 + 0.02 + j * 0.19
        INNER.append(box(x, x + 0.138, cb + 0.01, cb + CH - 0.012, z, z + 0.18, rc.choice(['e8e4dc', 'dcd8ce'])))
R, FL = cb + CH, 0.21                                                     # the rim, and each flap's width
mesh([((CX1, R, CZ0), (CX1 + 0.07, R - 0.2, CZ0), (CX1 + 0.07, R - 0.2, CZ1), (CX1, R, CZ1))], 'b89262')      # hanging
mesh([((CX0, R, CZ0), (CX1, R, CZ0), (CX1, R + 0.02, CZ0 - FL), (CX0, R + 0.02, CZ0 - FL))], 'b89262')      # folded out
mesh([((CX0, R, CZ0), (CX0 - 0.1, R - 0.18, CZ0), (CX0 - 0.1, R - 0.18, CZ1), (CX0, R, CZ1))], 'b89262')
FT = (R + FL * math.cos(math.radians(12)), CZ1 + FL * math.sin(math.radians(12)))    # the far flap, lifted nearly upright
mesh([((CX0, R, CZ1), (CX1, R, CZ1), (CX1, FT[0], FT[1]), (CX0, FT[0], FT[1]))], 'b89262')
# beside it: the box cutter, a roll of tape, a clipboard on the next carton towards the doors
box(0.7, 0.83, cb, cb + 0.018, 3.12, 3.15, 'e0b21c', turn=20)
rod((0.66, cb + 0.009, 3.14), (0.7, cb + 0.009, 3.13), 0.004, 'c8ccd0')
cyl(0.85, 3.42, 0.06, cb, cb + 0.05, 'c89a52')
cyl(0.85, 3.42, 0.035, cb + 0.001, cb + 0.051, '4a3a28')
box(0.3, 0.53, cb, cb + 0.012, 2.64, 2.95, '5a4e40', turn=-12)
box(0.33, 0.5, cb + 0.012, cb + 0.014, 2.68, 2.9, 'eeeae0', turn=-12)


# ---------------------------------------------------------------------------------------------------------------------
def officer(foot, facing, flap, torch, target, gaze):
    """The kit's wooden mannequin as the customs officer: standing at `foot` turned to face `facing` (world direction,
    level), a heavy-set man bent a little over the carton; his left hand at `flap`, his right holding the flashlight
    at `torch` aimed at `target`, his head turned to look at `gaze`; short hair, a moustache."""
    W = k.WOOD
    fx, fz = facing[0] / math.hypot(facing[0], facing[2]), facing[2] / math.hypot(facing[0], facing[2])
    lx, lz = -fz, fx

    def p(bx, by, bz):
        """A point in his own frame (x to his left, z ahead, y up from the floor), in the world."""
        return (foot[0] + bx * lx + bz * fx, by, foot[2] + bx * lz + bz * fz)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    for sd in (-1, 1):
        limb(p(sd * 0.1, 0.9, 0), p(sd * 0.11, 0.49, 0.02), 0.07)
        limb(p(sd * 0.11, 0.49, 0.02), p(sd * 0.12, 0.08, 0), 0.055)
        blob(*p(sd * 0.12, 0.045, 0.05), 0.05, 0.045, 0.11, W)
    blob(*p(0, 0.95, 0), 0.19, 0.1, 0.13, W)                               # pelvis, belly, broad chest, bent forward
    blob(*p(0, 1.07, 0.05), 0.2, 0.16, 0.16, W)
    blob(*p(0, 1.24, 0.07), 0.23, 0.2, 0.14, W)
    limb(p(0, 1.41, 0.1), p(0, 1.49, 0.13), 0.045)
    for sd, hand, bend in ((1, flap, (0.02, 0, 0.1)), (-1, torch, (-0.12, 0, 0))):   # the flap arm's elbow out in front
        sh = Vector(p(sd * 0.23, 1.38, 0.1))
        mid = (sh + Vector(hand)) / 2
        el = tuple(mid + (Vector(p(*bend)) - Vector(p(0, 0, 0))) + Vector((0, -0.08, 0)))
        limb(tuple(sh), el, 0.05)
        limb(el, hand, 0.042)
        blob(*hand, 0.045, 0.05, 0.045, W)
    aim = (Vector(target) - Vector(torch)).normalized()                  # the flashlight: a black tube, its lens ahead
    rod(tuple(Vector(torch) - aim * 0.08), tuple(Vector(torch) + aim * 0.09), 0.018, '1c1e20')
    rod(tuple(Vector(torch) + aim * 0.09), tuple(Vector(torch) + aim * 0.12), 0.024, '1c1e20')
    GLOW.append((rod(tuple(Vector(torch) + aim * 0.12), tuple(Vector(torch) + aim * 0.123), 0.02, 'f4f6ff'), 'f4f6ff', 30))
    hx, hy, hz = p(0, 1.6, 0.15)
    lk = (Vector(gaze) - Vector((hx, hy, hz))).normalized()
    blob(hx, hy, hz, 0.08, 0.105, 0.088, W)                                 # head, nose and eyes towards `look`
    blob(hx + lk.x * 0.09, hy + lk.y * 0.09 - 0.015, hz + lk.z * 0.09, 0.022, 0.03, 0.022, W)
    h = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s) / h, (lk.x * s + lk.z * c) / h
        blob(hx + ex * 0.075, hy + 0.012 + lk.y * 0.025, hz + ez * 0.075, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx + lk.x * 0.078, hy - 0.045 + lk.y * 0.06, hz + lk.z * 0.078, 0.034, 0.012, 0.034, '2a2622')   # moustache
    blob(hx - lk.x * 0.035, hy + 0.045 - lk.y * 0.02, hz - lk.z * 0.035, 0.083, 0.072, 0.086, '5a5550')   # short greying hair
    return hx, hy, hz


# he stands in the aisle beside the step, turned to the carton and three-quarters towards the doors
FOOT = (-0.2, 0, 3.5)
INSIDE = (CX0 + 0.28, cb + CH + 0.03, CZ1 - 0.04)            # where the beam falls, on the white boxes
GAZE = ((CX0 + CX1) / 2, cb + CH, (CZ0 + CZ1) / 2)                    # he looks into the carton's middle
FACE = Vector((CX0 + 0.25 - FOOT[0], 0, CZ0 - FOOT[2])).normalized()     # squared up to its near corner
MID = Vector((0.12, 1.28, 3.35))                                         # between his face and the carton: the jig's centre
CAM = Cam(pos=(MID.x, 1.6, 0.0), yaw=0, f=1150, cy=round(397 - 1150 * (1.6 - MID.y) / MID.z))
if not os.environ.get('EMPTY'):
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][os.environ['THEME']]
    assert (beat['pose'], beat['look']) == ('flashlight-flap', 'aside'), beat
    torch = (0.1, 1.29, 2.97)
    flap = (CX0 + 0.14, FT[0] - 0.01, FT[1] - 0.06)   # gripping its top edge from the front
    before = set(k.scene.objects)
    hx, hy, hz = officer(FOOT, (FACE.x, 0, FACE.z), flap, torch, INSIDE, GAZE)
    him = bpy.data.collections.new('him')
    for o in set(k.scene.objects) - before:
        him.objects.link(o)
        o.data.shade_smooth()                                             # a round head, not facets that read as pixels
    lens = Vector(torch) + (Vector(INSIDE) - Vector(torch)).normalized() * 0.14
    light('SPOT', tuple(lens), SPOT, 'f4f6ff', aim=INSIDE, size=0.01, spot=20, shadow=True)     # the hard beam
    light('AREA', ((CX0 + CX1) / 2, (R + FT[0]) / 2, FT[1] - 0.05), BOUNCE, 'f0dcc0', aim=(hx, hy, hz),
          size=0.3, only=him)                                             # the beam's spill off the lifted flap, onto his face
    GLOW.extend((o, 'fff4e0', 0.35) for o in INNER)                                             # the lit boxes inside glow


def glow(scene, *_):
    """Just before the shaded pass: the lens lit from within, a black world outside the doors' light, the sun
    only reaching the first metres of floor."""
    if bpy.context.view_layer.material_override:
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.01, 0.011, 0.012, 1)
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = SUN, k.rgb('fff2dc')[:3]


light('AREA', (0, 1.3, -0.4), DAY, 'dfe8f5', aim=(0, 1.0, 6), size=2.3)         # daylight through the open doors
bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=(-0.3, 1.0, -0.55))
