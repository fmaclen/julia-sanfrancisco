"""Palace: a guard at his post on the terrace before a palace gateway, dressed South Asian in shape only.

Flat and frontal, unlike the other scenes: a level camera looking straight ahead (yaw 0, "camera": "frontal" in
scene.json), the palace wall parallel to the picture and everything mirrored left to right about the gateway. The
guard stands dead centre at the top of three steps; four metres behind him the gateway, a pointed arch in a raised
sandstone frame with its double doors shut. Either side of it, outwards: a potted plant, a white sentry box under a
small dome, a tall niche with a vase. Ashlar courses, the red plinth and a deep eave on brackets run straight across;
the paving joints run straight into the picture to one vanishing point behind the guard.

An exterior lit for the weather the game lays over it: bright overcast, soft shading under things, no cast shadows.
The wall stands far enough back that its foot, and everything standing along it, stays above the subtitle band,
which holds only the steps, the terrace paving and the guard's legs.

Rendered per theme by ../../kit/storyboard.py: the theme's acting beat in scene.json picks the guard's pose and
where he looks; everything else is the same for every theme.
The other themes are their own sets: mediterranean the privy councillor in the council chamber (chamber.py),
east-asia the soldier on his break in the guardroom (guardroom.py).
"""
import json
import math
import os
import runpy
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import blob, box, cyl  # noqa: E402
from frame import Cam  # noqa: E402

if os.environ['THEME'] == 'mediterranean':  # the privy councillor in the council chamber: its own set
    runpy.run_path(str(Path(__file__).with_name('chamber.py')))
    sys.exit()
if os.environ['THEME'] == 'east-asia':  # the soldier eating noodles on his break in the guardroom: its own set
    runpy.run_path(str(Path(__file__).with_name('guardroom.py')))
    sys.exit()

CAM = Cam(yaw=0)
k.start(4)


def cut(target, *cutters):
    """Cut the cutters out of `target` (an arch, a niche); the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def arch(x0, x1, y0, spring, z0, z1, point=0.6):
    """A cutter for a pointed arched opening x0-x1 wide in a wall along x, from y0 up, springing at `spring`.

    Each side is an arc of radius `point` x the span, centred on the springing line; 0.5 makes a round arch.
    """
    r = point * (x1 - x0)
    top = math.acos((x1 - x0) / 2 / r - 1)          # the apex's angle seen from the left arc's centre
    n = 12
    left = [(x0 + r + r * math.cos(math.pi - (math.pi - top) * i / n), spring + r * math.sin(math.pi - (math.pi - top) * i / n))
            for i in range(n + 1)]
    right = [(x0 + x1 - px, py) for px, py in reversed(left[:-1])]
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((px, z0, py)) for px, py in [(x0, y0)] + left + right + [(x1, y0)]])
    geom = bmesh.ops.extrude_face_region(bm, geom=[face])['geom']
    bmesh.ops.translate(bm, vec=(0, z1 - z0, 0), verts=[v for v in geom if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, '000000')


wx, wz = CAM.ahead(5.0)                       # the guard, dead centre
P = 0.6                                       # the terrace's height: three steps up
ZS = wz - 0.4                                 # the top step's edge, just in front of his toes
Z = 9.4                                       # the palace wall's face: far enough back that its foot clears the band
T = 0.6                                       # its thickness
XW = 10                                       # the wall runs out of frame both sides
STONE, COURSE, RED, JOINT = 'e0bc8e', 'b8966b', 'b5654a', '8a7c68'

# three steps and the terrace, paved in square slabs centred on the guard; the joints run to the vanishing point.
# One mesh, its profile run across, so the foot of each riser is a drawn crease rather than where two boxes meet
bm = bmesh.new()
profile = [(ZS - 0.6, 0), (ZS - 0.6, P / 3), (ZS - 0.3, P / 3), (ZS - 0.3, 2 * P / 3), (ZS, 2 * P / 3), (ZS, P), (Z + 1, P),
           (Z + 1, 0)]
face = bm.faces.new([bm.verts.new((-XW, pz, py)) for pz, py in profile])
geom = bmesh.ops.extrude_face_region(bm, geom=[face])['geom']
bmesh.ops.translate(bm, vec=(2 * XW, 0, 0), verts=[v for v in geom if isinstance(v, bmesh.types.BMVert)])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
k.obj(bm, 'cdbfa5')
for i in range(-17, 17):
    xj = (i + 0.5) * 0.6
    box(xj - 0.006, xj + 0.006, P, P + 0.003, ZS, Z, JOINT)
    for s in range(2):
        box(xj - 0.006, xj + 0.006, P * (s + 1) / 3, P * (s + 1) / 3 + 0.003, ZS - 0.3 * (2 - s), ZS - 0.3 * (1 - s), JOINT)
zz = ZS + 0.6
while zz < Z:
    box(-XW, XW, P, P + 0.003, zz - 0.006, zz + 0.006, JOINT)
    zz += 0.6

# the palace wall, tall enough that no sky shows
wall = box(-XW, XW, P, 7, Z, Z + T, STONE)
gate = arch(-0.9, 0.9, P - 0.1, P + 1.9, Z - 0.1, Z + 0.35)
niches = [arch(sd * 5.0 - 0.45, sd * 5.0 + 0.45, P + 0.9, P + 2.5, Z - 0.1, Z + 0.3, point=0.5) for sd in (-1, 1)]
cutters = [gate, *niches]
cut(wall, *cutters)

# ashlar courses above a red sandstone plinth
y = P + 0.6
while y < 7:
    cut(box(-XW, XW, y - 0.012, y + 0.012, Z - 0.004, Z + 0.01, COURSE), *cutters)
    y += 0.42
cut(box(-XW, XW, P, P + 0.55, Z - 0.03, Z + 0.01, RED), *cutters)

# the gateway: a raised red frame round the arch, and two shut doors with a seam down the middle and a bottom rail
cut(box(-1.2, 1.2, P, P + 3.2, Z - 0.08, Z + 0.01, RED), gate)
box(-1.05, 1.05, P, P + 3.2, Z + 0.33, Z + 0.36, '5e3a22')
box(-0.012, 0.012, P, P + 3.0, Z + 0.32, Z + 0.33, '3f2616')
box(-0.9, 0.9, P + 0.3, P + 0.39, Z + 0.31, Z + 0.33, '3f2616')

# a deep eave straight across on stone brackets, each bracket wholly in frame and clear of the phone strip edges
box(-XW, XW, 4.15, 4.27, Z - 0.6, Z, RED)
for i in range(-5, 6):
    box(i * 1.1 - 0.08, i * 1.1 + 0.08, 3.85, 4.15, Z - 0.5, Z, RED)

for sd in (-1, 1):
    # a tall niche with a vase on its sill
    box(sd * 5.0 - 0.52, sd * 5.0 + 0.52, P + 0.84, P + 0.9, Z - 0.12, Z + 0.3, RED)
    k.asset('ceramic_vase_01', sd * 5.0, Z + 0.1, 0.62, ['4f7fa8'], y0=P + 0.9)
    # a potted plant against the wall beside the gateway
    k.asset('potted_plant_01', sd * 2.1, Z - 0.4, 1.3, ['3f7a3a', 'b8643c', '6b4a2e'], y0=P, turn=90 + sd * 50)
    # a sentry box: white, open at the front, under a flat roof and a small red dome
    sx, sz, sw = sd * 3.3, Z - 0.5, 0.9
    body = box(sx - sw / 2, sx + sw / 2, P, P + 2.2, sz - sw / 2, sz + sw / 2, 'efe9dc')
    cut(body, arch(sx - 0.3, sx + 0.3, P + 0.08, P + 1.6, sz - sw / 2 - 0.1, sz + sw / 2 - 0.08, point=0.5))
    box(sx - 0.6, sx + 0.6, P + 2.2, P + 2.3, sz - 0.6, sz + 0.6, 'a33b32')
    blob(sx, P + 2.3, sz, 0.42, 0.38, 0.42, 'a33b32')
    cyl(sx, sz, 0.02, P + 2.66, P + 2.85, 'c9a227', seg=8)

# the guard: pose and gaze from the theme's acting beat
THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
d = math.hypot(wx, wz)
look = {'aside': (0.087, 0, -0.996), 'camera': (-wx / d, 0, -wz / d)}[beat.get('look', 'aside')]
k.mannequin(wx, wz, look=look, table_z=wz, pose=beat.get('pose', 'attention'), y0=P)

k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', overcast=True)
