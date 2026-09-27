"""Hotel: two sets in one hotel, picked by the theme.

Mediterranean: the manager behind the reception desk of a small hotel lobby, dressed Mediterranean in shape only.

Level camera turned 35 degrees. The desk wraps round the manager: its left half squares up to the camera, its right
half runs diagonally away to the right, and both ends return to the wall behind him. A desk parallel to the wall all
the way would come towards the camera on the left and run off the bottom of the frame; this one, its foot recessed,
stays whole. Behind him, inside the safe box: pigeonholes and a board of keys; on the desk a plant, a bell, a monitor
and a lamp, each clear of the phone strip edges. Left of the desk a shallow bay with a shuttered arched window; right
of it the wall runs on past a niche with a vase and an arched doorway to the corner. Floor tiles, skirting, dado rail
and ceiling beams lock the perspective.

The sun comes low from the upper left through glazed arched doors in the left wall, which the camera cannot see, and
lays their barred patches on the floor and walls of the bay and on the end and front of the desk. Nothing stands on the floor in view: it would sit in the
subtitle band.

Africa: a young bellhop waits in the lift lobby of a mid-range city hotel, his right hand on the near post of a
brass luggage trolley loaded with a guest's cases, his left hand at his side, looking flatly at the visitor. The
camera is the visitor walking in from the entrance, looking into the lobby's inside corner (turned 40 degrees): the
lift wall, clad in pale stone with coursing joints, runs away to the left, a plain painted wall with a bench and a
framed abstract print over it runs away to the right. Two steel lifts, each with a floor indicator over it; he stands
just left of the near one, its call panel on its far side, a wall sconce between the lifts above the trolley, a plant
in a pot beyond the far lift. The trolley runs straight away from the camera beside him, so it stays inside the phone
strip. Warm downlights in the ceiling scallop the walls; the sun comes low from the upper left through the glazed
entrance off-frame left and lays its barred patches across the polished floor tiles in front of him.

Rendered per theme by ../../kit/storyboard.py: the theme's acting beat in scene.json picks the manager's pose and
where he looks; the bellhop's pose is built here, since the kit's mannequin has no trolley pose.
The latin-america theme is its own set, the house detective in the lobby lounge: lounge.py.
"""
import json
import math
import os
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'kit'))
import blender_kit as k  # noqa: E402
from blender_kit import box, cyl, rod  # noqa: E402
from frame import Cam  # noqa: E402

THEME = os.environ['THEME']
if THEME == 'latin-america':  # the house detective in the lobby lounge: its own set
    runpy.run_path(str(Path(__file__).with_name('lounge.py')))
    sys.exit()
beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
CAM = Cam(yaw=40, cy=226) if THEME == 'africa' else Cam()
k.start(3)
C, S = math.cos(CAM.yaw), math.sin(CAM.yaw)


def at(u, v):
    """The world (x, z) u metres right of and v metres ahead of the camera."""
    return u * C + v * S, -u * S + v * C


def offset(line, t):
    """A polyline of world (x, z) points moved t metres to its left, mitred at the corners."""
    ns = []
    for a, b in zip(line, line[1:]):
        d = math.dist(a, b)
        ns.append((-(b[1] - a[1]) / d, (b[0] - a[0]) / d))
    out = []
    for i, p in enumerate(line):
        a, b = ns[max(i - 1, 0)], ns[min(i, len(ns) - 1)]
        m = t / (1 + a[0] * b[0] + a[1] * b[1])
        out.append((p[0] + (a[0] + b[0]) * m, p[1] + (a[1] + b[1]) * m))
    return out


def prism(line, t0, t1, y0, y1, col):
    """The strip between offsets t0 and t1 of a polyline, standing from height y0 to y1."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, z, y0)) for x, z in offset(line, t0) + offset(line, t1)[::-1]])
    top = bmesh.ops.extrude_face_region(bm, geom=[face])['geom']
    bmesh.ops.translate(bm, vec=(0, 0, y1 - y0), verts=[v for v in top if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k.obj(bm, col)


def cut(target, *cutters):
    """Cut the cutters out of `target` (an arch, a niche); the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def arch(x0, x1, y0, spring, z0, z1, along='x'):
    """A cutter for an arched opening, x0-x1 wide along the wall (z0-z1 when the wall runs along z), from y0 up."""
    r = (x1 - x0) / 2
    if along == 'x':
        return box(x0, x1, y0, spring, z0, z1, '000000'), rod((x0 + r, spring, z0), (x0 + r, spring, z1), r, '000000', seg=48)
    return box(z0, z1, y0, spring, x0, x1, '000000'), rod((z0, spring, x0 + r), (z1, spring, x0 + r), r, '000000', seg=48)


def front_desk():
    """The manager behind the reception desk (mediterranean)."""
    wx, wz = CAM.ahead(5.0)                       # the manager, centred in the frame
    Z = wz + 1.2                                  # the wall behind him
    XL, XR = -0.8, 10.0                           # the left wall (out of frame) and the right wall
    XS, ZN = 1.2, 7.5                             # the bay left of the desk: its side and its back wall
    TOP = 1.1                                     # the desk's height
    FLOOR, WALL, TRIM, BEAM = 'c98f6a', 'e8e0d0', 'b8ad98', '7a5a3c'

    # floor, tiled; ceiling and its beams
    box(XL - 0.3, XR + 0.3, -0.05, 0, -1.3, ZN + 0.3, FLOOR)
    for i in range(-3, 22):
        box(XL, XR, 0, 0.003, i * 0.4 - 0.006, i * 0.4 + 0.006, '8e6248')
    for i in range(-2, 27):
        box(i * 0.4 - 0.006, i * 0.4 + 0.006, 0, 0.003, -1.3, ZN, '8e6248')
    box(XL - 0.3, XR + 0.3, 3.3, 3.45, -1.3, ZN + 0.3, WALL)
    x = XL + 0.4
    while x < XR:
        box(x - 0.08, x + 0.08, 3.1, 3.3, -1.3, ZN, BEAM)
        x += 1.1

    # walls: behind him, the bay's side and back, the right wall, the left wall with its arched doors, one behind the camera
    back = box(XS, XR, 0, 3.3, Z, Z + 0.3, WALL)
    box(XS, XS + 0.3, 0, 3.3, Z, ZN + 0.3, WALL)
    bay = box(XL - 0.3, XS, 0, 3.3, ZN, ZN + 0.3, WALL)
    box(XR, XR + 0.3, 0, 3.3, -1.3, Z + 0.3, WALL)
    left = box(XL - 0.3, XL, 0, 3.3, -1.3, ZN + 0.3, WALL)
    box(XL, XR, 0, 3.3, -1.6, -1.3, WALL)
    for zc in (0.2, 1.9, 3.6, 5.3, 7.0):              # glazed doors: their bars stripe the patches of sun, so they read as light
        cut(left, *arch(zc - 0.6, zc + 0.6, 0, 2.45, XL - 0.4, XL + 0.1, along='z'))
        box(XL - 0.2, XL - 0.14, 0, 3.05, zc - 0.03, zc + 0.03, 'f4f1ea')
        for y in (0.9, 1.7, 2.45):
            box(XL - 0.2, XL - 0.14, y - 0.03, y + 0.03, zc - 0.6, zc + 0.6, 'f4f1ea')

    # skirting and a dado rail round the visible walls
    for x0, x1, z0, z1 in ((XS + 0.3, XR, Z - 0.02, Z), (XL, XS, ZN - 0.02, ZN), (XS - 0.02, XS, Z, ZN), (XR - 0.02, XR, -1.3, Z)):
        box(x0, x1, 0, 0.12, z0, z1, TRIM)
        box(x0, x1, 1.0, 1.04, z0 - 0.01, z1 + 0.01, TRIM)

    # the bay's window: an arched recess closed by louvred shutters, on a sill
    cut(bay, *arch(0.35, 1.0, 1.25, 2.05, ZN - 0.05, ZN + 0.15))
    box(0.3, 1.05, 1.2, 1.25, ZN - 0.08, ZN + 0.02, TRIM)
    for x0, x1 in ((0.36, 0.67), (0.68, 0.99)):
        box(x0, x0 + 0.03, 1.25, 2.05, ZN + 0.06, ZN + 0.1, '5f7f6a')
        box(x1 - 0.03, x1, 1.25, 2.05, ZN + 0.06, ZN + 0.1, '5f7f6a')
        y = 1.29
        while y < 2.02:
            box(x0 + 0.03, x1 - 0.03, y, y + 0.025, ZN + 0.07, ZN + 0.09, '5f7f6a')
            y += 0.055

    # right of the desk: a niche with a vase and an arched doorway into a dim corridor
    cut(back, *arch(6.7, 7.2, 1.35, 1.85, Z - 0.05, Z + 0.2), *arch(7.9, 8.8, -0.1, 2.2, Z - 0.1, Z + 0.4))
    k.asset('ceramic_vase_01', 6.95, Z + 0.08, 0.38, ['d9c7a8'], y0=1.35)
    box(7.6, 9.1, 0, 3.3, 7.0, 7.3, 'c9bfae')
    box(7.3, 7.6, 0, 3.3, Z + 0.3, 7.3, 'c9bfae')
    box(9.1, 9.4, 0, 3.3, Z + 0.3, 7.3, 'c9bfae')

    def sconce(x, y, col='3a3a3a'):
        """A wall light on the back wall: a plate, a curved arm and a flared shade."""
        box(x - 0.05, x + 0.05, y - 0.08, y + 0.08, Z - 0.02, Z, col)
        rod((x, y, Z - 0.02), (x, y + 0.02, Z - 0.14), 0.012, col)
        cyl(x, Z - 0.16, 0.05, y, y + 0.14, 'efe3c2', r2=0.09, seg=24)

    sconce(2.1, 2.0)
    sconce(9.45, 2.0)

    # the desk: a recessed foot, a panelled body and a top that overhangs it, round a polyline along its front
    A, B = at(-1.3, 4.42), at(0.25, 4.42)
    Cx = B[0] + 3.4
    line = [(A[0], Z), A, B, (Cx, B[1]), (Cx, Z)]
    prism(line, 0.2, 0.4, 0, 0.1, '4a3526')
    prism(line, 0.03, 0.42, 0.1, TOP - 0.05, 'a0663f')
    prism(line, 0.0, 0.45, TOP - 0.05, TOP, 'e0d2b8')
    for y in (0.16, TOP - 0.16):
        prism(line, 0.015, 0.03, y, y + 0.04, 'b67a4e')
    for p, q in zip(line, line[1:]):                   # stiles between the panels
        n = max(1, round(math.dist(p, q) / 0.55))
        for i in range(1, n):
            t = i / n
            a = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            d = 0.02 / math.dist(p, q)
            prism([(a[0] - (q[0] - p[0]) * d, a[1] - (q[1] - p[1]) * d), (a[0] + (q[0] - p[0]) * d, a[1] + (q[1] - p[1]) * d)],
                  0.015, 0.03, 0.16, TOP - 0.12, 'b67a4e')

    # on the wall behind him: pigeonholes, five across and four high, a few with a letter in; a board of keys beside them
    x0, x1, y0, y1 = 3.35, 4.6, 1.5, 2.45
    box(x0, x1, y0, y1, Z - 0.02, Z, '6b4a2e')
    for i in range(6):
        xx = x0 + i * (x1 - x0) / 5
        box(xx - 0.015, xx + 0.015, y0, y1, Z - 0.3, Z - 0.02, '8a5a36')
    for j in range(5):
        yy = y0 + j * (y1 - y0) / 4
        box(x0 - 0.015, x1 + 0.015, yy - 0.015, yy + 0.015, Z - 0.3, Z - 0.02, '8a5a36')
    for i, j in ((0, 1), (2, 3), (3, 0), (4, 2), (1, 2)):
        xx, yy = x0 + (i + 0.5) * (x1 - x0) / 5, y0 + j * (y1 - y0) / 4 + 0.015
        box(xx - 0.09, xx + 0.09, yy, yy + 0.02, Z - 0.26, Z - 0.1, 'f4f1ea')
    box(2.75, 3.2, 1.55, 2.25, Z - 0.03, Z, '6b4a2e')
    for j, n in ((0, 4), (1, 3)):
        for i in range(n):
            hx, hy = 2.84 + i * 0.1 + j * 0.05, 2.15 - j * 0.33
            rod((hx, hy, Z - 0.03), (hx, hy + 0.01, Z - 0.07), 0.006, 'c9a227')
            if (i + j) % 3 != 1:
                rod((hx, hy - 0.005, Z - 0.06), (hx, hy - 0.07, Z - 0.06), 0.004, 'c9a227')         # the key
                k.blob(hx, hy - 0.14, Z - 0.06, 0.018, 0.07, 0.012, '8a2f2a')                        # its fob

    # the manager: pose and gaze from the theme's acting beat
    d = math.hypot(wx, wz)
    look = {'aside': (0.087, 0, -0.996), 'camera': (-wx / d, 0, -wz / d)}[beat.get('look', 'aside')]
    k.mannequin(wx, wz, look=look, table_z=wz - 0.2, pose=beat.get('pose', 'lean'), table_y=TOP)

    # on the desk: a plant at its left end, a bell by his hand, a monitor and a lamp along the right
    k.asset('potted_plant_02', *at(-1.15, 4.66), 0.34, ['3f7a3a', 'b8643c'], y0=TOP)
    bx, bz = at(-0.5, 4.6)
    cyl(bx, bz, 0.05, TOP, TOP + 0.012, '4a4a4a', seg=24)
    k.blob(bx, TOP + 0.012, bz, 0.045, 0.04, 0.045, 'd8b04a')
    cyl(bx, bz, 0.006, TOP + 0.05, TOP + 0.066, '4a4a4a', seg=8)
    mx, mz = 4.8, B[1] + 0.3
    box(mx - 0.1, mx + 0.1, TOP, TOP + 0.015, mz - 0.07, mz + 0.07, '2a2a2a', turn=-25)
    box(mx - 0.02, mx + 0.02, TOP, TOP + 0.2, mz + 0.03, mz + 0.06, '2a2a2a', turn=-25)
    box(mx - 0.25, mx + 0.25, TOP + 0.12, TOP + 0.43, mz + 0.06, mz + 0.09, '1f2a36', turn=-25)
    k.asset('desk_lamp_arm_01', 5.75, B[1] + 0.25, 0.5, ['2f5f8a'], y0=TOP, turn=150)

    k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.93, 0.51, -0.37))


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1, spot=None):
    """A lamp's light at world point `at`, casting no shadow; spots and areas aim at a point."""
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


def lift_lobby():
    """The bellhop waiting at the lifts with a guest's luggage (africa)."""
    wx, wz = CAM.ahead(5.5)
    ZA, XB = wz + 1.6, 7.0                    # the lift wall behind him, the right wall; they meet in the corner
    XL, ZF, TOP = -1.5, -2.0, 2.7             # the entrance wall off-frame left, the wall behind the camera, ceiling
    FLOOR, GROUT, WALL, SKIRT, STEEL, DOOR = 'd8ccb4', 'b5a78c', 'e6ddcc', '5a4a3a', '9aa0a6', 'b4b9be'
    glow = []                                 # (object, colour, strength): lit from within at render time

    # polished floor tiles, 60 cm, square to the walls; the ceiling
    floor = box(XL, XB, -0.05, 0, ZF, ZA, FLOOR)
    for i in range(-3, 13):
        box(XL, XB, 0, 0.002, i * 0.6 - 0.005, i * 0.6 + 0.005, GROUT)
    for i in range(-2, 12):
        box(i * 0.6 - 0.005, i * 0.6 + 0.005, 0, 0.002, ZF, ZA, GROUT)
    box(XL, XB, TOP, TOP + 0.1, ZF, ZA, 'f2eee6')

    # walls: the lift wall, the right wall, the one behind the camera, the entrance wall with its glazing
    box(XL, XB + 0.2, 0, TOP, ZA, ZA + 0.2, 'd4c3a4')                                  # clad in pale stone
    for y in (0.6, 1.2, 1.8, 2.4):
        box(XL, XB, y - 0.004, y + 0.004, ZA - 0.004, ZA, 'b3a080')
    box(XB, XB + 0.2, 0, TOP, ZF, ZA, WALL)
    box(XL, XB, 0, TOP, ZF - 0.2, ZF, WALL)
    entrance = box(XL - 0.2, XL, 0, TOP, ZF, ZA, WALL)
    cut(entrance, box(XL - 0.4, XL + 0.2, 0, 2.4, -1.4, 3.4, '000000'))
    for z in (-1.4, -0.4, 0.6, 1.6, 2.4, 3.4):                                         # mullions and a transom
        box(XL - 0.12, XL - 0.06, 0, 2.4, z - 0.04, z + 0.04, '4a4a4a')
    box(XL - 0.12, XL - 0.06, 2.1, 2.16, -1.4, 3.4, '4a4a4a')
    for x0, x1, z0, z1 in ((XL, XB, ZA - 0.015, ZA), (XB - 0.015, XB, ZF, ZA)):          # skirting
        box(x0, x1, 0, 0.1, z0, z1, SKIRT)

    # two lifts in the wall behind him, brushed steel doors in a steel surround, a floor indicator over each
    def lift(x0, x1):
        box(x0 - 0.1, x1 + 0.1, 0, 2.2, ZA - 0.04, ZA, STEEL)
        xm = (x0 + x1) / 2
        box(x0, xm - 0.004, 0.01, 2.1, ZA - 0.05, ZA - 0.03, DOOR)
        box(xm + 0.004, x1, 0.01, 2.1, ZA - 0.05, ZA - 0.03, DOOR)
        box(x0 - 0.1, x1 + 0.1, 0, 0.012, ZA - 0.12, ZA - 0.04, STEEL)                  # the sill
        box(xm - 0.18, xm + 0.18, 2.28, 2.38, ZA - 0.03, ZA, '1e1e1e')
        glow.append((box(xm - 0.03, xm + 0.03, 2.31, 2.35, ZA - 0.035, ZA - 0.03, 'ff9a3a'), 'ff9a3a', 4))

    lift(1.95, 2.95)
    lift(4.95, 5.95)
    # the call panel right of the near lift: up and down buttons on a steel plate
    px = 6.3
    box(px - 0.06, px + 0.06, 1.0, 1.26, ZA - 0.015, ZA, STEEL)
    for y in (1.08, 1.18):
        glow.append((rod((px, y, ZA - 0.025), (px, y, ZA - 0.01), 0.022, 'fff0c8'), 'fff0c8', 2))
    # the wall sconce by the lifts, a glowing drum on a plate
    sx, sy = 3.95, 2.1
    box(sx - 0.05, sx + 0.05, sy - 0.1, sy + 0.1, ZA - 0.02, ZA, '3a3a3a')
    glow.append((cyl(sx, ZA - 0.1, 0.08, sy - 0.12, sy + 0.12, 'fff0c8'), 'fff0c8', 3))
    light('POINT', (sx, sy, ZA - 0.3), 20, size=0.1)

    # ceiling downlights: a glowing disc each, pointing down
    for x, z in ((1.0, ZA - 0.8), (3.9, ZA - 0.8), (6.5, ZA - 0.8), (6.2, 2.6), (wx, wz), (1.5, 1.5)):
        glow.append((cyl(x, z, 0.07, TOP - 0.01, TOP, 'fff4d8'), 'fff4d8', 8))
        light('SPOT', (x, TOP - 0.05, z), 120, col='ffcf8f', aim=(x, 0, z), spot=110, size=0.05)

    # on the right wall: an upholstered bench; by the far lift a tall plant in a pot
    b0, b1 = 3.0, 4.6
    box(XB - 0.5, XB - 0.02, 0.36, 0.46, b0, b1, '6a4a3a')
    for z in (b0 + 0.06, b1 - 0.06):
        for x in (XB - 0.44, XB - 0.08):
            box(x - 0.025, x + 0.025, 0, 0.36, z - 0.025, z + 0.025, '3a2a1e')
    # over the bench, centred on it at eye height: a framed abstract print, blocks of muted colour
    fz, fy = (b0 + b1) / 2, 1.55
    box(XB - 0.04, XB, fy - 0.38, fy + 0.38, fz - 0.55, fz + 0.55, '4a3a2c')             # dark wooden frame
    box(XB - 0.045, XB - 0.04, fy - 0.32, fy + 0.32, fz - 0.49, fz + 0.49, 'e8e0cc')     # the pale ground
    for y0, y1, z0, z1, col in ((-0.24, 0.1, -0.4, -0.02, 'c08a4a'), (-0.1, 0.24, 0.06, 0.4, '4f7a78'),
                                (-0.26, -0.12, 0.0, 0.3, 'a8503a')):
        box(XB - 0.05, XB - 0.045, fy + y0, fy + y1, fz + z0, fz + z1, col)
    k.asset('potted_plant_01', 1.3, ZA - 0.35, 1.3, ['3f7a3a', '8a8378'])

    # the trolley and the bellhop, built in the camera's frame at his feet (u right, v away), then set in the room
    before = set(k.scene.objects)
    tu0, tu1, tv0, tv1 = -0.8, -0.32, 0.1, 1.1                        # the deck, left of him, running away
    BRASS = 'c9a227'
    box(tu0, tu1, 0.14, 0.22, tv0, tv1, '8a2f2a')                    # carpeted deck
    for u in (tu0, tu1):
        rod((u, 0.22, tv0), (u, 0.22, tv1), 0.018, BRASS)            # bumper rails
    for u in (tu0 + 0.06, tu1 - 0.06):                               # casters
        for v in (tv0 + 0.08, tv1 - 0.08):
            rod((u - 0.015, 0.05, v), (u + 0.015, 0.05, v), 0.05, '2a2a2a')
            box(u - 0.025, u + 0.025, 0.05, 0.14, v - 0.02, v + 0.02, '6a6a6a')
    r = (tu1 - tu0) / 2 - 0.01
    for v in (tv0 + 0.02, tv1 - 0.02):                               # an arch at each end
        for u in (tu0 + 0.01, tu1 - 0.01):
            rod((u, 0.22, v), (u, 1.55, v), 0.017, BRASS)
        pts = [((tu0 + tu1) / 2 - r * math.cos(math.pi * i / 10), 1.55 + r * math.sin(math.pi * i / 10)) for i in range(11)]
        for (u0, y0), (u1, y1) in zip(pts, pts[1:]):
            rod((u0, y0, v), (u1, y1, v), 0.017, BRASS)
    rod(((tu0 + tu1) / 2, 1.55 + r, tv0 + 0.02), ((tu0 + tu1) / 2, 1.55 + r, tv1 - 0.02), 0.017, BRASS)   # hanging rail
    # the guest's luggage: a big hard case on its end, a case lying flat with a small one on it, a holdall
    box(tu0 + 0.04, tu0 + 0.3, 0.22, 0.92, tv1 - 0.5, tv1 - 0.05, '2e4a6b')
    box(tu0 + 0.3, tu1 - 0.03, 0.22, 0.46, tv0 + 0.3, tv1 - 0.1, '3a3a3a')
    box(tu0 + 0.32, tu1 - 0.05, 0.46, 0.7, tv0 + 0.45, tv1 - 0.2, '7a2e2a')
    k.blob((tu0 + tu1) / 2, 0.33, tv0 + 0.16, 0.2, 0.1, 0.1, '5a5a3a')           # a soft holdall across the front

    def limb(a, b, rr):
        rod(a, b, rr, k.WOOD, r2=rr * 0.85)
        k.blob(a[0], a[1], a[2], rr * 1.3, rr * 1.3, rr * 1.3, k.JOINT)

    k.blob(0, 1.24, 0, 0.2, 0.2, 0.12, k.WOOD)                                  # chest
    k.blob(0, 1.08, 0, 0.16, 0.14, 0.11, k.WOOD)                                # belly
    k.blob(0, 0.97, 0, 0.17, 0.1, 0.11, k.WOOD)                                 # pelvis
    for sd in (-1, 1):
        limb((sd * 0.1, 0.92, 0), (sd * 0.1, 0.5, -0.02), 0.065)
        limb((sd * 0.1, 0.5, -0.02), (sd * 0.1, 0.08, 0), 0.05)
        k.blob(sd * 0.1, 0.045, -0.04, 0.045, 0.045, 0.1, k.WOOD)
    limb((-0.2, 1.4, 0), (-0.3, 1.16, 0.02), 0.045)                             # his right hand grips the trolley's
    limb((-0.3, 1.16, 0.02), (tu1 + 0.03, 1.04, tv0 + 0.06), 0.038)            # near post at hip height
    k.blob(tu1 + 0.01, 1.01, tv0 + 0.06, 0.045, 0.065, 0.05, k.WOOD)
    limb((0.2, 1.4, 0), (0.23, 1.12, 0), 0.045)                                 # his left hanging at his side
    limb((0.23, 1.12, 0), (0.24, 0.86, 0), 0.038)
    k.blob(0.24, 0.81, 0, 0.035, 0.06, 0.045, k.WOOD)
    limb((0, 1.44, 0), (0, 1.52, -0.01), 0.035)                                 # neck
    k.blob(0, 1.62, -0.02, 0.075, 0.105, 0.085, k.WOOD)                         # head, looking at the camera
    k.blob(0, 1.605, -0.105, 0.02, 0.028, 0.02, k.WOOD)
    for e in (-28, 28):
        k.blob(math.sin(math.radians(e)) * 0.078, 1.635, -0.02 - math.cos(math.radians(e)) * 0.078, 0.013, 0.013, 0.013, '2a1f16')
    m = Matrix.Translation((wx, wz, 0)) @ Matrix.Rotation(-CAM.yaw, 4, 'Z')    # his feet's frame to the world
    for o in set(k.scene.objects) - before:
        o.data.transform(m)

    light('AREA', (wx - 1.0, 2.4, wz - 2.2), 30, aim=(wx, 1.4, wz), size=1.5)  # soft fill from the entrance side

    def lamps(scene, *_):
        """Just before the shaded pass: lamps lit from within, the floor polished, the sun warm and low."""
        if bpy.context.view_layer.material_override:
            return
        for o, col, strength in glow:
            mat = bpy.data.materials.new('glow')
            em = mat.node_tree.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
            mat.node_tree.links.new(em.outputs[0], mat.node_tree.nodes['Material Output'].inputs['Surface'])
            o.data.materials.clear()
            o.data.materials.append(mat)
        mat = bpy.data.materials.new('polished')                                 # the floor tiles catch the lights
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = k.rgb(FLOOR)
        mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
        floor.data.materials.clear()
        floor.data.materials.append(mat)
        sun = bpy.data.lights['sun']
        sun.energy, sun.color = 4.5, k.rgb('ffd9a0')[:3]

    bpy.app.handlers.render_pre.append(lamps)
    k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.85, 0.45, -0.3))


{'africa': lift_lobby}.get(THEME, front_desk)()
