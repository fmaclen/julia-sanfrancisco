"""Sport club, latin-america: the club's tennis pro in the middle of a lesson on a red clay court.

Run by layout.py for this theme. A wiry woman in her forties stands on her half of the court, a wire ball basket on
its legs beside her and balls scattered over the clay. She has just fed a ball: racket resting on her right shoulder,
left hand on her hip, she faces across the net and watches her student on the far half, off-frame behind the
visitor. The court is one of a bank of courts: the neighbour's lines run on to the right, and the back fence behind
her baseline, hung with a dark green windscreen, closes the view with only sky above it. No trees, hills or buildings.

The camera is the visitor standing low just outside the near sideline by the net post, on her half, turned 35 degrees
to the right to look into it: the court lines and the fence run diagonally away to the right, and the net lies just
behind the camera, out of frame, so nothing crosses her. Her head is seen against the windscreen, and the middle of her
sits on the jig's middle line (horizon moved with frame.Cam's cy).

Strong low afternoon sun from the upper left and a little behind the fence: the windscreen lays a long shadow across
the back of the court, and she and the basket lay long shadows over the clay. A soft fill keeps her a little brighter
than the court.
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
from frame import PHONE, SE, Cam  # noqa: E402

CAM = Cam(pos=(0, 1.3, 0), yaw=35, f=1300, cy=280)   # low, beside the near sideline
k.start(17)

WX, WZ = CAM.ahead(5.0)                       # the pro
NZ = -0.5                                     # the net, just behind the camera: we stand on her half
SL = 0.6                                      # the near doubles sideline, just inside the camera
CW = 10.97                                    # doubles width
FZ = NZ + 11.885 + 6.4                        # the back fence, past the far baseline and its run-back
FH = 3.8                                      # the fence's height
CLAY, LINE, GREEN, POST = 'b85a36', 'efe9dc', '2f5a40', '2c4636'
BALL = 'd4e04a'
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


# ---------------------------------------------------------------------------------------------------------------------
# the clay, tiled (one huge face confuses the line art), and the lines of this court and its neighbour on the right
xs, zs = list(range(-40, 81, 4)), list(range(-16, int(FZ) + 6, 2))
mesh([((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)) for x0, x1 in zip(xs, xs[1:]) for z0, z1 in zip(zs, zs[1:])], CLAY)


def court(x0):
    """The white lines of a doubles court whose near sideline is at x0, the net at NZ."""
    def tape(xa, xb, za, zb):
        box(xa, xb, 0, 0.004, za, zb, LINE)
    b0, b1, w = NZ - 11.885, NZ + 11.885, 0.05
    for x in (x0, x0 + 1.37, x0 + CW - 1.37, x0 + CW):
        tape(x - w / 2, x + w / 2, b0, b1)                                  # doubles and singles sidelines
    for z in (b0, b1):
        tape(x0 - w / 2, x0 + CW + w / 2, z - 0.05, z + 0.05)               # baselines
        tape(x0 + CW / 2 - w / 2, x0 + CW / 2 + w / 2, z - 0.15 if z > NZ else z, z + 0.15 if z < NZ else z)   # centre marks
    for z in (NZ - 6.4, NZ + 6.4):
        tape(x0 + 1.37, x0 + CW - 1.37, z - w / 2, z + w / 2)               # service lines
    tape(x0 + CW / 2 - w / 2, x0 + CW / 2 + w / 2, NZ - 6.4, NZ + 6.4)      # centre service line


court(SL)
court(SL + CW + 7.3)

# ---------------------------------------------------------------------------------------------------------------------
# the back fence: green posts and a top rail, the windscreen hung on the court side of the chain-link up to the rail
FX0, FX1 = SL - 12, SL + 70
box(FX0, FX1, 0.06, FH - 0.08, FZ, FZ + 0.02, GREEN)
for i in range(int((FX1 - FX0) / 3) + 1):
    x = FX0 + i * 3
    cyl(x, FZ - 0.06, 0.04, 0, FH, POST, seg=10)
    box(x - 0.012, x + 0.012, 0.06, FH - 0.08, FZ - 0.006, FZ, '22452f')    # the windscreen's seam at each post
rod((FX0, FH, FZ - 0.06), (FX1, FH, FZ - 0.06), 0.03, POST)
SKY = box(-3000, 3000, -20, 900, 600, 605, 'bcdcf0')                      # the sky over it, casting no shadow
SKY.visible_shadow = False
GLOW.append((SKY, 'bcdcf0', 1.0))

# ---------------------------------------------------------------------------------------------------------------------
# the net: posts outside the doubles lines, the mesh sagging to the centre strap, a white headband along its top
PX0, PX1, XC = SL - 0.914, SL + CW + 0.914, SL + CW / 2


def top(x):
    """The height of the net's top at x: 1.07 m at the posts, pulled down to 0.914 m at the centre strap."""
    return 0.914 + 0.156 * abs(x - XC) / (XC - PX0)


for x in (PX0, PX1):
    cyl(x, NZ, 0.04, 0, 1.1, POST, seg=12)
    cyl(x, NZ, 0.05, 1.1, 1.13, POST, seg=12)
bm = bmesh.new()
cols, rows = int((PX1 - PX0) / 0.1), 9
grid = [[bm.verts.new((PX0 + (PX1 - PX0) * i / cols, NZ, 0.04 + (top(PX0 + (PX1 - PX0) * i / cols) - 0.09) * j / rows))
         for j in range(rows + 1)] for i in range(cols + 1)]
for i in range(cols):
    for j in range(rows):
        bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
NET = k.obj(bm, '20241f')
NET.modifiers.new('strands', 'WIREFRAME').thickness = 0.008
for a, b in ((PX0, XC), (XC, PX1)):
    rod((a, top(a) - 0.03, NZ), (b, top(b) - 0.03, NZ), 0.03, LINE, seg=8)   # the headband
    rod((a, 0.04, NZ), (b, 0.04, NZ), 0.01, '20241f', seg=6)                 # the bottom cord
box(XC - 0.025, XC + 0.025, 0, top(XC) - 0.03, NZ - 0.012, NZ + 0.012, LINE)  # the centre strap

# ---------------------------------------------------------------------------------------------------------------------
# the ball basket beside her: a wire cage on four splayed legs, full of balls
BX, BZ, BW, B0, B1 = WX + 0.55, WZ + 0.15, 0.32, 0.5, 0.86
WIRE = 'a4a9ad'
cs = [(BX + sx * BW / 2, BZ + sz * BW / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for (x, z), (sx, sz) in zip(cs, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    rod((x, B0, z), (x, B1, z), 0.006, WIRE, seg=6)
    rod((x, B0, z), (x + sx * 0.07, 0, z + sz * 0.07), 0.008, WIRE, seg=6)   # the legs
for y in (B0, B0 + 0.12, B0 + 0.24, B1):
    for (x0, z0), (x1, z1) in zip(cs, cs[1:] + cs[:1]):
        rod((x0, y, z0), (x1, y, z1), 0.005, WIRE, seg=6)
for i in range(1, 4):                                                       # the upright wires between the corners
    for a, b in ((cs[0], cs[1]), (cs[3], cs[2]), (cs[0], cs[3]), (cs[1], cs[2])):
        x, z = a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4
        rod((x, B0, z), (x, B1, z), 0.004, WIRE, seg=6)
br = random.Random(3)
r = 0.033
for iy in range(5):
    for ix in range(4):
        for iz in range(4):
            y = B0 + r + iy * 2 * r * 0.95
            blob(BX - BW / 2 + r * 1.2 + ix * (BW - 2.4 * r) / 3 + br.uniform(-0.006, 0.006), y,
                 BZ - BW / 2 + r * 1.2 + iz * (BW - 2.4 * r) / 3 + br.uniform(-0.006, 0.006), r, r, r, BALL)

# balls scattered over her half: loose round her and the basket, a few more out towards the baseline
rr = random.Random(8)
spots = ([(rr.uniform(WX - 1.0, WX + 1.8), rr.uniform(WZ - 1.2, WZ + 1.5)) for _ in range(9)]
         + [(rr.uniform(WX - 2.0, WX + 4.0), rr.uniform(WZ - 2.5, WZ + 3.5)) for _ in range(8)]
         + [(rr.uniform(SL + 2, SL + 10), rr.uniform(NZ + 8, NZ + 13)) for _ in range(5)])
for x, z in spots:
    px = CAM.p2(x, r, z)[0]
    if (any(abs(px - e) < 14 for e in PHONE + SE) or math.hypot(x - BX, z - BZ) < 0.3
            or math.hypot(x - WX, z - WZ) < 0.3 or x * 0.57 + z * 0.82 < 2.5):
        continue                                                            # clear of the strip edges, the basket, our feet
    blob(x, r, z, r, r, r, BALL)


# ---------------------------------------------------------------------------------------------------------------------
def placed(m, before):
    """Move everything made since `before` by the matrix `m` (Blender space)."""
    for o in set(k.scene.objects) - before:
        o.data.transform(m)


def pro(x, z, heading, look):
    """The kit's wooden mannequin as a wiry woman: body facing `heading` (world direction), racket resting on her
    right shoulder, left hand on her hip, head towards `look`, hair tied back."""
    W = k.WOOD
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(math.atan2(heading[0], -heading[2]), 4, 'Z')

    def body(x, y, z):
        """A point in her own frame (x to her left, z ahead, y up), in the world."""
        v = m @ Vector((x, -z, y))
        return (v.x, v.z, v.y)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    before = set(k.scene.objects)
    blob(0, 1.23, 0, 0.17, 0.17, 0.1, W)                                    # chest, waist, pelvis: slim
    blob(0, 1.07, 0, 0.13, 0.12, 0.09, W)
    blob(0, 0.95, 0, 0.15, 0.09, 0.1, W)
    for sd, foot in ((-1, (-0.1, 0.0)), (1, (0.17, 0.06))):                 # weight on the right leg, the left one out
        knee = (sd * 0.1 + (foot[0] - sd * 0.1) * 0.5, 0.49, foot[1] * 0.5)
        limb((sd * 0.09, 0.9, 0), knee, 0.06)
        limb(knee, (foot[0], 0.08, foot[1]), 0.045)
        blob(foot[0], 0.04, foot[1] - 0.04, 0.045, 0.04, 0.1, W)
    limb((0, 1.38, 0), (0, 1.47, -0.01), 0.035)
    placed(m, before)

    sh, el, hip = body(0.18, 1.37, 0), body(0.34, 1.12, 0.05), body(0.15, 0.97, -0.01)   # the left hand on her hip
    limb(sh, el, 0.042)
    limb(el, hip, 0.036)
    blob(*hip, 0.045, 0.05, 0.04, W)
    d = Vector((-0.25, 0.5, -0.83)).normalized()                           # the racket: grip in her right hand, in
    butt = Vector((-0.2, 1.22, 0.27))                                       # front of the shoulder, the shaft over it
    grip = butt + d * 0.09
    sh, el = body(-0.18, 1.37, 0), body(-0.25, 1.08, 0.1)
    limb(sh, el, 0.042)
    limb(el, body(*grip), 0.036)
    blob(*body(*grip), 0.045, 0.05, 0.045, W)
    r0 = set(k.scene.objects)
    rod((0, 0, 0), (0, 0.3, 0), 0.016, '2a2a2a', seg=8)                    # built along +y: handle, throat, the head
    rod((0, 0.3, 0), (0, 0.38, 0), 0.01, '1c3f7a', seg=6)
    blob(0, 0.53, 0, 0.13, 0.165, 0.014, '1c3f7a')                          # frame
    blob(0, 0.53, 0.004, 0.115, 0.15, 0.012, 'ddd8c8')                     # strings
    Z = Vector((d.x, -d.z, d.y))                                            # the shaft, in her frame's Blender axes
    X = (Vector((1, 0, 0)) - Z.x * Z).normalized()                          # the face opens sideways
    Y = Z.cross(X)
    rm = Matrix(((X.x, Y.x, Z.x, 0), (X.y, Y.y, Z.y, 0), (X.z, Y.z, Z.z, 0), (0, 0, 0, 1)))
    placed(m @ Matrix.Translation((butt.x, -butt.z, butt.y)) @ rm, r0)

    hx, hy, hz = x, 1.57, z                                                 # head, nose and eyes towards `look`
    blob(hx, hy, hz, 0.075, 0.1, 0.085, W)
    blob(hx + look[0] * 0.085, hy - 0.015, hz + look[2] * 0.085, 0.02, 0.028, 0.02, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.078, hy + 0.015, hz + ez * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - look[0] * 0.03, hy + 0.04, hz - look[2] * 0.03, 0.078, 0.07, 0.083, '2a2018')   # dark hair, tied back
    blob(hx - look[0] * 0.1, hy + 0.0, hz - look[2] * 0.1, 0.03, 0.03, 0.03, '2a2018')
    rod((hx - look[0] * 0.11, hy, hz - look[2] * 0.11), (hx - look[0] * 0.13, hy - 0.16, hz - look[2] * 0.13), 0.028, '2a2018', r2=0.012)


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('racket-hip', 'aside'), beat
student = (WX + 4.0, -6.0)                                                  # off-frame, behind the visitor's right
v = Vector((student[0] - WX, 0, student[1] - WZ)).normalized()
pro(WX, WZ, (0, 0, -1), (v.x, 0, v.z))
light('AREA', (WX - 0.5, 2.4, WZ - 2.5), 30, aim=(WX, 1.4, WZ), size=1.5)  # a soft fill from our side


def glow(scene, *_):
    """Just before each pass: the camera sees out to the sky, and the net's strands show only in the shaded pass (in
    the line art they only scribble over her). Before the shaded pass: the sky lit from within, the sun warm and low."""
    scene.camera.data.clip_end = 4000
    NET.hide_render = bool(bpy.context.view_layer.material_override)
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
    sun.energy, sun.color = 6, k.rgb('ffd49a')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.65, 0.22, 0.7))
