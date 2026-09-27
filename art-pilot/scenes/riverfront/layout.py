"""Riverfront: the sailor's parrot on the ship's rail, a stolen cracker in its beak.

The visitor comes up on the deck of an old sailing ship and finds the sailor's parrot, a blue-and-yellow macaw about
85 cm from beak to tail tip, perched on the weathered wooden cap rail. Crosswise in its beak, by the middle of its top
edge, it holds a comically big square saltine, docking holes in rows, with a treasure map inked on it: a coastline
outline, a dotted path, a red X. Its head is three-quarter towards the visitor and turned a little to the picture's
left; its pupils slide hard to the side: shifty, not meeting the visitor's eye.

Behind it only open sea out to a flat horizon, and clear sky: no land, no boats, no buildings, so nothing ties it to
one city.

The camera is the visitor standing at the rail, 0.95 m from the bird, level with its chest, looking straight out to
sea (frontal: the rail runs straight across the picture). The horizon crosses its chest, so its head is seen against
plain sky. The rail cuts the picture low, and the long tail hangs down behind it past the foot of the frame; the
middle of the bird from crown to feet sits on the jig's middle line (horizon moved with frame.Cam's cy).

Warm afternoon sun from the upper left, over the visitor's shoulder, lights the bird's front; the rail throws its
shadow down the stanchions. A soft fill keeps the bird a little brighter than the rail.

Rendered per theme by ../../kit/storyboard.py: the witness is a parrot, built here from blobs, not the mannequin.
The other themes are their own sets: mediterranean the stevedore on a river barge (barge.py), south-asia the tug
captain in his wheelhouse (wheelhouse.py).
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
from blender_kit import blob, box, rod  # noqa: E402
from frame import Cam  # noqa: E402

if os.environ['THEME'] == 'mediterranean':    # the stevedore on a moored river barge: its own set
    runpy.run_path(str(Path(__file__).with_name('barge.py')))
    sys.exit()
if os.environ['THEME'] == 'south-asia':       # the tug captain in his wheelhouse: its own set
    runpy.run_path(str(Path(__file__).with_name('wheelhouse.py')))
    sys.exit()

RAIL, D, EYE = 1.0, 0.95, 0.33                  # the rail's top above the deck; the bird's distance; its eye over its feet
CHEST = 0.2                                   # the camera's height over its feet
CAM = Cam(pos=(0, RAIL + CHEST, 0), yaw=0, f=1300, cy=385)   # the visitor, level with the bird's chest
k.start(13)

SEA = -2.0                                    # the water, below the deck
WOOD = '8a7a62'                               # the rail, grey with sun and salt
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


def placed(m, before):
    """Move everything made since `before` by the matrix `m` (Blender space)."""
    for o in set(k.scene.objects) - before:
        o.data.transform(m)


# ---------------------------------------------------------------------------------------------------------------------
# the sea: a flat blue-green sheet under short ripples, a few catching the sun, out to a drawn horizon under clear sky
zs = [2 + i * 1.5 for i in range(30)] + [47 + i * 8 for i in range(70)]    # tiled: one huge face confuses the line art
xs = list(range(-300, 301, 6))
mesh([((x0, SEA, z0), (x1, SEA, z0), (x1, SEA, z1), (x0, SEA, z1)) for x0, x1 in zip(xs, xs[1:]) for z0, z1 in zip(zs, zs[1:])],
     '3a7686')
rr = random.Random(21)
ripples = {'33697a': [], '4a8595': [], '5f9ca8': [], 'cfdcca': []}
for _ in range(1500):
    z = 4 + 120 * rr.random() ** 1.6
    x = rr.uniform(-0.5, 0.5) * z
    w, d = rr.uniform(0.25, 1.1) * (0.5 + z / 12), rr.uniform(0.03, 0.08) * (0.6 + z / 10)
    col = rr.choices(list(ripples), (4, 4, 2, 0.6 if x < 0 else 0.15))[0]
    ripples[col].append(((x - w, SEA + 0.003, z - d), (x + w, SEA + 0.003, z - d), (x + w, SEA + 0.003, z + d),
                         (x - w, SEA + 0.003, z + d)))
RIPPLES = [mesh(faces, col) for col, faces in ripples.items()]    # left out of the line art, where they only scribble
GLOW.append((box(-900, 900, -20, 500, 620, 625, 'bcdcf0'), 'bcdcf0', 1.0))   # the sky, past the water's edge

# the ship's rail: a weathered cap rail across the picture on two turned stanchions, clear of the phone strips
box(-3, 3, RAIL - 0.07, RAIL, D - 0.065, D + 0.065, WOOD)
box(-3, 3, RAIL - 0.085, RAIL - 0.07, D - 0.05, D + 0.05, '6f624e')
for x in (-0.46, 0.46):
    rod((x, 0, D), (x, RAIL - 0.085, D), 0.045, WOOD)
    rod((x, RAIL - 0.2, D), (x, RAIL - 0.12, D), 0.055, WOOD)                          # the turned collar under the rail


# ---------------------------------------------------------------------------------------------------------------------
def macaw(x, y, z, turn, glance):
    """A blue-and-yellow macaw with its feet on (x, y, z), facing the viewer: golden breast between blue wings, a long
    blue tail hanging behind the rail, green forehead, white bare face, a black throat band and a heavy hooked black
    beak holding a square saltine with a treasure map on it. The head is turned `turn` degrees (positive: towards the
    picture's left) and the pupils slide `glance` (0 to 1) out to the side of each eye."""
    before = set(k.scene.objects)
    BLUE, FLIGHT, GOLD, GREEN, WHITE, BLACK = '1f6fc4', '1a4f9a', 'f5b90f', '5fb04a', 'f2f0ea', '161616'
    blob(0, 0.15, 0.01, 0.075, 0.13, 0.07, GOLD)                                    # breast and belly
    blob(0, 0.05, 0.0, 0.06, 0.05, 0.055, 'd9a410')                                  # thighs
    for sd in (-1, 1):
        blob(sd * 0.065, 0.16, 0.03, 0.035, 0.125, 0.065, BLUE)                      # folded wings
        blob(sd * 0.045, 0.02, 0.06, 0.028, 0.08, 0.035, FLIGHT)                     # their flight feathers
        fx = sd * 0.03                                                               # feet: two toes over the rail's
        rod((fx, 0.03, 0.0), (fx, 0.008, -0.004), 0.011, '4a4a4a')                   # near edge, two round its back
        for a, dx in ((-1, -0.01), (-1, 0.01), (1, -0.008), (1, 0.008)):
            pts = [(fx + dx, 0.005, a * 0.005), (fx + dx * 1.4, 0.0, a * 0.03), (fx + dx * 1.5, -0.02, a * 0.035)]
            for p, q in zip(pts, pts[1:]):
                rod(p, q, 0.007, '3a3a3a')
    tail = [(0, 0.03, 0.06), (0, -0.15, 0.1), (0, -0.33, 0.13), (0, -0.48, 0.15)]    # the long tail, hanging behind
    for (p, q), r in zip(zip(tail, tail[1:]), (0.035, 0.027, 0.018)):
        rod(p, q, r, BLUE, r2=r * 0.75)
    blob(0, 0.28, 0.0, 0.05, 0.05, 0.05, BLUE)                                       # neck and nape
    H = set(k.scene.objects)
    hy = EYE - 0.005
    blob(0, hy, 0.0, 0.055, 0.058, 0.062, BLUE)                                      # head, beak towards -z
    blob(0, hy + 0.025, -0.035, 0.04, 0.03, 0.03, GREEN)                             # green forehead
    blob(0, hy - 0.05, -0.035, 0.042, 0.013, 0.022, BLACK)                           # black throat band
    for sd in (-1, 1):
        blob(sd * 0.036, hy - 0.014, -0.036, 0.014, 0.02, 0.017, WHITE)              # bare white face
        ex, ey, ez = sd * 0.046, hy + 0.012, -0.022
        blob(ex, ey, ez, 0.009, 0.012, 0.011, 'e8d670')                              # pale iris
        blob(ex + sd * 0.007, ey, ez + 0.006 * glance, 0.0045, 0.006, 0.0045, '0e0e0e')   # pupil, slid aside
    hook = [(0, hy - 0.005, -0.05), (0, hy - 0.012, -0.075), (0, hy - 0.03, -0.092), (0, hy - 0.052, -0.09),
            (0, hy - 0.068, -0.078)]                                                 # the upper mandible, hooked down
    for (p, q), r in zip(zip(hook, hook[1:]), (0.022, 0.018, 0.013, 0.008)):
        rod(p, q, r, BLACK, r2=r * 0.75)
        blob(*q, r * 0.75, r * 0.75, r * 0.75, BLACK)
    blob(0, hy - 0.048, -0.058, 0.02, 0.016, 0.022, '222222')                         # lower mandible
    neck = Vector((0, -0.01, 0.28))                                                  # Blender space
    m = Matrix.Translation(neck) @ Matrix.Rotation(math.radians(-turn), 4, 'Z') @ Matrix.Translation(-neck)
    placed(m, H)
    placed(Matrix.Translation((x, z, y)), before)
    tip = Matrix.Translation((x, z, y)) @ m @ Vector((0, -0.09, hy - 0.066))      # between the mandibles
    return tip.x, tip.z, tip.y


def cracker(gx, gy, gz, S):
    """A square saltine held crosswise in the beak by the middle of its top edge at (gx, gy, gz), its face square to
    the viewer, 2S wide: comically big, docking holes in rows, and a treasure map inked over them: a coastline
    outline, a dotted path and a red X. Nothing written."""
    before = set(k.scene.objects)
    u, INK = S / 0.03, '3a2414'                                                      # drawn at S 0.03, scaled up
    box(-S, S, -2 * S, 0, -0.004, 0.004, 'e3c07e')
    for i in (-2, 0, 2):
        for j in (-2, 0, 2):
            blob(i * S / 3, j * S / 3 - S, -0.0045, 0.0018 * u, 0.0018 * u, 0.001, 'b88a48')   # docking holes
    coast = [(-0.02, 0.022), (-0.004, 0.025), (0.01, 0.017), (0.022, 0.02), (0.024, 0.004), (0.014, -0.006),
             (0.018, -0.02), (0.002, -0.024), (-0.012, -0.016), (-0.024, -0.02), (-0.02, 0.0), (-0.026, 0.012),
             (-0.02, 0.022)]
    for (a, b), (c, d) in zip(coast, coast[1:]):                                     # the island's outline
        rod((a * u, b * u - S, -0.0045), (c * u, d * u - S, -0.0045), 0.0012 * u, INK)
    for t in range(6):                                                               # the dotted path to the X
        blob((-0.014 + t * 0.0045) * u, (0.012 - t * 0.004) * u - S, -0.005, 0.0013 * u, 0.0013 * u, 0.001, INK)
    for sx in (-1, 1):
        rod((0.008 * u, (-0.012 - sx * 0.004) * u - S, -0.005), (0.016 * u, (-0.012 + sx * 0.004) * u - S, -0.005),
            0.0015 * u, 'a0201a')
    placed(Matrix.Translation((gx, gz, gy)), before)


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('perch', 'aside'), beat
TURN = 22                                     # the head three-quarter, turned towards the picture's left
tip = macaw(0, RAIL, D, TURN, glance=1.0)
cracker(*tip, S=0.055)                        # as wide as the bird's head, and more
light('AREA', (-0.5, 1.9, D - 1.3), 15, aim=(0, RAIL + 0.2, D), size=1.0)   # a soft fill from the visitor's side


def glow(scene, *_):
    """Just before each pass: the camera sees out to the sky, and the ripples show only in the shaded pass. Before
    the shaded pass: the sky lit from within, the sun warm."""
    scene.camera.data.clip_end = 800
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
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 4.5, k.rgb('ffd9a0')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.55, 0.6, -0.45))
