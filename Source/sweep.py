"""VANE 10 · Sweep R4.3 / recessed controls / single colour / LattePanda IOTA. X+ is the Ethernet and upper wall edge.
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
GRID_ROWS = (-28, 28)
SNAPS = list(product(GRID_ROWS, (-14, 14)))
GRID_DEPTH = 6.8
GRID_GAP = 1.2  # Tray back to grid face, six 0.20 mm print layers.
STRAIGHT_GAP = 2.0  # Straight-entry variant, ten layers behind the snap roots.
X = 0
W, D = 91.2, 79.0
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
SEAM = 24.8
# Lower the roof five print layers. Keep the locks and guides referenced
# to the same tray seam, moving only their roots with the roof.
TOP = 34.4
OUTLET_H = TOP - 1.4 - SEAM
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


# Both flat ends have nominal 0.9 mm walls including their corner lands.
# The four-hole plate reaches X=44.20, the board X=44.00.
REAR = 44.70
FRONT = W / 2
JACK_Y, JACK_Z, JACK_R = -4.65, 18.35, 3.00
# Preserve the 15.40 mm sill. Raise the circular crown to a layer
# boundary without moving the connector or the plug gauge.
BORE_Z = JACK_Z + 0.05
# Socket-side Y min, Y max, Z min, Z max, corner radius. Trim to the
# mating faces with clearance for slim plug noses. The card and USB-C
# now have independent openings with a full two-path divider.
USB_END = (
    (-27.56, -13.18, 4.25, 19.60, 0.80),
    (-7.86, 6.70, 13.70, 21.20, 0.90),
    (11.70, 28.30, 13.40, 20.60, 1.00),
)
ETHERNET_END = (
    (-27.29, -9.74, 6.65, 20.80, 0.93),
    (3.08, 15.50, 17.40, 21.00, 0.78),
    (16.58, 27.88, 15.68, 21.60, 1.00),
)


def shell(z, h):
    return box(0, 0, REAR * 2, D - 3.6, z, h, R - 1.8)


def opening(sign, limits, rise):
    lo, hi, bottom, top, r = limits

    def section(x):
        # Keep the entire header on one 0.20 mm print layer. A larger
        # flare can start a thin, unsupported line ahead of the bridge.
        flare = 0.08 * (x - REAR) / (FRONT - REAR)
        wire = (
            c.Workplane("YZ", origin=(sign * x, (lo + hi) / 2, (bottom + top) / 2 + rise))
            .rect(hi - lo + 2 * flare, top - bottom + 2 * flare)
            .val()
        )
        return wire.fillet2D(r + flare, wire.Vertices())

    return c.Solid.makeLoft([section(REAR - 0.05), section(FRONT + 0.05)], ruled=True)


# Pass the complete PH housing through the empty USB-C window first,
# then slide the sleeve down into this U-shaped seat. Ease both edges.
DC_Y, DC_Z = 22.23, 12.40
DC_RADIUS = 3.10  # Round seat retained for the optional expansion tray.


def dc_exit(rise):
    def profile(x, flare):
        if not rise:
            # 5.4 wide with a flat land between the two R1.1 corners.
            wire = (
                c.Workplane("YZ", origin=(x, DC_Y, 14.2))
                .rect(5.4 + 2 * flare, 6.0 + 2 * flare)
                .val()
            )
            return wire.fillet2D(1.1 + flare, wire.Vertices())
        r = DC_RADIUS + flare
        return (
            c.Workplane("YZ", origin=(x, DC_Y, DC_Z + rise))
            .moveTo(-r, 5)
            .lineTo(-r, 0)
            .threePointArc((0, -r), (r, 0))
            .lineTo(r, 5)
            .close()
            .val()
        )

    return c.Solid.makeLoft(
        [
            profile(REAR - 0.12, 0.34),
            profile(REAR + 0.22, 0),
            profile(FRONT - 0.22, 0),
            profile(FRONT + 0.12, 0.34),
        ],
        ruled=True,
    )


# Standard tray only. A floor-level key under the cable seat prevents the
# saddle lifting. The post surrounds the original screw without changing its stack.
def dc_saddle(*, twin=False):
    # Printed flat, in assembly coordinates. Floor key prints on the bed.
    if twin:
        # Join the short cable foot to the USB-C collar.
        foot = box(40.15, 23.79, 8.7, 9.12, FLOOR, COLLAR_H, 1.25)
    else:
        foot = box(40.15, 27.65, 8.7, 16.84, FLOOR, 3.0, 1.25)
    # The two-post saddle takes up more play in the same 5.6 x 2.4 slot.
    key = box(44.70, DC_Y, 1.60, 5.26 if twin else 5.0, FLOOR, 2.2 if twin else 2.0, 0.26)
    # Keep the original cable and tie positions for both variants.
    deck = box(40.30, DC_Y, 8.2, 6.0, FLOOR, 9.2, 0.80)
    deck = c.Workplane(obj=deck).faces(">Z").edges().fillet(0.7).val()
    solid = join(foot, [deck, key])
    # 2.5 mm tie threads horizontally through the short bridge. The head
    # sits beside the deck at the card end, clear of the USB-C shell.
    tunnel = (
        c.Workplane("XZ", origin=(40.30, 26.5, 8.00))
        .rect(3.6, 2.4)
        .extrude(8.5)
        .edges("|Y")
        .fillet(0.45)
        .val()
    )
    if not twin:
        return cut(solid, [tunnel, cyl(40.5, 31.5, 3.50, 1.8, 12)])

    # The low web runs on top of the existing insert, under the ports.
    # Both standoffs still bear directly on the insert through open bores.
    edge = [
        (-29.0, 3.45),
        (-27, 3.45),
        (-23, WEB_W / 2),
        (15, WEB_W / 2),
        (19.25, 3.45),
        (21, 3.45),
    ]
    web = poly(
        [(POST_X + w, y) for y, w in edge] + [(POST_X - w, y) for y, w in reversed(edge)],
        FLOOR,
        WEB_H,
    )
    body = join(solid, [web] + [post_blank(y) for y in POST_Y])
    return cut(body, [tunnel] + [post_socket(y) for y in POST_Y])


POST_X = 40.5
POST_Y = (-31.5, 31.5)
POST_AF = 4.76  # Estimated from a 2.75 mm side on a regular hexagon.
SOCKET_AF = 4.90
COLLAR_H = 3.0
WEB_W, WEB_H = 4.5, 1.6


def hex_wire(y, across, z):
    """Keep two flats parallel to the port wall and point the corners along Y."""
    r = across / m.sqrt(3)
    return c.Wire.makePolygon(
        [(POST_X + r * m.sin(i * m.pi / 3), y + r * m.cos(i * m.pi / 3), z)
         for i in range(6)], close=True
    )


def post_hex(y, across, z, height):
    return c.Solid.extrudeLinear(hex_wire(y, across, z), [], (0, 0, height))


def post_blank(y):
    return box(POST_X, y, 7.4, 9.0, FLOOR, COLLAR_H, 1.8)


def post_socket(y):
    """Closed hex through-hole with entry bevel and first-layer relief."""
    return c.Solid.makeLoft(
        [hex_wire(y, SOCKET_AF + 2 * relief, FLOOR + z)
         for z, relief in ((-0.1, 0.3), (0.2, 0), (COLLAR_H - 0.4, 0),
                           (COLLAR_H + 0.1, 0.5))],
        ruled=True,
    )


def jack_bore(rise=0):
    return c.Solid.makeCylinder(JACK_R, 3, (44, JACK_Y, BORE_Z + rise), (1, 0, 0))


# The low corner of the stacked USB shell sweeps close to the rim
# when the jack goes in first. Relieve only the INSIDE above that
# opening, leaving one continuous line across the short bridge.
def stack_clearance(rise):
    return box(-44.40, -20.37, 1.44, 15.10, 18.90 + rise, 7.5)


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
# Each hook is between two boxed guides. Keep the hook free to flex
# independently of the grip on the sidewalls.
GUIDES = ((-37.85, 4.3), (-18.0, 8.4), (5.0, 8.1), (26.5, 7.0))
GUIDE_IN, GUIDE_OUT = 36.70, 37.95
GUIDE_GAP = 0.18
GUIDE_HEIGHT = 3.20
WALL_IN = 37.52
TOE = 38.70
BEARING_Z = 22.40
LEDGE_Z = 22.60
LOCK_W = 11.20
LEAF_GAP = 0.40
# Recess the four spring roots three layers into the 1.8 mm perimeter
# to recover flex length while keeping six layers of roof above them.
ROOT_Z = TOP - 1.2
FLAT_W = 8.40
STOP_W = 7.60
BIAS = 0.16
RELEASE = TOE - WALL_IN + 0.15


def lock_tab(x, side, deflection=0):
    """Flat hook backed by a tapered leaf. Deflection gauges the free end."""
    d = deflection
    neck = 37.45
    # In print orientation the two 45 degree cheeks support the ends of
    # the short bridge across the square shoulder. They also preload the seam.
    # Stop the tip one layer shorter so the deeper stop clears on opening.
    shoulder = BEARING_Z + TOE - neck
    leaf = yz(
        x,
        LOCK_W,
        side,
        [
            (34.95, ROOT_Z + 0.32),
            # Taper the inner face from 1.66 to 1.20 mm thick.
            # Keep the outer face, bearing ledge and toe positions fixed.
            (35.79, ROOT_Z - 0.70),
            (36.25 - d, shoulder),
            (36.25 - d, 22.30),
            (36.60 - d, 21.40),
            (36.60 - d, 20.40),
            (37.36 - d, 20.40),
            (TOE - d, 21.50),
            (TOE - d, BEARING_Z),
            (neck - d, BEARING_Z),
            (neck - d, shoulder),
            (neck, ROOT_Z - 0.70),
            (37.70, ROOT_Z + 0.15),
            (37.70, ROOT_Z + 0.32),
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
    slot = box(x, side * 38.65, 5.2, 2.70, top - 1.60, 1.20)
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
            (34.95, TOP - 1.48),
            (35.58, TOP - 2.50),
            (36.10 - d, 23.84),
            (36.10 - d, 22.65),
            (36.40 - d, 21.20),
            (37.25 - d, 21.20),
            (38.85 - d, 22.36),
            (38.85 - d, 22.60),
            (37.30 - d, 23.84),
            (37.30, TOP - 2.50),
            (37.70, TOP - 1.65),
            (37.70, TOP - 1.48),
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


def guide_foot(x, width, side, rise):
    # Support the tongues with a 45 degree ramp. Stay over the moving
    # keys on the control side. Elsewhere take up room beside the PCB.
    z = SEAM + rise
    if side < 0 and x > 22:
        return yz(x, width, side, [(37.90, z - 1.2), (38.3, z - 1.2), (38.3, z), (GUIDE_IN, z)])
    return yz(
        x,
        width,
        side,
        [(37.90, z - 8.3), (38.32, z - 8.3), (38.32, z), (35.90, z), (35.90, z - 6.30)],
    )


def guide(x, width, side, rise=0):
    # Flat faces arrest inward and outward slip. Only the tip is tapered.
    tongue = box(
        x,
        side * (GUIDE_IN + GUIDE_OUT) / 2,
        width,
        GUIDE_OUT - GUIDE_IN,
        SEAM + rise - 0.12,
        GUIDE_HEIGHT + 0.12,
    )
    return cham(tongue, ">Z", 0.34)


def guide_socket(x, width, side):
    # Printed upside down from the lid roof. The blind pocket opens
    # towards the tray, with a continuous inside and outside wall.
    return box(
        x,
        side * (GUIDE_IN + GUIDE_OUT) / 2,
        width + 0.42,
        GUIDE_OUT - GUIDE_IN + 2 * GUIDE_GAP,
        SEAM - 1,
        GUIDE_HEIGHT + 1.38,
    )


def socket_back(x, width, side):
    return box(x, side * 37.24, width + 2.3, 3.44, SEAM, TOP - SEAM - 1.5)


def ledge_stock(x, side, rise):
    # Extend the square stop inward while keeping the original outer face.
    return box(
        x, side * (WALL_IN + 38.15) / 2, LOCK_W + 1.45, 38.15 - WALL_IN, 20.75 + rise, SEAM - 20.75
    )


def end_key(sign, female, rise=0):
    # Reverse the Ethernet V so the cooler can tilt past the open rim.
    y = -33.40
    z = SEAM + rise
    bottom = -0.22
    top = 1.44 if female else 1.20
    w = 2.06 + (0.08 if female else 0)
    return yz(
        (FRONT + REAR) / 2 * sign,
        1.6 if female else 0.86,
        1,
        [
            (y - w + bottom, z - sign * bottom),
            (y + w - bottom, z - sign * bottom),
            (y + w - top, z - sign * top),
            (y - w + top, z - sign * top),
        ],
    )


def cooler_entry(rise):
    # Ease the inside of the rim over the projecting cooler edge.
    z = SEAM + rise
    return (
        c.Workplane("XZ", origin=(0, 34.85, 0))
        .polyline([(44.4, z - 1.6), (45.03, z - 0.97), (45.03, z + 0.5), (44.4, z + 0.5)])
        .close()
        .extrude(69.70)
        .val()
    )


def ears(pocket=False):
    # At the corners the standard M3 board fasteners clamp both printed
    # halves of the 2.4 mm floor. Keep the upper face flat on the build plate.
    r = 0.32 if pocket else 0
    return [
        box(e * 39.4, s * 30, 9.6 + 2 * r, 10.4 + 2 * r, 1.2, 3 if pocket else 1.2, 1.8 + r)
        for e in (-1, 1)
        for s in (-1, 1)
    ]


# Keep the original insert screw relief. The smaller cone in the tray
# carries the screw head load.
M3_CLEARANCE = 3.4
SEAT_DIAMETER = 6.2


def screws(upper=False):
    tools = []
    for x, y in PCB:
        if upper:
            tools.extend([cyl(x, y, 1.84, -1, 5), cone(x, y, 3.6, 1.80, -0.2, 1.8)])
        else:
            bore = M3_CLEARANCE / 2
            rim = SEAT_DIAMETER / 2
            # Start below the bed. A 90 degree cone loses 1 mm of radius
            # per mm of depth. Smaller heads sit deeper in the same taper.
            tools.extend(
                [cyl(x, y, bore, -1, 5), cone(x, y, rim + 0.2, bore, -0.2, rim + 0.2 - bore)]
            )
    return tools


# The tray ramp accepts both the Vane 08 and revised insert teeth.
CATCH_LINE = 29.22
LIP = 27.22
# Move each insert tooth 0.12 mm farther out along Y. Keep its shoulder
# height so the spring still travels 0.66 mm from seated to release.
TOOTH_REACH = 28.34
TOOTH_SHOULDER = 1.34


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


def panel_cuts(cover=False, rise=0):
    # 45 degree returns to the side rails above and below the thin flats.
    lo, hi = (26.5, TOP - 0.45) if cover else (2.75, 16.65 + rise)
    a, b = SIDE - 2.0, SIDE - WALL
    sec = [(a, lo), (b, lo + b - a), (b, hi - b + a), (a, hi)]
    tools = []
    for side in (-1, 1):
        end = 40.0 if cover or side == 1 else 21.35
        tools.append(yz((end - 40) / 2, end + 40, side, sec))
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


def frame(rise=0):
    a = outer(FLOOR, SEAM - FLOOR + rise).cut(shell(FLOOR - 0.5, SEAM - FLOOR + rise + 1))
    a = join(a, [ledge_stock(x, side, rise) for x in LOCKS for side in (-1, 1)])
    tools = [lock_pocket(x, s, rise) for x in LOCKS for s in (-1, 1)]
    tools.extend(detent_pocket(s, rise) for s in (-1, 1))
    # Finger access at the lid seam, on the two long edges.
    for side in (-1, 1):
        tools.append(box(-38, side * 39.5, 6, 2.1, SEAM + rise - 1.15, 2, 0.8))
    for sign, bank in ((-1, USB_END), (1, ETHERNET_END)):
        tools.extend(opening(sign, limits, rise) for limits in bank)
    tools.extend(
        [
            dc_exit(rise),
            jack_bore(rise),
            stack_clearance(rise),
            cooler_entry(rise),
            end_key(1, True, rise),
        ]
    )

    if not rise:
        tools.append(box(45, DC_Y, 3, 5.60, FLOOR - 0.10, 2.5))
    tools.extend(panel_cuts(False, rise))
    tools.extend(pad_clearance(x, rise) for x in BUTTONS)
    for i in range(13):
        x = -32 + 3.95 * i
        ht = 7.8 + rise * 0.58
        z = 6.0
        dx = min(2.72, ht * 0.32)
        pts = [(x, z), (x + 2.5, z), (x + 2.5 + dx, z + ht), (x + dx, z + ht)]
        tools.append(c.Workplane("XZ", origin=(0, 42, 0)).polyline(pts).close().extrude(84).val())
    lands = [end_key(-1, False, rise)]
    for side in (-1, 1):
        for x, width in GUIDES:
            lands.extend((guide_foot(x, width, side, rise), guide(x, width, side, rise)))
    a = join(cut(a, tools), lands)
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
    a = cham(a, "<Z", 0.30)
    a = a.cut(shell(SEAM - 1, TOP - SEAM - 0.8))
    # Expose the full fin outlet with one uninterrupted slot.
    tools = [box(46, 0, 6, 59.6, SEAM - 1, OUTLET_H + 1)]

    # The integral grille has 1.4 mm of material at the spokes.
    tools.append(cyl(FX, 0, GRILLE_R + 2.30, SEAM - 1, TOP - 1.4 - SEAM + 1))
    tools.extend(graphics())
    tools.extend(sweep())
    tools.extend(panel_cuts(True))
    tools.append(window())
    t = cut(a, tools + [end_key(-1, True)])
    backs = [socket_back(x, w, side) for side in (-1, 1) for x, w in GUIDES]
    pockets = [guide_socket(x, w, side) for side in (-1, 1) for x, w in GUIDES]
    # Relieve the backs and inside skin together before adding the leaves.
    # Keep 0.40 mm on both flanks and 0.45 mm behind each straight leaf.
    # The narrowest pocket end wall is 0.49 mm. Tongues stay unchanged.
    for x in LOCKS:
        for side in (-1, 1):
            pockets.append(
                box(x, side * 36.40, LOCK_W + 2 * LEAF_GAP, 3.0, SEAM - 1, ROOT_Z - SEAM + 1)
            )
    t = cut(join(t, backs), pockets)
    locks = [lock_tab(x, s) for x in LOCKS for s in (-1, 1)]
    return join(t, [end_key(1, False)] + locks + [detent(s) for s in (-1, 1)])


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
        # Extend the entry ramp with the tip. End the 45 degree retaining
        # face at the print bed without adding height to the plate.
        shoulder_base = TOOTH_REACH + TOOTH_SHOULDER - FLOOR
        tooth = yz(
            6.75,
            6.3,
            s,
            [
                (27.0, 0),
                (27.24, 0),
                (TOOTH_REACH, 1.04),
                (TOOTH_REACH, TOOTH_SHOULDER),
                (shoulder_base, FLOOR),
                (27.0, FLOOR),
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


def snap_profile(name):
    mesh = tm.load(ROOT / "Source" / "snaps" / f"{name}.stl")
    assert mesh.is_volume
    solid = faceted(mesh).rotate((0, 0, 0), (0, 0, 1), -90)
    return solid.translate((0, 0, -GRID_DEPTH))


def upper_hook():
    # Set only the upper hook face back 0.14 mm. The full-depth lower
    # snaps need a little upward travel as their leading edges enter.
    face = snap_profile("directional").intersect(box(10, 0, 8, 13, -7, 8))
    hook = face.translate((-0.14, 0, 0))
    # A shallow heel limits downward slip once flat. Its slope clears the
    # lower lip during angled entry. The central crossbar guides sideways.
    heel = (
        c.Workplane("XZ", origin=(0, 6.5, 0))
        .polyline([
            (-12.3, GRID_GAP), (-12.3, -1.1), (-10, -3.8),
            (-10, -6.4), (4, -GRID_DEPTH), (7, -GRID_DEPTH), (7, GRID_GAP),
        ])
        .close().extrude(13).val()
    )
    guide = box(0, 0, 9, 24.4, -4, 4 + GRID_GAP, 1.2)
    return join(heel, [hook, guide])


def mount():
    # Bear near the hooks instead of across the entire upper cell.
    # This leaves room to rock inward when the lower row bows away.
    pads = [
        box(36.6, 0, 9.2, 54, -GRID_GAP, GRID_GAP, 1.2),
        box(-28, 0, 26.4, 54, -GRID_GAP, GRID_GAP, 2),
    ]
    # Recess the connecting ribs so they cannot bottom out first.
    ribs = [box(0, y, 44, 7, -0.6, 0.6) for y in (-12, 12)]
    hook, spring = upper_hook(), snap_profile("symmetric")
    snaps = [
        (hook if x > 0 else spring).translate((x, y, -GRID_GAP))
        for x, y in SNAPS
    ]
    return join(join(cartridge(), pads + ribs), snaps)


def directional_spring(standard):
    """Keep the Ethernet-facing spring, its relief and both end anchors."""
    face = standard.intersect(box(11, 0, 4, 14.6, -7, 7))
    # Fill the cut-off internal pockets without entering the spring slot
    # (inner edge at X=11.10). The opposite heel carries the downward load.
    spine = box(1, 0, 20.16, 14.6, -GRID_DEPTH, GRID_DEPTH)
    heel = (c.Workplane("XZ", origin=(0, 5, 0))
            .polyline([(-12.38, 0), (-12.38, -3.8), (-10.38, -6.8),
                       (-6, -6.8), (-6, 0)]).close().extrude(10).val())
    # Guide the pair into the openings without two more side catches.
    guide = (c.Workplane("YZ", origin=(-4, 0, 0))
             .polyline([(-12.2, 0), (-12.2, -3.8), (-10.2, -6.8),
                        (10.2, -6.8), (12.2, -3.8), (12.2, 0)])
             .close().extrude(8).val())
    return join(spine, [face, heel, guide])


def straight_mount():
    """Drop-in cartridge for parallel entry with stock Full lower snaps."""
    spring = snap_profile("symmetric")
    upper = directional_spring(spring)
    gap = STRAIGHT_GAP
    pads = [box(x, 0, 26.4, 54, -gap, gap, 2) for x in GRID_ROWS]
    ribs = [box(0, y, 34, 10, -1.2, 1.2, 1.5) for y in (-14, 14)]
    snaps = [(upper if x > 0 else spring).translate((x, y, -gap)) for x, y in SNAPS]
    return join(join(cartridge(), pads + ribs), snaps)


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
        "parts",
        nargs="*",
        metavar="PART",
        help="Tray, Lid, Grid, Straight, Expansion or Twin (default: standard set)",
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "build", help="Output directory (default: build)"
    )
    args = parser.parse_args()
    available = ("Tray", "Lid", "Grid", "Expansion")
    choices = (*available, "Twin", "Straight")
    for part in args.parts:
        if part not in choices:
            parser.error(f"Unknown part {part!r}. Choose from {', '.join(choices)}.")
    for folder in ("Print", "CAD"):
        (args.out / folder).mkdir(parents=True, exist_ok=True)
    for part in args.parts or available:
        if part == "Twin":
            save(args.out, "05_Twin", dc_saddle(twin=True), -FLOOR)
        elif part == "Lid":
            save(args.out, "02_Sweep", lid(), TOP, True)
        elif part == "Tray":
            save(args.out, "01_Tray", lower_shell())
            save(args.out, "04_Saddle", dc_saddle(), -FLOOR)
        elif part == "Grid":
            save(args.out, "03_Grid", mount(), FLOOR, True)
        elif part == "Straight":
            save(args.out, "03_Grid_Straight", straight_mount(), FLOOR, True)
        elif part == "Expansion":
            save(args.out, "Tray_M2", lower_shell(15))
            for h in (13.4, 15):
                save(args.out, "Spacer_" + str(h).replace(".", "_"), spacer(h))


if __name__ == "__main__":
    main()
