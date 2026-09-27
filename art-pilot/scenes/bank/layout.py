"""Bank: one witness per theme, each where they work in the bank. Rendered per theme by ../../kit/storyboard.py; the
theme (THEME in the environment) picks the set and its acting beat in scene.json the pose and gaze.

latin-america, the vice president: a heavy-set man in his fifties, in shirt sleeves with his tie loosened, sits
behind his desk in his corner office off the banking hall, seen by the visitor who has just stepped in at the door.

The room is laid out the way an office works. The office takes a corner of the building: the outer wall on the left
is glass from sill to head height, its horizontal blinds let down with the slats nearly closed; the wall behind him is solid; the
two inner sides, the glass partitions onto the banking hall with the door in one, are behind the visitor. His desk
stands square in the room facing the door wall, two visitor chairs drawn up in front of it; his high-backed chair
behind it, and behind that a low credenza against the back wall with box files and folders on it. On the back wall,
hung unevenly the way they gather over the years: a few family photos left of his chair, a sales award plaque at his
shoulder, a framed map over the credenza and a framed certificate beyond it, all unreadable. On the desk: an
open laptop in front of him, its screen towards him, a closed folder at his right, the telephone at the far corner.
There is no desk lamp.

He sits leaning back in his chair, swivelled a little towards the door, fingers steepled over his stomach, his head
turned to look straight at the visitor: cagey, weighing how much to say.

The camera is the visitor, standing just inside the door in the front right corner at eye height, turned 40 degrees
to the left into the far left corner: the window wall runs away on the left, the back wall on the right, the desk's
front and its end at his left both show. The desk cuts him at the lap; his middle, head top to the desk's far edge,
sits on the jig's middle line (horizon moved with frame.Cam's cy).

The room is dim. Low afternoon sun from the upper left gets through the nearly closed blinds only as a few thin
bright stripes across the desk and the back wall behind him; he sits in shadow. The laptop screen is the key light on
his face: cool, bluish and weak, from below, so his eyes and face just read.

mediterranean, the teller: a young, thin man in his late twenties, in a white shirt and a narrow dark tie, seated at
his window on the tellers' counter, counting a banded brick of notes, seen by the customer standing at the window.

The counter runs the width of the branch: the customers' side a veneered front under a stone top, the tellers' side a
laminate worktop on drawer pedestals, a row of teller windows between. Each window is a pane of thick glass in an
aluminium frame, a dark rubber gasket round the pane and a faint slanting sheen across it, posts between the windows,
a fascia above; a round speak-through grille in the glass at mouth height, and a steel deal tray sunk through the
counter under the glass. On the tellers' side each position has its tall chair with a foot ring, a monitor at the
side turned to the chair, a keyboard, a stamp or a note counter; thin privacy fins stand at the posts. Behind the
tellers, the back office: two clerks' desks facing the counter, a row of filing cabinets with archive boxes on them,
a door to the vault passage with the wall clock over it, a noticeboard of pinned notes, a calendar, a framed print, a
plant in the corner. Nothing readable.

He sits on his tall chair leaning a little over the worktop, forearms forward, a banded brick of notes held flat and
low in both hands and tipped towards him, so the customer sees only its edge and band, never a note's face; his right
thumb riffles the corners of the top notes. Head bowed, eyes down on the count, absorbed, not yet looking up at the
customer.

The camera is the customer, standing at his window a little right of its middle, at eye height, turned 12 degrees
to the left: the row of windows runs away on the left. The grille sits beside his head, the tray and the bottom rail
in the foreground; his middle, head top to the worktop's far edge, sits on the jig's middle line.

Light, with real contrast: a downlight in the ceiling over each teller position, just behind the glass, throws a warm
pool on the worktop, his hands and the notes; his bowed face, turned down out of it, falls half in shade. The back
office behind him is dimmer, its fluorescent panels turned low; a weak daylight from the tall street windows behind
the customer, whose reflections lie faintly in the glass either side of him (mirrored from the street wall, never
over his face); low afternoon sun from the upper left through those windows lays bright bands across the counter.

africa, the guard at the branch's entrance: its own set, in entrance.py.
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
from frame import PHONE, SE, Cam, W  # noqa: E402

if os.environ['THEME'] == 'africa':           # the guard at the branch's entrance: its own set, built by entrance.py
    import runpy
    runpy.run_path(str(Path(__file__).with_name('entrance.py')))
    sys.exit()

THEME = os.environ['THEME']
BEAT = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
GLOW = []                                     # (object, colour, strength): lit from within at render time
SHADOWLESS = []                               # glowing panes the sun shines through
SHEER = []                                    # (object, colour, alpha, glow): see-through glass and its reflections
LONG = set()                                  # floor, walls, ceiling: may leave frame
SUN, SHADE = (6, 'ffc890'), (0.035, 0.04, 0.055, 1)   # the sun's strength and colour, the shade's skylight


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1, spot=None):
    """A light at world point `at`, casting no shadow; spots and areas aim at a point, a spot's cone `spot` degrees."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, False
    if kind == 'AREA':
        data.size = size
    if spot:
        data.spot_size, data.spot_blend = math.radians(spot), 0.8
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def turned(x, z, turn, make):
    """Build with make() facing the camera (-z) round (x, z), then turn it `turn` degrees (negative turns to +x)."""
    before = set(k.scene.objects)
    make()
    m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(-math.radians(turn), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
    new = set(k.scene.objects) - before
    for o in new:
        o.data.transform(m)
    return new


def check(cam, witness, top_of, cut_at):
    """Print solid things cut by the frame edge or straddling a phone strip edge near the witness, and the witness's
    head top, where the desk cuts them, and the middle of the two."""
    wx, wz = cut_at[0], cut_at[2]
    for o in k.scene.objects:
        if o.type != 'MESH' or o.hide_render or o in LONG:
            continue
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        if min((v.x - cam.pos[0]) * math.sin(cam.yaw) + (v.y - cam.pos[2]) * math.cos(cam.yaw) for v in vs) < 0.1:
            continue                                                                    # behind us
        p = [cam.p2(v.x, v.z, v.y) for v in vs]
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        if max(xs) < 0 or min(xs) > W or min(ys) > 890 or max(ys) < 0:
            continue
        edges = [e for e in (0, W) if min(xs) < e < max(xs)] + ['top'] * (min(ys) < 0 < max(ys))
        strips = [e for e in (*PHONE, *SE) if min(xs) < e < max(xs)]
        c = [sum(v[i] for v in vs) / len(vs) for i in range(3)]
        near = math.hypot(c[0] - wx, c[1] - wz) < 1.6
        if edges or (strips and near and o not in witness):
            print('CUT' if edges else 'strip', o.name, '(%.1f, %.1f, %.1f)' % (c[0], c[2], c[1]), edges or strips,
                  '%.0f-%.0f' % (min(xs), max(xs)))
    ys = [cam.p2(v.co.x, v.co.z, v.co.y)[1] for o in witness if o in top_of for v in o.data.vertices]
    head, desk = min(ys), cam.p2(*cut_at)[1]
    print('head top %.0f, desk cut %.0f, middle %.0f' % (head, desk, (head + desk) / 2))


def glow(scene, *_):
    """Just before each pass: see-through glass in the shaded pass, left out of the line art; then the screens and
    panes lit from within, the sun and the shade set per theme."""
    lines = bool(bpy.context.view_layer.material_override)
    for o, *_ in SHEER:                                       # the line art draws what is behind the glass
        o.hide_render = lines
    if lines:
        return
    for o, col, alpha, strength in SHEER:
        m = bpy.data.materials.new('sheer')
        m.surface_render_method = 'BLENDED'
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value, p.inputs['Alpha'].default_value = k.rgb(col), alpha
        p.inputs['Roughness'].default_value = 0.1
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = k.rgb(col), strength
        o.data.materials.clear()
        o.data.materials.append(m)
        o.visible_shadow = False
    mats = {}
    for o, col, strength in GLOW:
        if (col, strength) not in mats:
            m = mats[col, strength] = bpy.data.materials.new('glow')
            em = m.node_tree.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
            m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(mats[col, strength])
    for o in SHADOWLESS:
        o.visible_shadow = False
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = SUN[0], k.rgb(SUN[1])[:3]
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = SHADE


def vice_president():
    """The vice president's corner office (see the module docstring)."""
    cam = Cam(yaw=-40, cy=205)
    k.start(31)

    WX, WZ = cam.ahead(3.8)                   # his seat, close enough to read his face on a phone
    ZF, ZB = -0.8, WZ + 1.3                   # the door wall just behind us, the back wall behind his credenza
    XL, XR = WX - 2.6, 0.9                    # the window wall, the glass partition on the hall side
    TOP = 2.8
    CARPET, WALL, SKIRT = '5f6570', 'e2dccf', '7a6a56'
    WOOD, DARK, LEATHER = '5a3420', '3a2014', '2a2624'

    # the room: carpet, ceiling, the back wall, the window wall on the left; the door wall and partition behind us
    LONG.add(box(XL, XR, -0.05, 0, ZF, ZB, CARPET))
    LONG.add(box(XL, XR, TOP, TOP + 0.2, ZF, ZB, 'efebe2'))
    LONG.add(box(XL, XR, 0, TOP, ZB, ZB + 0.12, WALL))
    left = box(XL - 0.12, XL, 0, TOP, ZF, ZB + 0.12, WALL)                # thin, so the sun gets through
    LONG.update((left, box(XL, XR, 0, 0.1, ZB - 0.015, ZB, SKIRT), box(XL, XL + 0.015, 0, 0.1, ZF, ZB, SKIRT)))

    # the window wall: one long opening, mullions, blinds let down, slats nearly shut
    Z0, Z1, SILL, HEAD = ZF + 0.3, ZB - 0.25, 0.75, 2.2       # a low head: the sun misses his face
    cut(left, box(XL - 0.3, XL + 0.3, SILL, HEAD, Z0, Z1, '000000'))
    SHADOWLESS.append(box(XL - 2.0, XL - 1.98, -1, TOP + 2, ZF - 3, ZB + 3, 'f6f0e2'))   # bright haze, nothing seen
    GLOW.append((SHADOWLESS[-1], 'f6f0e2', 0.9))
    LONG.add(SHADOWLESS[-1])
    for z in [Z0 + i * (Z1 - Z0) / 3 for i in range(4)]:
        LONG.add(box(XL - 0.1, XL - 0.04, SILL, HEAD, z - 0.03, z + 0.03, '8a8d93'))  # mullions, in the glass line
    LONG.add(box(XL, XL + 0.18, SILL - 0.03, SILL, Z0 - 0.05, Z1 + 0.05, 'd8d2c4'))    # sill
    y = HEAD - 0.08
    LONG.add(box(XL + 0.03, XL + 0.1, HEAD - 0.07, HEAD, Z0, Z1, 'd9d4c8'))            # the blinds' headrail
    while y > SILL + 0.1:
        LONG.add(box(XL + 0.05, XL + 0.06, y - 0.057, y, Z0 + 0.02, Z1 - 0.02, 'd9d4c8'))  # a slat, nearly shut
        y -= 0.07
    LONG.add(box(XL + 0.035, XL + 0.085, y - 0.02, y + 0.01, Z0 + 0.02, Z1 - 0.02, 'c8c2b4'))  # the bottom rail

    # his desk, square in the room facing the door wall: pedestals at both ends, a modesty panel, a dark top
    D0, D1, DF, DB, DT = WX - 0.75, WX + 1.2, WZ - 1.1, WZ - 0.28, 0.76
    box(D0 - 0.02, D1 + 0.02, DT - 0.045, DT, DF - 0.03, DB + 0.02, DARK)
    for x0, x1 in ((D0, D0 + 0.45), (D1 - 0.45, D1)):
        box(x0, x1, 0.05, DT - 0.045, DF, DB, WOOD)
        box(x0 + 0.03, x1 - 0.03, 0, 0.05, DF + 0.03, DB - 0.03, DARK)
        for i in range(3):                                                             # drawer fronts on his side
            box(x0 + 0.04, x1 - 0.04, 0.1 + i * 0.2, 0.27 + i * 0.2, DB, DB + 0.012, '6b4028')
    box(D0 + 0.45, D1 - 0.45, 0.25, DT - 0.045, DF + 0.02, DF + 0.05, WOOD)             # modesty panel
    # on the desk: an open laptop in front of him, its screen towards him; the phone, a closed folder
    lx, lz = WX + 0.2, DB - 0.34                                                       # ahead of him, clear of his hands

    def laptop():
        box(lx - 0.165, lx + 0.165, DT, DT + 0.018, lz - 0.115, lz + 0.115, '3a3d44')         # base
        box(lx - 0.15, lx + 0.15, DT + 0.018, DT + 0.02, lz - 0.1, lz + 0.02, '1e1f24')       # keys
        lid = [box(lx - 0.165, lx + 0.165, DT + 0.01, DT + 0.23, lz + 0.1, lz + 0.115, '3a3d44')]
        lid.append(box(lx - 0.15, lx + 0.15, DT + 0.025, DT + 0.215, lz + 0.096, lz + 0.1, 'bcd4ff'))
        GLOW.append((lid[-1], 'bcd4ff', 2.5))                                          # the lit screen
        m = (Matrix.Translation((0, lz + 0.11, DT)) @ Matrix.Rotation(-math.radians(15), 4, 'X')
             @ Matrix.Translation((0, -(lz + 0.11), -DT)))                             # lid tipped back
        for o in lid:
            o.data.transform(m)
    turned(lx, lz, math.degrees(math.atan2(lx - WX, lz - WZ)), laptop)                   # facing him
    box(D0 + 0.05, D0 + 0.25, DT, DT + 0.05, DF + 0.06, DF + 0.26, '2a2a2e', turn=15)    # telephone
    rod((D0 + 0.07, DT + 0.07, DF + 0.16), (D0 + 0.23, DT + 0.07, DF + 0.16), 0.022, '2a2a2e')
    box(WX - 0.8, WX - 0.47, DT, DT + 0.018, DB - 0.5, DB - 0.26, '8a5a3a', turn=-8)    # a closed folder

    # the credenza against the back wall behind him, box files and folders on it
    C0, C1 = WX - 1.3, WX + 1.1
    box(C0, C1, 0.08, 0.72, ZB - 0.48, ZB, WOOD)
    box(C0 - 0.02, C1 + 0.02, 0.72, 0.75, ZB - 0.5, ZB, DARK)
    box(C0 + 0.03, C1 - 0.03, 0, 0.08, ZB - 0.45, ZB - 0.03, DARK)
    n = 4
    for i in range(n):                                                                 # its doors
        a = C0 + 0.03 + i * (C1 - C0 - 0.06) / n
        box(a + 0.01, a + (C1 - C0 - 0.06) / n - 0.01, 0.12, 0.68, ZB - 0.495, ZB - 0.48, '6b4028')
    x = C1 - 0.47
    for w, h, col in ((0.08, 0.32, '2e4a6b'), (0.08, 0.32, '2e4a6b'), (0.08, 0.32, '6b2e2a'), (0.08, 0.32, '2e4a6b'),
                      (0.08, 0.32, '3e5a3a')):
        box(x, x + w - 0.005, 0.75, 0.75 + h, ZB - 0.36, ZB - 0.07, col)                  # box files, upright
        x += w
    for i, col in enumerate(('d8c89a', 'c8b484', 'e0d4ac', '8a5a3a')):                    # a stack of folders
        box(C1 - 0.76, C1 - 0.49, 0.75 + i * 0.022, 0.772 + i * 0.022, ZB - 0.4, ZB - 0.12, col, turn=(i - 1.5) * 5)

    # what gathers on a VP's wall over the years, hung unevenly: family photos, an award plaque, a map, a certificate
    def hang(x0, x1, y0, y1, frame, inner, b=0.025):
        box(WX + x0, WX + x1, y0, y1, ZB - 0.03, ZB, frame)
        return box(WX + x0 + b, WX + x1 - b, y0 + b, y1 - b, ZB - 0.034, ZB - 0.03, inner)
    hang(-2.22, -2.0, 1.56, 1.84, '1e1f24', 'b89a7a')                                  # family photos, left of his chair
    hang(-1.92, -1.64, 1.34, 1.56, 'a8a8a0', '8a7a6a')
    hang(-1.86, -1.66, 1.68, 1.94, '3a2014', 'a0886a')
    hang(-0.58, -0.36, 1.52, 1.8, '4a2a18', '4a2a18', b=0.0)                           # sales award plaque
    box(WX - 0.54, WX - 0.4, 1.6, 1.72, ZB - 0.036, ZB - 0.03, 'b8923a')               # its blank brass plate
    hang(0.32, 1.26, 1.3, 1.94, '3a2014', '9ab4c4', b=0.035)                           # a framed map over the credenza:
    for u, v, rx, ry in ((0.55, 1.72, 0.13, 0.12), (0.62, 1.48, 0.07, 0.1), (0.9, 1.74, 0.16, 0.1),
                         (0.98, 1.52, 0.09, 0.1), (1.13, 1.45, 0.06, 0.04)):                # pale sea, a few land masses
        blob(WX + u, v, ZB - 0.034, rx, ry, 0.004, 'c8b88a')
    hang(1.5, 1.82, 1.45, 1.87, 'b8923a', 'efe8d4', b=0.02)                            # a framed certificate
    rod((WX + 1.72, 1.54, ZB - 0.04), (WX + 1.72, 1.54, ZB - 0.034), 0.03, '9a2a24')     # its seal

    # two visitor chairs in front of the desk, facing it
    def visitor_chair(x, z, turn):
        t = math.radians(turn)

        def at(u, v):                                           # chair-local (u right, v back) to world
            return x + u * math.cos(t) + v * math.sin(t), z - u * math.sin(t) + v * math.cos(t)
        for u, v in ((-0.22, -0.22), (0.22, -0.22), (-0.22, 0.2), (0.22, 0.2)):
            px, pz = at(u, v)
            rod((px, 0, pz), (px, 0.44, pz), 0.02, DARK)
        for u in (-0.22, 0.22):                                 # back legs rise into the back, arms along the sides
            px, pz = at(u, -0.22)
            rod((px, 0.44, pz), (px, 0.88, pz), 0.022, DARK)
            qx, qz = at(u, 0.2)
            rod((qx, 0.44, qz), (qx, 0.64, qz), 0.018, DARK)
            rod((px, 0.64, pz), (qx, 0.64, qz), 0.022, DARK)
        box(x - 0.25, x + 0.25, 0.42, 0.5, z - 0.24, z + 0.22, '6a4a3a', turn=turn)       # upholstered seat
        bx, bz = at(0, -0.23)                                   # the back towards the door: it faces the desk
        box(bx - 0.22, bx + 0.22, 0.58, 0.86, bz - 0.03, bz + 0.03, '6a4a3a', turn=turn)
    visitor_chair(WX - 0.1, DF - 0.62, 10)
    visitor_chair(WX + 0.75, DF - 0.62, -10)

    # the witness
    assert BEAT['pose'] == 'steeple-lean-back' and BEAT['look'] == 'camera', BEAT
    SWIVEL = -30                                               # the chair swivelled towards the door
    LEAN = math.radians(20)
    x, z = WX, WZ

    def lb(p):
        """A point of the upper body, leaned back round the hips."""
        dy, dz = p[1] - 0.55, p[2] - z
        return (p[0], 0.55 + dy * math.cos(LEAN) - dz * math.sin(LEAN), z + dy * math.sin(LEAN) + dz * math.cos(LEAN))

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(a[0], a[1], a[2], r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def chair():
        for a in range(5):
            t = math.radians(a * 72 + 18)
            ex, ez = x + 0.32 * math.cos(t), z + 0.32 * math.sin(t)
            rod((x, 0.09, z), (ex, 0.06, ez), 0.02, '1e1f24')
            blob(ex, 0.03, ez, 0.03, 0.03, 0.03, '1e1f24')
        rod((x, 0.09, z), (x, 0.44, z), 0.028, '8a8d93')
        box(x - 0.29, x + 0.29, 0.44, 0.54, z - 0.28, z + 0.16, LEATHER)                   # seat
        back = box(x - 0.28, x + 0.28, 0.54, 1.42, z + 0.12, z + 0.24, LEATHER)            # high back, reclined
        m = (Matrix.Translation((0, z + 0.12, 0.54)) @ Matrix.Rotation(-LEAN, 4, 'X')
             @ Matrix.Translation((0, -(z + 0.12), -0.54)))
        back.data.transform(m)
        for sd in (-1, 1):                                                                 # arms
            rod((x + sd * 0.3, 0.54, z + 0.02), (x + sd * 0.3, 0.66, z - 0.02), 0.018, '1e1f24')
            box(x + sd * 0.3 - 0.04, x + sd * 0.3 + 0.04, 0.66, 0.7, z - 0.22, z + 0.12, LEATHER)

    def body():
        blob(x, 0.62, z - 0.02, 0.19, 0.11, 0.13, k.WOOD)                                  # pelvis, on the seat
        blob(*lb((x, 0.78, z - 0.1)), 0.21, 0.17, 0.19, k.WOOD)                            # a heavy belly
        blob(*lb((x, 0.98, z - 0.02)), 0.23, 0.19, 0.14, k.WOOD)                           # chest
        for sd in (-1, 1):
            limb((x + sd * 0.11, 0.6, z - 0.04), (x + sd * 0.13, 0.57, z - 0.48), 0.075)   # thigh, under the desk
            limb((x + sd * 0.13, 0.57, z - 0.48), (x + sd * 0.14, 0.08, z - 0.52), 0.055)
            blob(x + sd * 0.14, 0.045, z - 0.6, 0.05, 0.045, 0.11, k.WOOD)
            sh = lb((x + sd * 0.23, 1.1, z))
            el = (x + sd * 0.3, 0.73, z - 0.06)                                           # elbow on the chair arm
            wr = (x + sd * 0.09, 0.9, z - 0.3)                                         # wrists before his stomach
            limb(sh, el, 0.05)
            limb(el, wr, 0.042)
            tip = (x, 1.03, z - 0.36)                                                     # fingertips meeting
            rod(wr, tip, 0.035, k.WOOD, r2=0.018)
        limb(lb((x, 1.13, z)), lb((x, 1.21, z - 0.01)), 0.045)                             # neck

    WITNESS = turned(x, z, SWIVEL, chair) | turned(x, z, SWIVEL, body)
    t = math.radians(SWIVEL)
    hx, hy, hz = lb((x, 1.31, z - 0.03))
    hx, hz = x + (hx - x) * math.cos(t) + (hz - z) * math.sin(t), z - (hx - x) * math.sin(t) + (hz - z) * math.cos(t)
    d = math.hypot(hx - cam.pos[0], hz - cam.pos[2])
    lx, lz = (cam.pos[0] - hx) / d, (cam.pos[2] - hz) / d                                   # straight at the visitor
    before = set(k.scene.objects)
    blob(hx, hy, hz, 0.08, 0.108, 0.09, k.WOOD)                                              # head
    blob(hx + lx * 0.09, hy - 0.015, hz + lz * 0.09, 0.021, 0.028, 0.021, k.WOOD)            # nose
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = lx * c - lz * s, lx * s + lz * c
        blob(hx + ex * 0.082, hy + 0.015, hz + ez * 0.082, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lx * 0.035, hy + 0.025, hz - lz * 0.035, 0.083, 0.095, 0.086, '6e6a64')       # short greying hair
    HEAD = set(k.scene.objects) - before
    WITNESS |= HEAD
    light('AREA', (WX + 1.2, 2.3, WZ - 2.2), 10, aim=(WX, 1.1, WZ), size=2.0)                 # a faint fill from the door
    light('SPOT', (lx, DT + 0.12, lz), 100, col='a0b8ff', aim=(hx, hy, hz), size=0.15, spot=55)          # the laptop's glow on his face

    # the far edge of the desk on the line from the camera to him: where the desk cuts him in the picture
    s = (DB - cam.pos[2]) / (WZ - cam.pos[2])
    check(cam, WITNESS, HEAD, (cam.pos[0] + s * (WX - cam.pos[0]), DT, DB))
    return cam, (-0.8, 0.4, -0.35)


def teller():
    """The tellers' counter and the back office behind it (see the module docstring). NOBODY=1 leaves him out."""
    global SUN, SHADE
    SUN, SHADE = (5, 'ffc890'), (0.03, 0.033, 0.04, 1)
    k.start(47)
    rng = k.rnd

    WW = 1.5                                  # one teller window; hers is the one centred on x 0
    WINS = [i * WW for i in range(-4, 4)]
    XL, XR = WINS[0] - WW / 2 - 0.3, WINS[-1] + WW / 2 + 0.3
    ZH = -1.8                                 # the branch's street wall, behind the customers
    ZC, ZG = 0.7, 1.05                        # the counter's front, the glass line
    ZT = ZG + 0.65                            # the back edge of the tellers' worktop
    ZB = ZG + 4.6                             # the back office's back wall
    TOP, CT, DT = 2.9, 1.06, 1.02             # ceiling; customer counter top; tellers' worktop
    G0, G1 = 1.12, 2.45                       # the glass, bottom and top
    STONE, VENEER, METAL, LAM = 'd6cdbc', '9a7a58', '9ea2a8', 'cfc8b8'
    NOTE = 'c9c6b0'                           # banknotes: worn and muted, one dull tone, never bright
    WALL, OFFICE, FLOOR, VINYL = 'e4ded2', 'dcd6c6', 'b8ae9e', 'a8a498'

    # the building: the customers' floor, the back office's vinyl, one ceiling, side walls, the back wall
    LONG.add(box(XL, XR, -0.05, 0, ZH, ZG, FLOOR))
    LONG.add(box(XL, XR, -0.05, 0, ZG, ZB, VINYL))
    LONG.add(box(XL, XR, TOP, TOP + 0.2, ZH, ZB, 'efebe2'))
    LONG.add(box(XL, XR, 0, TOP, ZB, ZB + 0.12, OFFICE))
    LONG.add(box(XL, XR, 0, 0.1, ZB - 0.015, ZB, '8a8478'))                            # skirting
    for a, b in ((XL - 0.12, XL), (XR, XR + 0.12)):
        LONG.add(box(a, b, 0, TOP, ZH, ZB + 0.12, WALL))

    # the street wall behind us: a row of tall windows, bright haze beyond, nothing seen
    street = box(XL, XR, 0, TOP, ZH - 0.12, ZH, WALL)
    LONG.add(street)
    HALL = [(-4.95, -3.35), (-2.45, -0.85), (0.05, 1.65), (2.55, 4.15)]
    SILL, HEAD = 0.9, 2.5
    cut(street, *[box(a, b, SILL, HEAD, ZH - 0.4, ZH + 0.3, '000000') for a, b in HALL])
    SHADOWLESS.append(box(XL - 3, XR + 3, -1, TOP + 2, ZH - 2.02, ZH - 2.0, 'f6f0e2'))
    GLOW.append((SHADOWLESS[-1], 'f6f0e2', 0.9))
    LONG.add(SHADOWLESS[-1])
    for a, b in HALL:
        m = (a + b) / 2
        LONG.add(box(m - 0.03, m + 0.03, SILL, HEAD, ZH - 0.08, ZH - 0.02, '8a8d93'))  # each window's mullion

    # the counter, the customers' side: a veneered front, a stone top, a kick recess at the floor
    LONG.add(box(XL, XR, 0, 0.1, ZC + 0.06, ZG, '3a342c'))
    top = box(XL, XR, CT - 0.04, CT, ZC - 0.03, ZG, STONE)
    # the tellers' side: a laminate worktop on cabinets, knee space at each position
    work = box(XL, XR, DT - 0.035, DT, ZG, ZT, LAM)
    LONG.update((top, work, box(XL, XR, 0.1, CT - 0.04, ZC, ZG, VENEER)))
    box(XL, XR, DT - 0.12, DT - 0.035, ZG, ZG + 0.05, 'b8a080')                        # the apron
    for x in WINS:
        LONG.add(box(x - WW / 2 + 0.03, x - 0.3, 0.05, DT - 0.035, ZG, ZT - 0.03, 'b8a080'))   # pedestal of drawers
        for i in range(3):
            LONG.add(box(x - WW / 2 + 0.07, x - 0.34, 0.12 + i * 0.28, 0.36 + i * 0.28, ZT - 0.03, ZT - 0.02, 'a88e6c'))
        LONG.add(box(x + 0.35, x + WW / 2 - 0.03, 0.05, DT - 0.035, ZG, ZT - 0.03, 'b8a080'))   # cupboard beside
        rod((x - 0.3, 0.14, ZG + 0.1), (x + 0.35, 0.14, ZG + 0.1), 0.015, METAL)        # footrail

    # each window: the deal tray sunk through the counter under the glass, a bottom rail either side of it,
    # the glass, a round speak-through grille at mouth height; posts between windows, a fascia above
    TR = 0.2
    for x in WINS:
        cut(top, box(x - TR, x + TR, CT - 0.05, CT + 0.1, ZG - 0.24, ZG + 0.01, '000000'))
        cut(work, box(x - TR, x + TR, DT - 0.05, DT + 0.1, ZG - 0.01, ZG + 0.2, '000000'))
        LONG.update((box(x - TR, x + TR, CT - 0.05, CT - 0.04, ZG - 0.24, ZG, 'b8bcc0'),   # tray floor, customers' side
                     box(x - TR, x + TR, DT - 0.045, DT - 0.035, ZG, ZG + 0.2, 'b8bcc0'),  # and the tellers'
                     box(x - TR, x + TR, DT - 0.045, CT - 0.04, ZG - 0.005, ZG + 0.005, 'b8bcc0'),  # the step
                     box(x - TR, x + TR, G0 - 0.02, G0, ZG - 0.02, ZG + 0.02, METAL)))  # the glass's edge over it
        for a, b in ((x - WW / 2, x - TR), (x + TR, x + WW / 2)):
            LONG.add(box(a, b, CT, G0, ZG - 0.03, ZG + 0.03, METAL))                 # the bottom rail
        pane = box(x - WW / 2 + 0.03, x + WW / 2 - 0.03, G0, G1, ZG - 0.006, ZG + 0.006, 'e8f2f0')
        SHEER.append((pane, 'e8f2f0', 0.07, 0.0))
        LONG.add(pane)
        # something for the eye to hold on the glass, so the grille is mounted in it
        a, b, g = x - WW / 2 + 0.03, x + WW / 2 - 0.03, 0.018
        for edge in ((a, b, G0, G0 + g), (a, b, G1 - g, G1), (a, a + g, G0, G1), (b - g, b, G0, G1)):
            LONG.add(box(*edge, ZG - 0.012, ZG + 0.012, '2e3236'))                      # the pane's rubber gasket
        for u0, w in ((-0.66, 0.1), (-0.52, 0.035)):                                    # a faint slanting sheen,
            bm = bmesh.new()                                                            # clear of him and the grille
            for u, v in ((u0, G0 + g), (u0 + w, G0 + g), (u0 + w + 0.36, G1 - g), (u0 + 0.36, G1 - g)):
                bm.verts.new((x + u, ZG - 0.008, v))
            bm.faces.new(bm.verts)
            SHEER.append((k.obj(bm, 'ffffff'), 'ffffff', 0.12, 0.35))
            LONG.add(SHEER[-1][0])
        gy = 1.47
        rod((x, gy, ZG - 0.012), (x, gy, ZG + 0.012), 0.075, METAL, seg=32)             # the grille's ring
        rod((x, gy, ZG - 0.014), (x, gy, ZG + 0.014), 0.06, '5a5e64', seg=32)           # its perforated disc
        for r in (0.02, 0.04):
            rod((x, gy, ZG - 0.016), (x, gy, ZG - 0.014), r, '7a7e84', seg=24)          # its rings of holes
            rod((x, gy, ZG - 0.017), (x, gy, ZG - 0.016), r - 0.006, '5a5e64', seg=24)
    for x in [w - WW / 2 for w in WINS] + [WINS[-1] + WW / 2]:
        box(x - 0.03, x + 0.03, CT, G1 + 0.05, ZG - 0.04, ZG + 0.04, METAL)            # posts
        if XL + 0.5 < x < XR - 0.5:
            box(x - 0.012, x + 0.012, DT, 1.42, ZG + 0.04, ZG + 0.6, 'c8ccd0')          # privacy fin, tellers' side
    LONG.add(box(XL, XR, G1, G1 + 0.05, ZG - 0.04, ZG + 0.04, METAL))                   # top rail
    LONG.add(box(XL, XR, G1 + 0.05, TOP, ZG - 0.08, ZG + 0.08, 'c8c0b0'))               # the fascia above

    # daylight from the street windows behind us, reflected faintly in the glass: each window (two lights)
    # mirrored in the glass line and seen from the customer's eye, clipped to the pane it lands on
    CAMX = 0.4
    eye = (CAMX, 1.6, 0.0)
    zm = 2 * ZG - ZH                                                                   # the mirrored window's z
    s = (ZG - eye[2]) / (zm - eye[2])
    for a, b in HALL:
        for u0, u1 in ((a + 0.06, (a + b) / 2 - 0.04), ((a + b) / 2 + 0.04, b - 0.06)):
            p0, p1 = eye[0] + (u0 - eye[0]) * s, eye[0] + (u1 - eye[0]) * s
            y0, y1 = eye[1] + (SILL + 0.05 - eye[1]) * s, eye[1] + (HEAD - 0.05 - eye[1]) * s
            for x in WINS:
                q0, q1 = max(p0, x - WW / 2 + 0.03), min(p1, x + WW / 2 - 0.03)
                if q1 > q0:
                    SHEER.append((box(q0, q1, y0, y1, ZG - 0.009, ZG - 0.008, 'fff4e4'), 'fff4e4', 0.14, 0.4))
                    LONG.add(SHEER[-1][0])

    # each teller's position: a monitor turned to her chair, a tall chair at the knee space, what she works with
    def monitor(x, z, turn):
        def make():
            box(x - 0.1, x + 0.1, DT, DT + 0.015, z - 0.08, z + 0.08, '2a2c30')
            box(x - 0.02, x + 0.02, DT, DT + 0.2, z + 0.02, z + 0.05, '2a2c30')
            box(x - 0.23, x + 0.23, DT + 0.12, DT + 0.42, z - 0.02, z + 0.02, '2a2c30')   # its back to the customer
        turned(x, z, turn, make)

    def chair(x, z, turn, height=0.7):
        def make():
            for a in range(5):
                t = math.radians(a * 72 + 18)
                ex, ez = x + 0.3 * math.cos(t), z + 0.3 * math.sin(t)
                rod((x, 0.08, z), (ex, 0.05, ez), 0.02, '1e1f24')
                blob(ex, 0.03, ez, 0.03, 0.03, 0.03, '1e1f24')
            rod((x, 0.08, z), (x, height, z), 0.025, METAL)
            ring = 0.2
            for a in range(0, 360, 30):                                                # the foot ring
                t0, t1 = math.radians(a), math.radians(a + 30)
                rod((x + ring * math.cos(t0), 0.4, z + ring * math.sin(t0)),
                    (x + ring * math.cos(t1), 0.4, z + ring * math.sin(t1)), 0.012, METAL)
            box(x - 0.23, x + 0.23, height, height + 0.08, z - 0.22, z + 0.2, '34383e')    # seat
            rod((x, height, z + 0.2), (x, height + 0.25, z + 0.24), 0.02, METAL)
            box(x - 0.2, x + 0.2, height + 0.22, height + 0.58, z + 0.22, z + 0.28, '34383e')   # back
        return turned(x, z, turn, make)

    for x in WINS:
        r = random.Random(int(x * 10) + 3)
        monitor(x + 0.62, ZG + 0.25, -60)                                           # at the side, clear of the window
        box(x + 0.02, x + 0.36, DT, DT + 0.02, ZG + 0.28, ZG + 0.43, '2a2c30', turn=r.uniform(-8, 8))   # keyboard
        if x:
            chair(x + r.uniform(-0.1, 0.1), ZT + r.uniform(0.15, 0.45), r.uniform(-40, 40))
        if r.random() < 0.6:                                                           # a rubber stamp, a pad
            cyl(x - 0.52, ZG + 0.35, 0.02, DT, DT + 0.08, '3a2a20')
            box(x - 0.64, x - 0.5, DT, DT + 0.012, ZG + 0.42, ZG + 0.52, '2e4a6b')
        if r.random() < 0.5:
            box(x - 0.62, x - 0.44, DT, DT + 0.1, ZG + 0.2, ZG + 0.45, '8a8d93')          # a note counter
    # at his window: a receipt printer
    box(0.62, 0.74, DT, DT + 0.1, ZG + 0.05, ZG + 0.2, 'e0dcd4')                        # receipt printer

    # the back office: two clerks' desks facing the counter, filing cabinets and a door on the back wall
    def desk(x0, x1, z0, z1):
        box(x0, x1, 0.72, 0.75, z0, z1, 'c8bca8')
        for a in (x0, x1 - 0.42):
            box(a, a + 0.42, 0, 0.72, z0 + 0.03, z1, '8a8d93')                            # drawer pedestals
        box(x0 + 0.42, x1 - 0.42, 0.3, 0.72, z0 + 0.02, z0 + 0.04, '8a8d93')            # modesty panel
    for x0, turn in ((-2.9, 20), (0.9, -10)):
        z0 = ZG + 2.3
        desk(x0, x0 + 1.5, z0, z0 + 0.75)
        monitor(x0 + 0.95, z0 + 0.35, 180 + turn / 4)
        box(x0 + 0.15, x0 + 0.5, 0.75, 0.77, z0 + 0.15, z0 + 0.4, 'efe8d8', turn=turn / 2)   # papers
        box(x0 + 0.2, x0 + 0.44, 0.77, 0.8, z0 + 0.1, z0 + 0.34, '6b2e2a', turn=-turn)     # a folder
        chair(x0 + 0.8, z0 + 1.1, turn, height=0.46)
    box(-2.4, -2.2, 0.75, 0.81, ZG + 2.45, ZG + 2.65, '2a2a2e', turn=10)                # a telephone
    cyl(1.95, ZG + 2.5, 0.04, 0.75, 0.85, 'f4f1ea')                                     # a mug

    def flat(x0, x1, y0, y1, col, t=0.0):
        """A flat thing on the back wall, standing t proud of it."""
        return box(x0, x1, y0, y1, ZB - t - 0.012, ZB - t, col)

    for i in range(5):                                                                  # filing cabinets
        x0 = -6.0 + i * 0.5
        box(x0, x0 + 0.47, 0, 1.32, ZB - 0.62, ZB, '8a8d93' if i != 3 else '7a8078')
        for j in range(4):
            box(x0 + 0.03, x0 + 0.44, 0.06 + j * 0.31, 0.33 + j * 0.31, ZB - 0.63, ZB - 0.62, '9ea2a6')
            box(x0 + 0.17, x0 + 0.3, 0.27 + j * 0.31, 0.29 + j * 0.31, ZB - 0.64, ZB - 0.63, '5a5e64')
    for x0, w, h, col in ((-5.95, 0.34, 0.26, 'c8b890'), (-5.6, 0.34, 0.26, 'c8b890'), (-5.8, 0.34, 0.24, 'b8a880'),
                          (-4.4, 0.3, 0.2, 'e0d8c0')):
        y0 = 1.32 + (0.26 if x0 == -5.8 else 0)
        box(x0, x0 + w, y0, y0 + h, ZB - 0.5, ZB - 0.08, col, turn=rng.uniform(-4, 4))  # archive boxes on top
    box(-3.75, -3.4, 0, 0.28, ZB - 0.75, ZB - 0.35, 'c8b890', turn=6)                  # boxes on the floor
    box(-3.72, -3.44, 0.28, 0.5, ZB - 0.72, ZB - 0.4, 'b8a880', turn=-3)
    D0, D1 = -3.0, -2.1                                                                 # the door to the vault passage
    flat(D0 - 0.07, D1 + 0.07, 0, 2.17, 'a89c84')
    flat(D0, D1, 0, 2.1, '8a7a62', 0.01)
    box(D1 - 0.14, D1 - 0.06, 1.0, 1.04, ZB - 0.06, ZB - 0.022, METAL)                  # its handle
    cx, cy, r = (D0 + D1) / 2, 2.42, 0.16                                               # the wall clock over it
    rod((cx, cy, ZB), (cx, cy, ZB - 0.04), r, '2a2d30', seg=32)
    rod((cx, cy, ZB - 0.04), (cx, cy, ZB - 0.045), r - 0.02, 'f4f4f0', seg=32)
    for a in range(0, 360, 30):                                                         # ticks, no numerals
        t = math.radians(a)
        blob(cx + 0.12 * math.sin(t), cy + 0.12 * math.cos(t), ZB - 0.047, 0.009, 0.009, 0.004, '2a2d30')
    box(cx - 0.007, cx + 0.007, cy, cy + 0.1, ZB - 0.052, ZB - 0.047, '2a2d30')
    box(cx, cx + 0.075, cy - 0.007, cy + 0.007, ZB - 0.052, ZB - 0.047, '2a2d30')
    # a noticeboard of pinned notes, a calendar, a framed print: nothing readable
    flat(0.1, 1.5, 1.15, 1.95, '6a5238')
    flat(0.14, 1.46, 1.19, 1.91, 'b8946a', 0.012)
    nb = random.Random(5)
    for _ in range(9):
        u, v = nb.uniform(0.2, 1.3), nb.uniform(1.25, 1.75)
        w, h = nb.uniform(0.1, 0.2), nb.uniform(0.12, 0.2)
        flat(u, min(u + w, 1.42), v, min(v + h, 1.87), nb.choice(['f4f1ea', 'efe6b0', 'f0d8d8', 'd8e4f0', 'f4f1ea']),
             0.024 + nb.random() * 0.006)
    flat(1.9, 2.3, 1.2, 1.8, 'f4f1ea')                                                  # a wall calendar
    flat(1.94, 2.26, 1.5, 1.76, '7a9ab4', 0.012)
    for i in range(4):
        flat(1.96, 2.24, 1.24 + i * 0.06, 1.27 + i * 0.06, 'c8c4bc', 0.012)
    flat(2.8, 3.8, 1.3, 1.95, '3a2a1e')                                                 # a framed print: sea and hills
    flat(2.85, 3.75, 1.35, 1.9, 'c8d4d8', 0.012)
    flat(2.85, 3.75, 1.35, 1.55, '5a7a8a', 0.02)
    blob(3.4, 1.55, ZB - 0.03, 0.3, 0.1, 0.004, '8a8a5a')
    k.asset('potted_plant_02', XL + 0.45, ZB - 0.45, 1.4, ['3e6b34', 'c8c2b4'])       # a plant in the corner
    box(3.9, 4.3, 0, 0.9, ZB - 0.45, ZB, '8a8d93')                                      # a low cupboard, a kettle
    cyl(4.05, ZB - 0.22, 0.07, 0.9, 1.1, 'e8e4dc', r2=0.05)

    # light: a downlight over each teller position, the key on his hands and notes; the back office's fluorescent
    # panels turned low, a weak daylight from the street windows
    for x in WINS:
        light('SPOT', (x, TOP - 0.02, ZG + 0.3), 100, col='ffe6c4', aim=(x, DT, ZG + 0.45), size=0.1, spot=45)
    for x in (-4.5, -1.5, 1.5, 4.0):
        for z in (ZG + 1.2, ZG + 3.4):
            GLOW.append((box(x - 0.3, x + 0.3, TOP - 0.02, TOP, z - 0.6, z + 0.6, 'eef4ff'), 'eef4ff', 1.2))
            light('AREA', (x, TOP - 0.05, z), 10, col='e8f0ff', aim=(x, 0, z), size=1.0)
    light('AREA', (0, 1.7, ZH + 0.1), 12, col='fff0e0', aim=(0, 1.2, ZG + 1.0), size=4.0)   # daylight off the street

    WX, WZ = 0.0, ZG + 0.85
    cam = Cam(pos=eye, yaw=-math.degrees(math.atan2(eye[0] - WX, WZ)), f=900, cy=240)
    if os.environ.get('NOBODY'):
        chair(WX, WZ + 0.05, 0)
        return cam, (-0.55, 0.3, -0.75)

    # the witness, seated at his window on the tall chair: slim and narrow-shouldered, leaning a little over the
    # worktop, riffling the corners of a banded brick of notes held low in both hands, head bowed over the count
    assert BEAT['pose'] == 'count-notes' and BEAT['look'] == 'down', BEAT
    WITNESS = chair(WX, WZ + 0.05, 0)
    x, z = WX, WZ
    before = set(k.scene.objects)

    def limb(a, b, r):
        rod(a, b, r, k.WOOD, r2=r * 0.85)
        blob(a[0], a[1], a[2], r * 1.3, r * 1.3, r * 1.3, k.JOINT)
    blob(x, 0.84, z + 0.03, 0.15, 0.1, 0.11, k.WOOD)                                    # narrow hips, on the seat
    blob(x, 1.0, z - 0.04, 0.13, 0.12, 0.09, k.WOOD)                                    # a flat middle
    blob(x, 1.16, z - 0.07, 0.16, 0.15, 0.1, k.WOOD)                                    # a thin chest, leaning in
    for sd in (-1, 1):
        limb((x + sd * 0.09, 0.82, z), (x + sd * 0.1, 0.8, z - 0.42), 0.058)            # thigh, into the knee space
        limb((x + sd * 0.1, 0.8, z - 0.42), (x + sd * 0.12, 0.44, z - 0.32), 0.045)
        blob(x + sd * 0.12, 0.42, z - 0.38, 0.045, 0.04, 0.1, k.WOOD)                   # foot on the ring
    # the brick, flat in his hands and tipped towards him just enough that the customer sees only its edge and band,
    # never a note's face; his right thumb riffles the corners of the top notes up at its left end
    n, TILT = Vector((x + 0.02, 1.1, z - 0.45)), 20                                     # its centre
    for sd, wr, hand in ((1, (x + 0.13, 1.08, z - 0.4), (n.x + 0.085, 1.1, z - 0.45)),   # his left hand grips it,
                         (-1, (x - 0.13, 1.1, z - 0.39), (n.x - 0.085, 1.13, z - 0.45))):  # his right riffles it
        sh, el = (x + sd * 0.17, 1.28, z - 0.07), (x + sd * 0.22, 1.04, z - 0.22)
        limb(sh, el, 0.04)
        limb(el, wr, 0.034)
        blob(*hand, 0.04, 0.042, 0.036, k.WOOD)
    L, D, T = 0.078, 0.035, 0.012                                                       # half length, half depth, half
    tilt = Matrix.Translation((n.x, n.z, n.y)) @ Matrix.Rotation(-math.radians(TILT), 4, 'X')         @ Matrix.Translation((-n.x, -n.z, -n.y))                                        # thickness; top towards him
    parts = [box(n.x - L, n.x + L, n.y - T, n.y + T, n.z - D, n.z + D, NOTE),
             box(n.x - 0.018, n.x + 0.018, n.y - T - 0.002, n.y + T + 0.002, n.z - D - 0.002, n.z + D + 0.002,
                 'd8d2c4')]                                                             # its paper band
    for i, lift in enumerate((10, 18, 26)):                                             # corners riffled up
        o = box(n.x - L, n.x + L, n.y + T + i * 0.001, n.y + T + 0.001 + i * 0.001, n.z - D, n.z + D, NOTE)
        pivot = Matrix.Translation((n.x + 0.02, 0, n.y + T))
        o.data.transform(pivot @ Matrix.Rotation(math.radians(lift), 4, 'Y') @ pivot.inverted())
        parts.append(o)
    for o in parts:
        o.data.transform(tilt)
    limb((x, 1.3, z - 0.1), (x, 1.37, z - 0.15), 0.032)                                 # neck, bent forward
    h = Vector((x, 1.445, z - 0.19))
    tip = math.radians(35)                                                              # head bowed over the notes
    f, u = Vector((0, -math.sin(tip), -math.cos(tip))), Vector((0, math.cos(tip), -math.sin(tip)))
    c = Matrix.Translation((h.x, h.z, h.y)) @ Matrix.Rotation(tip, 4, 'X') @ Matrix.Translation((-h.x, -h.z, -h.y))
    blob(*h, 0.074, 0.108, 0.084, k.WOOD).data.transform(c)                             # head, long and narrow
    blob(*(h + f * 0.086), 0.02, 0.028, 0.02, k.WOOD)                                   # nose
    for sd in (-1, 1):                                                                  # eyes, lids lowered to the notes
        e = h + 0.072 * (math.cos(math.radians(28)) * f + Vector((sd * math.sin(math.radians(28)), 0, 0))) + 0.02 * u
        blob(*e, 0.013, 0.009, 0.013, '2a1f16')
    blob(*(h + u * 0.035 - f * 0.045), 0.08, 0.088, 0.084, '1e1a18').data.transform(c)   # thick black hair
    HEAD = set(k.scene.objects) - before
    WITNESS |= HEAD

    t = (ZT - eye[2]) / (WZ - eye[2])
    check(cam, WITNESS, HEAD, (eye[0] + t * (WX - eye[0]), DT, ZT))
    return cam, (-0.55, 0.3, -0.75)


cam, sun = {'latin-america': vice_president, 'mediterranean': teller}[THEME]()
bpy.app.handlers.render_pre.append(glow)
k.render(cam, Path(__file__).parent / f'render-{THEME}.png', sun=sun)
