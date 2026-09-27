"""Museum, northern-europe theme: the docent under the whale in the great hall, mid-talk to a tour group.

Run by layout.py when THEME is northern-europe. The hall is built first, as it stands with nobody in it; the docent
and then the camera come after (EMPTY=1 in the environment renders the hall without him).

A natural history museum's great hall: a long, tall room of pale stone, its long walls divided into bays by
pilasters, each carrying an arched iron truss across the hall; the trusses hold a barrel roof glazed down its middle.
Along the far wall, bay by bay: tall wooden wall cases of specimens, arched doorways into the side galleries, and bays
with a pair of framed prints on one line over a bench; nothing hangs over a case. The far end wall has the arch into
the next hall, a giraffe on its plinth, tall wall cases and a bank of framed specimen panels, and 7 m up a gallery
across it on iron brackets with more wall cases and panels behind its railing. The floor is laid out the way it is
walked: an aisle along the near side where tours gather, with a bench and an iron meteorite roped off on its plinth;
a row of exhibits broken by cross paths, no two neighbours alike (table cases, glass towers, diorama boxes, a skull in
a glass cube, a horse skeleton on its plinth); the open middle under the whale, with benches, a giant ammonite on its
plinth, more table cases and the information stand by the whale's head; beyond it the big specimens on plinths with
room to walk round (a mounted moose, a reared bear, a fossil slab on an easel, a mammoth skeleton cast on a railed
platform); a row of tall cases; the far aisle. Down the
middle of the hall hangs a fin whale skeleton, 20 m long, about 5 m up, from V pairs of steel cables off four trusses:
a long flat skull with its bowed lower jaws, a short neck, fifteen pairs of ribs, flippers spread from their shoulder
blades, and a spine tapering away to the tail, in a slight dive, the head lower.

The docent, a man in his sixties in a cardigan with a lanyard, stands in the near aisle facing his tour group, the
whale's head overhead beyond the table cases: his left arm raised, pointing up at the skull, a clipboard held flat to
his front in his right hand, looking at the group. The camera is the group, 4 m back from him, low (1.05 m) and turned
35 degrees to the right (camera `right`): the cases, the far wall and the whale run diagonally away to the right, the
skull above and right of his head, the ribs sweeping up to the top left. The level camera is shifted so its horizon
crosses his middle and the picture above it is the hall's height.

Daylight through the skylight, warm and from the upper left, falls in shafts across the hall's far half onto the
whale, the floor and the far wall. The near aisle is in shade but for two shafts through a pair of roof lights on the near
slope: one falls across the docent, his face and raised arm, and the floor round his feet, and a second one from the
light below it in the same slope laying an equal rectangle on the floor in the foreground. The cases are lit
softly from inside, and a soft fill from the group's side keeps his shadow side readable.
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

k.start(31)

# the hall, long along x: the far long wall's face at z ZB, the near one behind the visitor at ZN, the ends at XA, XE
XA, XE, ZN, ZB = -25.0, 45.0, -6.0, 24.0
ZC = (ZN + ZB) / 2                            # the hall's middle line, under the ridge
SPRING, CROWN = 10.0, 16.5                     # where the arches spring off the walls, and their crown
BAY = 5.0                                     # pilasters and trusses every bay, at x = BAY * i
SKY = 5.5                                     # the skylight: the roof within this of the middle line is glass
HALF = (ZB - ZN) / 2
R = (HALF ** 2 + (CROWN - SPRING) ** 2) / (2 * (CROWN - SPRING))   # the arch: a circle through springs and crown
YC = CROWN - R                                # its centre's height
DEEP = 0.7                                    # the truss's depth, outer chord to inner
FLOOR, JOINT, BORDER = 'cdc4b1', 'a39884', '8c806c'
STONE, PIER, MOULD = 'd9d1c0', 'cec5b2', 'bdb29d'
IRON, ROOF, GLAZE = '4e5a54', 'e4ded0', '5e6866'
BONE, BONE2, CABLE = 'ddd1b2', 'cbbd98', '2e3236'
OAK, BRASS = '6e5038', 'b3964a'
GLOW, PANES, SHADED = [], [], []                # lit from within; glass; the shaded pass only (the haze, far joints)
rng = random.Random(31)


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1):
    """A lamp's light at world point `at`, casting no shadow; areas aim at a point."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, False
    if kind == 'AREA':
        data.size = size
    data.volume_factor = 0                    # only the sun lights the haze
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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, col)


def tube(pts, r, col, seg=8):
    """A round tube through world points, radius `r` (one value, or one per point), capped: a rib, a jaw, a cable."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    ps = [Vector((p[0], p[2], p[1])) for p in pts]
    bm, rings, n = bmesh.new(), [], None
    for i, p in enumerate(ps):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(i - 1, 0)]).normalized()
        if n is None:
            n = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        n = (n - t * n.dot(t)).normalized()                                   # carried along, so the tube never twists
        b = t.cross(n)
        rings.append([bm.verts.new(p + rs[i] * (n * math.cos(a) + b * math.sin(a)))
                      for a in (2 * math.pi * j / seg for j in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, col)


def arch_y(z, r=R):
    """The height of an arch of radius `r` (about the roof's centre) over the point z across the hall."""
    return YC + math.sqrt(max(r * r - (z - ZC) ** 2, 0))


# ---------------------------------------------------------------------------------------------------------------------
# the floor: big pale stone squares, a darker border band along the walls. Far down the hall the joints crowd into a
# black smear in the line art, so beyond XF they show in the shaded pass only
XF = 16.0
box(XA, XE, -0.05, 0, ZN, ZB, FLOOR)
for i in range(int(XA / 1.5), int(XE / 1.5) + 1):
    j = box(i * 1.5 - 0.008, i * 1.5 + 0.008, 0, 0.002, ZN, ZB, JOINT)
    if i * 1.5 > XF:
        SHADED.append(j)
for i in range(int(ZN / 1.5), int(ZB / 1.5) + 1):
    box(XA, XF, 0, 0.002, i * 1.5 - 0.008, i * 1.5 + 0.008, JOINT)
    SHADED.append(box(XF, XE, 0, 0.002, i * 1.5 - 0.008, i * 1.5 + 0.008, JOINT))
for z0, z1 in ((ZB - 1.3, ZB - 0.9), (ZN + 0.9, ZN + 1.3)):
    box(XA, XE, 0, 0.003, z0, z1, BORDER)


def wall(z, x0, x1, top, holes, face):
    """A long wall's face at z (facing -z when face is -1), tiled in half-metre squares so the line art sees it as a
    surface, with arched openings `holes` (x0, x1, spring height) cut through it."""
    xs = sorted({*(x0 + 0.5 * i for i in range(int((x1 - x0) / 0.5) + 1)), x1, *(h for a, b, _ in holes for h in (a, b))})
    ys = [0.5 * i for i in range(int(top / 0.5) + 1)] + ([top] if top % 0.5 else [])
    faces = []
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if any(h[0] <= a and b <= h[1] and d <= math.ceil((h[2] + (h[1] - h[0]) / 2) / 0.5) * 0.5 for h in holes):
                continue                                                               # the opening and its arch
            q = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]
            faces.append(q if face < 0 else q[::-1])
    for a, b, s in holes:                                                              # the spandrels over each arch
        m, w = (a + b) / 2, (b - a) / 2
        top = math.ceil((s + w) / 0.5) * 0.5
        arc = [(a, s)] + [(m - w * math.cos(t), s + w * math.sin(t)) for t in (math.pi * i / 16 for i in range(1, 16))] + [(b, s)]
        for p, q in zip(arc, arc[1:]):
            f = [(p[0], p[1], z), (q[0], q[1], z), (q[0], top, z), (p[0], top, z)]
            faces.append(f if face < 0 else f[::-1])
    mesh(faces, STONE)
    for a, b, s in holes:                                                              # each opening's reveal
        m, w = (a + b) / 2, (b - a) / 2
        pts = [(a, 0), (a, s)] + [(m - w * math.cos(t), s + w * math.sin(t)) for t in (math.pi * i / 16 for i in range(1, 16))] + [(b, s), (b, 0)]
        mesh([((p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], z + face * -0.5), (p[0], p[1], z + face * -0.5))
              for p, q in zip(pts, pts[1:])], PIER)


# the far wall's bays, left to right, each between two pilasters: what stands in it
BAYS = {-3: 'case', -2: 'prints', -1: 'case', 0: 'case', 1: 'door', 2: 'case', 3: 'prints', 4: 'case', 5: 'case',
        6: 'door', 7: 'case', 8: 'prints'}
doors = [(BAY * i + 1.3, BAY * i + 3.7, 2.6) for i, what in BAYS.items() if what == 'door']
wall(ZB, XA, XE, SPRING, doors, -1)
wall(ZN, XA, XE, SPRING, [], 1)
for x, s, holes in ((XA, 1, []), (XE, -1, [(ZC - 2.5, ZC + 2.5, 4.2)])):                # the end walls, up under the
    before = set(k.scene.objects)                                                      # vault: built as a long wall,
    wall(0, ZN, ZB, CROWN + 0.3, holes, -1)                                            # then turned to face down
    for o in set(k.scene.objects) - before:                                            # the hall; the far one opens
        o.data.transform(Matrix(((0, s, 0, x), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))   # into the next hall
box(XE, XE + 12, -0.05, 0, ZC - 6, ZC + 6, FLOOR)                                      # the next hall, dimmer: its
box(XE, XE + 12, 7.5, 7.7, ZC - 6, ZC + 6, ROOF)                                       # floor, ceiling, far wall,
box(XE + 12, XE + 12.2, 0, 7.5, ZC - 6, ZC + 6, 'd0c6b2')                              # and a case on it
for z in (ZC - 6, ZC + 6):
    box(XE, XE + 12, 0, 7.5, z - 0.1, z + 0.1, 'd0c6b2')
box(XE + 11.4, XE + 12, 0, 2.2, ZC - 1.8, ZC + 1.2, OAK)
light('AREA', (XE + 6, 7.3, ZC), 400, col='fff0d8', aim=(XE + 6, 0, ZC), size=6)
for i in range(int(XA / BAY) + 1, int(XE / BAY)):                                     # pilasters under every truss
    x = BAY * i
    for z, s in ((ZB, -1), (ZN, 1)):
        box(x - 0.4, x + 0.4, 0, SPRING - 1.1, min(z, z + s * 0.25), max(z, z + s * 0.25), PIER)
        box(x - 0.5, x + 0.5, SPRING - 1.1, SPRING - 0.9, min(z, z + s * 0.4), max(z, z + s * 0.4), MOULD)   # capital
        box(x - 0.5, x + 0.5, 0, 0.3, min(z, z + s * 0.32), max(z, z + s * 0.32), MOULD)                       # plinth
for z, s in ((ZB, -1), (ZN, 1)):                                                       # cornice, string course, skirting
    box(XA, XE, SPRING - 0.3, SPRING, min(z, z + s * 0.45), max(z, z + s * 0.45), MOULD)
    box(XA, XE, 4.4, 4.55, min(z, z + s * 0.08), max(z, z + s * 0.08), MOULD)
    box(XA, XE, 0, 0.18, min(z, z + s * 0.04), max(z, z + s * 0.04), BORDER)

# the roof: a barrel vault resting on the trusses, glazed down its middle but for a solid band over each truss, so
# the sun comes through in shafts; the sky high above lets it through. On the near slope, in every other bay, a pair of
# equal roof lights one above the other with a rib between: the sun through them lays two slanted rectangles side by
# side on the near aisle, the upper light's across the docent, the lower one's in the foreground
zs = [ZN + (ZB - ZN) * i / 56 for i in range(57)]
xs = [XA + 0.625 * i for i in range(int((XE - XA) / 0.625) + 1)]
ROOF_LIGHTS = [(-4.93, -3.86), (-3.32, -2.25)]  # z across the near slope, x 1.25 to 3.75 within every other bay


def glazed(x, z):
    return (abs(z - ZC) < SKY and abs(x - BAY * round(x / BAY)) > 0.7) or (
        1.25 < x % (2 * BAY) < 3.75 and any(z0 < z < z1 for z0, z1 in ROOF_LIGHTS))


roof = mesh([((a, arch_y(c), c), (b, arch_y(c), c), (b, arch_y(d), d), (a, arch_y(d), d))
             for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:]) if not glazed((a + b) / 2, (c + d) / 2)], ROOF)
roof.modifiers.new('thick', 'SOLIDIFY').thickness = 0.3
gz, bars = [ZC - SKY + 2 * SKY * i / 8 for i in range(9)], []
for x in xs[::2]:                                                                      # glazing bars across,
    if not glazed(x, ZC):
        continue
    bars.append(tube([(x, arch_y(z) - 0.03, z) for z in gz], 0.03, GLAZE, seg=6))
for z in gz:                                                                           # and along
    bars.append(rod((XA, arch_y(z) - 0.03, z), (XE, arch_y(z) - 0.03, z), 0.035, GLAZE, seg=6))
for o in bars:
    o.visible_shadow = False                                                           # too fine to shadow the sun
sky = box(XA - 40, XE + 40, CROWN + 6, CROWN + 6.1, ZN - 40, ZB + 40, 'fbf4e4')
sky.visible_shadow = False
GLOW.append((sky, 'fbf4e4', 1.0))

# the trusses: two arched iron chords, the inner one DEEP below the outer, laced with a zigzag of struts
for i in range(int(XA / BAY) + 1, int(XE / BAY)):
    x = BAY * i
    zo = [ZN + (ZB - ZN) * j / 40 for j in range(41)]
    tube([(x, arch_y(z) - 0.12, z) for z in zo], 0.1, IRON, seg=6)
    zi = [z for z in zo if R - DEEP > abs(z - ZC)]
    tube([(x, arch_y(z, R - DEEP), z) for z in zi], 0.09, IRON, seg=6)
    lace = [z for z in zi[::2]]
    for j, (a, b) in enumerate(zip(lace, lace[1:])):
        p, q = (a, arch_y(a) - 0.12), (b, arch_y(b, R - DEEP))
        if j % 2:
            p, q = (a, arch_y(a, R - DEEP)), (b, arch_y(b) - 0.12)
        rod((x, p[1], p[0]), (x, q[1], q[0]), 0.04, IRON, seg=6)


# ---------------------------------------------------------------------------------------------------------------------
# the far wall's contents
def specimen(x, y, z, kind, r):
    """One exhibit on a case shelf at floor y: a skull, a mounted bird, a shell, a long bone, a jar."""
    if kind == 'skull':
        blob(x, y + r * 0.6, z, r, r * 0.6, r * 0.8, 'e4dcc4')
        blob(x - r * 0.9, y + r * 0.35, z, r * 0.7, r * 0.3, r * 0.4, 'e4dcc4')
    elif kind == 'bird':
        rod((x, y, z), (x, y + 0.08, z), 0.01, '3a2a1c')
        blob(x, y + 0.08 + r * 0.5, z, r * 0.6, r * 0.5, r * 0.45, rng.choice(['6a5a48', '3a3a40', 'b8a888', '8a4a2a']))
        blob(x - r * 0.4, y + 0.08 + r * 1.05, z, r * 0.28, r * 0.28, r * 0.28, '4a4038')
    elif kind == 'shell':
        blob(x, y + r * 0.45, z, r, r * 0.45, r * 0.8, rng.choice(['e8c8a8', 'd8b890', 'f0e0d0']))
    elif kind == 'bone':
        rod((x - r * 1.5, y + 0.03, z), (x + r * 1.5, y + 0.03, z), 0.02, 'd8cca8')
        for e in (-1, 1):
            blob(x + e * r * 1.5, y + 0.035, z, 0.035, 0.035, 0.035, 'd8cca8')
    else:
        cyl(x, z, r * 0.6, y, y + r * 2.2, 'c8d4c8')
        blob(x, y + r, z, r * 0.4, r * 0.6, r * 0.4, 'd8c8a0')                        # something pale in spirit


def wall_case(x0, x1, top=2.7):
    """A tall wooden wall case against the far wall, glazed front and sides, three glass shelves of specimens in
    uneven clusters, lit softly from inside its top."""
    z1, z0 = ZB, ZB - 0.7
    box(x0, x1, 0, 0.5, z0, z1, OAK)                                                  # the base cupboard
    box(x0, x1, top, top + 0.25, z0 - 0.03, z1, OAK)                                   # the cornice
    box(x0, x1, 0.5, top, z1 - 0.02, z1, 'e8e2d4')                                     # a pale back board
    for x in (x0, x1):
        box(x - 0.04, x + 0.04, 0.5, top, z0 - 0.04, z0 + 0.04, OAK)
        box(x - 0.03, x + 0.03, 0.5, top, z1 - 0.06, z1, OAK)
    box((x0 + x1) / 2 - 0.03, (x0 + x1) / 2 + 0.03, 0.5, top, z0 - 0.04, z0 + 0.02, OAK)   # the doors' meeting stile
    PANES.append(box(x0 + 0.04, x1 - 0.04, 0.5, top, z0 - 0.01, z0 + 0.01, 'dce8ea'))
    for y in (0.5, 1.2, 1.85)[:3 if top > 2.3 else 2]:
        if y > 0.5:
            PANES.append(box(x0 + 0.05, x1 - 0.05, y - 0.012, y, z0 + 0.05, z1 - 0.05, 'dce8ea'))
        x = x0 + rng.uniform(0.1, 0.3)
        while x < x1 - 0.35:
            kind = rng.choice(['skull', 'skull', 'bird', 'shell', 'bone', 'jar'])
            r = rng.uniform(0.07, 0.14)
            specimen(x + r, y, z0 + rng.uniform(0.25, 0.45), kind, r)
            x += 2 * r + rng.choice([0.08, 0.15, 0.3, 0.55])
    GLOW.append((box(x0 + 0.1, x1 - 0.1, top - 0.03, top - 0.01, z0 + 0.1, z1 - 0.1, 'fff2d8'), 'fff2d8', 3))
    light('AREA', ((x0 + x1) / 2, top - 0.1, (z0 + z1) / 2), 60, col='fff0d8', aim=((x0 + x1) / 2, 0, (z0 + z1) / 2),
          size=x1 - x0 - 0.2)


def prints(x0, x1):
    """A bay with two framed natural history prints on one line, 1.7 m up, and a plain bench beneath them."""
    for cx, w, h in (((x0 * 2 + x1) / 3, 0.9, 1.1), ((x0 + 2 * x1) / 3, 0.9, 1.1)):
        box(cx - w / 2, cx + w / 2, 1.7 - h / 2, 1.7 + h / 2, ZB - 0.05, ZB, '3a2c20')
        box(cx - w / 2 + 0.08, cx + w / 2 - 0.08, 1.7 - h / 2 + 0.08, 1.7 + h / 2 - 0.08, ZB - 0.055, ZB - 0.05, 'ece4cc')
        blob(cx, 1.7, ZB - 0.06, w * 0.28, h * 0.22, 0.01, rng.choice(['8a7a5a', '6a7a60', '9a6a4a']))   # the plate
    b0, b1 = x0 + 1.0, x1 - 1.0
    box(b0, b1, 0.42, 0.47, ZB - 0.85, ZB - 0.45, OAK)
    for x in (b0 + 0.1, b1 - 0.14):
        box(x, x + 0.04, 0, 0.42, ZB - 0.82, ZB - 0.48, '3a3a3a')


def doorway(x0, x1):
    """Through the arched doorway: the side gallery, dimmer, a case against its far wall."""
    z1 = ZB + 6
    box(x0 - 2, x1 + 2, -0.05, 0, ZB, z1, FLOOR)
    box(x0 - 2, x1 + 2, 4.2, 4.4, ZB, z1, ROOF)
    box(x0 - 2, x1 + 2, 0, 4.2, z1, z1 + 0.2, 'd0c6b2')
    for x in (x0 - 2, x1 + 2):
        box(x - 0.1, x + 0.1, 0, 4.2, ZB, z1, 'd0c6b2')
    box(x0 - 0.8, x1 + 0.8, 0, 2.1, z1 - 0.6, z1, OAK)
    PANES.append(box(x0 - 0.75, x1 + 0.75, 0.6, 2.05, z1 - 0.62, z1 - 0.6, 'dce8ea'))
    light('AREA', ((x0 + x1) / 2, 4.0, ZB + 3), 150, col='fff0d8', aim=((x0 + x1) / 2, 0, ZB + 3), size=3)


for i, what in BAYS.items():
    x0, x1 = BAY * i + 0.5, BAY * (i + 1) - 0.5
    if what == 'case':
        wall_case(x0 + 0.35, x1 - 0.35)
    elif what == 'prints':
        prints(x0, x1)
    else:
        doorway(BAY * i + 1.3, BAY * i + 3.7)


# ---------------------------------------------------------------------------------------------------------------------
# the whale: a fin whale skeleton 20 m long, built along u (metres from the snout back to the tail), v across it
# (+ towards the far wall) and h up from its spine; hung down the hall's middle, head to the right, in a slight dive
XS, Y0 = 20.1, 5.0                          # the snout's x; the spine's height at the back of the skull


def at(u, v, h):
    """A point on the whale, in the world."""
    return (XS - u, Y0 + h + 0.05 * (u - 4.6), ZC + v + 0.5 * max(u - 4.6, 0) ** 2 / 15.4 ** 2)


def skull():
    """The skull: a long flat rostrum, triangular seen from above, widening back to the domed cranium and its broad
    eyebrow wings; beneath it the two lower jaws, bowed outward, meeting at the tip."""
    st = [(0.0, 0.06, -0.5, -0.6), (0.6, 0.3, -0.45, -0.62), (1.5, 0.55, -0.38, -0.6), (2.5, 0.8, -0.3, -0.58),
          (3.3, 1.0, -0.18, -0.55), (3.8, 1.2, 0.05, -0.5), (4.15, 1.22, 0.25, -0.45), (4.45, 1.0, 0.3, -0.38),
          (4.7, 0.55, 0.2, -0.28), (4.8, 0.22, 0.1, -0.15)]
    n, rings = 14, []
    for u, w, top, bot in st:
        mid, ring = (top + bot) / 2, []
        for j in range(n):
            t = 2 * math.pi * j / n
            c, s = math.cos(t), math.sin(t)
            ring.append(at(u, w * math.copysign(abs(c) ** 0.6, c), mid + (top - mid) * math.copysign(abs(s) ** 0.8, s)))
        rings.append(ring)
    mesh([(a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]) for a, b in zip(rings, rings[1:]) for j in range(n)]
         + [rings[0][::-1], rings[-1]], BONE2)
    for sd in (-1, 1):
        jaw = [(-0.1, 0.05, -0.66), (0.6, 0.42, -0.8), (1.6, 0.82, -0.92), (2.6, 1.1, -0.94), (3.5, 1.24, -0.86),
               (4.25, 1.15, -0.62)]
        tube([at(u, sd * v, h) for u, v, h in jaw], [0.08, 0.1, 0.12, 0.13, 0.13, 0.14], BONE)


def vertebrae():
    """The spine, snout to tail: 7 short neck bones, 15 with ribs, 15 lumbar with long side processes, then the tail
    tapering to a point, chevron bones under it. Returns the u of every vertebra with ribs."""
    us, u = [], 4.8
    for n, length in ((7, 0.1), (15, 0.3), (15, 0.33), (22, None)):
        for i in range(n):
            ln = length or 0.3 - 0.17 * i / 21
            us.append((u + ln / 2, ln))
            u += ln
    ribbed, tail = [], us[-1][0] - 14.8
    for i, (u, ln) in enumerate(us):
        t = max(0.0, (u - 14.8) / tail)
        r = 0.2 if i < 7 else (0.22 + 0.02 * min(1, (i - 7) / 15) if i < 37 else 0.23 * (1 - t) + 0.05 * t)
        tube([at(u - ln * 0.42, 0, 0), at(u + ln * 0.42, 0, 0)], r, BONE, seg=10)            # the body of the bone
        spine = 0.1 if i < 7 else (0.3 + 0.1 * min(1, (i - 7) / 12) if i < 37 else 0.4 * max(0, 1 - t * 1.6))
        if spine > 0.03:
            rod(at(u, 0, r * 0.8), at(u + 0.12, 0, r + spine), 0.035, BONE, r2=0.02, seg=6)   # the spine on top
        if 22 <= i < 37 or (i >= 37 and t < 0.45):
            reach = 0.55 if i < 37 else 0.5 * (1 - t / 0.45)
            for sd in (-1, 1):
                rod(at(u, sd * r * 0.8, 0), at(u + 0.05, sd * (r + reach), -0.05), 0.03, BONE, r2=0.018, seg=6)
        if i >= 37 and 0.03 < t < 0.7:                                                       # chevron bones
            drop = 0.32 * (1 - t)
            for sd in (-1, 1):
                rod(at(u, sd * 0.05, -r * 0.8), at(u + 0.04, 0, -r - drop), 0.02, BONE, seg=5)
        if 7 <= i < 22:
            ribbed.append(u)
    return ribbed


def ribs(ribbed):
    """Fifteen pairs of ribs, each from its vertebra's side, swept back, arching out and down; the deepest in the
    middle of the chest, the last ones short."""
    shape = [(0.25, 0.05), (0.7, -0.02), (0.95, -0.25), (1.02, -0.55), (0.95, -0.82), (0.78, -1.0)]
    for k_, u in enumerate(ribbed):
        drop = [1.0, 1.4, 1.75, 1.85, 1.9, 1.9, 1.85, 1.75, 1.6, 1.45, 1.3, 1.15, 1.0, 0.85, 0.7][k_]
        wide = [0.9, 1.1, 1.25, 1.3, 1.32, 1.32, 1.3, 1.25, 1.2, 1.12, 1.05, 0.98, 0.9, 0.82, 0.75][k_]
        for sd in (-1, 1):
            tube([at(u + 0.3 * t * t, sd * (0.2 + v * wide), h * drop) for t, (v, h) in
                  ((i / 5, p) for i, p in enumerate(shape))], [0.06, 0.06, 0.055, 0.05, 0.045, 0.04], BONE)


def flippers():
    """Each flipper hangs from its fan-shaped shoulder blade: upper arm, forearm, and four fingers of small bones,
    spread out and a little down, as if swimming."""
    for sd in (-1, 1):
        blade = [(5.2, -0.1), (5.35, 0.12), (5.8, 0.2), (6.25, 0.1), (6.45, -0.15), (5.95, -0.5), (5.75, -0.52)]
        pts = [at(u, sd * 1.15, h) for u, h in blade]
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((p[0], p[2], p[1])) for p in pts])
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, sd * 0.07, 0), verts=[v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        k.obj(bm, BONE2)
        sh, el, wr = at(5.85, sd * 1.2, -0.5), at(5.8, sd * 1.6, -0.8), at(6.0, sd * 2.15, -1.12)
        blob(*sh, 0.13, 0.13, 0.13, BONE)
        rod(sh, el, 0.11, BONE, r2=0.09)
        for dv in (-0.07, 0.07):
            rod((el[0], el[1], el[2] + dv), (wr[0] - dv, wr[1], wr[2]), 0.05, BONE)
        blob(*wr, 0.13, 0.08, 0.1, BONE)
        for f_, (du, dv, dh) in enumerate(((-0.2, 0.62, -0.3), (0.0, 0.75, -0.42), (0.2, 0.7, -0.4), (0.36, 0.52, -0.3))):
            a = wr
            for j in range(4 if f_ in (1, 2) else 3):
                b = at(6.0 + du * (j + 1) / 4, sd * (2.15 + dv * (j + 1) / 4), -1.12 + dh * (j + 1) / 4)
                rod(a, b, 0.035 - 0.005 * j, BONE)
                blob(*b, 0.042 - 0.006 * j, 0.042 - 0.006 * j, 0.042 - 0.006 * j, BONE)
                a = b


skull()
ribbed = vertebrae()
ribs(ribbed)
flippers()

# the cables: a V pair off the inner chord of each of four trusses, down to the skull and the spine
for x in (20.0, 15.0, 10.0, 5.0):
    u = XS - x
    hook = at(u, 0, 0.42 if u > 4.8 else 0.4)
    for dz in (-1.3, 1.3):
        rod((x, arch_y(ZC + dz, R - DEEP) - 0.05, ZC + dz), (hook[0], hook[1], hook[2]), 0.016, CABLE, seg=5)
    blob(*hook, 0.05, 0.05, 0.05, CABLE)

# ---------------------------------------------------------------------------------------------------------------------
# the hall's floor, laid out the way visitors walk it: an aisle along the near side where tours gather; a row of low
# table cases, broken by cross paths; the open middle under the whale with benches and the information stand; the big
# specimens on their plinths beyond it; a row of tall cases; the far aisle along the wall cases
def placed(before, x, z, turn=0, y0=0.0):
    """Swing everything made since `before` (built at the origin, facing +x) round by `turn` degrees (0 = facing +x,
    90 = facing -z, towards the near side) and set it down at (x, y0, z)."""
    m = Matrix.Translation((x, z, y0)) @ Matrix.Rotation(math.radians(-turn), 4, 'Z')
    for o in set(k.scene.objects) - before:
        o.data.transform(m)


def table_case(x0, x1, z0, z1):
    """A low table case: an oak frame on four legs, a shallow box glazed all round with a top sloping up to the back,
    small specimens laid out on pale felt inside."""
    for x in (x0 + 0.06, x1 - 0.06):
        for z in (z0 + 0.06, z1 - 0.06):
            box(x - 0.035, x + 0.035, 0, 0.78, z - 0.035, z + 0.035, OAK)
    box(x0, x1, 0.12, 0.16, z0 + 0.06, z1 - 0.06, OAK)                                  # the stretcher shelf
    box(x0, x1, 0.78, 0.86, z0, z1, OAK)
    box(x0 + 0.05, x1 - 0.05, 0.86, 0.87, z0 + 0.05, z1 - 0.05, 'd8d0bc')
    for x in (x0, x1):
        for z, top in ((z0, 1.0), (z1, 1.2)):
            box(x - 0.025, x + 0.025, 0.86, top, z - 0.025, z + 0.025, OAK)
        rod((x, 1.0, z0), (x, 1.2, z1), 0.02, OAK, seg=6)
    PANES.append(box(x0 + 0.02, x1 - 0.02, 0.86, 1.0, z0 - 0.01, z0 + 0.01, 'dce8ea'))
    lid = box(x0 + 0.02, x1 - 0.02, -0.006, 0.006, 0, z1 - z0, 'dce8ea')
    lid.data.transform(Matrix.Translation((0, z0, 1.0)) @ Matrix.Rotation(math.atan2(0.2, z1 - z0), 4, 'X'))
    PANES.append(lid)
    x = x0 + rng.uniform(0.15, 0.35)
    while x < x1 - 0.3:
        r = rng.uniform(0.05, 0.1)
        specimen(x + r, 0.87, rng.uniform(z0 + 0.2, z1 - 0.2), rng.choice(['shell', 'bone', 'skull', 'shell']), r)
        x += 2 * r + rng.choice([0.06, 0.12, 0.25, 0.4])


def tall_case(x0, x1, z0, z1):
    """A free-standing tall case glazed all round on an oak base, a stepped stand inside with a few mounted animals,
    lit softly from inside its top."""
    box(x0, x1, 0, 0.7, z0, z1, OAK)
    box(x0 - 0.03, x1 + 0.03, 2.1, 2.2, z0 - 0.03, z1 + 0.03, OAK)
    for x in (x0, x1):
        for z in (z0, z1):
            box(x - 0.03, x + 0.03, 0.7, 2.1, z - 0.03, z + 0.03, OAK)
    PANES.append(box(x0 + 0.01, x1 - 0.01, 0.7, 2.1, z0 + 0.01, z1 - 0.01, 'dce8ea'))
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    box(x0 + 0.15, x1 - 0.15, 0.7, 0.95, z0 + 0.15, z1 - 0.15, 'd8d0bc')                # the stepped stand
    box(xm - 0.25, xm + 0.25, 0.95, 1.25, zm - 0.2, zm + 0.2, 'd8d0bc')
    specimen(xm, 1.25, zm, 'bird', 0.2)
    for sx in (-1, 1):
        specimen(xm + sx * (x1 - x0) * 0.3, 0.95, zm + rng.uniform(-0.1, 0.1), rng.choice(['bird', 'skull', 'shell']),
                 rng.uniform(0.1, 0.15))
    GLOW.append((box(x0 + 0.1, x1 - 0.1, 2.07, 2.09, z0 + 0.1, z1 - 0.1, 'fff2d8'), 'fff2d8', 3))


def bench(x0, x1, z0, z1):
    box(x0, x1, 0.42, 0.47, z0, z1, OAK)
    for x in (x0 + 0.1, x1 - 0.14):
        box(x, x + 0.04, 0, 0.42, z0 + 0.03, z1 - 0.03, '3a3a3a')


def plinth(x0, x1, z0, z1, h, col='6a5444'):
    """A plain dark plinth with a lighter moulded top edge."""
    box(x0, x1, 0, h, z0, z1, col)
    box(x0 - 0.03, x1 + 0.03, h - 0.05, h, z0 - 0.03, z1 + 0.03, '8a7258')


def moose(x, z, turn, y0):
    """A mounted bull moose, standing: long legs, a humped shoulder, a long drooping muzzle, broad palmate antlers."""
    before, FUR, LEG, ANT = set(k.scene.objects), '4a3628', '5e4a3a', 'c8b48a'
    for lx in (0.75, -0.75):
        for lz in (-0.24, 0.24):
            rod((lx, 0.05, lz), (lx + 0.05, 0.7, lz), 0.05, LEG)
            rod((lx + 0.05, 0.7, lz), (lx, 1.35, lz), 0.075, LEG)
            blob(lx + 0.03, 0.04, lz, 0.07, 0.04, 0.05, '2a2018')
    blob(0, 1.6, 0, 1.2, 0.42, 0.38, FUR)                                               # the body, the shoulder hump
    blob(0.6, 1.85, 0, 0.5, 0.35, 0.34, FUR)
    rod((0.95, 1.85, 0), (1.35, 1.95, 0), 0.2, FUR, r2=0.14)                            # the neck
    blob(1.5, 1.9, 0, 0.22, 0.17, 0.14, FUR)                                            # the head and long muzzle
    rod((1.55, 1.88, 0), (1.95, 1.66, 0), 0.12, FUR, r2=0.1)
    blob(1.45, 1.66, 0, 0.05, 0.12, 0.04, FUR)                                          # the bell under the throat
    for s in (-1, 1):
        rod((1.4, 2.02, s * 0.1), (1.36, 2.2, s * 0.2), 0.03, FUR)                      # an ear
        rod((1.45, 2.05, s * 0.1), (1.45, 2.12, s * 0.3), 0.035, ANT)                   # the antler: a beam out,
        palm = [(1.45, 2.12, s * 0.3), (1.2, 2.32, s * 0.62), (1.28, 2.5, s * 0.85), (1.52, 2.46, s * 0.9),
                (1.7, 2.3, s * 0.7), (1.62, 2.15, s * 0.4)]
        mesh([palm], ANT)                                                                # a broad palm,
        for p in palm[1:5]:                                                              # tines round its rim
            rod(p, (p[0] + 0.02, p[1] + 0.12, p[2] + s * 0.05), 0.018, ANT)
    blob(-1.18, 1.62, 0, 0.06, 0.08, 0.05, FUR)
    placed(before, x, z, turn, y0)


def bear(x, z, turn, y0):
    """A mounted brown bear reared up on its hind legs, forepaws raised."""
    before, FUR = set(k.scene.objects), '3b2a1e'
    for lz in (-0.2, 0.2):
        rod((0, 0.05, lz), (0.02, 0.9, lz), 0.12, FUR, r2=0.15)
        blob(0.08, 0.05, lz, 0.16, 0.05, 0.09, FUR)
    blob(0.02, 1.25, 0, 0.36, 0.62, 0.42, FUR)                                          # the body, the chest
    blob(0.1, 1.72, 0, 0.3, 0.28, 0.38, FUR)
    blob(0.18, 2.06, 0, 0.17, 0.16, 0.17, FUR)                                          # the head, snout, ears
    rod((0.25, 2.03, 0), (0.42, 1.99, 0), 0.08, FUR, r2=0.06)
    blob(0.44, 1.99, 0, 0.03, 0.03, 0.035, '1a1410')
    for s in (-1, 1):
        blob(0.12, 2.2, s * 0.12, 0.05, 0.05, 0.03, FUR)
        rod((0.12, 1.8, s * 0.33), (0.35, 1.95, s * 0.42), 0.1, FUR, r2=0.08)          # the raised forelegs
        rod((0.35, 1.95, s * 0.42), (0.5, 2.15, s * 0.4), 0.08, FUR)
        blob(0.52, 2.18, s * 0.4, 0.08, 0.08, 0.07, FUR)
    placed(before, x, z, turn, y0)


def mammoth(x, z, turn, y0):
    """A cast of a mammoth skeleton, standing: pillar legs, the high domed skull, the long curling tusks, the spine
    sloping from the shoulders to the hips, the ribs hung under it."""
    before, CASTC, TUSK = set(k.scene.objects), '8a7358', 'e0d4b4'
    for lx, top in ((1.0, 2.35), (-1.05, 2.2)):
        for lz in (-0.42, 0.42):
            rod((lx, 0.08, lz), (lx + 0.04, 1.0, lz), 0.09, CASTC)
            blob(lx + 0.04, 1.0, lz, 0.12, 0.1, 0.12, CASTC)
            rod((lx + 0.04, 1.0, lz), (lx, top, lz * 1.1), 0.12, CASTC, r2=0.1)
            blob(lx + 0.06, 0.06, lz, 0.18, 0.06, 0.16, CASTC)
    spine = [(-1.7, 2.1, 0), (-1.2, 2.55, 0), (-0.3, 2.8, 0), (0.6, 3.05, 0), (1.15, 3.0, 0), (1.5, 2.8, 0)]
    tube(spine, [0.05, 0.1, 0.11, 0.12, 0.11, 0.1], CASTC)
    for lx in [i * 0.2 - 0.6 for i in range(9)]:
        top = 2.8 + 0.25 * (lx + 0.6) / 1.6
        rod((lx, top, 0), (lx - 0.05, top + 0.3 + 0.2 * (lx + 0.6) / 1.6, 0), 0.03, CASTC)   # the spines of the back
        for s in (-1, 1):
            tube([(lx, top - 0.05, s * 0.1), (lx - 0.05, top - 0.25, s * 0.55), (lx - 0.12, top - 0.8, s * 0.65),
                  (lx - 0.18, top - 1.25, s * 0.45)], [0.035, 0.035, 0.03, 0.025], CASTC, seg=6)
    blob(-1.15, 2.4, 0, 0.2, 0.34, 0.55, CASTC)                                         # the pelvis
    for s in (-1, 1):                                                                    # the shoulder blades
        mesh([[(1.05, 2.95, s * 0.35), (0.7, 2.75, s * 0.5), (0.85, 2.1, s * 0.5), (1.1, 2.3, s * 0.45)]], CASTC)
    blob(1.9, 2.9, 0, 0.45, 0.58, 0.42, CASTC)                                          # the skull, domed high,
    blob(1.95, 2.2, 0, 0.3, 0.16, 0.26, CASTC)                                          # the lower jaw
    for s in (-1, 1):
        tube([(2.15, 2.5, s * 0.2), (2.65, 2.0, s * 0.5), (3.2, 1.95, s * 0.7), (3.55, 2.3, s * 0.6),
              (3.5, 2.75, s * 0.3)], [0.12, 0.11, 0.09, 0.07, 0.04], TUSK)
    placed(before, x, z, turn, y0)


def fossil_slab(x, z):
    """A big fossil slab on a leaning steel easel, facing the near side: a grey stone slab with a marine reptile laid
    out on it in lighter bone, sinuous spine, pointed skull, four paddles."""
    before = set(k.scene.objects)
    W2, H2 = 1.3, 0.75
    box(-W2, W2, -H2, H2, -0.08, 0.08, '8e8474')
    RELIEF = 'cfc3a8'
    spine = [(-1.05 + 0.2 * i, 0.12 * math.sin(i * 0.7), -0.1) for i in range(11)]
    tube(spine, [0.02 + 0.03 * math.sin(math.pi * i / 10) for i in range(11)], RELIEF, seg=6)
    blob(1.12, 0.05, -0.09, 0.2, 0.06, 0.02, RELIEF)
    for i in range(1, 7):
        px, py = spine[i][0], spine[i][1]
        for s in (-1, 1):
            rod((px, py, -0.095), (px - 0.05, py + s * 0.14, -0.095), 0.01, RELIEF, seg=5)
    for px, s in ((0.35, 1), (0.35, -1), (-0.45, 1), (-0.45, -1)):
        blob(px - 0.05, s * 0.28, -0.09, 0.12, 0.05, 0.015, RELIEF)
    tilt = Matrix.Rotation(math.radians(-15), 4, 'X')
    for o in set(k.scene.objects) - before:
        o.data.transform(Matrix.Translation((0, 0, 1.25)) @ tilt)
    for s in (-1, 1):                                                                    # the easel: two legs up
        rod((s * 1.0, 0, 0.35), (s * 1.0, 1.25 + H2 * 0.95, -0.15), 0.03, '2e2e2e')        # its back, props behind,
        rod((s * 1.0, 0, -0.1), (s * 1.0, 1.9, 0.2), 0.025, '2e2e2e')                      # a ledge at its foot
    box(-W2, W2, 1.25 - H2 * 0.97 - 0.04, 1.25 - H2 * 0.97, -0.25, -0.05, '2e2e2e')
    placed(before, x, z)


def info_stand(x, z, turn):
    """The information stand: a round foot, a post, a sloping top with a picture of the skeleton on it."""
    before = set(k.scene.objects)
    cyl(0, 0, 0.2, 0, 0.03, '2e2e2e', seg=16)
    cyl(0, 0, 0.035, 0.03, 0.85, '2e2e2e', seg=10)
    for o in (box(-0.28, 0.28, 0.84, 0.88, -0.4, 0.4, '2e2e2e'), box(-0.24, 0.24, 0.88, 0.885, -0.36, 0.36, '2c4a5a')):
        o.data.transform(Matrix.Translation((0, 0, 0.86)) @ Matrix.Rotation(math.radians(30), 4, 'Y')
                         @ Matrix.Translation((0, 0, -0.86)))
    placed(before, x, z, turn)


def ammonite(x, z, r):
    """A giant fossil ammonite standing on edge in a steel cradle on a low plinth, its coiled whorls facing the near
    side."""
    plinth(x - r - 0.2, x + r + 0.2, z - 0.4, z + 0.4, 0.35)
    y = 0.35 + 0.15 + r
    rod((x, y, z - 0.12), (x, y, z + 0.12), r, '9a8a70', seg=24)
    tube([(x + r * (0.9 - 0.12 * t) * math.cos(t), y + r * (0.9 - 0.12 * t) * math.sin(t), z - 0.13)
          for t in (i * 0.3 for i in range(60))], 0.02, 'b8a888', seg=5)
    for sx in (-1, 1):
        rod((x + sx * r * 0.5, 0.35, z), (x + sx * r * 0.5, y - r * 0.8, z), 0.025, '2e2e2e')


def towers(x0, x1, z0, z1):
    """A pair of tall glass towers side by side, each a slim dark plinth under glass 2.2 m high on thin corner posts,
    glass shelves of small specimens, lit from inside its top."""
    w = (x1 - x0) * 0.38
    for a in (x0, x1 - w):
        b, top = a + w, 2.6
        box(a, b, 0, 0.4, z0, z1, '3a302a')
        box(a - 0.02, b + 0.02, top, top + 0.1, z0 - 0.02, z1 + 0.02, '3a302a')
        for x in (a, b):
            for z in (z0, z1):
                box(x - 0.02, x + 0.02, 0.4, top, z - 0.02, z + 0.02, '3a302a')
        PANES.append(box(a + 0.01, b - 0.01, 0.4, top, z0 + 0.01, z1 - 0.01, 'dce8ea'))
        for y in (0.4, 1.0, 1.55, 2.05):
            if y > 0.4:
                PANES.append(box(a + 0.03, b - 0.03, y - 0.01, y, z0 + 0.03, z1 - 0.03, 'dce8ea'))
            r = rng.uniform(0.06, 0.12)
            specimen(a + w / 2 + rng.uniform(-0.1, 0.1), y, (z0 + z1) / 2, rng.choice(['bird', 'skull', 'jar', 'shell']), r)
        GLOW.append((box(a + 0.05, b - 0.05, top - 0.03, top - 0.01, z0 + 0.05, z1 - 0.05, 'fff2d8'), 'fff2d8', 3))


def vitrine(x, z):
    """A glass cube on a plain pale stone pedestal, one big skull inside it."""
    box(x - 0.38, x + 0.38, 0, 0.95, z - 0.38, z + 0.38, 'a89a82')
    box(x - 0.42, x + 0.42, 0.9, 0.95, z - 0.42, z + 0.42, OAK)
    PANES.append(box(x - 0.4, x + 0.4, 0.95, 1.6, z - 0.4, z + 0.4, 'dce8ea'))
    for dx in (-0.4, 0.4):
        for dz in (-0.4, 0.4):
            box(x + dx - 0.012, x + dx + 0.012, 0.95, 1.6, z + dz - 0.012, z + dz + 0.012, BRASS)
    specimen(x, 0.95, z, 'skull', 0.2)


def deer(x, z, turn, y0):
    """A mounted roe deer, standing, head up."""
    before, FUR = set(k.scene.objects), '8a5a36'
    for lx in (0.28, -0.28):
        for lz in (-0.09, 0.09):
            rod((lx, 0, lz), (lx, 0.5, lz), 0.022, FUR)
    blob(0, 0.6, 0, 0.4, 0.17, 0.14, FUR)
    rod((0.3, 0.65, 0), (0.45, 0.95, 0), 0.07, FUR, r2=0.05)
    blob(0.5, 0.98, 0, 0.1, 0.06, 0.06, FUR)
    rod((0.52, 0.97, 0), (0.64, 0.92, 0), 0.04, FUR, r2=0.025)
    for s in (-1, 1):
        rod((0.46, 1.02, s * 0.03), (0.44, 1.12, s * 0.07), 0.018, FUR)
    placed(before, x, z, turn, y0)


def diorama(x0, x1, z0, z1):
    """A big diorama box: a closed oak cabinet on a base, glazed only on its front (towards the near aisle), inside a
    roe deer and two birds on rocky, mossy ground against a plain painted back, lit from inside its top."""
    top, fl = 2.7, 0.7
    box(x0, x1, 0, fl, z0, z1, OAK)
    box(x0, x1, top, top + 0.25, z0, z1, OAK)
    for a, b in ((x0, x0 + 0.1), (x1 - 0.1, x1)):
        box(a, b, fl, top, z0, z1, OAK)
    box(x0, x1, fl, top, z1 - 0.1, z1, OAK)
    box(x0 + 0.1, x1 - 0.1, fl, top, z1 - 0.12, z1 - 0.1, 'a9b3ad')                     # the painted back
    box(x0, x1, top - 0.2, top, z0, z0 + 0.06, OAK)                                    # the lintel over the glass
    PANES.append(box(x0 + 0.1, x1 - 0.1, fl, top - 0.2, z0 + 0.02, z0 + 0.04, 'dce8ea'))
    for i in range(7):                                                                 # the ground: rocks and moss
        blob(rng.uniform(x0 + 0.3, x1 - 0.3), fl + 0.05, rng.uniform(z0 + 0.4, z1 - 0.3), rng.uniform(0.2, 0.45),
             rng.uniform(0.08, 0.25), rng.uniform(0.2, 0.35), rng.choice(['7a7466', '8a8274', '5e6a44', '6e7a50']))
    deer(x0 + (x1 - x0) * 0.45, (z0 + z1) / 2 + 0.1, 80, fl + 0.05)
    for bx in (x0 + 0.5, x1 - 0.6):
        specimen(bx, fl + 0.2, z0 + 0.8, 'bird', 0.14)
    GLOW.append((box(x0 + 0.15, x1 - 0.15, top - 0.03, top - 0.01, z0 + 0.2, z1 - 0.2, 'fff2d8'), 'fff2d8', 3))
    light('AREA', ((x0 + x1) / 2, top - 0.1, (z0 + z1) / 2), 60, col='fff0d8', aim=((x0 + x1) / 2, 0, (z0 + z1) / 2),
          size=x1 - x0 - 0.3)


def horse(x, z, turn, y0):
    """A horse's skeleton standing on its plinth: four jointed legs, the spine arching from the tail over the back to
    the withers, the neck rising to the long skull, ribs hung from the chest."""
    before = set(k.scene.objects)
    for leg in ([(0.62, 0.04), (0.6, 0.35), (0.64, 0.75), (0.56, 1.15), (0.48, 1.4)],
                [(-0.52, 0.04), (-0.55, 0.35), (-0.66, 0.72), (-0.48, 1.02), (-0.6, 1.38)]):
        for lz in (-0.17, 0.17):
            tube([(px, py, lz) for px, py in leg], [0.03, 0.035, 0.035, 0.045, 0.05], BONE, seg=6)
            blob(leg[0][0] + 0.03, 0.03, lz, 0.06, 0.03, 0.05, BONE)
    spine = [(-1.1, 1.05), (-0.8, 1.36), (-0.5, 1.46), (0.0, 1.42), (0.4, 1.5), (0.62, 1.58), (0.8, 1.68), (1.02, 1.98),
             (1.18, 2.12)]
    tube([(px, py, 0) for px, py in spine], [0.02, 0.04, 0.05, 0.05, 0.05, 0.05, 0.045, 0.04, 0.035], BONE, seg=8)
    for lx in [i * 0.1 - 0.35 for i in range(10)]:
        top = 1.43 + 0.08 * max(0, lx) / 0.55
        for s in (-1, 1):
            tube([(lx, top - 0.03, s * 0.05), (lx - 0.03, top - 0.15, s * 0.27), (lx - 0.08, top - 0.5, s * 0.31),
                  (lx - 0.12, top - 0.78 + 0.25 * abs(lx - 0.1), s * 0.17)], 0.016, BONE, seg=5)
    blob(-0.62, 1.36, 0, 0.22, 0.13, 0.2, BONE)                                        # the pelvis
    for s in (-1, 1):                                                                  # the shoulder blades
        mesh([[(0.66, 1.62, s * 0.2), (0.42, 1.52, s * 0.24), (0.5, 1.2, s * 0.24), (0.62, 1.22, s * 0.22)]], BONE)
    blob(1.26, 2.1, 0, 0.13, 0.1, 0.09, BONE)                                          # the skull, long face, jaw
    rod((1.27, 2.08, 0), (1.7, 1.74, 0), 0.085, BONE, r2=0.06)
    rod((1.2, 1.98, 0), (1.66, 1.68, 0), 0.035, BONE)
    placed(before, x, z, turn, y0)


def giraffe(x, z, turn, y0):
    """A mounted giraffe, standing: long legs, the back sloping from the shoulders, the long neck up to the small head
    with its two short horns; tan with darker patches."""
    before, HIDE, SPOT = set(k.scene.objects), 'c89a5c', '7a4a26'
    for lx, top in ((0.55, 2.0), (-0.5, 1.85)):
        for lz in (-0.2, 0.2):
            rod((lx, 0.05, lz), (lx + 0.03, 1.0, lz), 0.045, HIDE)
            rod((lx + 0.03, 1.0, lz), (lx, top, lz), 0.07, HIDE, r2=0.055)
            blob(lx + 0.03, 0.04, lz, 0.07, 0.04, 0.06, '2a2018')
    blob(0.3, 2.15, 0, 0.55, 0.42, 0.33, HIDE)                                         # shoulders, then hips
    blob(-0.35, 1.97, 0, 0.5, 0.36, 0.3, HIDE)
    rod((0.62, 2.35, 0), (1.12, 4.3, 0), 0.2, HIDE, r2=0.09)                          # the neck
    blob(1.18, 4.42, 0, 0.19, 0.12, 0.1, HIDE)                                        # the head and muzzle
    rod((1.25, 4.42, 0), (1.55, 4.28, 0), 0.09, HIDE, r2=0.065)
    for s in (-1, 1):
        rod((1.1, 4.5, s * 0.05), (1.08, 4.66, s * 0.07), 0.025, HIDE)                  # the horns and ears
        rod((1.05, 4.48, s * 0.07), (0.98, 4.55, s * 0.18), 0.02, HIDE)
    rod((-0.82, 2.05, 0), (-0.9, 1.3, 0), 0.02, HIDE)                                  # the tail
    for px, py, sx in ((0.2, 2.3, 0.18), (-0.3, 2.1, 0.16), (0.5, 1.95, 0.14), (-0.55, 1.85, 0.12), (0.78, 3.0, 0.1),
                       (0.95, 3.7, 0.08)):
        for s in (-1, 1):
            blob(px, py, s * (0.34 if px < 0.7 else 0.14), sx, sx * 0.9, 0.02, SPOT)
    placed(before, x, z, turn, y0)


def meteorite(x, z):
    """An iron meteorite the size of an armchair on a low round stone plinth, roped off: a dark, lumpy mass, and a low
    rope sagging between six brass-topped posts round it."""
    cyl(x, z, 0.75, 0, 0.26, '6a5444', seg=24)
    cyl(x, z, 0.78, 0.22, 0.26, '8a7258', seg=24)
    for dx, dy, dz, rx, ry, rz in ((0, 0.5, 0, 0.4, 0.26, 0.32), (0.2, 0.64, 0.06, 0.24, 0.2, 0.22),
                                   (-0.22, 0.44, -0.08, 0.24, 0.18, 0.24), (0.04, 0.72, -0.1, 0.18, 0.14, 0.16)):
        blob(x + dx, dy, z + dz, rx, ry, rz, '5e554a')
    ring = [(x + 1.25 * math.cos(t), z + 1.25 * math.sin(t)) for t in (math.pi / 6 + math.pi * i / 3 for i in range(6))]
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        cyl(a, b, 0.022, 0, 0.9, '3a3632', seg=8)
        cyl(a, b, 0.12, 0, 0.03, '3a3632', seg=12)
        blob(a, 0.92, b, 0.035, 0.035, 0.035, BRASS)
        tube([(a + (c - a) * t, 0.86 - 0.14 * math.sin(math.pi * t), b + (d - b) * t) for t in (i / 6 for i in range(7))],
             0.022, '6a2a2a', seg=6)


def railing(x0, x1, z0, z1):
    """A low brass rail on dark posts round a rectangle."""
    for (a, b) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        n = max(1, round(math.dist(a, b) / 1.3))
        for i in range(n + 1):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            cyl(p[0], p[1], 0.025, 0, 0.95, '3a3632', seg=8)
            cyl(p[0], p[1], 0.08, 0, 0.03, '3a3632', seg=12)
        for y in (0.93, 0.45):
            rod((a[0], y, a[1]), (b[0], y, b[1]), 0.022 if y > 0.5 else 0.012, BRASS, seg=8)


# the row along the near aisle, one exhibit per bay with a cross path at every truss, no two neighbours alike: low
# table cases, a pair of glass towers, a big diorama box, a skull in a glass cube, a horse skeleton on its plinth
ROW = {-4: 'table', -3: 'towers', -2: 'diorama', -1: 'table', 0: 'horse', 1: 'table', 2: 'vitrine', 3: 'horse',
       4: 'diorama', 5: 'towers', 6: 'table', 7: 'vitrine', 8: 'diorama'}
for i, what in ROW.items():
    x0, x1 = BAY * i + 1.0, BAY * (i + 1) - 1.0
    if what == 'table':
        table_case(x0, x1, 3.0, 4.0)
    elif what == 'towers':
        towers(x0 + 0.4, x1 - 0.4, 3.1, 3.9)
    elif what == 'diorama':
        diorama(x0 + 0.2, x1 + 0.2, 2.9, 4.3)
    elif what == 'vitrine':
        vitrine((x0 + x1) / 2, 3.5)
    else:
        plinth(x0 + 0.1, x1 + 0.1, 2.95, 4.05, 0.4)
        horse((x0 + x1) / 2 - 0.2, 3.5, 0, 0.4)
# the near aisle, where tours gather: a bench facing the whale, and the iron meteorite roped off on its plinth
bench(7.0, 8.8, 1.2, 1.6)
meteorite(13.0, -0.6)
# the open middle under the whale: two benches facing it and the information stand by its head
bench(0.8, 3.0, 5.6, 6.0)
bench(9.5, 11.7, 5.6, 6.0)
info_stand(21.8, 6.4, 60)
ammonite(7.6, 9.6, 0.65)                                                             # and low things under it
table_case(20.5, 23.5, 8.6, 9.6)
table_case(31.0, 34.0, 8.6, 9.6)
# the big specimens beyond, each on its plinth, with room to walk round: the moose, the bear, the fossil slab with a
# bench before it, the mammoth cast on a railed platform
plinth(5.0, 8.2, 13.9, 15.5, 0.45)
moose(6.6, 14.7, 70, 0.45)
plinth(10.8, 12.2, 14.0, 15.4, 0.4)
bear(11.5, 14.7, 95, 0.4)
fossil_slab(17.0, 14.6)
bench(15.9, 18.1, 11.9, 12.3)
PX0, PX1, PZ0, PZ1 = 22.5, 29.5, 13.0, 17.0
box(PX0, PX1, 0, 0.25, PZ0, PZ1, '7a6a58')
box(PX0 - 0.03, PX1 + 0.03, 0.2, 0.25, PZ0 - 0.03, PZ1 + 0.03, '8a7258')
mammoth(25.8, 15.0, 100, 0.25)
tall_case(33.0, 34.4, 14.2, 15.6)
tall_case(37.6, 39.0, 14.2, 15.6)
railing(PX0 - 0.5, PX1 + 0.5, PZ0 - 0.5, PZ1 + 0.5)
# the row of tall cases along the far aisle, with cross paths
for i in range(-4, 9):
    if i % 3 == 1:
        continue
    x0, x1 = BAY * i + 1.3, BAY * (i + 1) - 1.3
    tall_case(x0, x1, 18.6, 19.6) if i % 2 else table_case(x0 - 0.3, x1 + 0.3, 18.6, 19.6)


# ---------------------------------------------------------------------------------------------------------------------
# the far end wall, round the arch into the next hall. On the floor left of the arch: a giraffe on its plinth, a tall
# wall case, a bank of framed specimen panels; right of it another wall case. Above, a gallery runs across the end on
# iron brackets, an iron railing along its edge, more wall cases and a second bank of panels along its back wall
def panel_bank(x0, x1, y0, y1, rows, cols):
    """A bank of framed specimen panels in one block against the far wall, rows by cols: dark frames, pale boards, a
    few small specimens pinned out on each, texture only."""
    w, h = (x1 - x0) / cols, (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            a, c = x0 + i * w + 0.04, y0 + j * h + 0.04
            b, d = a + w - 0.08, c + h - 0.08
            box(a, b, c, d, ZB - 0.06, ZB, '3a2c20')
            box(a + 0.06, b - 0.06, c + 0.06, d - 0.06, ZB - 0.065, ZB - 0.06, rng.choice(['ece4cc', 'e4dcc8', 'd8d4c4']))
            for q in range(3):
                blob(a + (b - a) * (q + 1) / 4, c + (d - c) * rng.uniform(0.35, 0.65), ZB - 0.07, 0.06, 0.04, 0.01,
                     rng.choice(['8a6a44', '5a6a58', '9a5a3a', '3a3a40']))


def to_end(before, y0=0.0):
    """Swing what was built since `before` against the far wall round onto the far end wall, raised by y0: the far
    wall's x becomes the end wall's -z."""
    m = Matrix(((0, 1, 0, XE - ZB), (-1, 0, 0, 0), (0, 0, 1, y0), (0, 0, 0, 1)))
    for o in set(k.scene.objects) - before:
        if o.type == 'MESH':
            o.data.transform(m)
        else:
            o.matrix_world = m @ o.matrix_world


before = set(k.scene.objects)
wall_case(-18.8, -15.4, top=3.2)                                                       # z 15.4 to 18.8
panel_bank(-23.4, -19.6, 1.1, 3.4, 2, 4)
wall_case(-5.6, -2.4, top=3.2)                                                         # right of the arch
to_end(before)
plinth(40.6, 43.0, 12.6, 14.6, 0.45)
giraffe(41.8, 13.6, 120, 0.45)
GY, GD = 7.3, 1.8                                                                      # the gallery's floor, depth
box(XE - GD, XE, GY - 0.3, GY, ZN, ZB, STONE)
box(XE - GD - 0.06, XE - GD + 0.02, GY - 0.4, GY + 0.05, ZN, ZB, MOULD)
for z in [ZN + 1.0 + 2.0 * i for i in range(15)]:
    if ZC - 3 < z < ZC + 3:
        continue                                                                       # none over the arch
    rod((XE, GY - 1.4, z), (XE - GD + 0.2, GY - 0.32, z), 0.05, IRON, seg=6)          # an iron bracket
    box(XE - GD + 0.1, XE, GY - 0.42, GY - 0.3, z - 0.05, z + 0.05, IRON)
RX = XE - GD + 0.08
for i in range(int((ZB - ZN) / 1.0) + 1):
    cyl(RX, ZN + i * 1.0, 0.025, GY, GY + 1.0, IRON, seg=6)                            # the railing's posts
for y, r in ((GY + 1.0, 0.035), (GY + 0.5, 0.015), (GY + 0.12, 0.015)):
    rod((RX, y, ZN), (RX, y, ZB), r, IRON, seg=6)
before = set(k.scene.objects)
wall_case(-23.6, -20.6, top=2.4)
panel_bank(-19.9, -17.1, 0.9, 2.2, 2, 3)
wall_case(-16.6, -12.8, top=2.4)
wall_case(-11.4, -6.6, top=1.9)                                                        # over the arch, lower
wall_case(-5.4, -0.6, top=2.4)
panel_bank(0.2, 3.0, 0.9, 2.2, 2, 3)
to_end(before, GY)


# ---------------------------------------------------------------------------------------------------------------------
# the docent in the near aisle, facing his group, the whale's head overhead beyond the table cases; the camera is the
# group, low and turned 35 degrees right to him
GX, GZ = 9.6, 0.0
D, YAW = 4.1, 35
CAM = Cam(pos=(GX - D * math.sin(math.radians(YAW)), 1.05, GZ - D * math.cos(math.radians(YAW))), yaw=YAW, f=966, cy=390)


def docent(x, z, beat):
    """The kit's wooden mannequin as a man in his sixties, facing the camera: his left arm (the viewer's right)
    raised high, pointing up and back at the whale; his right hand holding a clipboard flat to his front; a
    lanyard with a card round his neck; short grey hair, receding."""
    cx, cz = CAM.pos[0], CAM.pos[2]
    fw = Vector((x - cx, z - cz)).normalized()                                       # from the group towards him
    rt = Vector((fw.y, -fw.x))                                                         # the viewer's right

    def P(dx, y, dz):
        """A point in his frame: dx to the viewer's right, dz away from the group."""
        return (x + dx * rt.x + dz * fw.x, y, z + dx * rt.y + dz * fw.y)

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    blob(*P(0, 1.25, 0.01), 0.2, 0.2, 0.13, k.WOOD)                                  # chest, a soft belly, pelvis
    blob(*P(0, 1.07, -0.02), 0.17, 0.15, 0.13, k.WOOD)
    blob(*P(0, 0.97, 0), 0.17, 0.1, 0.11, k.WOOD)
    for sd, foot in ((-1, (-0.13, 0.02)), (1, (0.1, -0.02))):                          # weight on his right leg
        limb(P(sd * 0.1, 0.92, 0), P(foot[0], 0.5, foot[1] - 0.02), 0.065)
        limb(P(foot[0], 0.5, foot[1] - 0.02), P(foot[0], 0.08, foot[1]), 0.05)
        blob(*P(foot[0], 0.045, foot[1] - 0.05), 0.05, 0.045, 0.11, k.WOOD)
    sh, el, wr, tip = P(0.2, 1.42, 0.02), P(0.36, 1.7, 0.07), P(0.47, 1.98, 0.14), P(0.53, 2.12, 0.2)
    limb(sh, el, 0.045)                                                                # the raised arm
    limb(el, wr, 0.038)
    blob(*wr, 0.04, 0.05, 0.04, k.WOOD)
    rod(wr, tip, 0.012, k.WOOD)                                                        # the pointing finger
    ang = math.atan2(fw.x, fw.y)
    sh, el, wr = P(-0.2, 1.42, 0.0), P(-0.29, 1.1, -0.06), P(-0.2, 0.92, -0.2)
    limb(sh, el, 0.045)                                                                # the clipboard, held flat
    limb(el, wr, 0.038)                                                                # against his front
    before = set(k.scene.objects)
    box(-0.115, 0.115, -0.16, 0.16, -0.006, 0.006, '8a6a44')                            # hardboard, paper, clip
    box(-0.1, 0.1, -0.15, 0.13, -0.009, -0.006, 'f2f0ea')
    box(-0.04, 0.04, 0.13, 0.17, -0.014, -0.004, '9a9ea4')
    cp = P(-0.1, 1.05, -0.185)
    for o in set(k.scene.objects) - before:
        o.data.transform(Matrix.Translation((cp[0], cp[2], cp[1])) @ Matrix.Rotation(-ang, 4, 'Z')
                         @ Matrix.Rotation(math.radians(-8), 4, 'Y') @ Matrix.Rotation(math.radians(-12), 4, 'X'))
    blob(*wr, 0.045, 0.05, 0.035, k.WOOD)
    limb(P(0, 1.44, 0.01), P(0, 1.52, 0.0), 0.037)                                     # the neck
    hx, hy, hz = P(0, 1.62, -0.01)
    blob(hx, hy, hz, 0.078, 0.105, 0.087, k.WOOD)
    look = (-fw.x, 0, -fw.y) if beat['look'] == 'camera' else (rt.x, 0, rt.y)
    blob(hx + look[0] * 0.087, hy - 0.015, hz + look[2] * 0.087, 0.02, 0.028, 0.02, k.WOOD)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = look[0] * c - look[2] * s, look[0] * s + look[2] * c
        blob(hx + ex * 0.08, hy + 0.015, hz + ez * 0.08, 0.013, 0.013, 0.013, '2a1f16')
    blob(*P(0, hy + 0.02, 0.035), 0.082, 0.085, 0.075, 'a8a6a0')                      # grey hair, back and sides
    for sd in (-1, 1):                                                                 # the lanyard and its card
        rod(P(sd * 0.07, 1.46, 0.0), P(sd * 0.02, 1.31, -0.14), 0.008, '2a4a8a', seg=5)
    box(-0.04, 0.04, 1.21, 1.31, -0.005, 0.005, 'f2f0ea').data.transform(
        Matrix.Translation((P(0, 0, -0.14)[0], P(0, 0, -0.14)[2], 0)) @ Matrix.Rotation(-ang, 4, 'Z'))


THEME = os.environ['THEME']
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
assert (beat['pose'], beat['look']) == ('point-up', 'camera'), beat
if not os.environ.get('EMPTY'):
    docent(GX, GZ, beat)
    light('AREA', (GX - 1.4, 1.9, GZ - 2.4), 40, aim=(GX, 1.4, GZ), size=1.5)     # soft fill from the group's side

# the skylight's soft daylight over the whole hall, apart from the sun (it leaves the haze to the sun alone)
for x in (-10.0, 10.0, 30.0):
    light('AREA', (x, CROWN - 1.5, ZC), 900, col='f4f0ea', aim=(x, 0, ZC), size=18)

# the air in the hall: a faint haze the sun lights into shafts under the skylight
AIR = box(XA + 0.1, XE - 0.1, 0.01, CROWN + 0.5, ZN + 0.1, ZB - 0.1, 'ffffff')
SHADED.append(AIR)


def glow(scene, *_):
    """Just before each pass: glass and haze show only in the shaded pass. Before the shaded pass: the sky lit from
    within, the glass see-through, the haze in the air, the sun warm."""
    for o in PANES + SHADED:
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
    g = bpy.data.materials.new('glass')
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = k.rgb('dce8ea'), 0.05
    b.inputs['Alpha'].default_value = 0.12
    for o in PANES:
        o.data.materials.clear()
        o.data.materials.append(g)
    h = bpy.data.materials.new('haze')
    nodes = h.node_tree.nodes
    nodes.remove(nodes['Principled BSDF'])
    vol = nodes.new('ShaderNodeVolumeScatter')
    vol.inputs['Density'].default_value = 0.045
    vol.inputs['Anisotropy'].default_value = -0.3                                     # back towards the sun: the group
    h.node_tree.links.new(vol.outputs[0], nodes['Material Output'].inputs['Volume'])
    AIR.data.materials.clear()
    AIR.data.materials.append(h)
    scene.eevee.use_volumetric_shadows, scene.eevee.volumetric_end = True, 80
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.04, 0.04, 0.044, 1)   # dim shade: shafts show
    sun = bpy.data.lights['sun']
    sun.energy, sun.color, sun.angle = 5.5, k.rgb('fff0d6')[:3], math.radians(1)


bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.5, 0.8, -0.2))
