"""Library: a different library per theme; THEME picks the set. The mediterranean archive basement is its own file,
archive.py.

east-asia: the circulation desk of a modern public library, seen by a patron walking up to it. The clerk, a young man,
stands behind the long white counter checking in returns: his right hand lays a book flat on the RFID check-in pad
set into the counter top (a dark rectangle with a small status light), his left takes the next book off the pile of
returns, head bowed over the job, only half aware of the visitor. No handheld scanner. The counter carries what the
job needs: the check-in screen and keyboard off to his right, the pile of returns by his left hand. The return
trolley stands at his left, parked just past the counter's end, its three shelves full. Behind him, the staff side: a low sorting shelf of returns waiting to go back, and the back wall with what a public
library pins up, all unreadable: a wide framed map of the district right behind his head, a clock, a corkboard of
notices and a few posters. To the left, one straight run of plain shelving units along the back wall, under a
ceiling of LED panels in rows.

The camera is the patron, at eye height 3.5 m from him, turned 35 degrees to the left: the counter's front and its
near end both show, the back wall and its shelves run away to the left. The counter cuts him at the hips; his visible
middle sits on the jig's middle line (horizon moved with frame.Cam's cy).

Light is cool, deliberately cooler than the warm scenes, but not even: only some of the LED ceiling panels are on,
the ones over the counter brightest, so the desk sits in a pool of light while the shelves and the far end of the
room fall into shade, with deep shadow under the counter's overhang, the shelves and the trolley. Strong daylight
through the glass entrance front behind the patron's left shoulder lays its mullions across the darker floor.

south-asia: the reference room of an old institutional library. The reference librarian, a woman in her sixties,
stands at the heavy teak reference desk with both hands flat on a big reference volume lying open before her, and
peers at the visitor over the reading glasses low on her nose, their chain looped round her neck. Behind her the
back wall is teak shelving of old bound volumes floor to cornice, with the card catalogue built into the base of one
bay at her left: a deeper cabinet of small drawers. There is no lamp on the desk. In the left wall stand tall glazed
windows in a teak architrave, their louvred teak shutters hung inside, one leaf shut and one swung partly open against
the heat; a big leafy plant in a terracotta pot fills the front corner by the window. (The ceiling fan was dropped:
under this high ceiling, at this eye height, its mount is always out of frame.)

The camera is the visitor standing off the desk's end, at eye height 4.5 m from her, turned 40 degrees to the left
into the room's inside corner: the window wall runs away on the left, the shelved back wall on the right. The desk
cuts her at the hips; her visible middle sits on the jig's middle line.

Warm afternoon sun comes low from the upper left through the shutters and lays slatted light across the desk, the
open book and the floor; with the room's daylight and a soft fill from the visitor's side it keeps her a little
brighter than the room.

Rendered by ../../kit/storyboard.py; the clerk's pose is built here, since the kit's mannequin has no check-in pose, and
the librarian is the kit's 'lean' with glasses and chain added.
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

if os.environ['THEME'] == 'mediterranean':    # the archivist in the basement stacks: its own set, built by archive.py
    import runpy
    runpy.run_path(str(Path(__file__).with_name('archive.py')))
    sys.exit()

THEME = os.environ['THEME']
BEAT = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][THEME]
BOOKS = ['7a2e2a', '2e4a6b', '3e5a3a', 'b89a5a', '5a3a52', 'd8cfb8', 'c8553d', '2a6f8f', 'e0b84a', '4a4a52', '8fae5a',
         'e8e2d4']
GLOW = []                                     # (object, colour, strength): lit from within at render time
SLABS = {}                                    # colour: boxes, built as one object each (thousands of books)


def light(kind, at, energy, col='ffd9a0', aim=None, size=0.1, shadow=False, spot=None):
    """A light at world point `at`, casting no shadow unless asked; spots and areas aim at a point, a spot's cone
    `spot` degrees wide."""
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = energy, k.rgb(col)[:3]
    data.shadow_soft_size, data.use_shadow = size, shadow
    if kind == 'AREA':
        data.size = size
    if spot:
        data.spot_size, data.spot_blend = math.radians(spot), 0.7
    o = bpy.data.objects.new(kind, data)
    o.location = (at[0], at[2], at[1])
    if aim:
        d = Vector((aim[0] - at[0], aim[2] - at[2], aim[1] - at[1]))
        o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    k.scene.collection.objects.link(o)


def slab(x0, x1, y0, y1, z0, z1, col):
    """A box added to its colour's object (see build_slabs)."""
    SLABS.setdefault(col, []).append((x0, x1, y0, y1, z0, z1))


def build_slabs():
    for col, boxes in SLABS.items():
        bm = bmesh.new()
        for x0, x1, y0, y1, z0, z1 in boxes:
            vs = bmesh.ops.create_cube(bm, size=1)['verts']
            bmesh.ops.scale(bm, vec=(x1 - x0, z1 - z0, y1 - y0), verts=vs)
            bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (z0 + z1) / 2, (y0 + y1) / 2), verts=vs)
        k.obj(bm, col)


def shelving(a0, a1, face, height, rng, along='x', depth=0.3, levels=6, frame='d9dbdc', fill=0.9, cols=BOOKS):
    """A shelving run from a0 to a1 along x (books facing -z, their spines at z = face) or along z (facing +x, spines at
    x = face), filled unevenly with upright books; `fill` is the share of shelf left without gaps."""
    def s(u0, u1, y0, y1, v0, v1, col):
        if along == 'x':
            slab(u0, u1, y0, y1, face + v0, face + v1, col)
        else:
            slab(face - v1, face - v0, y0, y1, u0, u1, col)
    s(a0, a1, 0.08, height, depth - 0.02, depth, frame)                               # back
    n = max(1, round((a1 - a0) / 0.9))
    for i in range(n + 1):
        u = a0 + i * (a1 - a0) / n
        s(u - 0.012, u + 0.012, 0, height, 0, depth, frame)                          # uprights
    s(a0, a1, 0, 0.08, 0.02, depth, '8a8d90')                                        # plinth
    ys = [0.08 + i * (height - 0.1) / levels for i in range(levels + 1)]
    for y in ys[1:]:
        s(a0, a1, y - 0.02, y, 0, depth, frame)
    for lo, hi in zip(ys, ys[1:]):
        u = a0 + 0.02
        while u < a1 - 0.06:
            if rng.random() > fill:                                                   # a gap
                u += rng.uniform(0.08, 0.3)
                continue
            w, h = rng.uniform(0.022, 0.05), rng.uniform(0.5, 0.88) * (hi - lo - 0.03)
            if u + w > a1 - 0.02:
                break
            s(u, u + w, lo, lo + h, 0.02, depth - 0.04, rng.choice(cols))
            u += w + 0.002


def cut(target, *cutters):
    """Cut the cutters out of `target`; the cutters stay out of the render."""
    for c in cutters:
        m = target.modifiers.new('cut', 'BOOLEAN')
        m.object, m.operation = c, 'DIFFERENCE'
        c.hide_render = True


def glow(sun_energy, sun_col, world, shade=None):
    """A render_pre handler: just before the shaded pass, lamps lit from within, the sun and the shade's colour set;
    `shade` sets how far ambient occlusion reaches under things (m)."""
    def handler(scene, *_):
        if bpy.context.view_layer.material_override:
            return
        if shade:
            scene.eevee.fast_gi_distance = shade
        for o, col, strength in GLOW:
            m = bpy.data.materials.new('glow')
            em = m.node_tree.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
            m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
            o.data.materials.clear()
            o.data.materials.append(m)
        sun = bpy.data.lights['sun']
        sun.energy, sun.color = sun_energy, k.rgb(sun_col)[:3]
        scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = world
    return handler


# ---------------------------------------------------------------------------------------------------------------------
def circulation():
    CAM = Cam(yaw=-35, cy=295)
    k.start(21)
    rng = random.Random(21)
    WX, WZ = CAM.ahead(3.5)                   # the clerk
    ZB = WZ + 1.7                             # the back wall
    XL, XR, ZF, TOP = -12.5, 1.6, -1.6, 2.8   # side walls, the glass front behind the patron, the ceiling
    FLOOR, SEAM, WALL, CEIL = '8e949a', '7a8086', 'e4e6e6', 'f2f2f0'
    OAK, WHITE, STEEL, DARK = 'd2b48a', 'efefeb', 'a8acb0', '2a2d30'

    # floor in carpet tiles, the ceiling with its rows of LED panels, the walls; the glass front is behind the camera
    box(XL, XR, -0.05, 0, ZF, ZB, FLOOR)
    for i in range(int((XR - XL) / 0.6) + 1):
        slab(XL + i * 0.6 - 0.002, XL + i * 0.6 + 0.002, 0, 0.002, ZF, ZB, SEAM)
    for i in range(int((ZB - ZF) / 0.6) + 1):
        zz = ZF + i * 0.6
        for x0, x1 in (((XL, WX - 2.05), (WX + 0.8, XR)) if WZ - 0.9 < zz < WZ - 0.2 else ((XL, XR),)):
            slab(x0, x1, 0, 0.002, zz - 0.002, zz + 0.002, SEAM)       # stopped at the counter: the line art saw through it
    box(XL, XR, TOP, TOP + 0.1, ZF, ZB, CEIL)
    # Only some panels are on, so the room falls into pools of light and shade: the ones over the counter bright,
    # a few dim ones further off, the rest off; the far end of the room is left dark
    for j, z in enumerate([ZB - 0.9 - 1.8 * i for i in range(4)]):
        x, i = XR - 1.2, 0
        while x > XL + 0.5:
            near = abs(x - WX) < 1.8 and abs(z - WZ) < 1.5
            panel = box(x - 0.6, x + 0.6, TOP - 0.02, TOP, z - 0.3, z + 0.3, 'eef4ff' if near else 'c4cad2')
            if near or ((i + j) % 2 == 0 and x > -8):
                GLOW.append((panel, 'eef4ff', 5 if near else 1.5))
            box(x - 0.64, x + 0.64, TOP - 0.015, TOP, z - 0.34, z + 0.34, 'c8ccd0')     # its frame
            x, i = x - 2.4, i + 1
    light('SPOT', (WX, TOP - 0.05, WZ - 0.4), 300, col='e8f0ff', aim=(WX, 0, WZ - 0.4), size=0.3, shadow=True, spot=85)   # a pool on the desk
    light('AREA', (-5.0, TOP - 0.05, WZ), 35, col='e8f0ff', aim=(-5.0, 0, WZ), size=5)                                     # dim, the room
    box(XL, XR, 0, TOP, ZB, ZB + 0.2, WALL)
    box(XL - 0.2, XL, 0, TOP, ZF, ZB, WALL)
    box(XR, XR + 0.2, 0, TOP, ZF, ZB, WALL)
    box(XL, XR, 0, 0.1, ZB - 0.015, ZB, '8a8d90')                                     # skirting
    for i in range(int((XR - XL) / 1.2) + 1):                                         # the glass front: mullions only
        x = XL + i * 1.2
        box(x - 0.04, x + 0.04, 0, TOP, ZF - 0.1, ZF, '5a5e62')
    box(XL, XR, 2.2, 2.26, ZF - 0.1, ZF, '5a5e62')
    box(XL, XR, 2.65, TOP, ZF - 0.1, ZF, '5a5e62')

    # to the left, the library's shelves: one straight run of plain units along the back wall, full of books, capped
    # and closed at its near end by an oak end panel; nothing stands in front of it, so no planes overlap
    shelving(XL + 0.02, -5.6, ZB - 0.32, 2.3, random.Random(50), depth=0.32)
    box(XL + 0.02, -5.57, 2.3, 2.34, ZB - 0.34, ZB, OAK)                                  # top cap
    box(-5.6, -5.57, 0, 2.34, ZB - 0.34, ZB, OAK)                                         # end panel

    # the staff side behind him: a low sorting shelf of returns waiting to go back
    shelving(WX - 2.3, WX + 0.8, ZB - 0.4, 1.25, random.Random(60), depth=0.4, levels=3, fill=0.75)   # both sides of him

    # what the back wall carries, nothing readable and each clear of the phone strips: by the shelves a poster and
    # the clock; a wide framed map of the district right behind him, filling the wall either side of him on phones,
    # its colours pale so his dark hair reads against it; past him the corkboard of notices and two more posters
    def flat(x0, x1, y0, y1, col, t=0.0):
        """A flat thing on the back wall, standing t proud of it (layers stack by t)."""
        box(x0, x1, y0, y1, ZB - t - 0.01, ZB - t, col)

    for x0, x1, y0, y1, bg, parts in (
            (-5.57, -5.33, 1.3, 1.62, 'e8b04a', (((0.1, 0.9, 0.35, 0.85), 'c8553d'), ((0.1, 0.9, 0.1, 0.2), '2e4a6b'))),
            (-1.0, -0.72, 1.55, 1.95, 'a8c8d8', (((0.15, 0.85, 0.4, 0.9), '3e5a3a'), ((0.15, 0.6, 0.12, 0.25), 'f4f1ea'))),
            (-0.64, -0.38, 1.42, 1.96, 'f4f1ea', (((0, 1, 0.55, 1), '2a6f8f'), ((0.12, 0.88, 0.15, 0.4), 'e0b84a')))):
        flat(x0, x1, y0, y1, bg)                                                                   # the posters
        for (a, b, c, d), col in parts:
            flat(x0 + a * (x1 - x0), x0 + b * (x1 - x0), y0 + c * (y1 - y0), y0 + d * (y1 - y0), col, 0.01)
    cx, cy, r = -5.45, 1.84, 0.1                                                                 # the wall clock
    rod((cx, cy, ZB), (cx, cy, ZB - 0.04), r, '2a2d30', seg=32)
    rod((cx, cy, ZB - 0.04), (cx, cy, ZB - 0.045), r - 0.015, 'f4f4f0', seg=32)
    for a in range(0, 360, 30):                                                                  # hour ticks, no numerals
        t = math.radians(a)
        blob(cx + 0.078 * math.sin(t), cy + 0.078 * math.cos(t), ZB - 0.047, 0.006, 0.006, 0.003, '2a2d30')
    box(cx - 0.005, cx + 0.005, cy, cy + 0.065, ZB - 0.052, ZB - 0.047, '2a2d30')                # its hands
    box(cx, cx + 0.05, cy - 0.005, cy + 0.005, ZB - 0.052, ZB - 0.047, '2a2d30')
    M0, M1, MB, MT = -4.28, -2.32, 1.32, 2.2                                                     # the map behind him
    flat(M0, M1, MB, MT, '2a2d30')
    flat(M0 + 0.03, M1 - 0.03, MB + 0.03, MT - 0.03, 'efe9d8', 0.01)
    for u0, u1, v0, v1, col in ((0.04, 0.28, 0.55, 0.9, 'c8dcb4'), (0.6, 0.76, 0.28, 0.5, 'c8dcb4'),
                                (0.83, 0.96, 0.62, 0.92, 'c8dcb4'), (0.02, 0.36, 0.3, 0.37, 'a8c8dc'),
                                (0.34, 0.6, 0.22, 0.29, 'a8c8dc'), (0.58, 0.98, 0.12, 0.2, 'a8c8dc'),
                                (0.4, 0.41, 0.04, 0.96, 'cdc6b8'), (0.76, 0.77, 0.04, 0.96, 'cdc6b8'),
                                (0.02, 0.98, 0.7, 0.715, 'cdc6b8')):
        flat(M0 + u0 * (M1 - M0), M0 + u1 * (M1 - M0), MB + v0 * (MT - MB), MB + v1 * (MT - MB), col, 0.02)   # parks, river, roads
    flat(-1.92, -1.1, 1.38, 2.05, 'b8bcc0')                                                       # the corkboard
    flat(-1.89, -1.13, 1.41, 2.02, 'b08a5a', 0.01)
    for x0, y0, w, h, col in ((-1.85, 1.78, 0.14, 0.2, 'f4f1ea'), (-1.68, 1.82, 0.12, 0.16, 'f2e6a8'),
                              (-1.52, 1.72, 0.16, 0.24, 'f4f1ea'), (-1.3, 1.8, 0.13, 0.17, 'e8b8c0'),
                              (-1.82, 1.46, 0.16, 0.22, 'b8d8e8'), (-1.6, 1.5, 0.12, 0.15, 'f4f1ea'),
                              (-1.4, 1.45, 0.2, 0.2, 'f2e6a8')):
        flat(x0, x0 + w, y0, y0 + h, col, 0.02)                                                   # pinned notices
        blob(x0 + w / 2, y0 + h - 0.02, ZB - 0.04, 0.008, 0.008, 0.008, 'c0392b')                # each one's pin

    # the counter: a white top over a light oak front on a dark recessed plinth
    TT = 1.0
    CX0, CX1, CF, CB = WX - 2.0, WX + 0.75, WZ - 0.85, WZ - 0.22
    box(CX0 + 0.04, CX1 - 0.04, 0, 0.1, CF + 0.08, CB - 0.02, DARK)
    box(CX0, CX1, 0.1, TT - 0.03, CF + 0.02, CB, OAK)
    box(CX0 - 0.04, CX1 + 0.04, TT - 0.03, TT, CF - 0.04, CB + 0.02, WHITE)                  # overhanging
    for x in (CX0 + 0.9, CX0 + 1.85):                                                 # joints between its panels
        box(x - 0.006, x + 0.006, 0.1, TT - 0.03, CF + 0.015, CF + 0.02, 'b0936a')

    # on it, off to his right: the check-in screen turned towards him and its keyboard
    mx, mz = WX - 1.6, CB - 0.2
    box(mx - 0.1, mx + 0.1, TT, TT + 0.015, mz - 0.08, mz + 0.08, DARK, turn=35)
    box(mx - 0.025, mx + 0.025, TT, TT + 0.22, mz - 0.02, mz + 0.02, DARK, turn=35)
    box(mx - 0.27, mx + 0.27, TT + 0.14, TT + 0.47, mz - 0.03, mz + 0.0, '3a3e44', turn=35)
    box(WX - 1.28, WX - 0.95, TT, TT + 0.02, WZ - 0.5, WZ - 0.36, '4a4e52', turn=25)   # keyboard
    # by his left hand the pile of returns still to check in, spines every way
    for i, (w, d, h, t, col) in enumerate(((0.19, 0.27, 0.035, 5, '2a6f8f'), (0.16, 0.23, 0.03, -8, 'd8cfb8'),
                                            (0.17, 0.25, 0.045, 14, '7a2e2a'), (0.14, 0.21, 0.025, 2, 'e0b84a'))):
        y = TT + sum(b[2] for b in ((0.19, 0.27, 0.035), (0.16, 0.23, 0.03), (0.17, 0.25, 0.045))[:i])
        bx, bz = WX + 0.45 + 0.01 * i, WZ - 0.5 + 0.01 * (i % 2)
        box(bx - w / 2, bx + w / 2, y, y + h, bz - d / 2, bz + d / 2, col, turn=t)

    # the return trolley parked at his left, past the counter's end: three shelves of books, a push handle, casters
    T0, T1, TZ0, TZ1 = WX + 0.95, WX + 1.6, WZ + 0.1, WZ + 0.52   # clear of the SE and desktop edges
    for x in (T0, T1 - 0.02):
        box(x, x + 0.02, 0.12, 1.02, TZ0, TZ1, 'b8bcc0')                             # end panels
    for y in (0.14, 0.52, 0.9):
        box(T0, T1, y - 0.02, y, TZ0, TZ1, 'b8bcc0')
        u = T0 + 0.03
        while u < T1 - 0.06:
            if rng.random() < 0.08:
                u += rng.uniform(0.05, 0.12)
                continue
            w, h = rng.uniform(0.025, 0.05), rng.uniform(0.17, 0.3)
            if u + w > T1 - 0.03:
                break
            box(u, u + w, y, y + h, TZ0 + 0.04, TZ1 - 0.05, rng.choice(BOOKS), turn=rng.uniform(-4, 4))
            u += w + 0.004
    rod((T1, 1.0, TZ0 + 0.06), (T1 + 0.1, 1.02, TZ0 + 0.06), 0.012, STEEL)          # push handle
    rod((T1 + 0.1, 1.02, TZ0 + 0.06), (T1 + 0.1, 1.02, TZ1 - 0.06), 0.012, STEEL)
    rod((T1, 1.0, TZ1 - 0.06), (T1 + 0.1, 1.02, TZ1 - 0.06), 0.012, STEEL)
    for x in (T0 + 0.06, T1 - 0.06):
        for z in (TZ0 + 0.05, TZ1 - 0.05):
            rod((x, 0.12, z), (x, 0.08, z), 0.012, DARK)
            k.wheel(x, z, 0.05, 0.03, DARK)

    # the clerk: a wooden mannequin behind the counter, laying a book flat on the RFID check-in pad set into the
    # counter top with his right hand, his left taking the next book off the pile, head bowed over the pad
    assert (BEAT['pose'], BEAT['look']) == ('check-in', 'down'), BEAT
    x, z, W_ = WX, WZ, k.WOOD

    def limb(a, b, r):
        rod(a, b, r, W_, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    lean = 0.06
    blob(x, 1.24, z - 0.7 * lean, 0.2, 0.2, 0.12, W_)                               # chest, belly, pelvis
    blob(x, 1.08, z - 0.3 * lean, 0.16, 0.14, 0.11, W_)
    blob(x, 0.97, z, 0.17, 0.1, 0.11, W_)
    for sd in (-1, 1):
        limb((x + sd * 0.1, 0.92, z), (x + sd * 0.1, 0.5, z - 0.02), 0.065)
        limb((x + sd * 0.1, 0.5, z - 0.02), (x + sd * 0.1, 0.08, z), 0.05)
        blob(x + sd * 0.1, 0.045, z - 0.04, 0.045, 0.045, 0.1, W_)
    px, pz = x - 0.05, z - 0.46                                                      # the pad, flush in the top
    box(px - 0.17, px + 0.17, TT - 0.01, TT + 0.004, pz - 0.13, pz + 0.13, '1e2124')
    GLOW.append((blob(px - 0.14, TT + 0.006, pz - 0.105, 0.012, 0.004, 0.012, '5ee07a'), '5ee07a', 4))   # its status light
    box(px - 0.08, px + 0.08, TT + 0.004, TT + 0.034, pz - 0.115, pz + 0.115, 'c8553d', turn=-8)       # the book on it
    limb((x - 0.2, 1.4, z - lean), (x - 0.27, 1.12, z - 0.15), 0.045)                # right arm, hand flat on the book
    limb((x - 0.27, 1.12, z - 0.15), (x - 0.1, TT + 0.07, z - 0.4), 0.038)
    blob(x - 0.07, TT + 0.06, z - 0.46, 0.045, 0.022, 0.07, W_)
    limb((x + 0.2, 1.4, z - lean), (x + 0.32, 1.13, z - 0.18), 0.045)                # left arm, reaching to the pile
    limb((x + 0.32, 1.13, z - 0.18), (x + 0.37, TT + 0.16, z - 0.4), 0.038)
    blob(x + 0.38, TT + 0.15, z - 0.45, 0.042, 0.05, 0.05, W_)                        # fingers on the top book
    limb((x, 1.44, z - lean), (x, 1.5, z - lean - 0.04), 0.035)                      # neck, bent forward
    h = Vector((x, 1.585, z - lean - 0.08))
    tip = math.radians(30)                                                           # head bowed over the book
    f, u = Vector((0, -math.sin(tip), -math.cos(tip))), Vector((0, math.cos(tip), -math.sin(tip)))
    head = blob(*h, 0.075, 0.105, 0.085, W_)
    c = Matrix.Translation((h.x, h.z, h.y))
    head.data.transform(c @ Matrix.Rotation(tip, 4, 'X') @ c.inverted())
    blob(*(h + f * 0.09), 0.02, 0.028, 0.02, W_)                                     # nose
    for sd in (-1, 1):
        e = h + 0.074 * (math.cos(math.radians(28)) * f + Vector((sd * math.sin(math.radians(28)), 0, 0))) + 0.03 * u
        blob(*e, 0.013, 0.013, 0.013, '2a1f16')
    hair = blob(*(h + u * 0.045 - f * 0.035), 0.08, 0.085, 0.085, '2a2420')          # short black hair, top and back
    hair.data.transform(c @ Matrix.Rotation(tip, 4, 'X') @ c.inverted())
    light('AREA', (x - 0.6, 2.5, z - 1.8), 25, col='f0f4ff', aim=(x, 1.4, z), size=1.5)   # soft fill on his face

    build_slabs()
    bpy.app.handlers.render_pre.append(glow(5.0, 'fff6ea', (0.05, 0.06, 0.08, 1), shade=1.5))
    k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.55, 0.42, -0.72))


# ---------------------------------------------------------------------------------------------------------------------
def reference():
    CAM = Cam(yaw=-40, cy=310)
    k.start(31)
    WX, WZ = CAM.ahead(4.5)                   # the librarian
    ZB = WZ + 1.3                             # the back wall, lined with shelves
    XL = ZB * math.tan(math.radians(-55))     # the window wall, meeting it in the corner left of her
    XR, ZF, TOP = 1.0, -1.5, 4.2
    FLOOR, JOINT, WALL, DADO, CEIL = 'c8b69a', 'a8967a', 'efe6d2', 'b8a888', 'f4eee0'
    TEAK, DARK, BRASS, PAGE = '6b4428', '3e2616', 'b8923a', 'efe6cf'
    OLD = ['6b2a22', '3e4a32', '5a4632', '2e3a4a', '8a6a42', '4a2a2a', 'a8905e', '3a3228', '7a5a3a', 'c8b890']

    def turned(before, angle, x, z):
        """Turn everything made since `before` by `angle` degrees about the vertical through (x, z)."""
        m = Matrix.Translation((x, z, 0)) @ Matrix.Rotation(math.radians(angle), 4, 'Z') @ Matrix.Translation((-x, -z, 0))
        for o in set(k.scene.objects) - before:
            o.data.transform(m)

    # stone floor, high ceiling, lime-washed walls with a dado; the wall behind the visitor closes the room
    box(XL, XR, -0.05, 0, ZF, ZB, FLOOR)
    for i in range(int((XR - XL) / 0.6) + 1):
        slab(XL + i * 0.6 - 0.002, XL + i * 0.6 + 0.002, 0, 0.002, ZF, ZB, JOINT)
    for i in range(int((ZB - ZF) / 0.6) + 1):
        slab(XL, XR, 0, 0.002, ZF + i * 0.6 - 0.002, ZF + i * 0.6 + 0.002, JOINT)
    box(XL, XR, TOP, TOP + 0.2, ZF, ZB, CEIL)
    box(XL, XR, 0, TOP, ZB, ZB + 0.2, WALL)
    left = box(XL - 0.3, XL, 0, TOP, ZF, ZB, WALL)                                    # thick, for deep window reveals
    box(XR, XR + 0.2, 0, TOP, ZF, ZB, WALL)
    box(XL, XR, 0, TOP, ZF - 0.2, ZF, WALL)
    box(XL, XL + 0.02, 0, 1.0, ZF, ZB, DADO)
    box(XL, XL + 0.05, TOP - 0.25, TOP, ZF, ZB, DADO)                                  # cornice
    box(XL, XR, TOP - 0.25, TOP, ZB - 0.05, ZB, DADO)

    # tall glazed windows in the left wall, set in a teak architrave, with louvred teak shutters hung on the inside
    # against the heat: the near leaf shut, the far one swung open and folded back towards the corner, baring the glass
    SILL, HEAD, LEAF, SASH = 0.7, 3.4, 0.55, '4a5a4a'
    for zc in (ZB - 1.05, ZB - 3.8):
        z0, z1 = zc - LEAF, zc + LEAF
        cut(left, box(XL - 0.4, XL + 0.1, SILL, HEAD, z0, z1, '000000'))
        glass = box(XL - 0.17, XL - 0.15, SILL, HEAD, z0, z1, 'f4ead0')                 # the glass, bright with the day
        glass.visible_shadow = False                                                       # outside, letting the sun in
        GLOW.append((glass, 'f4ead0', 1.1))
        for zz in (z0 + 0.03, (z0 + zc) / 2, zc, (zc + z1) / 2, z1 - 0.03):              # the casements' stiles and bars
            w = 0.015 if zz in ((z0 + zc) / 2, (zc + z1) / 2) else 0.03
            box(XL - 0.19, XL - 0.13, SILL, HEAD, zz - w, zz + w, SASH)
        for yy in (SILL + 0.03, SILL + 0.9, SILL + 1.8, HEAD - 0.03):
            box(XL - 0.19, XL - 0.13, yy - 0.02, yy + 0.02, z0, z1, SASH)
        box(XL - 0.02, XL + 0.12, SILL - 0.05, SILL, z0 - 0.12, z1 + 0.12, DADO)          # sill
        for a, b in ((z0 - 0.12, z0), (z1, z1 + 0.12)):
            box(XL, XL + 0.03, SILL - 0.05, HEAD + 0.12, a, b, TEAK)                       # architrave
        box(XL, XL + 0.03, HEAD, HEAD + 0.12, z0 - 0.12, z1 + 0.12, TEAK)
        for a, b, hinge, swing in ((z0, zc, z0, 0), (zc, z1, z1, 95)):   # degrees into the room                     # the two leaves
            before = set(k.scene.objects)
            for c, d in ((a, a + 0.05), (b - 0.05, b)):
                box(XL + 0.03, XL + 0.07, SILL, HEAD, c, d, TEAK)                           # stiles
            for y0 in (SILL, HEAD - 0.06):
                box(XL + 0.03, XL + 0.07, y0, y0 + 0.06, a, b, TEAK)                       # rails
            y = SILL + 0.1
            while y < HEAD - 0.08:
                box(XL + 0.035, XL + 0.065, y, y + 0.035, a + 0.04, b - 0.04, TEAK)         # louvres
                y += 0.075
            for y in (SILL + 0.35, HEAD - 0.35):
                box(XL + 0.03, XL + 0.075, y - 0.04, y + 0.04, hinge - 0.012, hinge + 0.012, '2a2a2a')   # hinges
            if swing:
                turned(before, swing, XL + 0.05, hinge)

    # in the front corner by the window, a big leafy plant in a terracotta pot
    k.asset('potted_plant_02', XL + 0.8, ZB - 2.03, 1.4, ['3e6b34', 'a8552e'])   # clear of the desktop edge

    # the back wall: tall teak shelves of old bound volumes, up to a cornice
    shelving(XL + 0.02, XR, ZB - 0.36, 3.0, random.Random(70), depth=0.36, levels=9, frame=TEAK, fill=0.95, cols=OLD)
    box(XL + 0.02, XR, 3.0, 3.12, ZB - 0.4, ZB, DARK)

    # the card catalogue, built into the base of one bay of the shelving at her left: a deeper cabinet of small
    # drawers under the shelves, clear of the phone strips (the shelving splits into 9 bays)
    bay = (XR - XL - 0.02) / 9
    C0, C1, CF = XL + 0.02 + 6 * bay, XL + 0.02 + 7 * bay, ZB - 0.56
    box(C0, C1, 0, 0.08, CF + 0.03, ZB - 0.36, DARK)                                     # plinth
    box(C0, C1, 0.08, 0.93, CF, ZB - 0.36, TEAK)
    box(C0 - 0.01, C1 + 0.01, 0.93, 0.97, CF - 0.02, ZB - 0.36, DARK)                     # its top
    dw, dh = (C1 - C0 - 0.06) / 5, 0.13
    for i in range(5):
        for j in range(6):
            x0, y0 = C0 + 0.03 + i * dw, 0.12 + j * dh
            box(x0 + 0.006, x0 + dw - 0.006, y0, y0 + dh - 0.012, CF - 0.012, CF, '8a5a36')
            box(x0 + dw / 2 - 0.025, x0 + dw / 2 + 0.025, y0 + 0.075, y0 + 0.097, CF - 0.016, CF - 0.012, BRASS)   # blank label plate
            blob(x0 + dw / 2, y0 + 0.04, CF - 0.018, 0.012, 0.01, 0.008, BRASS)                             # its pull

    # the reference desk: heavy panelled teak, standing height, square to the room
    DT = 0.95
    D0, D1, DF, DB = WX - 1.35, WX + 1.0, WZ - 0.8, WZ - 0.2
    box(D0 + 0.04, D1 - 0.04, 0, 0.08, DF + 0.04, DB - 0.02, DARK)
    box(D0, D1, 0.08, DT - 0.05, DF, DB, TEAK)
    box(D0 - 0.04, D1 + 0.04, DT - 0.05, DT, DF - 0.04, DB + 0.03, DARK)
    for x0, x1 in ((D0 + 0.08, D0 + 0.7), (D0 + 0.8, D1 - 0.8), (D1 - 0.7, D1 - 0.08)):     # raised panels on its front
        for a, b, c, d in ((x0, x1, 0.18, 0.21), (x0, x1, DT - 0.15, DT - 0.12), (x0, x0 + 0.03, 0.18, DT - 0.12),
                           (x1 - 0.03, x1, 0.18, DT - 0.12)):
            box(a, b, c, d, DF - 0.015, DF, '8a5a36')
    for a, b, c, d in ((DF + 0.08, DB - 0.08, 0.18, 0.21), (DF + 0.08, DB - 0.08, DT - 0.15, DT - 0.12),
                       (DF + 0.08, DF + 0.11, 0.18, DT - 0.12), (DB - 0.11, DB - 0.08, 0.18, DT - 0.12)):
        box(D1, D1 + 0.015, c, d, a, b, '8a5a36')                                          # and on its end

    # on it: the heavy reference volume open before her, and nothing else: no lamp
    bx, bz = WX, WZ - 0.47
    box(bx - 0.3, bx + 0.3, DT, DT + 0.015, bz - 0.2, bz + 0.2, '6b2a22')                 # its boards
    for sd in (-1, 1):
        box(min(bx, bx + sd * 0.285), max(bx, bx + sd * 0.285), DT + 0.015, DT + 0.055, bz - 0.19, bz + 0.19, PAGE)
    rod((bx, DT + 0.05, bz - 0.19), (bx, DT + 0.05, bz + 0.19), 0.012, 'd8cdb0')           # the gutter

    # the librarian: hands flat on the open book, peering at the visitor over her reading glasses
    assert (BEAT['pose'], BEAT['look']) == ('lean', 'camera'), BEAT
    d = math.hypot(WX, WZ)
    look = (-WX / d, 0, -WZ / d)
    k.mannequin(WX, WZ, look, table_z=WZ - 0.3, pose='lean', table_y=DT + 0.055)
    hx, hy, hz = WX, 1.62, WZ - 0.12                                                     # her head, where the kit puts it
    blob(hx - look[0] * 0.03, hy + 0.04, hz - look[2] * 0.03, 0.082, 0.085, 0.088, 'a8a8a2')   # grey hair, drawn back
    blob(hx - look[0] * 0.1, hy + 0.02, hz - look[2] * 0.1, 0.045, 0.045, 0.045, 'a8a8a2')      # into a bun
    side = (look[2], 0, -look[0])                                                        # across her face
    tip = [hx + look[0] * 0.05, 1.3, hz + look[2] * 0.05]                                # where the chain hangs to
    for sd in (-1, 1):                                                                   # the glasses, low on her nose
        g = (hx + look[0] * 0.095 + sd * side[0] * 0.03, hy - 0.052, hz + look[2] * 0.095 + sd * side[2] * 0.03)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.004, location=(g[0], g[2], g[1]),
                                         rotation=(math.pi / 2, 0, math.atan2(look[2], look[0]) + math.pi / 2))
        o = bpy.context.active_object
        o.data.transform(o.matrix_basis)
        o.matrix_basis = Matrix()
        o.color = k.rgb('3a2a1c')
        ear = (hx + sd * side[0] * 0.075, hy - 0.02, hz + sd * side[2] * 0.075)
        rod((g[0] + sd * side[0] * 0.02, g[1], g[2] + sd * side[2] * 0.02), ear, 0.003, '3a2a1c')   # temple
        rod(ear, (tip[0] + sd * side[0] * 0.09, 1.3, tip[2] + sd * side[2] * 0.09), 0.003, BRASS)   # the chain
    rod((tip[0] + side[0] * 0.09, 1.3, tip[2] + side[2] * 0.09), (tip[0] - side[0] * 0.09, 1.3, tip[2] - side[2] * 0.09),
        0.003, BRASS)
    light('AREA', (WX + 1.0, 2.6, WZ - 1.8), 40, aim=(WX, 1.4, WZ), size=1.5)            # soft fill from the visitor's side

    build_slabs()
    bpy.app.handlers.render_pre.append(glow(4.5, 'ffd9a0', (0.16, 0.15, 0.14, 1)))
    k.render(CAM, Path(__file__).parent / f'render-{THEME}.png', sun=(-0.9, 0.37, 0.2))


{'east-asia': circulation, 'south-asia': reference}[THEME]()
