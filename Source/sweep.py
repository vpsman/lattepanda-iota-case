"""VANE 10 · Sweep R3.1 / recessed controls / single colour / LattePanda IOTA. X+ is the Ethernet and upper wall edge.
Run python Source/sweep.py from the repository root. Dimensions in millimetres.
STEP uses assembly coordinates, STL uses print coordinates.
"""

import argparse
import math as m
from itertools import product
from pathlib import Path

import cadquery as c
import trimesh as tm
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing

ROOT = Path(__file__).resolve().parents[1]
INSERT_BIAS = 0.14
SNAPS = list(product((-28, 28), (-14, 14)))
X = 0
W, D = 94.0, 79.0
R = 4.6
FX = -10.8
# The FIT1027 STEP gives a 41.03 mm lip and a 26.974 mm motor face.
# Use a shallower sweep across the shorter span to keep two nozzle paths.
GRILLE_R = 21.0
HUB_R = 13.50
SWEEP_ANGLE = 0.26
MID_R = (HUB_R + GRILLE_R) / 2
SPOKES = 12
FLOOR = 2.4
STAND = 18.0
SEAM = 24.6
TOP = 35.4
PCB = list(product((-40.5, 40.5), (-31.5, 31.5)))


def box(x, y, w, d, z, h, r=0):
    a = c.Workplane("XY", origin=(x, y, z)).box(w, d, h, centered=(True, True, False))
    return (a.edges("|Z").fillet(r) if r else a).val()


def cyl(x, y, r, z, h):
    return c.Solid.makeCylinder(r, h, (x, y, z))


def cone(x, y, r1, r2, z, h):
    return c.Solid.makeCone(r1, r2, h, (x, y, z))


def cham(s, which, k):
    return c.Workplane(obj=s).faces(which).edges().chamfer(k).val()


def poly(pts, z, h):
    return c.Workplane("XY", origin=(0, 0, z)).polyline(pts).close().extrude(h).val()


def join(a, others):
    return a.fuse(*others).clean()


def cut(a, tools):
    return a.cut(*tools).clean()


def outer(z, h):
    return box(X, 0, W, D, z, h, R)


# Rear of the reveal sits about 0.65 mm off the board edge. Each tuple
# describes the socket-side and outside profiles as (Y min, Y max, sill).
REAR = 44.65
FRONT = W / 2
USB_END = (
    ((-29.0, -11.60, 3.95), (-29.57, -11.17, 3.40)),  # stacked USB-A
    ((-8.70, 7.46, 12.40), (-9.43, 7.46, 11.80)),  # USB-A
    ((9.20, 30.55, 11.70), (9.20, 30.80, 11.10)),  # HDMI
)
ETHERNET_END = (
    ((-27.95, -9.10, 5.30), (-28.60, -8.45, 4.60)),  # RJ45
    ((-9.55, 2.00, 13.30), (-9.90, 2.45, 12.70)),  # audio
    ((-0.50, 17.50, 15.95), (-1.00, 18.00, 15.25)),  # microSD
    ((15.00, 29.35, 14.25), (14.35, 30.00, 13.60)),  # USB-C
)


def opening(sign, inside, outside, rise):
    """Loft a U-shaped entrance. Continue the cut just beyond both faces."""

    def profile(x):
        t = (x - REAR) / (FRONT - REAR)
        lo, hi, sill = (a + t * (b - a) for a, b in zip(inside, outside, strict=True))
        z = sill + rise
        r = 1.50
        return (
            c.Workplane("YZ", origin=(sign * x, 0, 0))
            .moveTo(lo, SEAM + rise + 1)
            .lineTo(lo, z + r)
            .radiusArc((lo + r, z), -r)
            .lineTo(hi - r, z)
            .radiusArc((hi, z + r), -r)
            .lineTo(hi, SEAM + rise + 1)
            .close()
            .val()
        )

    return c.Solid.makeLoft([profile(REAR - 0.1), profile(FRONT + 0.1)], ruled=True)


def shell(z, h):
    return box(0, 0, W - 3.6, D - 3.6, z, h, R - 1.8)


# y/z cross section mirrored across Y=0, extruded along X
def yz(x, w, side, pts):
    return (
        c.Workplane("YZ", origin=(x - w / 2, 0, 0))
        .polyline([(side * y, z) for y, z in pts])
        .close()
        .extrude(w)
        .val()
    )


# Four positive locks take lift loads. Two separate detents draw the long
# edges down. Radial coordinates below are mirrored for the opposite side.
LOCKS = (-29.0, 16.0)
DETENT = -6.0
KX = (-18.0, 5.0, 31.0)
WALL_IN = 37.70
TOE = 38.70
BEARING_Z = 22.40
LEDGE_Z = 22.60
LOCK_W = 10.40
FLAT_W = 7.20
STOP_W = 6.40
BIAS = 0.16
RELEASE = TOE - WALL_IN + 0.15


def lock_tab(x, side, deflection=0):
    """Flat hook backed by a tapered leaf. Deflection gauges the free end."""
    d = deflection
    neck = 37.45
    # In print orientation the two 45 degree cheeks support the ends of
    # the short bridge across the square shoulder. They also preload the seam.
    shoulder = BEARING_Z + TOE - neck
    leaf = yz(
        x,
        LOCK_W,
        side,
        [
            (34.95, 33.92),
            (35.62, 32.90),
            (36.08 - d, shoulder),
            (36.18 - d, 22.30),
            (36.60 - d, 21.40),
            (36.60 - d, 20.20),
            (37.36 - d, 20.20),
            (TOE - d, 21.50),
            (TOE - d, BEARING_Z),
            (neck - d, BEARING_Z),
            (neck - d, shoulder),
            (neck, 32.90),
            (37.70, 33.75),
            (37.70, 33.92),
        ],
    )
    w = (LOCK_W - FLAT_W) / 2
    cheeks = [
        yz(
            x + sign * (FLAT_W + w) / 2,
            w,
            side,
            [(neck - d, BEARING_Z), (TOE - d, BEARING_Z), (neck - d, shoulder)],
        )
        for sign in (-1, 1)
    ]
    return join(leaf, cheeks)


def lock_pocket(x, side, rise=0):
    """A square stop over a recessed pick slot. Only the cheeks ride ramps."""
    top = LEDGE_Z + rise
    width = LOCK_W + 0.80
    # Bridge the 0.8 mm outer skin two layers before starting the ledge.
    # Otherwise the slicer starts an unanchored loop above the pick slot.
    slot = box(x, side * 38.65, STOP_W, 2.70, top - 1.60, 1.20)
    slot = c.Workplane(obj=slot).edges("|Y and <Z").fillet(0.45).val()
    # Separate recesses flank the central ledge. Leave 0.40 mm axial
    # clearance between the edge of the stop and each sloping cheek.
    w = (width - STOP_W) / 2
    recess = box(x, side * 37.90, STOP_W, 1.60, 20.5 + rise, LEDGE_Z - 20.5)

    high = BEARING_Z + TOE - BIAS + rise
    flanks = [
        yz(
            x + sign * (STOP_W + w) / 2,
            w,
            side,
            [
                (37.3, 20.5 + rise),
                (38.70, 20.5 + rise),
                (38.70, high - 38.70),
                (37.3, high - 37.3),
            ],
        )
        for sign in (-1, 1)
    ]
    return join(recess, [slot, *flanks])


def detent(side, deflection=0):
    # The middle pair can cam out after unlocking the corner hooks.
    d = deflection
    return yz(
        DETENT,
        9.2,
        side,
        [
            (34.95, 33.92),
            (35.58, 32.90),
            (36.10 - d, 23.84),
            (36.10 - d, 22.65),
            (36.40 - d, 21.20),
            (37.25 - d, 21.20),
            (38.85 - d, 22.36),
            (38.85 - d, 22.60),
            (37.30 - d, 23.84),
            (37.30, 32.90),
            (37.70, 33.75),
            (37.70, 33.92),
        ],
    )


def detent_pocket(side, rise):
    return yz(
        DETENT,
        9.8,
        side,
        [
            (37.35, 21.32 + rise),
            (38.70, 21.32 + rise),
            (38.70, 22.40 + rise),
            (37.35, 23.48 + rise),
        ],
    )


def keys(female=False, rise=0):
    # A V on each end constrains Y. Six side keys carry X shear.
    # The flanks have 0.08 mm horizontal relief when seated.
    z = SEAM + rise
    bottom = -0.22
    top = 1.44 if female else 1.20
    w = 2.38 + (0.08 if female else 0)
    out = []
    for s in [-1, 1]:
        for x in KX:
            dx = 1.50 if female else 0.86
            pts = [
                (x + u, z + v)
                for u, v in [
                    (-w + bottom, bottom),
                    (w - bottom, bottom),
                    (w - top, top),
                    (-w + top, top),
                ]
            ]
            out.append(
                c.Workplane("XZ", origin=(0, 38.6 * s + dx, 0))
                .polyline(pts)
                .close()
                .extrude(2 * dx)
                .val()
            )
        # Clear the exhaust and both banks of port openings.
        y = -33.2
        out.append(
            yz(
                46.1 * s,
                3.0 if female else 1.72,
                1,
                [
                    (y - w + bottom, z + bottom),
                    (y + w - bottom, z + bottom),
                    (y + w - top, z + top),
                    (y - w + top, z + top),
                ],
            )
        )
    return out


def ears(pocket=False):
    # At the corners the standard M3 board fasteners clamp both printed
    # halves of the 2.4 mm floor. Keep the upper face flat on the build plate.
    r = 0.32 if pocket else 0
    return [
        box(e * 39.4, s * 30, 9.6 + 2 * r, 10.4 + 2 * r, 1.2, 3 if pocket else 1.2, 1.8 + r)
        for e in (-1, 1)
        for s in (-1, 1)
    ]


def screws(upper=False):
    tools = []
    for x, y in PCB:
        tools.extend(
            [
                cyl(x, y, 1.84 if upper else 1.7, -1, 5),
                cone(x, y, 3.6 if upper else 3.5, 1.80 if upper else 1.7, -0.2, 1.8),
            ]
        )
    return tools


# Vane 08 spring shoulder is y + z = 29.56. Move the matching tray
# ramp down 0.20 mm and extend its lip inwards, without changing the insert.
CATCH_LINE = 29.22
LIP = 27.22


def base():
    a = cham(outer(0, FLOOR), "<Z", 0.22)
    tools = [box(0, 0, 83.7, 55.1, -1, 5, 1.3), box(0, 0, 89.1, 55.1, 1.2, 3, 1.3)] + ears(True)
    for s in (-1, 1):
        for e in (-1, 1):
            tools.append(box(e * 24.4, s * 27.7, 21.6, 5.6, 1.2, 3, 1.4))
    a = cut(a, tools + screws())
    # Local ledges only, between the fixed ends of the two spring slots.
    # Grow inwards at 45 degrees from below. Leave a 0.2 mm land and
    # bevel the entry on the inside face so the plate cams into position.
    for side in (-1, 1):
        a = a.fuse(box(7.0, side * 27.65, 8.4, 1.30, 0, FLOOR))
        pocket = yz(
            7.0,
            8.4,
            side,
            [
                (26.8, -1),
                (28.70, -1),
                (28.70, CATCH_LINE - 28.70),
                (LIP, CATCH_LINE - LIP),
                (LIP, 2.20),
                (27.62, 2.60),
                (26.8, 2.60),
            ],
        )
        a = a.cut(pocket)
    return a.clean()


# Vane 08 interface coordinates. Flat faces are relieved on the inside.
WALL = 0.86
FACE = 0.8
BUTTONS = (25.795, 33.74)  # +X toward Ethernet, power then reset
PAD_GAP = 0.40
SWITCH_Y = 35.76
SWITCH_Z = 19.49
SIDE = 39.5
POWER_Y = 39.00
RESET_Y = 38.74
STEM_OUT = 38.04
CAP_IN = 37.84
STOP_Y = 36.91
KEY_W = 5.40
KEY_H = 6.60
KEY_R = 1.75
RELIEF = 0.65


def relief(x0, x1, s, lo, hi, end=False):
    # 45 degree return into the rails. The thin flat is 2 contiguous paths.
    outside = 47 if end else 39.5
    a = REAR - 0.2 if end and lo < 20 else outside - 2.0
    b = outside - WALL
    sec = [(a, lo), (b, lo + b - a), (b, hi - b + a), (a, hi)]
    if end:
        return (
            c.Workplane("XZ", origin=(0, x1, 0))
            .polyline([(s * u, v) for u, v in sec])
            .close()
            .extrude(x1 - x0)
            .val()
        )
    return yz((x0 + x1) / 2, x1 - x0, s, sec)


def panel_cuts(cover=False, rise=0):
    lo, hi = (26.5, 34.95) if cover else (2.75, 20.94 + rise)
    tools = []
    for s in [-1, 1]:
        # The button jambs and webs at the connectors are structural.
        tools.append(relief(-40.0, 40.0 if cover or s == 1 else 21.35, s, lo, hi))
        if cover:
            tools.append(relief(-32.4, 32.4, s, lo, hi, True))
        else:
            # Bring the thin wall back to full depth below each sill on a
            # printable slope. Keep both dividers solid through their depth.
            for inside, _ in ETHERNET_END if s == 1 else USB_END:
                start, end, sill = inside
                ceiling = sill + rise - 0.75
                if ceiling - lo > 3.5:
                    tools.append(relief(start + 0.8, end - 0.8, s, lo, ceiling, True))
    return tools


def window():
    # Retain a broad perimeter for the finger roots and a 1.4 mm guard.
    panel = box(0, 0, 86.0, 68.6, TOP - 2.0, 2.0 - FACE, 3.6)
    # Four layers in the open fields. Leave five under the two 0.4 mm
    # inscriptions so the letter and button recesses keep 0.6 mm backing.
    return cut(
        panel,
        [
            cyl(FX, 0, GRILLE_R + 3.05, TOP - 2.5, 3),
            box(28.5, 1.7, 9.0, 26.0, TOP - 1.0, 2, 1.6),
            box(30, -34.5, 16, 9.0, TOP - 1.0, 2, 1.6),
        ],
    )


def key_outline(x, r, y, depth, extra=0.0):
    # Common centre and corner offsets keep an even clearance around each key.
    return (
        c.Workplane("XZ", origin=(x, -y, SWITCH_Z + r))
        .rect(KEY_W + extra * 2, KEY_H + extra * 2)
        .extrude(depth)
        .edges("|Y")
        .fillet(KEY_R + extra)
        .val()
    )


def pad_clearance(x, r):
    # A hidden pocket runs up behind the two-path sidewall. Only the rounded
    # head is visible. Close the pocket above the free end with a short bridge.
    pocket = box(x, -(SIDE - WALL - 2), KEY_W + 2 * RELIEF, 4.0, 5.60 + r, 17.85)
    pocket = c.Workplane(obj=pocket).edges("|Y").fillet(0.60).val()
    return pocket.fuse(key_outline(x, r, 38.0, 3.0, RELIEF)).clean()


def button(x, r=0, reset=False):
    # A 1.2 mm leaf sits 0.60 mm behind the outside skin. A sloping root
    # grows out of the fixed wall and a second ramp supports the fingertip pad.
    def section(w, pts):
        return yz(x, w, -1, [(y, z + r) for y, z in pts])

    top = RESET_Y if reset else POWER_Y
    foot = section(
        5.2,
        [
            (37.70, 4.12),
            (38.96, 4.12),
            (38.96, 5.60),
            (STEM_OUT, 5.60),
            (STEM_OUT, 16.40),
            (38.28, 16.72),
            (38.28, 17.86),
            (CAP_IN, 17.86),
            (36.84, 16.25),
            (36.84, 5.48),
        ],
    )
    # Round plan shape and a printable lead-in instead of a projecting cap.
    head = key_outline(x, r, CAP_IN, top - CAP_IN)
    ramp = section(6.0, [(STEM_OUT, 16.21), (39.42, 17.88), (39.42, 15.65), (STEM_OUT, 15.65)])
    head = head.cut(ramp)
    # Project only over the centre of the actual switch.
    f = SWITCH_Y + PAD_GAP
    nose = section(2.10, [(38.00, 16.54), (37.05, 16.45), (f, 18.78), (f, 20.16), (38.00, 20.36)])
    return join(foot, [head, nose])


def stops(x, r=0):
    # The two fixed flanks behind each key stop travel beyond the switch.
    stops = []
    for s in (-1, 1):
        pts = [
            (x + s * u, z + r)
            for u, z in [(1.68, 18.90), (3.52, 16.84), (3.97, 16.84), (3.97, 20.17), (1.68, 20.17)]
        ]
        stop = (
            c.Workplane("XZ", origin=(0, -STOP_Y + 0.86, 0))
            .polyline(pts)
            .close()
            .extrude(0.86)
            .val()
        )
        root = yz(
            x + s * 3.96,
            1.16,
            -1,
            [
                (STOP_Y - 0.86, 16.84 + r),
                (38.1, 14.43 + r),
                (38.1, 20.17 + r),
                (STOP_Y - 0.86, 20.17 + r),
            ],
        )
        stops.append(stop.fuse(root).clean())
    return stops


def lintels():
    # A sloped top edge on each opening prints as part of the inverted lid.
    # Size at the socket and flare towards the outside. The 45-degree inner
    # lead-in grows from the shell and leaves clearance for the original tray.
    parts = []
    for (inside, _), z in zip(USB_END, (20.60, 22.60, 22.40), strict=True):
        lo, hi = inside[:2]
        section = [
            (-FRONT, SEAM + 0.50),
            (-FRONT, z + 0.80),
            (-REAR, z),
            (-REAR, SEAM - 0.55),
            (-45.20, SEAM),
            (-45.20, SEAM + 0.50),
        ]
        parts.append(
            c.Workplane("XZ", origin=(0, hi - 0.35, 0))
            .polyline(section)
            .close()
            .extrude(hi - lo - 0.70)
            .val()
        )
    return parts


def frame(rise=0):
    a = outer(FLOOR, SEAM - FLOOR + rise).cut(shell(FLOOR - 0.5, SEAM - FLOOR + rise + 1))
    tools = [lock_pocket(x, s, rise) for x in LOCKS for s in (-1, 1)]
    tools.extend(detent_pocket(s, rise) for s in (-1, 1))
    # Finger access at the lid seam, on the two long edges.
    for side in (-1, 1):
        tools.append(box(-38, side * 39.5, 6, 2.1, SEAM + rise - 1.15, 2, 0.8))
    for sign, bank in ((-1, USB_END), (1, ETHERNET_END)):
        # The narrow return lands on the floor outside the insert rebate.
        a = a.fuse(box(sign * (REAR + 0.40), 0.2, 0.80, 61.2, FLOOR, SEAM + rise - FLOOR))
        tools.extend(opening(sign, inside, outside, rise) for inside, outside in bank)
    tools.extend(panel_cuts(False, rise))
    tools.extend(pad_clearance(x, rise) for x in BUTTONS)
    for i in range(13):
        x = -32 + 3.95 * i
        ht = 7.8 + rise * 0.58
        z = 6.0
        dx = min(2.72, ht * 0.32)
        pts = [(x, z), (x + 2.5, z), (x + 2.5 + dx, z + ht), (x + dx, z + ht)]
        tools.append(c.Workplane("XZ", origin=(0, 42, 0)).polyline(pts).close().extrude(84).val())
    a = join(cut(a, tools), keys(False, rise))
    for i, x in enumerate(BUTTONS):
        a = join(a, stops(x, rise) + [button(x, rise, i == 1)])
    return a


def arc_slot(x, y, r0, r1, a, b, z, rounding):
    def v(r, k):
        return (x + r * m.cos(k), y + r * m.sin(k))

    w = c.Workplane("XY", origin=(0, 0, z)).moveTo(*v(r0, a)).lineTo(*v(r1, a))
    w = w.threePointArc(v(r1, (a + b) / 2), v(r1, b)).lineTo(*v(r0, b))
    w = w.threePointArc(v(r0, (a + b) / 2), v(r0, a)).close().extrude(4)
    return w.edges("|Z").fillet(rounding).val() if rounding else w.val()


def graphics():
    # u,v are right and up on the face when the Ethernet edge is on top.
    def symbol(points):
        return poly([(v, -u) for u, v in points], TOP - 0.4, 1)

    def stroke(u, v, w, h, r=0):
        return box(v, -u, h, w, TOP - 0.4, 1, r)

    # The O is an annular pocket. Its inner island is anchored at layer 3.
    t = [
        stroke(-11.35, 28.5, 1.14, 5.4, 0.17),
        stroke(-4.85, 28.5, 6.4, 5.4, 1.92).cut(box(28.5, 4.85, 3.24, 4.15, TOP - 0.55, 1.5, 0.87)),
        symbol(
            [
                (0.48, 31.2),
                (6.40, 31.2),
                (6.40, 30.08),
                (4.01, 30.08),
                (4.01, 25.8),
                (2.87, 25.8),
                (2.87, 30.08),
                (0.48, 30.08),
            ]
        ),
        symbol(
            [
                (7.95, 25.8),
                (11.05, 31.2),
                (12.23, 31.2),
                (15.33, 25.8),
                (13.98, 25.8),
                (11.64, 29.93),
                (9.30, 25.8),
            ]
        ),
    ]
    t = [o.translate((0, 1.7, 0)) for o in t]
    # Power below reset at the right edge of a wall-mounted IOTA.
    u = 33.8
    t.append(arc_slot(25.8, -u, 1.62, 2.57, 0.62, 2 * m.pi - 0.62, TOP - 0.4, 0.26))
    t.append(stroke(u, 27.27, 0.92, 3.12, 0.4))
    t.append(arc_slot(33.74, -u, 1.59, 2.49, 1.97, m.tau + 0.90, TOP - 0.4, 0.23))
    # A wedge at the left end of the reset arrow.
    t[-1] = t[-1].fuse(symbol([(u - 2.67, 33.91), (u - 0.53, 34.66), (u - 2.47, 36.25)])).clean()
    # Three short diagonal bars on the solid hub. The markings are blind.
    for k in [-1, 0, 1]:
        t.append(
            box(FX, -k * 2.68, 6.65 if k == 0 else 4.7, 1.33, TOP - 0.4, 1, 0.53).rotate(
                (FX, 0, 0), (FX, 0, 1), -22
            )
        )
    return t


def sweep():
    # The arms flare at the two roots. Between them the cutout follows two
    # smooth arcs. Rounding the corners avoids knife points at both ends.
    tools = []
    n = SPOKES
    for i in range(n):
        a = 2 * m.pi * i / n

        def pt(r, t):
            return (FX + r * m.cos(t), r * m.sin(t))

        def side(r, edge, angle=a):
            offset = {HUB_R: 0.78, MID_R: 0.62, GRILLE_R: 1.00}[r] / r
            curve = {HUB_R: 0, MID_R: 0.11, GRILLE_R: SWEEP_ANGLE}[r]
            return pt(r, angle + curve + (2 * m.pi / n - offset if edge else offset))

        w = c.Workplane("XY", origin=(0, 0, TOP - 3)).moveTo(*side(HUB_R, 0))
        w = w.threePointArc(side(MID_R, 0), side(GRILLE_R, 0)).threePointArc(
            pt(GRILLE_R, a + SWEEP_ANGLE + m.pi / n), side(GRILLE_R, 1)
        )
        w = w.threePointArc(side(MID_R, 1), side(HUB_R, 1)).threePointArc(
            pt(HUB_R, a + m.pi / n), side(HUB_R, 0)
        )
        tools.append(w.close().extrude(4).edges("|Z").fillet(0.86).val())
    # A recessed arc broken at the four quadrants.
    for i in range(4):
        a = i * m.pi / 2
        tools.append(
            arc_slot(
                FX,
                0,
                GRILLE_R + 1.40,
                GRILLE_R + 2.32,
                a + 0.052,
                a + m.pi / 2 - 0.052,
                TOP - 0.4,
                0.39,
            )
        )
    return tools


def lid():
    a = cham(outer(SEAM, TOP - SEAM), ">Z", 0.8)
    a = cham(a, "<Z", 0.38)
    a = a.cut(shell(SEAM - 1, TOP - SEAM - 0.8))
    # A single open slot sits directly over the fin outlet at the RJ45 edge.
    tools = [box(46, 0, 6, 59.6, SEAM - 1, 33.8 - SEAM + 1)]
    # The integral grille has 1.4 mm of material at the spokes.
    tools.append(cyl(FX, 0, GRILLE_R + 2.30, SEAM - 1, TOP - 1.4 - SEAM + 1))
    tools.extend(graphics())
    tools.extend(sweep())
    tools.extend(panel_cuts(True))
    tools.append(window())
    t = cut(a, tools + keys(True))
    locks = [lock_tab(x, s) for x in LOCKS for s in (-1, 1)]
    return join(t, lintels() + locks + [detent(s) for s in (-1, 1)])


def lower_shell(rise=0):
    # Monolithic open tray with a rebate for the insert.
    a = base().fuse(frame(rise)).clean()
    return a


# 6.8 mm openGrid insert. The two snap profiles come from mitufy (see CREDITS.md).
def cartridge():
    a = box(0, 0, 83.0, 54.4, 0, 2.4, 1.5)
    ledges = [box(0, 0, 88.4, 54.4, 1.2, 1.2, 1.5)] + ears()
    for s in (-1, 1):
        for e in (-1, 1):
            ledges.append(box(e * 24.4, s * 27.7, 20.8, 4.8, 1.2, 1.2, 1.2))
    a = join(a, ledges)
    for s in (-1, 1):
        void = (
            box(0, s * 24.35, 24, 1.9, -1, 5, 0.9).fuse(box(11, s * 26.1, 2, 5, -1, 5, 0.9)).clean()
        )
        a = a.cut(void)
        zt = 1.20 + INSERT_BIAS
        tooth = yz(
            6.75,
            6.3,
            s,
            [
                (27.0, 0),
                (27.24, 0),
                (28.22, 0.92),
                (28.22, zt),
                (27.2, zt + 1.02),
                (27.0, zt + 1.02),
            ],
        )
        a = a.fuse(tooth)
    return cut(a.clean(), screws(True) + [mark()])


def faceted(m):
    sew = BRepBuilderAPI_Sewing(1e-6)
    for tri in m.triangles:
        sew.Add(
            c.Face.makeFromWires(
                c.Wire.makePolygon([c.Vector(*v) for v in tri], close=True)
            ).wrapped
        )
    sew.Perform()
    shell = c.Shape.cast(sew.SewedShape())
    s = c.Solid.makeSolid(shell).clean()
    assert s.isValid() and abs(s.Volume() - m.volume) < 0.01
    return s


def mark():
    return poly([(0, -1.5), (7, -1.5), (7, -4.5), (13, 0), (7, 4.5), (7, 1.5), (0, 1.5)], -0.4, 0.8)


def spacer(h):
    return cyl(0, 0, 3.25, 0, h).cut(cyl(0, 0, 1.7, -1, h + 2))


def mount():
    profiles = []
    # +X is the top pair of hooks. The other two flex into place last.
    for name in ("directional", "symmetric"):
        mesh = tm.load(ROOT / "Source" / "snaps" / f"{name}.stl")
        assert mesh.is_volume
        profiles.append(faceted(mesh).rotate((0, 0, 0), (0, 0, 1), -90))
    return (
        cartridge().fuse(*[profiles[int(x < 0)].translate((x, y, -6.8)) for x, y in SNAPS]).clean()
    )


def save(out, name, solid, z_shift=0, flip=False):
    if len(solid.Solids()) != 1 or not solid.isValid():
        raise ValueError(f"{name}: expected one valid CAD solid")
    solid = solid.Solids()[0]
    solid.exportStep(str(out / "CAD" / f"{name}.step"))
    if flip:
        solid = solid.rotate((0, 0, 0), (1, 0, 0), 180)
    path = out / "Print" / f"{name}.stl"
    solid.translate((0, 0, z_shift)).exportStl(str(path), 0.015, 0.095, relative=False)
    mesh = tm.load(path)
    if not mesh.is_volume or mesh.body_count != 1 or abs(mesh.bounds[0, 2]) > 1e-4:
        raise ValueError(f"{name}: expected a single printable volume on Z=0")
    print(name, mesh.extents.round(2), flush=True)


def main():
    parser = argparse.ArgumentParser(description="Build Vane 10 STEP and STL files.")
    parser.add_argument(
        "parts", nargs="*", metavar="PART", help="Tray, Lid, Grid or Expansion (default: all)"
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "build", help="Output directory (default: build)"
    )
    args = parser.parse_args()
    available = ("Tray", "Lid", "Grid", "Expansion")
    for part in args.parts:
        if part not in available:
            parser.error(f"Unknown part {part!r}. Choose from {', '.join(available)}.")
    for folder in ("Print", "CAD"):
        (args.out / folder).mkdir(parents=True, exist_ok=True)
    for part in args.parts or available:
        if part == "Lid":
            save(args.out, "02_Sweep", lid(), TOP, True)
        elif part == "Tray":
            save(args.out, "01_Tray", lower_shell())
        elif part == "Grid":
            save(args.out, "03_Grid", mount(), FLOOR, True)
        elif part == "Expansion":
            save(args.out, "Tray_M2", lower_shell(15))
            for h in (13.4, 15):
                save(args.out, "Spacer_" + str(h).replace(".", "_"), spacer(h))


if __name__ == "__main__":
    main()
