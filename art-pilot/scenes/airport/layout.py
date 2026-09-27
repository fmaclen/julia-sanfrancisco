"""Airport: the captain by the nose of her twin turboprop on its stand, its airstair door folded down and open.

The visitor walks up across the apron to a regional airliner parked on its stand line for the next flight, mid
turnaround. The captain, a woman in her forties, stands on the apron 2 m ahead of the nose tip and 1.7 m out to its left,
by the nose, her clipboard held at her waist in her left hand, her right arm at her side, dark aviator sunglasses on. She has
just looked up from the paperwork and glances up and away to the visitor's left, guarded, not at the visitor.

The aircraft is built to a Dash 8-100: a 22.25 m tube 2.69 m across, the nose a long slim taper over its last 3.8 m to
a pointed tip, with a small windscreen of flat panes in dark frames set far back on its raked top and a small cockpit
side window each side; oval cabin windows (0.25 x 0.35 m) in a straight row at 0.76 m pitch just above mid-height; the
wing (25.9 m across) on top of the fuselage, the engines hanging under it 3.94 m out with four-bladed propellers 3.96 m
across at rest, feathered (black, yellow tips), their long nacelles running on past the wing's trailing edge; the main
gear out of the nacelles 7.95 m behind the nose gear, 7.9 m apart; a T-tail with a dorsal fillet. White with a stripe
above the windows and a grey belly. Every wheel stands on yellow chocks, fore and aft, the nose gear on the yellow
lead-in line of its stand, which is painted at an angle across the slab grid. The passenger door, forward on the left,
is open: a doorway with rounded corners in a light frame, dark inside but for a pale curtain at its aft side. It is an
airstair door as wide as the doorway, hinged at its sill and folded down and out into a gentle 2 m flight that hangs on
its hinge and cables with its lowest edge about 10 cm clear of the concrete, nothing touching the ground: five deep
boxed steps on its inner face, its curved skin the stair's sides, thin handrails. Round the stand, as a Dash 8's
ground handling has it: a compact ground power unit, a white body on a black chassis with chunky pneumatic tyres, a
control panel with gauges and a display facing the visitor, vent louvres, the towbar folded up and the spare cable
coiled on a hook, stands off the nose on the right; one thick black cable drops from it to the concrete, runs along the
ground in a loose curve and rises into the ground power receptacle panel on the lower right of the nose just behind
the nose gear bay; a cone under each wingtip and behind the tail; a
baggage tug and two carts staged aft of the left wing beside the airstair for the hold door aft.

Behind, 55 m off, the airside row, square to the slab grid, generic and nothing that ties it to one city: on the left
a small arched-roof hangar with one door leaf slid open on its dark inside; then the low workshop and office block of
the maintenance hangar; the maintenance hangar itself, very tall, its wide sliding doors closed but for one slid half
across, a parked aircraft's tail glimpsed in the dark gap; and the same low block along its far side, with windows, a
roller door, a staff door, air conditioners and oil drums. Along the fronts, parked in line in the equipment area: a
fuel bowser, a baggage tractor with two carts, a ground power unit and a set of towed passenger stairs. Sky above
them; no land, no skyline.

The camera is the visitor, eye low at 0.9 m, 3.2 m from her, turned 35 degrees to the left of the slab grid: the
hangar row and the slab joints run diagonally away to the left. The aircraft is seen close, from ahead of its left
side, about 15 degrees off its nose: from so low an eye that is as far round as the view can go while the right
engine still shows past the nose and the right main gear stays clear of the nose gear. Both wings, both engines, all
three gear legs, the airstair, the ground power unit and its cable into the nose read; the left wingtip runs off the right edge. From this angle the doorway itself
is a narrow dark slit above the stair. Her head is seen against the plain white side
of the nose, below the windscreen; the nose gear stands clear to her right (the viewer's left), the airstair to her
left. Her whole figure stands in frame; her visible middle sits on the jig's middle line (horizon moved with
frame.Cam's cy).

Hard, high late-morning sun from the upper left, from the camera's side: a bright concrete apron, short dark shadows
straight under the fuselage, the wing and the nacelle. A soft fill keeps her a little brighter than the aircraft.

Rendered per theme by ../../kit/storyboard.py: the pose is built here, since the kit's mannequin has no clipboard pose.
EMPTY=1 in the environment renders the stand without her.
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

SETS = {'south-asia': 'galley.py', 'latin-america': 'baggage.py'}   # other themes are their own sets
if os.environ['THEME'] in SETS:
    import runpy
    runpy.run_path(str(Path(__file__).with_name(SETS[os.environ['THEME']])))
    sys.exit()

E, S, D = 0.9, 320, 3.2                       # eye height; her scale in px per metre; her distance
CAM = Cam(pos=(0, E, 0), yaw=-35, f=S * D, cy=385 + 0.85 * S - S * E)
k.start(3)

EMPTY = bool(os.environ.get('EMPTY'))         # EMPTY=1: the apron and the aircraft without her
WX, WZ = CAM.ahead(D)                         # the captain, big enough to read on a phone
HX, HOFF = -2.00, 0.31                         # she stands this far ahead of the nose tip, this far out from its left side
THETA = math.radians(12)                      # the tail's bearing from straight away (positive: away to the right)
WHITE, BELLY, STRIPE, GLASS, BLACK = 'eef0ee', 'b9bdc0', '1d6b86', '34495a', '1c1d1f'
FRAME = '15191c'                              # the windscreen's frames
YELLOW, CONCRETE, JOINT, GREY = 'e8b420', 'cbc7bd', 'b0aca2', '8a8d90'
GLOW = []                                     # (object, colour, strength): lit from within at render time


def light(kind, at, energy, col='fff4e6', aim=None, size=0.1):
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


def tube(rings, cols=None, caps=True):
    """A closed skin through rings of world points; `cols(i, j)` colours the face after point j of ring i."""
    faces = {}
    n = len(rings[0])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            faces.setdefault(cols(i, j) if callable(cols) else cols, []).append((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if caps:
        first = cols(0, 0) if callable(cols) else cols
        faces[first] += [rings[0][::-1], rings[-1]]
    return [mesh(f, c) for c, f in faces.items()]


def slab(outline, t, col):
    """A flat plate `t` thick through world points `outline` (its faces offset along their own normal)."""
    v = [Vector(p) for p in outline]
    n = (v[1] - v[0]).cross(v[2] - v[0]).normalized() * t / 2
    lo, hi = [tuple(p - n) for p in v], [tuple(p + n) for p in v]
    return mesh([lo[::-1], hi] + [(lo[i], lo[(i + 1) % len(v)], hi[(i + 1) % len(v)], hi[i]) for i in range(len(v))], col)


def world(xc, zc):
    """A horizontal direction given in the camera's frame (x' right, z' ahead) as a world (x, z)."""
    c, s = math.cos(CAM.yaw), math.sin(CAM.yaw)
    return xc * c + zc * s, -xc * s + zc * c


R, C = 1.345, 2.35                                        # fuselage radius and centreline height (Dash 8-100)


def framed(theta, hx, hoff):
    """Points in a frame on the apron (X along bearing `theta` from straight away, Y up, Z across it, away from the
    camera), its origin placed so that she stands `hx` along X from it and `hoff` beyond a fuselage side."""
    aft = world(math.sin(theta), math.cos(theta))
    right = world(*max(((math.cos(theta), -math.sin(theta)), (-math.cos(theta), math.sin(theta))), key=lambda v: v[1]))
    ox, oz = WX - hx * aft[0] + (R + hoff) * right[0], WZ - hx * aft[1] + (R + hoff) * right[1]
    return lambda X, Y, Z: (ox + X * aft[0] + Z * right[0], Y, oz + X * aft[1] + Z * right[1])


G = framed(math.radians(-32), 0.0, 1.2)       # the apron grid and the airside row, square to it
A = framed(THETA, HX, HOFF)                   # the aircraft on its stand: X aft from the nose tip, Z towards its
#                                               right; with THETA positive that is away from us, so its left side,
#                                               with the passenger door, faces the camera


# ---------------------------------------------------------------------------------------------------------------------
# the apron: bright concrete slabs laid square to the lead-in line, which runs under the nose gear
xs = list(range(-400, 401, 20))
zs = [-5 + 5 * i for i in range(20)] + [100 + 25 * i for i in range(40)]      # tiled: one huge face confuses the line art
mesh([((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)) for x0, x1 in zip(xs, xs[1:]) for z0, z1 in zip(zs, zs[1:])], CONCRETE)
joints = []
for i in range(-4, 5):
    zz = 2.5 + 5 * i
    joints.append((G(-30, 0.002, zz - 0.03), G(40, 0.002, zz - 0.03), G(40, 0.002, zz + 0.03), G(-30, 0.002, zz + 0.03)))
for i in range(-6, 9):
    xx = 1 + 5 * i
    joints.append((G(xx - 0.03, 0.002, -22), G(xx + 0.03, 0.002, -22), G(xx + 0.03, 0.002, 22), G(xx - 0.03, 0.002, 22)))
mesh(joints, JOINT)
mesh([(A(-40, 0.004, -0.08), A(40, 0.004, -0.08), A(40, 0.004, 0.08), A(-40, 0.004, 0.08))], YELLOW)

# the airside row behind the aircraft, square to the same apron grid as the slabs and the lead-in line, its fronts 55 m
# aft of the nose: on the left a small arched-roof hangar with one door open; then the low workshop and office block
# of the maintenance hangar, the tall maintenance hangar with one door partly open on a tail inside, and more of the
# low block along its far side. Along the fronts, the equipment area: a fuel bowser, a baggage tractor with two
# carts, a set of passenger stairs and a ground power unit, parked in line. Sky over it all
XR = 55                                       # the building line, in the aircraft's frame


def abox(X0, X1, Y0, Y1, Z0, Z1, col, F=G):
    """A box square to frame F (the apron grid unless given)."""
    c = [F(X, Y, Z) for X in (X0, X1) for Y in (Y0, Y1) for Z in (Z0, Z1)]
    return mesh([[c[i] for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))], col)


def front(Z0, Z1, Y0, Y1, col, t=0.1, X=XR):
    """A panel on a building front (doors, windows, bands), standing `t` proud of it towards the apron."""
    return abox(X - t, X, Y0, Y1, Z0, Z1, col)


def wheels(X, Z, r, pts, col='242424', F=G):
    """Wheels of radius r at (X, Z) offsets in frame F, axles across Z."""
    for dx, dz in pts:
        rod(F(X + dx, r, Z + dz - 0.1), F(X + dx, r, Z + dz + 0.1), r, col, seg=14)


# the small arched hangar: its curved roof spans the front and runs back as a barrel
H0, H1, EAVE, CREST = -20, 4, 7, 12
arc = [(H0 + (H1 - H0) * i / 24, EAVE + (CREST - EAVE) * math.sin(math.pi * i / 24)) for i in range(25)]
mesh([[G(XR, 0, H0), G(XR, 0, H1)] + [G(XR, y, z) for z, y in reversed(arc)]], 'd8d6ca')
mesh([(G(XR, ya, za), G(XR, yb, zb), G(XR + 40, yb, zb), G(XR + 40, ya, za)) for (za, ya), (zb, yb) in zip(arc, arc[1:])], '6f7d78')
front(H0 - 0.3, H1 + 0.3, EAVE - 0.2, EAVE + 0.2, '6f7d78', t=0.35)            # the gutter
leaves = [(H0 + 1 + 3.7 * i, H0 + 4.7 + 3.7 * i) for i in range(6)]           # six sliding door leaves
for i, (z0, z1) in enumerate(leaves):
    if i != 5:
        front(z0 + 0.04, z1 - 0.04, 0, 6.2, 'c4c8c4', t=0.2)
front(leaves[4][0], leaves[4][1] - 0.1, 0, 6.2, 'bcc0bc', t=0.5)              # the last leaf slid over its neighbour
front(leaves[5][0], leaves[5][1], 0, 6.2, '25292b', t=0.05)                     # the open bay, dark inside
front(leaves[0][0], leaves[5][1], 6.2, 6.6, '8e928c', t=0.6)                   # the door track

# the maintenance hangar: tall and wide, its big sliding doors under a deep header, one door partly open
M0, M1, MH, DH = 58, 130, 22, 17
abox(XR, XR + 60, 0, MH, M0, M1, 'c9ccc6')
front(M0 - 0.2, M1 + 0.2, MH - 0.6, MH + 0.3, '9aa09c', t=0.3)                 # the roof edge
front(M0 + 1, M1 - 1, DH, DH + 0.7, '858a86', t=0.8)                           # the door track
doors = [(M0 + 1 + 14 * i, M0 + 15 + 14 * i) for i in range(5)]
for i, (z0, z1) in enumerate(doors):
    if i != 3:
        front(z0 + 0.1, z1 - 0.1, 0, DH, 'b8bdb9', t=0.3)
        front(z0 + 6.9, z0 + 7.1, 0.5, DH - 0.5, 'a5aaa6', t=0.35)            # a panel seam down each door
front(doors[3][0] + 7, doors[4][0] + 6.9, 0, DH, 'b0b5b1', t=0.75)            # the fourth door slid half across the fifth
front(doors[3][0], doors[3][0] + 7, 0, DH, '222629', t=0.05)                   # the gap, dark inside
tl = doors[3][0] + 3.5                        # glimpsed in the gap, the tail of an aircraft in for maintenance
front(tl - 0.2, tl + 0.2, 3.6, 9.4, 'd8dad6', t=0.1)                           # its fin, tailplane and tail cone, seen
front(tl - 3.1, tl + 3.1, 9.4, 9.7, 'd8dad6', t=0.1)                           # from behind
front(tl - 0.7, tl + 0.7, 3.0, 4.0, 'c8cac6', t=0.1)

# the low workshop and office block along both sides of the maintenance hangar
for z0, z1 in ((6, M0), (M1, 190)):
    abox(XR, XR + 14, 0, 6.2, z0, z1, 'ddd3bd')
    front(z0 - 0.1, z1 + 0.1, 5.7, 6.5, 'b3a991', t=0.2)                       # the parapet band
for z in (136, 147, 158, 170, 181):                                           # its windows, frames and sills
    front(z - 0.1, z + 2.1, 3.4, 4.8, 'f0ece2', t=0.08)
    front(z, z + 2.0, 3.5, 4.7, '3b4a55', t=0.1)
for z in (141, 164):
    front(z, z + 2.0, 1.1, 2.3, 'f0ece2', t=0.08)
    front(z + 0.1, z + 1.9, 1.2, 2.2, '3b4a55', t=0.1)
front(133, 137.5, 0, 4.2, 'a7aaa6', t=0.12)                                    # a roller door
front(152, 153.2, 0, 2.2, '4e5e52', t=0.1)                                     # the staff door
for z in (145, 175):                                                           # air conditioners on brackets
    front(z, z + 1.0, 5.0, 5.6, 'e8e8e2', t=0.4)
for dz, col in ((154.2, '2f5d8a'), (155.0, '2f5d8a'), (154.6, '3b3f44')):     # oil drums by the door
    x, _, z = G(XR - 0.5 - (0.6 if col == '3b3f44' else 0), 0, dz)
    cyl(x, z, 0.3, 0, 0.88, col)

# the equipment area along the fronts, everything parked in line and square to the grid
GX = XR - 8                                   # the parking line, 8 m out from the fronts
fb = -8                                       # the fuel bowser, parked along the fronts: cab, then tank
abox(GX - 1.2, GX + 1.2, 0.6, 2.9, fb, fb + 2.2, 'b04a3a')
abox(GX - 1.21, GX + 1.21, 1.7, 2.6, fb + 0.1, fb + 0.9, '2c3a44')             # the windscreen and side windows
abox(GX - 1.1, GX + 1.1, 0.6, 1.0, fb + 2.2, fb + 8.4, '3a3d40')              # the chassis
rod(G(GX, 1.95, fb + 2.4), G(GX, 1.95, fb + 8.2), 1.05, 'e6e6e0', seg=20)     # the tank
for dz in (0.8, 5.6, 7.2):
    rod(G(GX - 1.1, 0.5, fb + dz), G(GX + 1.1, 0.5, fb + dz), 0.5, '242424', seg=14)
tz = 2                                        # the baggage tractor and its two carts, in a train along the fronts
abox(GX - 0.65, GX + 0.65, 0.35, 1.1, tz, tz + 2.6, 'd9a52a')
for dx in (-0.6, 0.6):
    for dz in (0.9, 2.4):
        rod(G(GX + dx, 1.1, tz + dz), G(GX + dx, 1.95, tz + dz), 0.04, '3a3d40')
abox(GX - 0.7, GX + 0.7, 1.95, 2.05, tz + 0.8, tz + 2.5, '3a3d40')
wheels(GX, tz, 0.32, [(dx, dz) for dx in (-0.6, 0.6) for dz in (0.5, 2.1)])
for i in range(2):
    z0 = tz + 3.2 + 3.6 * i
    rod(G(GX, 0.45, z0 - 0.6), G(GX, 0.45, z0), 0.03, '3a3d40')                # the drawbar
    abox(GX - 0.75, GX + 0.75, 0.45, 0.6, z0, z0 + 3.0, '6d7378')             # the bed
    for dx in (-0.7, 0.7):
        for dz in (0.05, 2.95):
            rod(G(GX + dx, 0.6, z0 + dz), G(GX + dx, 1.9, z0 + dz), 0.035, '6d7378')
    abox(GX - 0.8, GX + 0.8, 1.9, 2.0, z0 - 0.05, z0 + 3.05, '6d7378')        # the roof
    abox(GX + 0.68, GX + 0.74, 0.7, 1.85, z0 + 0.1, z0 + 2.9, '2f4a6a')       # a canvas side, drawn down
    wheels(GX, z0, 0.2, [(dx, dz) for dx in (-0.6, 0.6) for dz in (0.4, 2.6)])
sz = 29.5                                     # a set of towed passenger stairs, their top towards the apron
abox(GX - 4.2, GX + 1.6, 0.35, 0.8, sz - 1.1, sz + 1.1, '8c9196')             # the chassis
wheels(GX, sz, 0.3, [(dx, dz) for dx in (-3.6, 1.0) for dz in (-1.0, 1.0)])
for dz in (-0.75, 0.75):
    rod(G(GX + 1.4, 0.8, sz + dz), G(GX - 2.8, 3.1, sz + dz), 0.09, 'c9ccce')      # the stringers
    rod(G(GX + 1.4, 1.8, sz + dz), G(GX - 2.8, 4.1, sz + dz), 0.035, 'e8e8e2')     # the handrails
    rod(G(GX - 2.8, 4.1, sz + dz), G(GX - 4.1, 4.1, sz + dz), 0.035, 'e8e8e2')
abox(GX - 4.1, GX - 2.8, 3.0, 3.15, sz - 0.8, sz + 0.8, 'c9ccce')             # the top platform
for i in range(8):
    x, y = GX + 1.2 - 0.52 * i, 0.95 + 0.29 * i
    abox(x - 0.2, x + 0.1, y, y + 0.05, sz - 0.75, sz + 0.75, 'b8bcbf')       # the treads
gz = 20.5                                     # the ground power unit on its trailer, its cable coiled on top
abox(GX - 0.6, GX + 0.6, 0.45, 1.6, gz, gz + 2.1, 'd07a2a')
abox(GX - 0.62, GX + 0.62, 0.8, 1.2, gz + 0.3, gz + 1.0, '3a3d40')            # a louvred grille
wheels(GX, gz, 0.25, [(dx, dz) for dx in (-0.55, 0.55) for dz in (0.4, 1.7)])
rod(G(GX, 0.5, gz), G(GX, 0.35, gz - 1.1), 0.03, '3a3d40')                    # the towbar
GLOW.append((box(-1500, 600, -20, 700, 300, 305, 'a9d0f0'), 'a9d0f0', 1.0))

# ---------------------------------------------------------------------------------------------------------------------
# the aircraft: a Dash 8-100 to its real dimensions. 22.25 m long, a 2.69 m tube with its floor about 1 m up; the
# wing, 25.9 m across, sits on top; the engines hang under it 3.94 m out, their four-bladed propellers 3.96 m across
# at rest; the main gear folds into the nacelles, 7.95 m behind the nose gear; a T-tail 7.5 m high with a dorsal fillet
L, NOSE, TAIL = 22.25, 3.8, 15.6


def section(X):
    """The fuselage at X: its bottom, top and half-width. The nose is a long slim taper over its last 3.8 m to a
    pointed tip a quarter of the way up the barrel, its belly nearly straight, its top raked down from the windscreen;
    the tail sweeps up from under."""
    if X < NOSE:
        t = X / NOSE
        return C - R + 0.7 * (1 - t) ** 1.8, C + R - 1.93 * (1 - t) ** 1.4, 0.03 + (R - 0.03) * t ** 0.8
    if X > TAIL:
        u = (X - TAIL) / (L - TAIL)
        return 1.0 + 2.2 * u ** 1.4, C + R - 0.2 * u ** 2, R * (1 - 0.8 * u)
    return C - R, C + R, R


N = 32
stations = [0.02] + [NOSE * (i / 16) ** 1.3 for i in range(1, 17)] + [NOSE + 0.5 * i for i in range(1, int((TAIL - NOSE) / 0.5) + 1)] + \
           [TAIL + (L - TAIL) * i / 10 for i in range(1, 11)]
ANG = [2 * math.pi * j / N for j in range(N)]
rings = []
for X in stations:
    yb, yt, w = section(X)
    rings.append([A(X, (yb + yt) / 2 + (yt - yb) / 2 * math.cos(a), -w * math.sin(a)) for a in ANG])


def skin(i, j):
    """The livery and glazing: a small windscreen set far back on the raked top of the nose, flat angular panes in
    dark frames; a small cockpit side window each side; a stripe above the cabin windows, a grey belly."""
    X = (stations[i] + stations[i + 1]) / 2
    phi = math.degrees(ANG[j]) + 180 / N
    phi = min(phi, 360 - phi)                                             # from the top, either side
    if 2.65 < X < 3.3 and any(a < phi < b for a, b in ((6, 27), (33, 52))):
        return GLASS
    if 3.4 < X < 3.72 and 57 < phi < 68:
        return GLASS
    if 2.5 < X < 3.78 and phi < 71:
        return FRAME
    if 58 < phi < 66 and X > NOSE + 0.2:
        return STRIPE
    return BELLY if phi > 138 else WHITE


tube(rings, skin)


def on_nose(X, phi, out=0.015):
    """A point on the nose's skin at station X, `phi` degrees round from the top (positive: the left side), standing
    `out` proud of it."""
    yb, yt, w = section(X)
    a = math.radians(phi)
    k = 1 + out / max(w, 0.05)
    return A(X, (yb + yt) / 2 + (yt - yb) / 2 * math.cos(a) * k, -w * math.sin(a) * k)


for sd in (-1, 1):                                                        # the windscreen: two flat panes a side
    for (x0, x1), (p0, p1) in (((2.7, 3.25), (6, 26)), ((2.75, 3.3), (33, 51)), ((3.42, 3.7), (57, 67))):
        slab([on_nose(x0, sd * p0), on_nose(x1, sd * p0), on_nose(x1, sd * p1), on_nose(x0, sd * p1)], 0.01, GLASS)
for i in range(13):                                                       # the cabin windows down the near side
    X = 5.4 + 0.76 * i
    if abs(X - 7.0) > 0.45:                                               # none in the propeller's plane
        mesh([[A(X + 0.125 * math.cos(a), 2.55 + 0.175 * math.sin(a), -R - 0.01) for a in ANG[::2]]], GLASS)

slab([A(16.6, 3.55, 0), A(20.9, 3.6, 0), A(21.6, 7.35, 0), A(19.7, 7.35, 0)], 0.26, WHITE)          # the fin
slab([A(14.0, 3.66, 0), A(16.7, 3.56, 0), A(17.5, 4.7, 0)], 0.2, WHITE)                             # its dorsal fillet
for sd in (-1, 1):                                                                                   # the T-tail
    slab([A(19.6, 7.4, 0), A(21.5, 7.4, 0), A(21.9, 7.4, sd * 3.9), A(20.9, 7.4, sd * 3.9)][::sd], 0.14, WHITE)


def wing_ring(Z):
    """The wing's section at span Z: constant chord inboard of the engines, tapering outboard, a little dihedral."""
    o = max(0.0, abs(Z) - 3.94) / 9.0
    c, le, yb = 2.6 - 1.25 * o, 8.6 + 0.3 * o, 3.62 + 0.35 * o
    t = 0.16 * c * (1 - 0.3 * o)
    pts = [(le, yb + 0.45 * t), (le + 0.06 * c, yb + 0.85 * t), (le + 0.35 * c, yb + t), (le + c, yb + 0.4 * t),
           (le + c, yb + 0.32 * t), (le + 0.45 * c, yb), (le + 0.06 * c, yb + 0.1 * t)]
    return [A(x, y, Z) for x, y in pts]


tube([wing_ring(Z) for Z in (-12.95, -3.94, 0, 3.94, 12.95)], 'e2e5e4')

EZ, EY, PX = -3.94, 2.95, 7.0                 # the near engine: span position, axis height, propeller plane
nac = [(7.1, 2.95, 0.44, 0.44), (7.6, 2.95, 0.56, 0.5), (8.6, 3.0, 0.8, 0.55), (11.4, 3.0, 0.8, 0.55),
       (13.2, 3.45, 0.2, 0.25)]
for z0 in (EZ, -EZ):
    tube([[A(X, yc + hy * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)),
             z0 + hz * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a))) for a in (2 * math.pi * j / 20 for j in range(20))]
          for X, yc, hy, hz in nac], 'e6e8e6')
    blob(*A(PX + 0.15, EY - 0.42, z0), 0.08, 0.07, 0.22, '2a2d30')          # the intake lip under the spinner
    rod(A(PX + 0.12, EY, z0), A(PX - 0.7, EY, z0), 0.34, 'e9ebea', r2=0.04)  # the spinner
    for b in (45, 135, 225, 315):                                        # four blades, feathered, yellow tips
        d = (math.cos(math.radians(b)), math.sin(math.radians(b)))
        for s0, s1, col in ((0.3, 1.83, BLACK), (1.83, 1.98, YELLOW)):
            w0, w1 = 0.14 * (1 - 0.4 * s0 / 1.98), 0.14 * (1 - 0.4 * s1 / 1.98)
            mesh([[A(PX - w0, EY + d[0] * s0, z0 + d[1] * s0), A(PX + w0, EY + d[0] * s0, z0 + d[1] * s0),
                   A(PX + w1, EY + d[0] * s1, z0 + d[1] * s1), A(PX - w1, EY + d[0] * s1, z0 + d[1] * s1)]], col)

# the main gear out of the nacelles and the nose gear under the cockpit, each on its chocks
for X, Z, r, w, top in ((9.95, EZ, 0.42, 0.25, 2.3), (9.95, -EZ, 0.42, 0.25, 2.3), (2.0, 0, 0.28, 0.16, 1.4)):
    rod(A(X, r, Z), A(X, top, Z), 0.08 if r > 0.3 else 0.05, GREY)
    rod(A(X, r, Z - w - 0.04), A(X, r, Z + w + 0.04), 0.04, GREY)
    for sd in (-1, 1):
        z0, z1 = Z + sd * 0.03, Z + sd * (w + 0.03)
        rod(A(X, r, z0), A(X, r, z1), r, '242424', seg=20)
        for f in (-1, 1):                                                 # a chock before and behind each wheel
            x0, x1 = X + f * (r + 0.05), X + f * (r + 0.3)
            lo = [A(x0, 0, z0), A(x1, 0, z0), A(x0, r * 0.55, z0)]
            hi = [A(x0, 0, z1), A(x1, 0, z1), A(x0, r * 0.55, z1)]
            mesh([lo, hi] + [(lo[i], lo[(i + 1) % 3], hi[(i + 1) % 3], hi[i]) for i in range(3)], YELLOW)

# the passenger door, forward on the left just behind the cockpit, open: a doorway 0.75 x 1.65 m with rounded corners,
# its sill at cabin floor height, in a light frame, dark inside but for the pale curtain and lining at its aft side. It
# is an airstair door as wide as the doorway: hinged at its sill, it has folded down and out, its lower section unfolded,
# into a 2 m flight at a gentle rise, and hangs there on its hinge and cables, its bottom edge a hand's breadth clear of
# the concrete, nothing touching the ground; its inner face five deep boxed steps, its curved outer skin the stair's
# sides, thin handrails rising from the lower steps to the door frame


def hull(Y):
    """The skin's offset out to the left side at height Y (negative Z)."""
    return -math.sqrt(R * R - (Y - C) ** 2)


def doorway(half, y0, y1, r, off, cols):
    """A patch on the left of the hull shaped like a doorway with rounded corners, `off` proud of the skin: its
    stations DX-half to DX+half split at the stations in `cols` [(x_to, colour), ...]."""
    ys = [y0 + (y1 - y0) * i / 24 for i in range(25)]

    def span(y):
        d = max(0.0, r - (y - y0), r - (y1 - y))
        inset = r - math.sqrt(max(0.0, r * r - d * d))
        return DX - half + inset, DX + half - inset
    faces = {}
    for a, b in zip(ys, ys[1:]):
        (a0, a1), (b0, b1) = span(a), span(b)
        lo_a, lo_b = a0, b0
        for x_to, col in cols:
            hi_a, hi_b = min(x_to, a1), min(x_to, b1)
            if hi_a > lo_a and hi_b > lo_b:
                faces.setdefault(col, []).append((A(lo_a, a, hull(a) - off), A(hi_a, a, hull(a) - off),
                                                  A(hi_b, b, hull(b) - off), A(lo_b, b, hull(b) - off)))
            lo_a, lo_b = max(lo_a, hi_a), max(lo_b, hi_b)
    for col, f in faces.items():
        mesh(f, col)


DX, SILL, HEAD, DW = 4.6, 1.3, 2.95, 0.375     # the doorway's centre station, sill and head heights, half its width
doorway(DW + 0.05, SILL - 0.05, HEAD + 0.05, 0.19, 0.008, [(DX + 1, 'c4c8ca')])                  # the frame
doorway(DW, SILL, HEAD, 0.14, 0.012, [(DX + 0.12, '15191d'), (DX + 1, 'b8b0a0')])               # inside, the curtain
S = Vector((hull(SILL) - 0.02, SILL))          # the airstair's hinge at the sill and its free end (Z, Y), hanging
F = Vector((S.x - math.sqrt(2.0 ** 2 - (SILL - 0.2) ** 2), 0.2))   # so its lowest edge clears the ground by ~10 cm
d = (F - S).normalized()
up = Vector((d.y, -d.x))                       # square to the stair's line, up and outwards: the steps' side
for xs in (DX - DW + 0.03, DX + DW - 0.03):    # its sides: the door's curved skin and frame, seen edge on
    top = [S + (F - S) * i / 8 + up * 0.04 for i in range(9)]
    bot = [S + (F - S) * i / 8 - up * (0.1 + 0.12 * math.sin(math.pi * i / 8)) for i in range(9)]
    slab([A(xs, p.y, p.x) for p in top + bot[::-1]], 0.05, 'dfe2e0')
for i in range(1, 6):                          # five boxed steps standing proud of the sides, one solid block each
    p = S + (F - S) * (i - 0.1) / 4.9 + up * 0.18    # evenly spaced, the last at the free end
    abox(DX - DW + 0.04, DX + DW - 0.04, p.y - 0.2, p.y, p.x, p.x + 0.33, '6e7478', A)
for xs in (DX - DW - 0.03, DX + DW + 0.03):    # the handrails, from the lower steps up to the door frame
    b = S + (F - S) * 0.75 + up * 0.2
    rod(A(xs, b.y, b.x), A(xs, b.y + 0.95, b.x), 0.018, 'c8ccd0')
    rod(A(xs, b.y + 0.95, b.x), A(xs, 2.35, hull(2.35) - 0.03), 0.018, 'c8ccd0')
    rod(A(xs, 1.95, hull(1.95) - 0.02), A(xs, S.y + (F.y - S.y) * 0.4, S.x + (F.x - S.x) * 0.4), 0.008, '8a8d90')


# the stand round the turnaround. A compact ground power unit stands on the concrete off the nose on the right, a
# little ahead of it, lengthwise to the aircraft: a visible black chassis on four chunky pneumatic tyres carrying a
# white box body with rounded top edges and a lid seam; on the end facing the visitor a dark control panel with three
# round gauges and a small display, vent louvres down its side, the towbar folded up at its far end, and a hook on its
# side with the spare cable coiled on it. One thick black cable drops from the coil to the concrete, runs along the
# ground in a loose curve towards the nose, outboard of the nose-wheel chocks, and rises in a short run into the small
# ground power receptacle panel on the lower right of the nose, just behind the nose gear bay. A cone on the ground
# under each wingtip and behind the tail. Aft of the left wing, beside the airstair, a baggage tug with two carts,
# staged for the hold door aft on the left
GX0, GX1, GZ = -1.2, 0.6, 1.5                 # the power unit's length along the aircraft and its line
for dz in (-0.44, 0.44):                                                            # the black chassis: side rails
    abox(GX0 + 0.05, GX1 - 0.05, 0.2, 0.34, GZ + dz - 0.04, GZ + dz + 0.04, '1f2123', A)
abox(GX0 + 0.1, GX1 - 0.1, 0.24, 0.38, GZ - 0.4, GZ + 0.4, '1f2123', A)
for x in (GX0 + 0.32, GX1 - 0.32):                                                  # four chunky pneumatic tyres
    for sd in (-1, 1):
        rod(A(x, 0.21, GZ + sd * 0.42), A(x, 0.21, GZ + sd * 0.6), 0.21, '232323', seg=18)
        rod(A(x, 0.21, GZ + sd * 0.58), A(x, 0.21, GZ + sd * 0.61), 0.09, '9ea2a0')  # their hubs
abox(GX0, GX1, 0.38, 0.98, GZ - 0.5, GZ + 0.5, 'eceeea', A)                          # the white body
for dz in (-0.44, 0.44):                                                            # its rounded top edges
    rod(A(GX0, 0.96, GZ + dz), A(GX1, 0.96, GZ + dz), 0.06, 'eceeea')
abox(GX0 + 0.02, GX1 - 0.02, 0.98, 1.03, GZ - 0.44, GZ + 0.44, 'eceeea', A)
abox(GX0 - 0.012, GX1 + 0.012, 0.84, 0.86, GZ - 0.512, GZ + 0.512, '7b807e', A)       # the lid seam
abox(GX0 - 0.02, GX0, 0.45, 0.8, GZ - 0.38, GZ + 0.38, '2a2e31', A)                 # the control panel, facing us:
for dz in (-0.22, -0.02, 0.18):                                                     # three round gauges
    x, yy, z = A(GX0 - 0.02, 0.7, GZ + dz)
    blob(x, yy, z, 0.05, 0.05, 0.05, 'e8e6dc')
abox(GX0 - 0.03, GX0 - 0.02, 0.52, 0.6, GZ - 0.2, GZ + 0.12, '7fb08a', A)          # and a small display
for n in range(6):                                                                  # vent louvres down its side
    y = 0.46 + 0.055 * n
    abox(GX0 + 0.45, GX0 + 1.15, y, y + 0.025, GZ - 0.52, GZ - 0.5, '3f4346', A)
for dz in (-0.3, 0.3):                                                              # the towbar folded up at its far end
    rod(A(GX1 + 0.04, 0.3, GZ + dz), A(GX1 + 0.08, 0.95, GZ + dz * 0.15), 0.028, '1f2123')
rod(A(GX1 + 0.08, 0.95, GZ - 0.05), A(GX1 + 0.08, 0.95, GZ + 0.05), 0.04, '1f2123')  # its eye
rod(A(GX1 - 0.35, 0.9, GZ - 0.5), A(GX1 - 0.35, 0.9, GZ - 0.64), 0.025, '1f2123')  # the cable hook, the spare cable
coil = [A(GX1 - 0.35 + 0.2 * math.sin(a), 0.7 + 0.2 * math.cos(a), GZ - 0.64) for a in ANG[::2]]
for q0, q1 in zip(coil, coil[1:] + coil[:1]):
    rod(q0, q1, 0.035, '1c1d1f')
RX = 2.45                                     # the receptacle panel: lower right of the nose, behind the nose gear bay
rp = [on_nose(x, ph, 0.01) for x, ph in ((RX - 0.09, -128), (RX + 0.09, -128), (RX + 0.09, -142), (RX - 0.09, -142))]
slab(rp, 0.02, '3a3d40')
plug = Vector(on_nose(RX, -135, 0.02))
knots = [Vector(A(GX1 - 0.35, 0.52, GZ - 0.66)), Vector(A(GX1 - 0.2, 0.04, GZ - 0.85)),    # down off the coil,
         Vector(A(GX1 + 0.5, 0.04, GZ - 0.6)), Vector(A(1.3, 0.04, 1.05)),                 # a loose curve along the
         Vector(A(2.2, 0.04, 0.95)), Vector(A(2.45, 0.45, 0.85)),                           # ground, and up
         plug + Vector((0, -0.12, 0))]
for i in range(len(knots) - 1):                                                    # the thick black cable, smoothed
    k0, k1, k2, k3 = knots[max(i - 1, 0)], knots[i], knots[i + 1], knots[min(i + 2, len(knots) - 1)]
    pts = [0.5 * (2 * k1 + (k2 - k0) * t + (2 * k0 - 5 * k1 + 4 * k2 - k3) * t * t + (3 * k1 - k0 - 3 * k2 + k3) * t ** 3)
           for t in (j / 6 for j in range(7))]
    for q0, q1 in zip(pts, pts[1:]):
        rod(tuple(q0), tuple(q1), 0.035, '1c1d1f')
rod(tuple(plug + Vector((0, -0.12, 0))), tuple(plug), 0.05, '6d7378')             # its plug, pushed home
for X, Z in ((9.9, 13.4), (9.9, -13.4), (23.6, 0)):                               # the cones
    x, _, z = A(X, 0, Z)
    box(x - 0.2, x + 0.2, 0, 0.03, z - 0.2, z + 0.2, '1c1d1f')
    cyl(x, z, 0.16, 0.03, 0.72, 'e8641e', r2=0.03)
    cyl(x, z, 0.108, 0.3, 0.44, 'f2f2ee', r2=0.083)
BX, BZ = 0.0, -8.3                                                                # the baggage train's place and line
abox(BX + 12.0, BX + 14.6, 0.35, 1.1, BZ - 0.65, BZ + 0.65, 'd9a52a', A)                    # the tug
abox(BX + 13.6, BX + 13.75, 1.1, 1.6, BZ - 0.55, BZ + 0.55, '3a3d40', A)                    # its seat back
for dx in (BX + 12.2, BX + 14.4):
    for dz in (-0.6, 0.6):
        rod(A(dx, 1.1, BZ + dz), A(dx, 1.95, BZ + dz), 0.035, '3a3d40')
abox(BX + 12.1, BX + 14.5, 1.95, 2.05, BZ - 0.7, BZ + 0.7, '3a3d40', A)                     # its roof
wheels(0, BZ, 0.32, [(x, dz) for x in (BX + 12.5, BX + 14.1) for dz in (-0.6, 0.6)], F=A)
for i in range(2):                                                                # the carts, canvas drawn down
    x0 = BX + 15.2 + 3.6 * i
    rod(A(x0 - 0.6, 0.45, BZ), A(x0, 0.45, BZ), 0.03, '3a3d40')                   # the drawbar
    abox(x0, x0 + 3.0, 0.45, 0.6, BZ - 0.75, BZ + 0.75, '6d7378', A)
    for dx in (0.05, 2.95):
        for dz in (-0.7, 0.7):
            rod(A(x0 + dx, 0.6, BZ + dz), A(x0 + dx, 1.9, BZ + dz), 0.035, '6d7378')
    abox(x0 - 0.05, x0 + 3.05, 1.9, 2.0, BZ - 0.8, BZ + 0.8, '6d7378', A)
    abox(x0 + 0.1, x0 + 2.9, 0.7, 1.85, BZ - 0.74, BZ - 0.68, '2f4a6a', A)
    wheels(0, BZ, 0.2, [(x0 + dx, dz) for dx in (0.4, 2.6) for dz in (-0.6, 0.6)], F=A)

# ---------------------------------------------------------------------------------------------------------------------
def captain(foot, heading, look, pitch):
    """The kit's wooden mannequin as a woman of average build: body turned to face `heading` (world direction), her
    clipboard held at her waist in her left hand, her right arm at her side, head towards `look` and tipped up by
    `pitch` degrees; her hair tied back in a low bun."""
    x, y0, z = foot
    before = set(k.scene.objects)
    W = k.WOOD

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def P(x, y, ahead):
        """A point in her own frame (x to her left, y up, `ahead` in front of her), before she is turned."""
        return (x, y, -ahead)

    blob(*P(0, 1.2, 0), 0.17, 0.17, 0.105, W)                               # chest, waist, pelvis
    blob(*P(0, 1.03, 0), 0.135, 0.12, 0.095, W)
    blob(*P(0, 0.91, 0), 0.165, 0.1, 0.11, W)
    for sd, ahead in ((-1, 0.0), (1, 0.06)):                                # her weight on her right leg
        limb(P(sd * 0.09, 0.86, 0), P(sd * 0.1, 0.47, ahead / 2), 0.062)
        limb(P(sd * 0.1, 0.47, ahead / 2), P(sd * 0.11, 0.08, ahead), 0.047)
        blob(*P(sd * 0.11, 0.045, ahead + 0.04), 0.042, 0.042, 0.1, W)
    limb(P(0, 1.36, 0), P(0, 1.44, 0), 0.034)
    limb(P(-0.18, 1.33, 0), P(-0.2, 1.06, -0.01), 0.042)                    # the right arm hanging at her side
    limb(P(-0.2, 1.06, -0.01), P(-0.2, 0.82, 0.02), 0.035)
    blob(*P(-0.2, 0.77, 0.025), 0.032, 0.055, 0.042, W)
    hand = P(0.13, 0.99, 0.24)                                              # the left forearm forward to the clipboard
    limb(P(0.18, 1.33, 0), P(0.21, 1.06, 0.0), 0.042)
    limb(P(0.21, 1.06, 0.0), hand, 0.035)
    blob(*hand, 0.035, 0.05, 0.045, W)
    cc, u = Vector(P(0.01, 1.01, 0.28)), Vector(P(1, 0, 0))                 # the clipboard: tipped up towards her face
    v, n = Vector(P(0, 0.64, 0.77)), Vector(P(0, 0.77, -0.64))
    for col, hw, hl, t0, t1 in (('7a5334', 0.115, 0.16, -0.004, 0.004), ('f4f2ea', 0.1, 0.13, 0.004, 0.007)):
        c = [cc + a * hw * u + b * hl * v for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        lo, hi = [p + t0 * n for p in c], [p + t1 * n for p in c]
        mesh([lo[::-1], hi] + [(lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]) for i in range(4)], col)
    clip = cc + 0.14 * v + 0.012 * n
    rod(clip - 0.045 * u, clip + 0.045 * u, 0.012, 'c8ccd0')
    a = math.atan2(heading[0], -heading[2])
    m = Matrix.Translation((x, z, y0)) @ Matrix.Rotation(a, 4, 'Z')
    for o in set(k.scene.objects) - before:
        o.data.transform(m)

    hx, hy, hz = x, y0 + 1.54, z                                            # the head, in the world
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    blob(hx, hy, hz, 0.074, 0.1, 0.084, W)
    blob(hx + look[0] * 0.084 * cp, hy - 0.015 + 0.084 * sp, hz + look[2] * 0.084 * cp, 0.02, 0.028, 0.02, W)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.077 * cp, hy + 0.015 + 0.077 * sp, hz + ez * 0.077 * cp, 0.012, 0.012, 0.012, '2a1f16')
    f = Vector((look[0] * cp, sp, look[2] * cp)).normalized()                  # aviator sunglasses: facing her gaze,
    sd = Vector((look[2], 0, -look[0])).normalized()                            # two dark teardrop lenses drooping
    up = sd.cross(f) if sd.cross(f).y > 0 else f.cross(sd)                     # outwards, a thin metal bridge and
    head = Vector((hx, hy, hz))                                                 # temple arms
    inner = []
    for sg in (-1, 1):
        o, c = sd * sg, head + f * 0.088 + sd * sg * 0.035 + up * 0.014
        pts = []
        for i in range(16):
            t = 2 * math.pi * i / 16
            dx = 0.03 * math.cos(t) + (0.008 * -math.sin(t) if math.sin(t) < 0 else 0)
            dy = 0.022 * math.sin(t) if math.sin(t) >= 0 else 0.032 * math.sin(t)
            pts.append(tuple(c + o * dx + up * dy))
        slab(pts, 0.005, '121416')
        inner.append(c - o * 0.028 + up * 0.012)
        rod(tuple(c + o * 0.03 + up * 0.012), tuple(c + o * 0.036 + up * 0.012 - f * 0.1), 0.003, 'b9b4a6')
    rod(tuple(inner[0]), tuple(inner[1]), 0.004, 'b9b4a6')
    blob(hx - look[0] * 0.03, hy + 0.035, hz - look[2] * 0.03, 0.078, 0.08, 0.085, '2a211a')      # her hair
    blob(hx - look[0] * 0.1, hy - 0.03, hz - look[2] * 0.1, 0.045, 0.042, 0.045, '2a211a')        # the bun


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('clipboard', 'aside'), beat
to_cam, left = Vector((-WX, 0, -WZ)).normalized(), Vector((-math.cos(CAM.yaw), 0, math.sin(CAM.yaw)))


def turned(deg):
    """The direction from her towards the camera, swung `deg` degrees to the viewer's left."""
    r = math.radians(deg)
    return tuple(math.cos(r) * to_cam + math.sin(r) * left)


if not EMPTY:
    captain((WX, 0, WZ), turned(-15), turned(40), 12)
    light('AREA', (WX + 0.8, 2.4, WZ - 2.2), 25, aim=(WX, 1.3, WZ), size=1.5)   # a soft fill from the visitor's side


def glow(scene, *_):
    """Just before each pass: the camera sees out to the sky. Before the shaded pass: the sky lit from within, the
    sun hard and near white."""
    scene.camera.data.clip_end = 1200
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
    sun.energy, sun.color = 5.0, k.rgb('fff6e8')[:3]


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.53, 2.4, -0.98))
