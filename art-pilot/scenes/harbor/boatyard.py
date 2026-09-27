"""Harbor, boatyard: the sailor sitting on a box under his hauled-out boat, scraping the fouling off her bottom.

The visitor walks into a boatyard on a bright, cold day. His boat, a 9 m sailing yacht with her mast out for the
season, stands on the gravel hard-standing: her fin keel on timber keel blocks, her hull held upright by three
pairs of adjustable steel stands, each pair chained across under her. White topsides, a navy boot stripe, faded
red-brown antifouling below, and along the bottom under the waterline a band of rough, dull crust: dead barnacles
and dried weed. The sailor, a weathered man in his forties or fifties, sits on a low upturned fish crate (60 x 40
cm, 33 cm tall, so his knees rise above his hips) in the shade under the curve of her hull, his back mostly to the
visitor: leaning forward, both feet planted, both arms up working a long-handled scraper into the crust above him,
his left hand near the blade and his right lower down the shaft, his head tipped back and his eyes on the blade. A
bucket stands by him, scraped crust lies on the gravel, and a garden hose runs off across the yard. Further back
more hulls stand on their stands in rows, a ladder leaning against the nearest. The
yard is closed off at the back by a galvanised chain-link fence along its far boundary and, off to the right, the
long clad side of the boat shed, with what piles up against it: stacks of timber blocks, steel cradles, a boat on
her trailer under a tarp. No water, shore or skyline: only hulls, gravel, the fence, the shed and sky.

The camera is the visitor crouched too, eye 0.6 m above the gravel, 3.4 m behind him and to his left, looking up at
the hull curving overhead (right: turned 35 degrees, the boat runs away diagonally to the right, her bow off towards
the right edge). His face shows three-quarters from behind: cheek and the line of his nose, turned up to the
scraper, greying hair on the back of his head. The middle of him and his raised scraper sits on the jig's middle
line (horizon moved with frame.Cam's cy).

Warm, low afternoon sun from the left, on this side of her, about 20 degrees up: it comes in under the edge of her
hull and lights him (his back, left shoulder, raised arms and the side of his face), the crate and the gravel round
them, while her bottom above him stays in shade. Her shadow falls away behind him and to the right, over the gravel
under her and beyond; the stands throw long shadows. The shade is open shade, lit by the sky and by the sunlit gravel
bouncing light up under her (a shadowless sun from below), so every form in it reads.

Run for the northern-europe theme by layout.py: its own set. EMPTY=1 in the environment renders the yard without him.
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
from blender_kit import blob, box, cyl, rod, wheel  # noqa: E402
from frame import Cam  # noqa: E402

k.start(13)
WHITE, NAVY, STEEL, TIMBER = 'f2f1ec', '1f2f4f', '8f969c', '7a5a3a'
CRUST = ['595741', '716d59', '4b4a3b']        # the fouling, dull: dried weed and dead barnacles
GRAVEL = ['8e8a82', '9a958c', '7e7a73', 'a6a196', '85807a']
GLOW = []                                     # (object, colour, strength): lit from within at render time
SUN = (-0.8, 0.36, -0.48)                      # towards the sun: low from the left, this side of her, in under her edge


def mesh(faces, col):
    """One object from faces given as lists of world points."""
    bm = bmesh.new()
    for f in faces:
        bm.faces.new([bm.verts.new((x, z, y)) for x, y, z in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return k.obj(bm, col)


def line(pts, r, col):
    """A hose, chain or rail through world points."""
    for a, b in zip(pts, pts[1:]):
        rod(a, b, r, col, seg=8)


class Yacht:
    """A sailing yacht's hull standing ashore: transom at `at` (world x, z), running along `heading` (degrees from
    +x towards +z), `length` long, her waterline `wl` above the ground. Points in her own frame are (s, y, w): s
    metres from the transom, y up from the ground, w across towards her starboard side (+)."""

    def __init__(self, at, heading, length, beam, wl, top=WHITE, boot=NAVY, bottom='7e3f35'):
        self.at, self.L, self.B, self.wl = at, length, beam, wl
        self.c, self.s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
        us = [i / 40 for i in range(41)]
        rows = [[self.p(*q) for q in self.section(u, -1)] + [self.p(*q) for q in self.section(u, 1)[-2::-1]] for u in us]
        n = len(rows[0]) - 1                                            # segments round the hull, 7 a side
        cols = [boot, top, top, boot, bottom, bottom, bottom]
        for j, col in enumerate(cols):
            self.loft(rows, col, [j, n - 1 - j])
        mesh([rows[0]], top)                                            # the transom
        deck = [[self.p(u * length, self.sheer(u), -self.deck(u)), self.p(u * length, self.sheer(u), self.deck(u))] for u in us]
        self.loft(deck, 'd8d6ce')

    def fit(self, cabin=0.45, mast=False):
        """Her deck gear, what shows from the ground: a cabin trunk with dark windows, the pushpit, stanchions and
        lifelines, the bow pulpit; a mast and boom if she still has them. `cabin` is the trunk's height (a motor
        boat's wheelhouse is taller)."""
        L, top = self.L, self.sheer(0.5)
        c0, c1, cw = 0.3 * L, 0.68 * L, self.B * 0.31
        bm = [self.p(c0, top, -cw), self.p(c1, top, -cw * 0.8), self.p(c1, top, cw * 0.8), self.p(c0, top, cw)]
        up = [(x, y + cabin, z) for x, y, z in bm]
        mesh([up] + [(bm[i], bm[(i + 1) % 4], up[(i + 1) % 4], up[i]) for i in range(4)], 'e8e6de')
        for i in (0, 2):                                                # the windows along the trunk's sides
            a, b = Vector(bm[i]), Vector(bm[(i + 1) % 4])
            for f0 in (0.15, 0.45, 0.72):
                q0, q1 = a + (b - a) * f0, a + (b - a) * (f0 + 0.16)
                lo, hi = Vector((0, cabin * 0.45, 0)), Vector((0, cabin * 0.8, 0))
                mesh([(tuple(q0 + lo), tuple(q1 + lo), tuple(q1 + hi), tuple(q0 + hi))], '2b3440')
        for sd in (-1, 1):
            posts = [self.p(u * L, self.sheer(u), sd * self.deck(u) * 0.95) for u in (0.08, 0.25, 0.42, 0.58, 0.74, 0.87)]
            for x, y, z in posts:
                rod((x, y, z), (x, y + 0.6, z), 0.012, 'c8ccd0')
            line([(x, y + 0.6, z) for x, y, z in posts], 0.006, 'c8ccd0')
            line([(x, y + 0.3, z) for x, y, z in posts], 0.006, 'c8ccd0')
            line([self.p(0, self.sheer(0), sd * self.deck(0) * 0.9), self.p(0, self.sheer(0) + 0.65, sd * self.deck(0) * 0.9),
                  self.p(0.08 * L, self.sheer(0.08) + 0.6, sd * self.deck(0.08) * 0.95)], 0.013, 'c8ccd0')          # the pushpit
            line([self.p(0.87 * L, self.sheer(0.87) + 0.6, sd * self.deck(0.87) * 0.95), self.p(0.97 * L, self.sheer(0.97) + 0.62, sd * 0.05),
                  self.p(0.99 * L, self.sheer(0.99), 0)], 0.013, 'c8ccd0')                                          # the pulpit
        if mast:
            m = self.p(0.42 * L, top + cabin, 0)
            rod(m, (m[0], m[1] + 1.3 * L, m[2]), 0.07, 'b8bcc0')
            rod((m[0], m[1] + 0.9, m[2]), self.p(0.05 * L, top + cabin + 0.9, 0), 0.05, 'b8bcc0')
            line([(m[0], m[1] + 1.3 * L, m[2]), self.p(0.99 * L, self.sheer(0.99) + 0.1, 0)], 0.006, '5a5e62')   # the forestay
            line([(m[0], m[1] + 1.3 * L, m[2]), self.p(0.02 * L, self.sheer(0.02) + 0.6, 0)], 0.006, '5a5e62')   # the backstay

    def p(self, s, y, w):
        return (self.at[0] + s * self.c - w * self.s, y, self.at[1] + s * self.s + w * self.c)

    def loft(self, rows, col, js=None):
        js = range(len(rows[0]) - 1) if js is None else js
        return mesh([(a[j], a[j + 1], b[j + 1], b[j]) for a, b in zip(rows, rows[1:]) for j in js], col)

    def half(self, u):
        """Half-beam at the waterline, at fraction u from the transom to the stem: fine forward, ending short of the
        raked stem."""
        h = self.B / 2 * 0.94
        return h * max(0, 1 - ((u - 0.42) / 0.5) ** 2) ** 0.9 if u > 0.42 else h * (1 - 0.3 * ((0.42 - u) / 0.42) ** 1.6)

    def deck(self, u):
        """Half-beam at the sheer: fuller than the waterline forward, where the bow flares."""
        h = self.B / 2
        return h * max(0, 1 - ((u - 0.4) / 0.6) ** 2) ** 0.7 if u > 0.4 else h * (1 - 0.2 * ((0.4 - u) / 0.4) ** 1.6)

    def depth(self, u):
        """How far the hull's bottom reaches below the waterline."""
        return (0.06 + 0.42 * math.sin(math.pi * min(u / 0.92, 1)) ** 0.7) * self.B / 3

    def sheer(self, u):
        return self.wl + (0.95 + 0.35 * u * u) * self.B / 3

    def section(self, u, side):
        """Points down one side at u, sheer to keel root: toe rail, topsides, the boot stripe, the round bilge."""
        b, d, s, t = self.half(u), self.depth(u), self.sheer(u), self.deck(u)
        pts = [(t, s), (t * 0.995, s - 0.07), (b + (t - b) * 0.12, self.wl + 0.12), (b, self.wl), (b * 0.93, self.wl - 0.3 * d),
               (b * 0.75, self.wl - 0.62 * d), (b * 0.45, self.wl - 0.88 * d), (0, self.wl - d)]
        return [(u * self.L, y, side * w) for w, y in pts]

    def skin(self, u, t, side=-1):
        """The point on her bottom at u, t of the way from the waterline (0) down round the bilge to the keel root
        (1), on one side; and the outward normal there (approximate)."""
        pts = self.section(u, side)[3:]
        i = min(int(t * 4), 3)
        f = t * 4 - i
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        q = a + (b - a) * f
        tan = b - a
        nrm = Vector((0, -tan.z, tan.y)) if side < 0 else Vector((0, tan.z, -tan.y))   # outward, across the tangent
        return tuple(q), nrm.normalized()

    def fin(self, root0, root1, tip0, tip1, bottom, thick, col):
        """A fin (keel or rudder): a tapered slab from its root chord (s0, s1) inside the hull down to its tip chord
        at height `bottom`."""
        ry = self.wl - self.depth((root0 + root1) / 2 / self.L) + 0.05
        corners = []
        for s, y, t in ((root0, ry, thick), (root1, ry, thick * 0.6), (tip1, bottom, thick * 0.4), (tip0, bottom, thick * 0.8)):
            corners.append((s, y, t))
        near = [self.p(s, y, -t / 2) for s, y, t in corners]
        far = [self.p(s, y, t / 2) for s, y, t in corners]
        faces = [near, far[::-1]] + [(near[i], near[(i + 1) % 4], far[(i + 1) % 4], far[i]) for i in range(4)]
        return mesh(faces, col)


def stand(yacht, u, t, side, rng):
    """An adjustable boat stand under the bilge: a tripod base on the gravel, a steel tube, a screw and a swivel pad
    against the hull at (u, t). Returns its foot (world x, z)."""
    pad, nrm = yacht.skin(u, t, side)
    s, y, w = pad
    wb = w + side * 0.35                                               # the base stands out from under the hull
    top = yacht.p(s, y, w)
    foot = yacht.p(s, 0, wb)
    apex = (foot[0], 0.45, foot[2])
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(3):
        a = a0 + i * 2 * math.pi / 3
        rod(apex, (foot[0] + 0.45 * math.cos(a), 0.02, foot[2] + 0.45 * math.sin(a)), 0.02, STEEL)
    screw = Vector(top) + (Vector(apex) - Vector(top)).normalized() * 0.3
    rod(apex, tuple(screw), 0.035, '3f6a8a')                           # the tube, painted
    rod(tuple(screw), top, 0.016, 'b8bcc0')                             # the threaded rod
    blob(*top, 0.1, 0.03, 0.1, '2a2c2e')                               # the pad on the hull
    return foot


def yard_boat(at, heading, length, beam, wl, top, boot, bottom, rng, keel=True, mast=False):
    """Another boat laid up in the yard: a yacht on her keel and three pairs of stands, or a motor boat with a
    wheelhouse on timber blocks."""
    y = Yacht(at, heading, length, beam, wl, top, boot, bottom)
    y.fit(0.45 if keel else 1.0, mast)
    L = length
    if keel:
        y.fin(0.4 * L, 0.56 * L, 0.46 * L, 0.56 * L, 0.3, 0.16, '2e2f33')
        blocks(y, 0.5 * L, rng)
    else:
        for s in (0.3 * L, 0.65 * L):
            for i in range(int((wl - y.depth(s / L)) / 0.15)):
                x, _, z = y.p(s, 0, 0)
                box(x - 0.3, x + 0.3, i * 0.15, (i + 1) * 0.15 - 0.005, z - 0.12, z + 0.12, TIMBER, turn=-(heading if i % 2 else heading + 90))
    for u in (0.25, 0.5, 0.72):
        for side in (-1, 1):
            stand(y, u, 0.55, side, rng)
    return y


def blocks(y, s, rng):
    """Timber keel blocks under the keel's foot: three baulks stacked crosswise."""
    x, _, z = y.p(s, 0, 0)
    for i, (dx, dz) in enumerate(((0.55, 0.2), (0.2, 0.55), (0.55, 0.18))):
        h = 0.1
        box(x - dx, x + dx, i * h, (i + 1) * h - 0.004, z - dz, z + dz, rng.choice(['7a5a3a', '6e5034', '84623f']))


# ---------------------------------------------------------------------------------------------------------------------
# his boat: 9 m, transom towards the camera side of the yard, running away along +x; her waterline 2.0 m up
rb = random.Random(5)
BOAT = Yacht((-2.0, 0.0), 0, 9.0, 3.0, 2.0)
BOAT.fit()
L = BOAT.L
BOAT.fin(3.6, 5.0, 4.0, 5.0, 0.3, 0.17, '2e2f33')                      # the fin keel, cast iron, down to its blocks
blocks(BOAT, 4.5, rb)
BOAT.fin(0.5, 0.95, 0.6, 0.95, 1.0, 0.08, '7e3f35')                    # the spade rudder
for u in (0.24, 0.5, 0.74):                                            # three pairs of stands, chained across
    feet = [stand(BOAT, u, 0.5, sd, rb) for sd in (-1, 1)]
    a, b = [(f[0], 0.4, f[2]) for f in feet]
    line([a, ((a[0] + b[0]) / 2, 0.15, (a[2] + b[2]) / 2), b], 0.012, '5a5e62')

# her fouling: one continuous band of rough, dull crust from just under the waterline down round the bilge, its
# lower edge ragged, thinning out towards bow and stern, mottled in irregular patches; a clean scraped stretch
# where he has already worked, its edges ragged too
rf = random.Random(17)
SCRAPED = (0.63, 0.73)                                                # the stretch he has done, as fractions of her length
NU, NT = 160, 10                                                      # the band's grid: along her, and down it


def on(u, t, side, lift):
    """A world point `lift` out from her bottom at (u, t), and the outward normal there."""
    q, nrm = BOAT.skin(u, t, side)
    return BOAT.p(q[0], q[1] + nrm.y * lift, q[2] + nrm.z * lift), nrm


def lower(u):
    """How far down round the bilge the crust reaches at u (0 the waterline, 1 the keel root)."""
    taper = max(0.12, min(1, (u - 0.08) / 0.14, (0.93 - u) / 0.12))
    return taper * (0.74 + 0.05 * math.sin(u * 29) + 0.03 * math.sin(u * 71 + 1))


MOTTLE = []                                                           # left out of the line art, where they only scribble
for side in (-1, 1):
    us = [0.08 + 0.85 * i / NU for i in range(NU + 1)]
    lift = [[0.006 + rf.uniform(0, 0.012) for _ in range(NT + 1)] for _ in us]

    def tt(i, j):
        return 0.03 + (lower(us[i]) - 0.03) * j / NT

    grid = [[on(u, tt(i, j), side, lift[i][j])[0] for j in range(NT + 1)] for i, u in enumerate(us)]
    cut = [SCRAPED[0] + rf.uniform(-0.012, 0.012) for _ in range(NT)], [SCRAPED[1] + rf.uniform(-0.012, 0.012) for _ in range(NT)]
    base = []
    for i in range(NU):
        for j in range(NT):
            if side < 0 and cut[0][j] < us[i] < cut[1][j]:
                continue
            base.append((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    mesh(base, CRUST[0])
    patch, fu, ft = {1: [], 2: []}, [0.08 + 0.85 * i / (NU * 3) for i in range(NU * 3 + 1)], [j / (NT * 3) for j in range(NT * 3 + 1)]
    for i in range(NU * 3):
        for j in range(NT * 3):
            u = fu[i]
            if side < 0 and cut[0][j // 3] < u < cut[1][j // 3]:
                continue
            n = math.sin(u * 190 + j * 0.8) + 0.8 * math.sin(u * 410 - j * 1.9) + rf.uniform(-0.9, 0.9)
            if abs(n) > 1.1:                                          # a fleck of paler barnacle crust, or darker weed
                patch[1 if n > 0 else 2].append(tuple(on(fu[a], 0.03 + (lower(fu[a]) - 0.03) * ft[b], side, 0.022)[0]
                                                      for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))))
    MOTTLE += [mesh(f, CRUST[c]) for c, f in patch.items()]

# ---------------------------------------------------------------------------------------------------------------------
# the yard: other boats laid up in rows beyond, a ladder against the nearest, a hose across the gravel
ro = random.Random(23)
NEXT = yard_boat((9.0, 3.2), -4, 10.0, 3.2, 2.05, 'eceae2', '8a2a24', '2f3a4a', ro)
yard_boat((1.5, 8.5), 3, 8.5, 2.9, 1.95, '233a5c', WHITE, '6e3a30', ro)
yard_boat((16.0, 9.0), 178, 8.0, 2.8, 1.3, WHITE, '3a5a3a', '3a3f48', ro, keel=False)
yard_boat((-14.0, 14.0), -3, 9.0, 3.0, 1.95, WHITE, NAVY, '6e3a30', ro, mast=True)
yard_boat((-9.0, 7.0), 2, 9.5, 3.1, 2.0, 'e6e2d6', NAVY, '7a3a30', ro)
for i, (x, z, h) in enumerate(((-20, 30, 5), (-6, 34, -3), (8, 31, 2), (22, 36, 176), (36, 30, 4), (50, 38, -2), (-34, 38, 3))):
    yard_boat((x, z), h, ro.uniform(7.5, 11), ro.uniform(2.6, 3.4), ro.uniform(1.6, 2.1), ro.choice([WHITE, 'e6e2d6', '233a5c', 'f0eee6']),
              ro.choice([NAVY, '8a2a24', '3a5a3a']), ro.choice(['7a3a30', '2f3a4a', '6e3a30']), ro, keel=i % 3 != 1, mast=i in (2, 5))
# the aluminium ladder up the near side of the next boat
lu = 0.3
top = NEXT.p(lu * NEXT.L, NEXT.sheer(lu) + 0.3, -NEXT.half(lu) * 1.03 - 0.05)
foot = NEXT.p(lu * NEXT.L, 0, -NEXT.half(lu) - 1.1)
side = Vector(NEXT.p(1, 0, 0)) - Vector(NEXT.p(0, 0, 0))
for o in (-0.22, 0.22):
    rod(tuple(Vector(foot) + side * o), tuple(Vector(top) + side * o), 0.025, 'c4c8cc')
n = int((Vector(top) - Vector(foot)).length / 0.28)
for i in range(1, n):
    q = Vector(foot) + (Vector(top) - Vector(foot)) * i / n
    rod(tuple(q - side * 0.22), tuple(q + side * 0.22), 0.016, 'c4c8cc')

# ---------------------------------------------------------------------------------------------------------------------
# the yard's far boundary, behind the last row: a chain-link fence along it, and the boat shed down its right-hand
# side, the shed's long wall facing the yard, a big sliding door part open; against the wall what a yard stacks
# there: timber keel blocks, spare steel cradles, a boat on her trailer under a tarp
FZ, SX = 46.0, 64.0                                                   # the fence line (z) and the shed's yard wall (x)
GALV, CLAD, TARP = '9ca3a8', 'a7b0a8', '35587e'
for x in range(-90, 87, 3):                                           # the fence: posts, top rail, bottom wire
    cyl(x, FZ, 0.03, 0, 2.4, GALV, seg=8)
rod((-90, 2.4, FZ), (86, 2.4, FZ), 0.022, GALV)
rod((-90, 0.08, FZ), (86, 0.08, FZ), 0.006, GALV)
MESH = [mesh([((-90, 0.08, FZ), (86, 0.08, FZ), (86, 2.4, FZ), (-90, 2.4, FZ))], '8a9094')]   # the wire mesh: see-through
SZ0, SZ1, EAVE = -15.0, FZ - 2, 7.0
box(SX, SX + 22, 0, EAVE, SZ0, SZ1, CLAD)                             # the shed, its roof pitched along its length
rx = SX + 11
mesh([((SX, EAVE, SZ0), (SX, EAVE, SZ1), (rx, EAVE + 2.2, SZ1), (rx, EAVE + 2.2, SZ0))], '8e9794')
box(SX - 0.05, SX, 0, 0.5, SZ0, SZ1, '7f817d')                        # its concrete plinth
box(SX - 0.25, SX, EAVE - 0.2, EAVE, SZ0, SZ1, '8e9794')              # the gutter
for z in range(int(SZ0) + 3, int(SZ1), 3):                            # the cladding's panel seams
    box(SX - 0.03, SX, 0.5, EAVE - 0.2, z - 0.04, z + 0.04, '96a097')
box(SX - 0.02, SX + 0.3, 0, 6.0, 9.0, 13.0, '26292a')                 # the door opening, dark inside
box(SX - 0.18, SX - 0.06, 0, 6.0, 13.0, 18.0, 'b3bbb3')               # the sliding leaf, pushed aside
rod((SX - 0.1, 6.15, 8.5), (SX - 0.1, 6.15, 18.5), 0.05, '7f817d')    # its track
rs = random.Random(53)
for z in (1.5, 3.2, 21.5):                                            # stacks of timber blocks
    for i in range(rs.randint(5, 9)):
        x0 = SX - 1.6 + rs.uniform(-0.05, 0.05)
        if i % 2:
            box(x0, x0 + 1.2, i * 0.15, (i + 1) * 0.15 - 0.005, z - 0.2, z + 0.2, rs.choice(['7a5a3a', '6e5034', '84623f']))
        else:
            box(x0 + 0.4, x0 + 0.8, i * 0.15, (i + 1) * 0.15 - 0.005, z - 0.6, z + 0.6, rs.choice(['7a5a3a', '6e5034', '84623f']))
for i in range(3):                                                    # spare cradles stacked flat: a frame, four pads up
    y, x0, z0 = 0.05 + i * 0.35, SX - 3.4, 5.5 + i * 0.1
    for a, b in (((x0, z0), (x0 + 2.2, z0)), ((x0, z0 + 2.6), (x0 + 2.2, z0 + 2.6)), ((x0, z0), (x0, z0 + 2.6)),
                 ((x0 + 2.2, z0), (x0 + 2.2, z0 + 2.6))):
        rod((a[0], y, a[1]), (b[0], y, b[1]), 0.04, '3f6a8a')
    for x, z in ((x0 + 0.3, z0 + 0.4), (x0 + 1.9, z0 + 0.4), (x0 + 0.3, z0 + 2.2), (x0 + 1.9, z0 + 2.2)):
        rod((x, y, z), (x, y + 0.3, z), 0.03, '3f6a8a')
tx, tz = SX - 2.6, 29.0                                               # a boat on her trailer, under a tarp, bow to the shed's end
for z in (tz - 0.6, tz + 0.6):
    wheel(tx - 0.9, z, 0.32, 0.2)
    wheel(tx + 0.9, z, 0.32, 0.2)
box(tx - 1.0, tx + 1.0, 0.45, 0.55, tz - 3.2, tz + 3.0, '5a5e62')
rod((tx, 0.5, tz + 3.0), (tx, 0.45, tz + 4.4), 0.05, '5a5e62')       # the drawbar
blob(tx, 1.35, tz, 1.15, 0.85, 3.4, TARP)
blob(tx, 1.2, tz + 2.8, 0.8, 0.6, 0.9, TARP)

# ---------------------------------------------------------------------------------------------------------------------
# the gravel hard-standing, tiled out from the camera, with loose stones near it; the sky beyond
EYE = 0.6
HIPS = (BOAT.p(5.7, 0, -1.0)[0], BOAT.p(5.7, 0, -1.0)[2])              # where he sits, under her bilge between two stands
D, YAW = 3.4, 35
MID = 0.9                                                             # the height put on the jig's middle line
CAM = Cam(pos=(HIPS[0] - D * math.sin(math.radians(YAW)), EYE, HIPS[1] - D * math.cos(math.radians(YAW))), yaw=YAW,
          f=980, cy=round(397 + 980 * (MID - EYE) / D))
cs, sn = math.cos(CAM.yaw), math.sin(CAM.yaw)


def cf(u, y, v):
    """The world point `u` to the camera's right and `v` ahead of it, at height y."""
    return (CAM.pos[0] + u * cs + v * sn, y, CAM.pos[2] - u * sn + v * cs)


vs = [0.3 + i * 0.5 for i in range(40)] + [20.3 + i * 4 for i in range(70)]
ts = [-1.5 + i * 0.05 for i in range(61)]
mesh([(cf(t0 * v0, 0, v0), cf(t1 * v0, 0, v0), cf(t1 * v1, 0, v1), cf(t0 * v1, 0, v1))
      for t0, t1 in zip(ts, ts[1:]) for v0, v1 in zip(vs, vs[1:])], '8a867e')
rg = random.Random(31)
stones = {c: [] for c in GRAVEL}
for _ in range(5000):
    v = 0.8 + 25 * rg.random() ** 2
    u = rg.uniform(-1.3, 1.3) * v
    r = rg.uniform(0.008, 0.025) * (1 + v / 12)
    x, _, z = cf(u, 0, v)
    stones[rg.choice(GRAVEL)].append(((x - r, 0.002, z - r * 0.7), (x + r, 0.002, z - r * 0.7), (x + r * 0.7, 0.002, z + r), (x - r * 0.6, 0.002, z + r)))
STONES = [mesh(f, c) for c, f in stones.items()]                       # left out of the line art, where they only scribble
sx, _, sz = cf(0, 0, 500)
GLOW.append((box(sx - 900, sx + 900, -20, 600, sz - 2.5, sz + 2.5, 'bcd6ec', turn=-YAW), 'bcd6ec', 1.0))   # the sky

# by him: the upturned crate he sits on, in under her side; a bucket of water; the crust he has scraped off lying on
# the gravel under the clean stretch; the hose off to the tap
FACING = (0.26, 0, 0.966)                                             # in under her side, turned a little towards her bow
cx, cz = HIPS[0] - 0.04 * FACING[0], HIPS[1] - 0.04 * FACING[2]
turn = math.degrees(math.atan2(-FACING[0], FACING[2]))
CRATE = 0.33                                                          # an old fish crate, upside down: 60 x 40 cm, 33 cm tall
box(cx - 0.3, cx + 0.3, 0, CRATE, cz - 0.2, cz + 0.2, '8a7358', turn=turn)
for y in (0.11, 0.22, 0.32):                                          # the gaps between its boards
    box(cx - 0.304, cx + 0.304, y - 0.006, y + 0.006, cz - 0.204, cz + 0.204, '4a3c2c', turn=turn)
bx_, _, bz_ = BOAT.p(6.45, 0, -1.75)
cyl(bx_, bz_, 0.13, 0, 0.3, '3a6a9a', r2=0.15)
cyl(bx_, bz_, 0.152, 0.27, 0.3, '2f5a86')
rw = random.Random(41)
for _ in range(30):
    x, _, z = BOAT.p(rw.uniform(5.2, 6.4), 0, rw.uniform(-1.3, -0.5))
    r = rw.uniform(0.015, 0.035)
    blob(x, 0.008, z, r, 0.006, r * rw.uniform(0.5, 1), rw.choice(CRUST))
knots = [BOAT.p(6.2, 0.03, -2.0), BOAT.p(5.6, 0.03, -2.5), BOAT.p(5.9, 0.03, -3.1), BOAT.p(7.0, 0.03, -3.2),
         BOAT.p(8.5, 0.03, -2.8), BOAT.p(10.5, 0.03, -2.6), BOAT.p(12.5, 0.03, -1.4), BOAT.p(14.0, 0.03, 0.2)]
hose = []                                                             # a smooth curve through the knots (Catmull-Rom)
for a, b, c, d in zip([knots[0]] + knots, knots, knots[1:], knots[2:] + [knots[-1]]):
    for i in range(8):
        t = i / 8
        hose.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(3)))
line(hose + [knots[-1]], 0.014, '3f7a3a')


# ---------------------------------------------------------------------------------------------------------------------
def sailor(hips, facing, scraper):
    """The kit's wooden mannequin as a sailor sitting on the low crate, facing `facing` (world direction, level): his
    knees up above his hips, both feet planted, leaning forward, both arms up working a long-handled scraper
    two-handed, its blade against the hull at `scraper`, his left hand near the blade and his right down the shaft;
    head tipped back and turned up to the blade; short greying hair on the back of his head."""
    W, GLOVE = k.WOOD, '3a4250'
    fx, fz = facing[0] / math.hypot(facing[0], facing[2]), facing[2] / math.hypot(facing[0], facing[2])
    lx, lz = -fz, fx

    def p(bx, by, bz):
        """A point in his own frame (x to his left, z ahead, y up from the gravel), in the world."""
        return (hips[0] + bx * lx + bz * fx, by, hips[1] + bx * lz + bz * fz)

    def limb(a, b, r):
        rod(a, b, r, W, r2=r * 0.85)
        blob(*a, r * 1.3, r * 1.3, r * 1.3, k.JOINT)

    def arm(sh, hand, out):
        """Upper arm and forearm with the hand, 0.32 m each, from the shoulder to the grip; the elbow bends towards
        `out`."""
        sh, hand = Vector(sh), Vector(hand)
        d = hand - sh
        assert d.length < 0.64, d.length                                 # within reach
        bend = Vector(out) - Vector(p(0, 0, 0))
        bend = (bend - d * bend.dot(d) / d.length_squared).normalized()
        el = sh + d / 2 + bend * math.sqrt(0.32 ** 2 - (d.length / 2) ** 2)
        limb(tuple(sh), tuple(el), 0.05)
        limb(tuple(el), tuple(hand), 0.042)
        blob(*hand, 0.047, 0.052, 0.047, GLOVE)

    y0 = CRATE + 0.08                                                   # his hip joints, just above the crate top
    for sd, spread in ((1, 0.2), (-1, 0.16)):                          # thighs rising to the knees, shins down to the feet
        hip, knee, heel = p(sd * 0.1, y0, 0.0), p(sd * spread, 0.53, 0.38), p(sd * (spread - 0.01), 0.09, 0.43)
        limb(hip, knee, 0.068)
        limb(knee, heel, 0.052)
        blob(*p(sd * (spread - 0.01), 0.045, 0.48), 0.05, 0.045, 0.05, W)
        rod(p(sd * (spread - 0.01), 0.05, 0.40), p(sd * (spread - 0.01), 0.04, 0.62), 0.045, W)   # the foot, flat
    lean = 0.3                                                          # forward, in under her

    def t(d, bx=0.0):
        return p(bx, y0 + d * math.cos(lean), -0.02 + d * math.sin(lean))

    blob(*t(0.05), 0.18, 0.1, 0.13, W)
    blob(*t(0.2), 0.17, 0.14, 0.14, W)
    blob(*t(0.36), 0.22, 0.18, 0.15, W)
    limb(t(0.52), t(0.61), 0.046)
    blade = Vector(scraper)                                             # the scraper: blade on the crust, shaft down to him
    shaft = (Vector(p(0.3, 0.7, 0.45)) - blade).normalized()          # pushed up from out past his left knee
    rod(tuple(blade), tuple(blade + shaft * 0.07), 0.045, 'c8ccd0', r2=0.02, seg=4)
    rod(tuple(blade + shaft * 0.07), tuple(blade + shaft * 0.9), 0.016, 'c8412a')
    arm(t(0.5, 0.22), blade + shaft * 0.18, p(0.3, -0.5, 0.2))           # left hand near the blade
    arm(t(0.5, -0.22), blade + shaft * 0.5, p(-0.3, -0.5, 0.1))         # right hand across him, down the shaft
    hx, hy, hz = t(0.74)
    lk = (Vector(scraper) - Vector((hx, hy, hz))).normalized()
    lk = Vector((lk.x, min(lk.y, 0.6), lk.z)).normalized()             # the head tips back; the eyes do the rest
    blob(hx, hy, hz, 0.08, 0.105, 0.088, W)                            # head, nose and eyes towards the scraper
    blob(hx + lk.x * 0.09, hy + lk.y * 0.09 - 0.01, hz + lk.z * 0.09, 0.022, 0.03, 0.022, W)
    h = math.hypot(lk.x, lk.z)
    for e in (-28, 28):
        c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
        ex, ez = (lk.x * c - lk.z * s) / h, (lk.x * s + lk.z * c) / h
        blob(hx + ex * 0.07, hy + 0.015 + lk.y * 0.04, hz + ez * 0.07, 0.013, 0.013, 0.013, '2a1f16')
    blob(hx - lk.x / h * 0.03, hy + 0.025, hz - lk.z / h * 0.03, 0.086, 0.1, 0.09, '6a6660')   # short greying hair over the back
    return hx, hy, hz


if not os.environ.get('EMPTY'):
    beat = json.loads((Path(__file__).parent / 'scene.json').read_text())['paintings'][os.environ['THEME']]
    assert (beat['pose'], beat['look']) == ('sit-scrape', 'up'), beat
    q, nrm = BOAT.skin(0.615, 0.66, -1)                                 # in the crust above him, at the edge of the scraped stretch
    sailor(HIPS, FACING, BOAT.p(*q))


def glow(scene, *_):
    """Just before each pass: the camera sees out to the sky, and the stones show only in the shaded pass. Before
    the shaded pass: the sky lit from within, the sun warm and low, and the open shade filled by the sky."""
    scene.camera.data.clip_end = 800
    for o in STONES + MOTTLE + MESH:
        o.hide_render = bool(bpy.context.view_layer.material_override)
    if bpy.context.view_layer.material_override:
        return
    m = bpy.data.materials.new('mesh')                                  # the fence's wire mesh: mostly holes
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value, bsdf.inputs['Alpha'].default_value = k.rgb('8a9094'), 0.3
    for o in MESH:
        o.data.materials.clear()
        o.data.materials.append(m)
    for o, col, strength in GLOW:
        m = bpy.data.materials.new('glow')
        em = m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value, em.inputs['Strength'].default_value = k.rgb(col), strength
        m.node_tree.links.new(em.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface'])
        o.data.materials.clear()
        o.data.materials.append(m)
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = WORLD
    sun = bpy.data.lights['sun']
    sun.energy, sun.color = 5.0, k.rgb('ffe6c4')[:3]


WORLD = (0.28, 0.3, 0.35, 1)                                         # the sky's light in the shade
bounce = bpy.data.lights.new('bounce', 'SUN')                         # sunlit gravel all round throws light up
bounce.energy, bounce.color, bounce.use_shadow = 1.6, k.rgb('d8d0c0')[:3], False   # into the shade under the hulls
lo = bpy.data.objects.new('bounce', bounce)
lo.rotation_euler = Vector((0, 0, 1)).to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.collection.objects.link(lo)
bpy.app.handlers.render_pre.append(glow)
k.render(CAM, Path(__file__).parent / f'render-{os.environ["THEME"]}.png', sun=SUN)
