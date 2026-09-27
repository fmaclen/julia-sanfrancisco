"""Foreign ministry, stair hall: the attache hurrying down the main stair with his briefcase, phone at his ear,
glancing at the visitor at the foot of the flight.

A young man in his thirties in a sharp suit comes down the stair two-thirds of the way up: his rear foot still on the
tread above, his front foot landing on the next, his left hand swinging a briefcase, his right holding a phone to
his ear. He does not stop; he only glances down at the visitor.

The hall is laid out the way a ministry's grand stair hall works. A straight flight of terrazzo stairs, solid
underneath, runs up along the back wall from the hall floor on the right to an upper landing against the end wall on
the left, where an opening leads off to the upper corridor, a wall clock over it and a tall gilt mirror on the end
wall beside it. The flight's open side has a plain steel handrail on square balusters, one to a tread, with a newel
post at the foot. The walls carry a marble wainscot that rakes up with the flight under a moulded cap, stone
pilasters, and a stepped cornice under the ceiling; up the stair wall hang two large framed landscapes on one
hanging line raking with the flight, a pair of brass sconces either side of the lower one. In the end wall, tall
panelled double doors in dark polished wood with brass handles stand in a stone architrave under a cornice and a low
pediment. Past the foot of the flight, a tall plant in a pot. A terrazzo floor with brass strips.

The camera is the visitor on the hall floor just past the foot of the flight, a low eye (1.15 m), turned left to
look up the flight: the stair and the back wall run away diagonally to the left, up to the end wall and the landing.
His visible middle sits on the jig's middle line (horizon moved with frame.Cam's cy).

Light: one tall window in the front wall, behind the visitor and out of the picture, lets in one low, hard shaft of
late afternoon sun from the upper left. It falls on his front and face, faintly visible in the dusty air, and throws
the window's barred shape and his shadow onto the stair wall behind him and across the treads; the sconces glow
small and warm. The rest of the hall is dim, lit only by what the sun bounces.

Run for the africa theme by layout.py: its own set. EMPTY=1 in the environment renders the hall without him.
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

THEME = os.environ['THEME']
EMPTY = bool(os.environ.get('EMPTY'))
GLOW = []                                     # (object, colour, strength): lit from within at render time

k.start(31)
# the end wall is x 0, the back wall z ZB; the flight runs along the back wall, its open side at ZS
ZB, ZS, ZF, XR, TOP = 4.0, 2.6, -3.0, 12.0, 6.4
N, GO, RISE = 16, 0.3, 0.165                  # treads, going, rise
X_TOP = 1.7                                   # the upper landing: x 0 to X_TOP
X_FOOT = X_TOP + N * GO
LAND = N * RISE
SUN = (-0.35, 0.35, -0.8)                     # towards the sun: low, from the upper left, behind the visitor
FLOOR, STRIP, WALL, SKIRT = 'bdb6a6', 'a8905a', 'e2d9c2', '6a5e4c'
TERRAZZO, NOSING, STEEL = 'cfc7b6', '5a544a', '3a3e3c'


def light(kind, at, energy, col='ffe0b0', aim=None, size=0.1, shadow=True):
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


def tread(i):
    """Tread i (1 at the foot, N the last below the landing): its x span and its top."""
    x0 = X_FOOT - i * GO
    return x0, x0 + GO, i * RISE


# ---------------------------------------------------------------------------------------------------------------------
# the hall: terrazzo floor with brass strips, a plain ceiling, the end wall, the back wall, and the front wall behind the
# visitor (thin, so the sun gets through its window)
box(-0.2, XR, -0.05, 0, ZF, ZB, FLOOR)
for i in range(1, 11):
    box(-0.2, XR, 0, 0.002, ZF + i * 1.2 - 0.008, ZF + i * 1.2 + 0.008, STRIP)
    box(i * 1.2 - 0.008, i * 1.2 + 0.008, 0, 0.002, ZF, ZB, STRIP)
box(-0.2, XR, TOP, TOP + 0.2, ZF, ZB, 'e6e0d0')
box(-0.16, 0, 0, TOP, ZF, ZB, WALL)
box(-0.2, XR, 0, TOP, ZB, ZB + 0.16, WALL)
front = box(-0.2, XR, 0, TOP, ZF - 0.16, ZF, WALL)
box(X_FOOT, XR, 0, 0.12, ZB - 0.045, ZB - 0.03, SKIRT)

# the tall window in the front wall, behind the visitor and out of the picture, placed where the low sun through it
# falls on him on the flight: a painted steel frame, glazing bars, sunlit haze beyond
W0, W1, SILL, HEAD = 0.6, 2.1, 3.6, 6.0
cutter = box(W0, W1, SILL, HEAD, ZF - 0.5, ZF + 0.3, '000000')
m = front.modifiers.new('cut', 'BOOLEAN')
m.object, m.operation = cutter, 'DIFFERENCE'
cutter.hide_render = True
FRAME = 'd8d2c0'
for a, b in ((W0, W0 + 0.06), (W1 - 0.06, W1), ((W0 + W1) / 2 - 0.02, (W0 + W1) / 2 + 0.02)):
    box(a, b, SILL, HEAD, ZF - 0.12, ZF - 0.06, FRAME)
for y in (SILL, SILL + 0.6, SILL + 1.2, SILL + 1.8, HEAD - 0.06):
    box(W0, W1, y, y + 0.04, ZF - 0.12, ZF - 0.06, FRAME)
sky = box(W0 - 4, W1 + 4, 0, 12, ZF - 3.0, ZF - 2.95, 'fff0d0')
sky.visible_shadow = False
GLOW.append((sky, 'fff0d0', 2.2))

# ---------------------------------------------------------------------------------------------------------------------
# the flight: solid terrazzo steps built up from the floor, a dark nosing on each; the landing a solid block in the
# corner, an opening off it to the upper corridor
for i in range(1, N + 1):
    x0, x1, y = tread(i)
    box(x0, x1, 0, y, ZS, ZB, TERRAZZO)
    box(x1 - 0.035, x1 + 0.008, y - 0.025, y + 0.003, ZS, ZB, NOSING)
box(0, X_TOP, 0, LAND, ZS, ZB, TERRAZZO)
box(X_TOP - 0.035, X_TOP + 0.008, LAND - 0.025, LAND + 0.003, ZS, ZB, NOSING)
# the side face, a shade darker: one plastered sawtooth under the treads and the landing, so it reads as one wall
edge = [(0, 0), (0, LAND - 0.03)] + [p for i in range(N, 0, -1) for p in ((tread(i)[0], i * RISE - 0.03),
                                                                             (tread(i)[1], i * RISE - 0.03))]
edge += [(X_FOOT, 0)]
bm = bmesh.new()
bm.faces.new([bm.verts.new((x, ZS - 0.01, y)) for x, y in edge])
k.obj(bm, 'c2baa8')
box(0.3, 1.4, LAND, LAND + 2.2, ZB - 0.02, ZB + 0.2, '2a2622')                     # the corridor opening, dark beyond
for a, b in ((0.22, 0.3), (1.4, 1.48)):
    box(a, b, LAND, LAND + 2.28, ZB - 0.04, ZB, 'b8ae98')                          # its plain architrave
box(0.22, 1.48, LAND + 2.2, LAND + 2.28, ZB - 0.04, ZB, 'b8ae98')
# a stepped skirting up the back wall along the flight
for i in range(1, N + 1):
    x0, x1, y = tread(i)
    box(x0, x1, y, y + 0.1, ZB - 0.015, ZB, SKIRT)

# the handrail on the open side: a square baluster on every tread, a flat steel rail on top, a newel post at the foot,
# and the rail carried along the landing's edge to the end wall
H = 0.9
for i in range(1, N + 1):
    x0, x1, y = tread(i)
    box((x0 + x1) / 2 - 0.009, (x0 + x1) / 2 + 0.009, y, y + H, ZS + 0.04, ZS + 0.058, STEEL)
for x in (0.3, 0.8, 1.3):
    box(x - 0.009, x + 0.009, LAND, LAND + H, ZS + 0.04, ZS + 0.058, STEEL)
nx = X_FOOT - GO / 2
box(nx - 0.03, nx + 0.03, RISE, RISE + H + 0.1, ZS + 0.02, ZS + 0.08, STEEL)       # the newel post
rod((nx, RISE + H + 0.02, ZS + 0.05), (X_TOP - GO / 2, LAND + H, ZS + 0.05), 0.022, STEEL)
rod((X_TOP - GO / 2, LAND + H, ZS + 0.05), (0, LAND + H, ZS + 0.05), 0.022, STEEL)

# ---------------------------------------------------------------------------------------------------------------------
# the walls of a grand stair hall: a marble wainscot, raking up the back wall with the flight, capped by a moulding;
# stone pilasters; a moulded cornice under the ceiling
MARBLE, CAP, STONE = 'ada08a', '8a7c62', 'd2c8b2'


def poly(pts, col):
    """One flat face through world points: a wall panel of any outline."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in pts])
    return k.obj(bm, col)


WS = 1.2                                      # the wainscot's height above the floor, the treads and the landing
poly([(XR, 0, ZB - 0.03), (XR, WS, ZB - 0.03), (X_FOOT, WS, ZB - 0.03), (X_TOP, LAND + WS, ZB - 0.03),
      (1.5, LAND + WS, ZB - 0.03), (1.5, 0, ZB - 0.03)], MARBLE)
rod((XR, WS, ZB - 0.035), (X_FOOT, WS, ZB - 0.035), 0.025, CAP)
rod((X_FOOT, WS, ZB - 0.035), (X_TOP, LAND + WS, ZB - 0.035), 0.025, CAP)
rod((X_TOP, LAND + WS, ZB - 0.035), (1.5, LAND + WS, ZB - 0.035), 0.025, CAP)
box(0, 0.03, 0, WS, ZF, ZS, MARBLE)                                                  # on the end wall too
rod((0.035, WS, ZF), (0.035, WS, ZS), 0.025, CAP)
for x in (1.85, 7.05):                                                              # pilasters on the back wall, a bay apart
    box(x - 0.24, x + 0.24, 0, TOP - 0.55, ZB - 0.08, ZB, STONE)
    box(x - 0.3, x + 0.3, TOP - 0.62, TOP - 0.5, ZB - 0.12, ZB, STONE)             # a plain capital
for a, b, d in ((TOP - 0.14, TOP, 0.22), (TOP - 0.3, TOP - 0.14, 0.12), (TOP - 0.36, TOP - 0.3, 0.06)):
    box(0, XR, a, b, ZB - d, ZB, STONE)                                             # the cornice, stepped out
    box(0, d, a, b, ZF, ZB, STONE)

# the end wall: tall panelled double doors in dark polished wood with brass handles, in a stone architrave under a
# cornice and a low pediment
DZ0, DZ1, DH = 1.05, 2.05, 3.0
DM = (DZ0 + DZ1) / 2
box(0, 0.1, 0, DH + 0.18, DZ0 - 0.18, DZ1 + 0.18, STONE)                           # the architrave
box(0, 0.12, DH + 0.18, DH + 0.4, DZ0 - 0.3, DZ1 + 0.3, STONE)                     # its frieze and cornice
box(0, 0.16, DH + 0.4, DH + 0.48, DZ0 - 0.36, DZ1 + 0.36, STONE)
bm = bmesh.new()                                                                    # the pediment
tri = [(DZ0 - 0.36, DH + 0.48), (DZ1 + 0.36, DH + 0.48), (DM, DH + 0.9)]
vs = [bm.verts.new((x, z, y)) for x in (0, 0.14) for z, y in tri]
bm.faces.new(vs[:3])
bm.faces.new(vs[3:][::-1])
for i in range(3):
    j = (i + 1) % 3
    bm.faces.new((vs[i], vs[j], vs[j + 3], vs[i + 3]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
k.obj(bm, STONE)
for z0, z1 in ((DZ0, DM - 0.005), (DM + 0.005, DZ1)):                              # the two leaves
    box(0.1, 0.14, 0, DH, z0, z1, '3e2414')
    for y0, y1 in ((0.2, 0.95), (1.15, 2.1), (2.3, DH - 0.15)):
        box(0.14, 0.16, y0, y1, z0 + 0.08, z1 - 0.08, '52301c')                   # raised panels
    zh = z1 - 0.07 if z1 < DM else z0 + 0.07
    box(0.16, 0.2, 1.0, 1.35, zh - 0.012, zh + 0.012, 'c9a24a')                   # a tall brass handle

# up the stair wall, on one hanging line raking with the flight, two large framed landscapes, a pair of brass wall
# sconces either side of the lower one; the clock over the landing's opening; a tall mirror on the landing


def rake(x):
    """The height of the flight's tread line at x: 0 past the foot, LAND at the landing."""
    return min(LAND, max(0.0, (X_FOOT - x) / GO * RISE))


for x0, x1 in ((2.4, 3.6), (5.55, 6.45)):
    y0 = rake((x0 + x1) / 2) + 1.75
    y1 = y0 + 1.1
    box(x0, x1, y0, y1, ZB - 0.05, ZB, '5a4028')                                   # the frame
    box(x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, ZB - 0.055, ZB - 0.05, '7a8a6a')     # a landscape, no detail
    box(x0 + 0.08, x1 - 0.08, y0 + 0.08, y0 + 0.36, ZB - 0.057, ZB - 0.055, 'a88a5a')
    box(x0 + 0.08, x1 - 0.08, y1 - 0.38, y1 - 0.08, ZB - 0.057, ZB - 0.055, '9ab0b8')
SY = rake(6.0) + 2.3
for x in (5.38, 6.62):
    box(x - 0.05, x + 0.05, SY - 0.1, SY + 0.1, ZB - 0.03, ZB, 'b8923a')          # its back plate
    rod((x, SY - 0.05, ZB - 0.03), (x, SY + 0.05, ZB - 0.15), 0.012, 'b8923a')     # its arm
    GLOW.append((cyl(x, ZB - 0.15, 0.06, SY + 0.05, SY + 0.21, 'fff0d0', r2=0.045), 'ffe6b8', 1.2))   # its shade, lit
    light('POINT', (x, SY + 0.15, ZB - 0.25), 3, size=0.05, shadow=False)
k.asset('potted_plant_02', X_FOOT + 0.35, ZB - 0.35, 1.3, ['3e6b34', '8a5a3a'])
rod((0.85, LAND + 2.62, ZB), (0.85, LAND + 2.62, ZB - 0.05), 0.17, '2a2a2a', seg=24)             # the clock: a dark rim,
rod((0.85, LAND + 2.62, ZB - 0.05), (0.85, LAND + 2.62, ZB - 0.052), 0.15, 'eeeae0', seg=24)     # a pale face
box(0, 0.05, LAND + 0.25, LAND + 2.35, 2.95, 3.75, 'b8923a')                       # the mirror: a gilt frame,
box(0.05, 0.055, LAND + 0.32, LAND + 2.28, 3.02, 3.68, 'aeb8bc')                   # the glass

# ---------------------------------------------------------------------------------------------------------------------
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
WX, WZ = X_FOOT - 7 * GO, 3.25               # where he is on the flight: stepping down onto tread 7
G = tread(7)[2]
D, YAW, EYE, F = 4.5, -50, 1.15, 1150
MID = G + 1.0                                 # what shows of him is centred on the jig's middle line
CAM = Cam(pos=(WX - D * math.sin(math.radians(YAW)), EYE, WZ - D * math.cos(math.radians(YAW))), yaw=YAW, f=F,
          cy=round(395 + F * (MID - EYE) / D))
for name, p in (('foot', (X_FOOT, 0, ZS)), ('landing', (X_TOP, LAND, ZS)), ('corner', (0, LAND, ZB)),
                ('him', (WX, G + 1.0, WZ)), ('head', (WX, G + 1.75, WZ)), ('mirror', (0, LAND + 2.35, 2.95)),
                ('door', (0, DH, DZ0 - 0.18)), ('pediment', (0, DH + 0.9, DM)), ('sconce', (6.62, SY, ZB)), ('painting B', (6.4, rake(5.85) + 2.85, ZB)),
                ('pilaster', (7.05, 3, ZB))):
    print('P', name, [round(v) for v in CAM.p2(*p)])



def attache(look):
    """The kit's wooden mannequin as the attache coming down the flight towards +x: his left foot still on tread 8, his
    right landing on tread 7, knees giving; his right hand holds a phone to his ear, his left swings a briefcase by his
    side. His head turns to `look`; short dark hair."""
    W = k.WOOD
    f, lft, up = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))           # facing down the flight; his left

    def limb(a, b, r):
        rod(tuple(a), tuple(b), r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    base = Vector((WX, G, WZ))
    feet = {1: Vector(((tread(8)[0] + tread(8)[1]) / 2 - 0.05, tread(8)[2], WZ + 0.1)),   # left: behind, on the heel's ball
            -1: Vector(((tread(7)[0] + tread(7)[1]) / 2 + 0.02, tread(7)[2], WZ - 0.1))}   # right: landing ahead
    pelvis = base + up * 0.93 + f * 0.02
    for sd, foot in feet.items():
        hip = pelvis + lft * sd * 0.1 - up * 0.04
        knee = (hip + foot) / 2 + f * (0.1 if sd > 0 else 0.06) + up * 0.02
        limb(hip, knee, 0.065)
        limb(knee, foot + up * 0.08, 0.05)
        heel = 0.06 if sd > 0 else 0                                               # the rear heel lifting
        o = blob(*(foot + up * (0.045 + heel) + f * 0.04), 0.1, 0.045, 0.05, W)
    chest = pelvis + up * 0.3 + f * 0.04
    blob(*pelvis, 0.11, 0.1, 0.18, W)
    blob(*(pelvis + up * 0.12 + f * 0.02), 0.11, 0.14, 0.17, W)
    blob(*chest, 0.12, 0.2, 0.21, W)
    neck = chest + up * 0.21
    limb(neck, neck + up * 0.08, 0.035)
    head = neck + up * 0.19 + f * 0.01
    # his right arm: the elbow down at his side, the forearm rising beside his head, the phone to his right ear
    sh = chest + up * 0.16 - lft * 0.2
    ear = head - lft * 0.08
    el = sh - up * 0.24 - lft * 0.1 + f * 0.03
    limb(sh, el, 0.045)
    limb(el, ear - lft * 0.04, 0.038)
    blob(*(ear - lft * 0.045), 0.03, 0.05, 0.035, W)
    box(ear.x - 0.01, ear.x + 0.05, ear.y - 0.07, ear.y + 0.07, ear.z - 0.035, ear.z - 0.02, '1e1e22')   # the phone
    # his left arm swinging a little forward, the briefcase hanging from it
    sh = chest + up * 0.16 + lft * 0.2
    el = sh - up * 0.28 + f * 0.05 + lft * 0.03
    hand = el - up * 0.25 + f * 0.1 + lft * 0.02
    limb(sh, el, 0.045)
    limb(el, hand, 0.038)
    blob(*hand, 0.04, 0.045, 0.035, W)
    box(hand.x - 0.22, hand.x + 0.22, hand.y - 0.36, hand.y - 0.05, hand.z - 0.05, hand.z + 0.05, '3a2418')   # briefcase
    for dx in (-0.06, 0.06):
        rod((hand.x + dx, hand.y - 0.05, hand.z), (hand.x + dx, hand.y + 0.01, hand.z), 0.008, '2a1a10')     # its handle
    # the head, glancing down at the visitor; short dark hair
    lk = Vector(look).normalized()
    blob(*head, 0.075, 0.105, 0.085, W)
    blob(*(head + lk * 0.085 + Vector((0, -0.015, 0))), 0.02, 0.028, 0.02, W)
    hz = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s_ = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s_) / hz, (lk.x * s_ + lk.z * c) / hz
        blob(head.x + ex * hz * 0.078, head.y + lk.y * 0.078 + 0.015, head.z + ez * hz * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    back = Vector((lk.x, 0, lk.z)).normalized()
    blob(*(head - back * 0.02 + Vector((0, 0.03, 0))), 0.08, 0.085, 0.086, '1e1712')


if not EMPTY:
    assert (beat['pose'], beat['look']) == ('stairs-phone', 'camera'), beat
    hd = Vector((WX, G + 1.64, WZ))
    attache(tuple(Vector(CAM.pos) - hd))                                           # straight at the visitor below


def shaft():
    """The dust the sun shows up in: the window's opening swept along the sunlight, far enough to reach the floor."""
    d = -Vector(SUN).normalized() * 12
    bm = bmesh.new()
    near = [Vector((x, y, ZF)) for x, y in ((W0, SILL), (W1, SILL), (W1, HEAD), (W0, HEAD))]
    vs = [bm.verts.new((p.x, p.z, p.y)) for p in near] + [bm.verts.new((p.x + d.x, p.z + d.z, p.y + d.y)) for p in near]
    bm.faces.new(vs[:4])
    bm.faces.new(vs[4:][::-1])
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs[i], vs[j], vs[j + 4], vs[i + 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, 'ffffff')


VOL = shaft()
light('AREA', (CAM.pos[0], 3.0, CAM.pos[2]), 50, 'd8dce4', aim=(WX, 2.0, WZ), size=3.0, shadow=False)   # faint fill


def glow(scene, *_):
    """Just before the shaded pass: the haze lit from within, the sun low, warm and hard, the hall dim, dust in the
    shaft. Before the line-art pass: the dust hidden."""
    if bpy.context.view_layer.material_override:
        VOL.hide_render = True
        return
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    m = bpy.data.materials.new('dust')
    nodes = m.node_tree.nodes
    nodes.remove(nodes['Principled BSDF'])
    vol = nodes.new('ShaderNodeVolumePrincipled')                                 # glowing dust, lit by nothing else
    vol.inputs['Density'].default_value = 0
    vol.inputs['Emission Color'].default_value, vol.inputs['Emission Strength'].default_value = k.rgb('ffd49a'), 0.04
    m.node_tree.links.new(vol.outputs[0], nodes['Material Output'].inputs['Volume'])
    VOL.data.materials.clear()
    VOL.data.materials.append(m)
    VOL.visible_shadow = False
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 7, k.rgb('ffcf8a')[:3]
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.05, 0.055, 1)
    scene.eevee.fast_gi_distance = 2
    scene.eevee.volumetric_tile_size, scene.eevee.volumetric_end = '2', 20


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=SUN)
