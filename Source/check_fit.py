"""Check generated STEP geometry. These gauges do not predict clip forces."""

from itertools import product
from math import sqrt

import cadquery as cq
import sweep as s

# Sample overmoulds, in mm. These are clearance targets, not connector specs.
# Name, end, centre Y and Z, width, height, corner radius.
PLUGS = (
    ("lower USB-A", -1, -20.37, 8.04, 13.7, 6.8, 0.75),
    ("upper USB-A", -1, -20.37, 15.91, 13.7, 6.8, 0.75),
    ("single USB-A", -1, -0.58, 17.46, 13.90, 6.9, 0.80),
    ("HDMI", -1, 20.0, 17.0, 16.0, 6.6, 0.95),
    ("Ethernet", 1, -18.52, 13.8, 16.8, 13.4, 0.85),
    ("audio", 1, s.JACK_Y, s.JACK_Z, 9.0, 9.0, 4.49),
    ("card slot", 1, 9.365, 19.22, 11.20, 1.1, 0.10),
    ("USB-C", 1, 22.23, 18.65, 10.6, 5.2, 0.95),
)

# R3.1 blunt shoulders remain useful as negative controls. Report which
# former targets would foul the narrower apertures.
WIDE = (
    ("lower USB-A", -1, -20.37, 8.04, 16.5, 7.5, 1.3),
    ("single USB-A", -1, -0.58, 17.46, 15.5, 9.5, 1.5),
    ("HDMI", -1, 20.0, 17.0, 20.5, 10.0, 1.5),
    ("Ethernet", 1, -18.52, 13.8, 18.0, 16.0, 1.6),
    ("USB-C", 1, 22.23, 18.65, 13.5, 8.0, 1.5),
)


def load(name, folder=s.ROOT / "build" / "CAD"):
    return cq.importers.importStep(str(folder / (name + ".step"))).val()


def check_lock(rail, x, side):
    # At first the two sloped cheeks preload the seam. 0.20 mm of axial
    # movement brings the flat faces together with 0.82 mm overlap left.
    free = s.lock_tab(x, side)
    seated = s.lock_tab(x, side, s.BIAS)
    released = s.lock_tab(x, side, s.RELEASE)
    at_stop = s.lock_tab(x, side, s.BIAS + 0.20)

    def hits(tab, lift):
        return rail.intersect(tab.translate((0, 0, lift))).Volume() > 1e-5

    assert hits(free, 0) and not hits(seated, 0)
    assert hits(s.lock_tab(x, side, s.BIAS - 0.02), 0)
    assert not hits(at_stop, 0.20)
    # Isolate the flat part. The original ramp design would continue up
    # and in. The new stop must still block a nearly retracted hook.
    stop = rail.intersect(s.box(x, side * 38.6, 7.4, 2.4, 22.6, 1.0))
    for travel in (0.41, 0.95, 1.13):
        hook = s.lock_tab(x, side, travel).translate((0, 0, 0.25))
        assert stop.intersect(hook).Volume() > 0.01, (x, side, travel)
    # A thin pick can push the vertical face without hitting the wall.
    pick = s.box(x, side * 38.71, 3.0, 2.68, 21.65, 0.45)
    assert rail.distance(pick) > 0.09 and seated.intersect(pick).Volume() > 0.1
    assert abs(released.distance(pick)) < 1e-5
    for lift in (0, 0.25, 0.60, 1.6, 2.8, 3.2, 4.4):
        assert not hits(released, lift), (x, side, lift)
    assert not hits(free, 4.4)
    # Avoid solving grip by moving the hooks into the board or cooler.
    assert released.distance(s.box(0, 0, 88, 70, 20.4, 1)) > 0.23
    assert released.distance(s.box(0, 0, 87, 69, 21.4, 11)) > 0.23


def check_free_leaves(lid):
    # Inspect the exported solid. A regenerated tab alone cannot reveal
    # a fuse to either guide, or to the skin, anywhere along the free span.
    for x, side in product(s.LOCKS, (-1, 1)):
        section = s.box(
            x, 37 * side, s.LOCK_W + 4, 6, s.SEAM + 0.01, s.ROOT_Z - 0.70 - s.SEAM - 0.01
        )
        pieces = lid.intersect(section).Solids()
        assert len(pieces) == 2, (x, side, "hook joined to housing")
        assert pieces[0].distance(pieces[1]) > 0.39, (x, side, "hook gap too narrow")
        # The slot beside the spring must continue to 1.2 mm below the face.
        for edge in (x - 5.80, x + 5.80):
            slot = s.box(edge, 36.70 * side, 0.30, 1.5, s.SEAM, s.TOP - 1.20 - s.SEAM)
            assert lid.intersect(slot).Volume() < 1e-5
            roof = s.box(edge, 36.70 * side, 0.30, 1.5, s.TOP - 1.20, 1.20)
            assert roof.cut(lid).Volume() < 1e-5
    print("All four printed hook leaves are independent of the guide blocks and skin.")


def check_joint(tray, lid):
    # Only the two cheeks of each lock and the two centre detents may
    # overlap in the relaxed CAD export. The keys and port returns must fit.
    clashes = tray.intersect(lid).Solids()
    assert len(clashes) == 10, [solid.Center() for solid in clashes]
    for side in (-1, 1):
        for x in s.LOCKS:
            assert (
                sum(
                    abs(a.Center().x - x) < s.LOCK_W / 2 and a.Center().y * side > s.WALL_IN
                    for a in clashes
                )
                == 2
            )
            rail = tray.intersect(s.box(x, 38 * side, 12, 10, 19.5, 7))
            check_lock(rail, x, side)
        assert any(
            abs(a.Center().x - s.DETENT) < 0.01 and a.Center().y * side > s.WALL_IN for a in clashes
        )
        rail = tray.intersect(s.box(s.DETENT, side * 38, 12, 10, 20.5, 5.5))
        for lift in (0, 0.2, 0.6, 1.8):
            d = min(0.40 + lift / 0.8, 1.15)
            for delta in (0, -0.02):
                tab = s.detent(side, d + delta).translate((0, 0, lift))
                contact = rail.intersect(tab).Volume() > 1e-5
                assert contact == (delta < 0), (side, lift, delta)
    print("Four square stops block lift and clear on release. Both centre detents engage.")


def check_guides(tray, lid):
    # Use the STEP faces to measure independent movement of each side.
    # A squeeze or outward bow should hit a straight face well before the
    # hooks can disengage. Keep the constraint until the hooks clear.
    for side in (-1, 1):
        for x, w in s.GUIDES:
            area = s.box(x, side * 37.6, w + 0.8, 5, s.SEAM + 0.001, 3.7)
            tab = tray.intersect(area)
            receiver = lid.intersect(s.box(x, side * 37.6, w + 1.3, 5, s.SEAM - 0.001, 4))
            assert abs(tab.distance(receiver) - s.GUIDE_GAP) < 1e-5
            for sign in (-1, 1):
                for lift in (0, 0.2, 1.8):
                    assert (
                        tab.intersect(
                            receiver.translate((0, sign * (s.GUIDE_GAP + 0.03), lift))
                        ).Volume()
                        > 0.05
                    )
    # Original 0.64 mm of flat engagement remains even at full guide play.
    assert s.TOE - s.BIAS - (s.LEDGE_Z - s.BEARING_Z) - s.WALL_IN - s.GUIDE_GAP >= 0.6399
    print("All eight guides limit relative wall motion in both directions.")


def grid_gauges():
    """Nominal 6.8 mm Full opening, alone and in the four-cell fixture."""
    # Nominal half-width and perpendicular corner distance at each depth.
    # https://github.com/morganp/OpenSCAD_opengrid#the-interface-in-numbers
    def section(depth, flat, corner):
        end = corner * sqrt(2) - flat
        points = [(flat, end), (end, flat), (-end, flat), (-flat, end),
                  (-flat, -end), (-end, -flat), (end, -flat), (flat, -end)]
        return cq.Wire.makePolygon([(x, y, -depth) for x, y in points], close=True)

    front = [(0, 12.9, 15.629), (0.4, 12.5, 15.229),
             (1.4, 12.5, 14.229), (2.4, 13.2, 14.229)]
    back = [(6.8 - d, f, c) for d, f, c in reversed(front)]
    opening = cq.Solid.makeLoft([section(*row) for row in front + back], ruled=True)
    cell = s.box(0, 0, 28, 28, -6.8, 6.8).cut(opening)

    # The grid front is below the tray back. Test the complete insert
    # against all four sockets together, including the ribs between them.
    grid = s.box(0, 0, 100, 84, -6.8, 6.8).cut(
        *[opening.translate((x, y, 0)) for x, y in product((-28, 28), (-14, 14))]
    )
    return cell, grid


def check_grid(insert):
    """Check all four seated snaps, then sample lower snap entry and retention."""
    cell, grid = grid_gauges()
    seated = insert.translate((0, 0, s.GRID_GAP))
    assert abs(seated.BoundingBox().zmin + 6.8) < 1e-4
    assert seated.intersect(grid).Volume() < 1e-6
    for x in (-28, 36.6):
        # Each pad seats on the rib between the two cells in its row.
        pad = s.box(x, 0, 8, 2, 0, 1.2)
        assert pad.cut(seated).Volume() < 1e-6
    print("Both pads seat on the grid ribs. All four snaps fit the nominal cells.")

    # Rotate about the Ethernet edge of the pad. Give the complete lower
    # pair room to pass a grid bowed up to 2 mm toward the case at entry.
    axis = (41.2, 0, 0), (41.2, 1, 0)
    tilted = seated.rotate(*axis, 10)
    bottom = seated.intersect(s.box(-28, 0, 28, 56, -7, 7))
    gap = bottom.rotate(*axis, 10).BoundingBox().zmin
    assert gap > 3
    for lift in (7, 6, 5, 4, 3, 2, 1, 0):
        entering = tilted.translate((-0.9, 0, lift))
        assert grid.intersect(entering).Volume() < 1e-6, lift
    for dx in (-0.6, -0.3, 0, 0.2):
        assert grid.intersect(tilted.translate((dx, 0, 0))).Volume() < 1e-6, dx
    print(f"At 10 degrees the upper hooks slide in with {gap:.2f} mm below the lower tips.")

    # Only the four flexible bumps on each lower snap may cross a lip.
    # Mask their projections outside the 24.8 mm body in local axes,
    # leaving every rigid edge, the pads and the upper hooks in the probe.
    bodies = [s.box(-28, y, 24.8, 24.8, -7, 7) for y in (-14, 14)]
    core = bottom.intersect(*bodies)
    assert len(core.Solids()) == 2 and core.Volume() > 0.98 * bottom.Volume()
    rigid = seated.cut(s.box(-28, 0, 28, 56, -7, 7)).fuse(core)

    # Sample the small upward play needed while swinging the deep tips
    # through the mouth of each cell. The insert settles back on centre.
    for angle in (*range(10, 0, -1), 0.75, 0.5, 0.25):
        slide = min(0.2, 0.05 * angle)
        moved = rigid.rotate(*axis, angle).translate((slide, 0, 0))
        assert grid.intersect(moved).Volume() < 1e-6, angle
        # A flush wall closes off the rear of every cell.
        assert seated.rotate(*axis, angle).BoundingBox().zmin >= -6.80001, angle

    # At entry the lower bodies need a little upward travel. Holding
    # this offset through closure can jam both rigid shoulders. Probe
    # beyond the spring slots to exclude the flexible part of each face.
    for angle, slide in ((4, 0.16), (0.75, 0.12)):
        moved = rigid.rotate(*axis, angle).translate((slide, 0, 0))
        clash = grid.intersect(moved)
        for y in (-14, 14):
            shoulder = s.box(-28, y + 7, 28, 1, -6.8, 6.8)
            assert clash.intersect(shoulder).Volume() > 1e-6, (angle, slide, y)
    print("Both lower shoulders need room to recentre before the snap faces clear.")

    # Check the shoulder sweep against the full STEP assembly. Hold the
    # upper bearing line fixed while rotating in the plane of the grid.
    for angle, slide in ((3.78, .21), (.75, .04)):
        aligned = rigid.rotate(*axis, angle)
        assert grid.intersect(aligned.translate((slide, 0, 0))).Volume() < 1e-6
        skew = aligned.rotate((41.2, 0, 0), (41.2, 0, 1), .15)
        collisions = grid.intersect(skew.translate((slide, 0, 0))).Solids()
        for side in (-1, 1):
            assert any(solid.Center().x < -14 and side*solid.Center().y > 0
                       for solid in collisions), (angle, side)
    print("A fixed 0.15 degree skew obstructs both lower bodies in the sampled poses.")

    check_grid_flex(grid, seated, rigid)

    # Guard the entire lower profile, including the notch, all four
    # spring gaps and the retaining ramps, against trimming or scaling.
    standard = s.snap_profile("symmetric")
    for y in (-14, 14):
        hook = seated.intersect(s.box(28, y, 28, 28, -7, 7)).translate((-28, -y, 0))
        assert abs(hook.BoundingBox().zmin + 6.8) < 1e-4
        stop = cell.intersect(hook.translate((-0.2, 0, 0.8)))
        assert stop.Volume() > 0.1 and stop.Center().x > 12.5
        snap = bottom.intersect(s.box(-28, y, 28, 28, -7, 7)).translate((28, -y, 0))
        assert abs(snap.BoundingBox().zmin + 6.8) < 1e-4
        assert standard.cut(snap).Volume() < 1e-5
        assert snap.cut(standard).Volume() < 1e-5
        stops = cell.intersect(snap.translate((0, 0, 0.8))).Solids()
        for side in (-1, 1):
            assert any(side * part.Center().y > 12.5 for part in stops)
            assert any(side * part.Center().x > 12.5 for part in stops)
    print("Both lower snaps match the complete Full profile and catch on all four sides.")


def check_grid_flex(grid, seated, rigid):
    # Offset parallel rows and join them with a solid sloping web. These
    # are geometric probes, not a prediction of panel stiffness or force.
    top_row = grid.intersect(s.box(32, 0, 36, 84, -7, 8))
    lower_row = grid.intersect(s.box(-32, 0, 36, 84, -7, 8))
    case = s.box(0, 0, s.W, s.D, s.GRID_GAP, s.FLOOR)
    for bow, angle, pivot, slide in ((1.2, 1.26, 41.2, 0.05), (-1.2, -0.9, 32, -0.06)):
        web = (
            cq.Workplane("XZ", origin=(0, 42, 0))
            .polyline([(-14, bow), (14, 0), (14, -6.8), (-14, bow - 6.8)])
            .close().extrude(84).val()
        )
        panel = top_row.fuse(web, lower_row.translate((0, 0, bow)))
        for step in range(9, max(0, int(angle)), -1):
            travel = min(0.2, step * (0.04 if bow > 0 else 0.055))
            part = rigid.rotate((41.2, 0, 0), (41.2, 1, 0), step)
            assert panel.intersect(part.translate((travel, 0, 0))).Volume() < 1e-6, (bow, step)

        # The exposed spring bumps may still be under load while the
        # panel is bent. Check rigid clearance and contact on withdrawal.
        rotation = ((pivot, 0, 0), (pivot, 1, 0), angle)
        for part in (case, rigid):
            moved = part.rotate(*rotation).translate((slide, 0, 0))
            assert panel.intersect(moved).Volume() < 1e-6, bow
        pull = seated.rotate(*rotation).translate((slide, 0, 0.8))
        hits = panel.intersect(pull).Solids()
        for x, y in s.SNAPS:
            assert any(
                abs(h.Center().x - x) < 14 and abs(h.Center().y - y) < 14
                for h in hits
            ), (bow, x, y)
    print("Rigid bodies clear and all four cells resist withdrawal at +/-1.2 mm row offset.")


def check_insert(tray, insert):
    # No tray surface may touch the grid before the pads seat.
    assert abs(tray.BoundingBox().zmin) < 1e-5
    # The only overlap before the insert springs flex should be at the teeth.
    clashes = tray.intersect(insert).Solids()
    assert len(clashes) == 2
    for side in (-1, 1):
        assert any(abs(a.Center().x - 6.75) < 0.01 and a.Center().y * side > 27 for a in clashes)
        region = s.box(7, side * 27.5, 8.4, 3.4, -0.5, 5)
        tooth = insert.intersect(region)
        lip = tray.intersect(region)
        # Seated preload, rising ramp, lip crossing and the entry bevel.
        for lift, travel in ((0, 0.46), (0.4, 0.86), (0.66, 1.12), (0.8, 1.12), (1.3, 0.98)):
            for delta in (0, -0.02):
                gauge = tooth.translate((0, -side * (travel + delta), lift))
                contact = lip.intersect(gauge).Volume() > 1e-5
                assert contact == (delta < 0), (side, lift, delta)
    print("Both insert teeth preload 0.46 mm and clear at 1.12 mm. Plate and ears clear.")


def check_ports(tray, lid):
    # Start the overmould where the plug actually seats. Only the
    # projecting barrel of the audio socket extends all the way to X=46.
    ends = {}
    for sign in (-1, 1):
        region = s.box(sign * 44, 0, 7, 68, 2.4, 24)
        ends[sign] = [a.intersect(region) for a in (tray, lid)]
    for sample in PLUGS + WIDE:
        name, sign, y, z, w, h, r = sample
        x0 = {
            "audio": 46.0,
            "card slot": 43.1,
            "USB-C": 43.97,
            "Ethernet": 44.0,
            "HDMI": 43.99,
        }.get(name, 43.90)
        tray_end, lid_end = ends[sign]
        plug = (
            cq.Workplane("YZ", origin=(sign * x0, y, z))
            .rect(w, h)
            .extrude(sign * 7)
            .edges("|X")
            .fillet(r)
            .val()
        )
        gap = min(tray_end.distance(plug), lid_end.distance(plug))
        if sample in WIDE:
            print(f"{name} wide {w} x {h} mm body: {'blocked' if gap < 1e-5 else 'clear'}")
            continue
        print(f"{name} clearance {gap:.2f} mm")
        assert gap > 0.24, name
        if name in ("upper USB-A", "single USB-A", "HDMI", "Ethernet", "USB-C"):
            # A second gauge flares out over the 3 mm behind the socket.
            sections = []
            for x, width, height in [(x0, w - 0.8, h - 0.8), (x0 + 3, w, h + 1)]:
                wire = cq.Workplane("YZ", origin=(sign * x, y, z)).rect(width, height).val()
                sections.append(wire.fillet2D(r, wire.Vertices()))
            shoulder = cq.Solid.makeLoft(sections, ruled=True)
            assert min(tray_end.distance(shoulder), lid_end.distance(shoulder)) > 0.24, name


def check_end_fit(tray, lid):
    # The round barrel is offset slightly from the centre of its housing.
    barrel = cq.Solid.makeCylinder(2.50, 2.0, (44, -4.649, 18.35), (1, 0, 0))
    ends = [part.intersect(s.box(44, 0, 6, 66, 2.4, 32)) for part in (tray, lid)]
    assert min(a.distance(barrel) for a in ends) > 0.43
    for x, y in s.PCB:
        region = tray.intersect(s.box(x, y, 11, 11, 2.45, 19))
        assert region.distance(s.cyl(x, y, 3.25, 2.5, 18)) > 0.29
    # Check the full uninterrupted outlet, including both end edges.
    window = s.box(45, 0, 3, 59.6, s.SEAM, 8.2)
    assert window.intersect(ends[1]).Volume() < 1e-5
    # At the outside of the tray the jack must be a closed ring.
    ring = cq.Solid.makeCylinder(3.72, 0.7, (44.8, s.JACK_Y, s.JACK_Z), (1, 0, 0)).cut(
        s.jack_bore()
    )
    assert ring.cut(ends[0]).Volume() < 1e-5
    print("Barrel, standoffs and exhaust clear.")


def flat_lead(travel=0):
    """Rounded 4.8 x 2.8 mm sleeve. Sweep vertically to the window if requested."""
    return (
        cq.Workplane("YZ", origin=(30, 22.23, 13.00 + travel / 2))
        .rect(4.80, 2.80 + travel)
        .extrude(21)
        .edges("|X")
        .fillet(1.0)
        .val()
    )


def tie_envelope():
    # Bound the strap at the crown and a low head beside the deck.
    return cq.Compound.makeCompound(
        [
            s.box(40.30, 22.23, 2.50, 7.8, 14.4, 1.10),
            s.box(40.30, 16.35, 5.0, 5.0, 8.2, 5.8),
            s.box(40.30, 22.23, 2.50, 10.0, 7.45, 1.10),
        ]
    )


def stepped_bore():
    """Ideal 0.20 mm slices of the 6 mm opening, before sag or shrinkage."""
    # Both trays bridge at Z=21.40 relative to the standard floor. The
    # expansion adds 75 whole layers. Include the stair edges below the
    # bridge, since they can be closer to the barrel than the bridge itself.
    assert abs(s.BORE_Z + s.JACK_R - 21.40) < 1e-6
    assert abs(s.BORE_Z - s.JACK_R - 15.40) < 1e-6
    edge = []
    for i in range(30):
        z = 15.40 + i * 0.20
        half = sqrt(s.JACK_R**2 - (z + 0.10 - s.BORE_Z) ** 2)
        if i != 15:  # The two centre layers share one vertical edge.
            edge.append((half, z))
        edge.append((half, z + 0.20))
    outline = edge + [(-y, z) for y, z in reversed(edge)]
    return (
        cq.Workplane("YZ", origin=(s.REAR, s.JACK_Y, 0))
        .center(0, s.BORE_Z)
        .rect(8, 8)
        .center(0, -s.BORE_Z)
        .polyline(outline)
        .close()
        .extrude(s.FRONT - s.REAR)
        .val()
    )


def check_entry(tray, expansion=False):
    """Lower the USB end while sliding the jack into the closed bore.

    Sample poses in the assembly coordinate system. The standoffs have
    to be seated in the tray first. The blocks bound the critical edges
    of the cooler, board and stacked USB rather than the entire assembly.
    """
    wall = tray.intersect(s.box(45, 0, 4, 71, 3, 24))
    opposite = tray.intersect(s.box(-45, -20.37, 4, 18, 3, 24))
    barrel = cq.Solid.makeCylinder(2.50, 2.0, (44, -4.649, 18.35), (1, 0, 0))
    pcb = s.box(42, 0, 4, 70, 20.4, 1.0)
    cooler = s.box(42, 0, 3, 69, 24.5, 6.15)
    stack = s.box(-42.4, -20.37, 3.0, 13.0, 4.835, 14.27)
    usb_c = s.box(39, 22.23, 10, 9.4, 17.07, 3.33)
    sleeve = cq.Solid.makeCylinder(2.70, 21, (30, 22.23, 12.40), (1, 0, 0))
    if not expansion:
        sleeve = cq.Compound.makeCompound([flat_lead(), tie_envelope(), load("04_Saddle")])
    poses = [
        (16, -2.35, 0.25),
        (16, -1.75, 0.08),
        (16, -1.25, 0),
        (16, -0.80, 0),
        (14, -0.53, 0),
        (13, -0.34, 0),
        (12.5, -0.25, 0),
        (12, -0.16, 0),
        (11, -0.08, 0),
        (10, 0, 0),
        (9, 0.04, 0),
        (8, 0.08, 0),
        (6, 0.11, 0),
        (4, 0.14, 0),
        (2, 0.07, 0),
        (0, 0, 0),
    ]
    # Let the jack ride slightly below centre during entry. Blend the
    # offset back to zero as the PCB comes to rest on the corner posts.
    post = s.cyl(40.5, 31.5, 3.25, 2.4, 18)
    steps = stepped_bore()
    clearance = []
    for angle, dx, dz in poses:
        drop = min(0.125, angle * 0.018)
        dz -= drop

        def move(part, angle=angle, dx=dx, dz=dz):
            return part.rotate((46, 0, 18.35), (46, 1, 18.35), angle).translate((dx, 0, dz))

        # Check the recommended path and a nominal entry without the drop.
        jack = move(barrel)
        gap = min(wall.distance(jack), steps.distance(jack))
        assert gap > 0.25, (angle, dx, gap)
        assert steps.distance(jack.translate((0, 0, drop))) > 0.15, (angle, dx)
        clearance.append(gap)
        if angle:
            assert post.distance(move(pcb)) > 0.03, (angle, dx)
        for gauge in (pcb, cooler):
            assert wall.distance(move(gauge)) > 0.08, (angle, dx)
        assert opposite.distance(move(stack)) > 0.08, (angle, dx)
        assert sleeve.distance(move(usb_c)) > 1.3, (angle, dx)
    print(f"Sampled jack entry clears both ends. Stepped bore margin {min(clearance):.3f} mm before sag.")


def check_drop(tray, insert):
    # Enclose the plate and its R1.8 ears in a rounded envelope. Add
    # 0.25 mm all round, including the corner radii, for a straight drop.
    b = insert.BoundingBox()
    envelope = s.box(0, 0, b.xlen, b.ylen, b.zmin - 0.1, b.zlen + 0.2, 1.8)
    assert insert.cut(envelope).Volume() < 1e-5
    sweep = s.box(0, 0, b.xlen + 0.50, b.ylen + 0.50, 2.41, 42, 2.05)
    assert tray.intersect(sweep).Volume() < 1e-5
    print("Straight insert path clears both banks and the control side.")


def check_screws(tray, insert):
    # Ideal, sharp-edged 90 degree heads. Check bearing at each depth,
    # including the interface with the original insert at Z=1.2.
    for x, y in s.PCB:
        zone = s.box(x, y, 8, 8, -0.1, 2.6)
        seat = tray.intersect(zone)
        ear = insert.intersect(zone)
        for diameter in (5.4, 5.5, 5.8, 6.0):
            z = (6.2 - diameter) / 2
            screw = s.cone(x, y, diameter / 2, 1.5, z, diameter / 2 - 1.5).fuse(
                s.cyl(x, y, 1.5, z, 6)
            )
            assert seat.intersect(screw).Volume() < 1e-6
            assert ear.intersect(screw).Volume() < 1e-6
            assert seat.intersect(screw.translate((0, 0, 0.03))).Volume() > 0.10
    print("Four 90 degree seats accept 5.4 to 6.0 mm sample heads.")


def check_controls(tray):
    for x in s.BUTTONS:
        control = tray.intersect(s.box(x, -37, 7.6, 6, 16, 7))
        switch = s.box(x, -35.38, 2, 0.76, 18.79, 1.37)
        assert abs(control.distance(switch) - 0.40) < 1e-5
    print("Both switch noses have 0.4 mm nominal clearance.")


def check_dc_exit(tray, expansion=False):
    # A straight sweep of a rectangular PH housing through the EMPTY tray.
    # No corner fillet is assumed on the housing. Allow for the standoff.
    plug = s.box(42, 22.23, 20, 10.2, 16.14, 5.0)
    post = s.cyl(40.5, 31.5, 3.25, 2.4, 18)
    assert tray.distance(plug) > 0.24 and post.distance(plug) > 0.9
    if not expansion:
        saddle = load("04_Saddle")
        assert saddle.distance(post) > 0.249
        assert saddle.distance(plug) > 4
        # Slide into the floor keyway before fitting the corner standoff.
        for dx in (-2, -1, -0.5, 0):
            part = saddle.translate((dx, 0, 0))
            assert part.intersect(tray).Volume() < 1e-6
        assert abs(saddle.BoundingBox().zmin - load("03_Grid").BoundingBox().zmax) < 1e-5
        # Hard stops on outward pull and upward tilt.
        for delta in ((0.35, 0, 0), (0, 0, 0.55)):
            assert saddle.translate(delta).intersect(tray).Volume() > 0.15
        assert tray.distance(flat_lead(5.64)) > 0.29
        assert saddle.intersect(flat_lead(5.64)).Volume() < 1e-6
        assert saddle.distance(tie_envelope()) > 0.29
        assert tray.distance(tie_envelope()) > 1
        print("Flat lead, PH housing, saddle, tie gauges, floor key and post clear.")
        return
    # Continuous sweep of the sleeved lead down from the window. This
    # includes the throat and both edge bevels, not the internal wire bend.
    path = (
        cq.Workplane("YZ", origin=(30, 22.23, 12.40))
        .moveTo(-2.7, 0)
        .threePointArc((0, -2.7), (2.7, 0))
        .lineTo(2.7, 6.24)
        .threePointArc((0, 8.94), (-2.7, 6.24))
        .close()
        .extrude(21)
        .val()
    )
    assert tray.distance(path) > 0.24
    # The parked sleeve must clear the socket as the board enters.
    sleeve = cq.Solid.makeCylinder(2.70, 21, (30, 22.23, 12.40), (1, 0, 0))
    assert tray.distance(sleeve) > 0.39
    print("Empty tray passes a 10.2 x 5.0 mm housing and a 5.4 mm sleeve into its seat.")


def check_vent(tray):
    # Bare lead ends, through the final diagonal slot on the side without
    # buttons. This checks mechanical clearance only, not strain relief.
    for x, z in ((17.482, 8.6), (18.314, 11.2)):
        wire = cq.Solid.makeCylinder(0.9, 22, (x, 23, z), (0, 1, 0))
        assert tray.distance(wire) > 0.28
    print("Two 1.8 mm round gauges clear the last vent on the plain side.")


def check_roof(lid):
    """FIT1027 gauges at the installed height above the standard tray floor."""
    # The shroud reaches Z32.05 around the intake. Check the narrow perimeter
    # and the local step under the grille separately, including blind markings.
    assert abs(lid.BoundingBox().zmax - 34.4) < 1e-5
    crown = s.box(0, 0, 87, 69, 31.95, 0.10)
    lip = s.cyl(-10.8, 0, 22, 31.95, 0.10).cut(s.cyl(-10.8, 0, 20.51, 31.9, 0.25))
    fan = s.cyl(-10.8, 0, 20.5, 31.35, 0.10)
    assert lid.distance(crown) > 0.54
    assert lid.distance(lip) > 0.94
    assert lid.distance(fan) > 1.54
    for x, y in s.PCB:
        # A 6 mm diameter, 3.5 mm high head in each cooler recess.
        assert lid.distance(s.cyl(x, y, 3.0, 25.65, 3.5)) > 0.9
    print("Reduced roof clears the cooler, fan, intake rim and four sample screw heads.")


def check_grille(lid):
    """Check the exported grille against the FIT1027 face and intake lip."""
    # A slice below the blind hub markings must be solid across the motor.
    z = s.TOP - 0.90
    hub = s.cyl(s.FX, 0, 26.974 / 2, z, 0.2)
    assert hub.cut(lid).Volume() < 1e-5
    # Project the entire grille thickness onto the annulus. The twelve
    # apertures should remain open all the way through the lid.
    annulus = s.cyl(s.FX, 0, 41.027 / 2, s.TOP - 1.4, 1.4).cut(
        s.cyl(s.FX, 0, 26.974 / 2, s.TOP - 2.0, 3.0)
    )
    openings = annulus.cut(lid)
    assert len(openings.Solids()) == 12
    fraction = openings.Volume() / annulus.Volume()
    assert fraction > 0.81
    print(f"FIT1027 motor face covered. Open intake annulus {fraction:.1%}.")


def main():
    lid = load("02_Sweep")
    check_grille(lid)
    check_roof(lid)
    check_free_leaves(lid)
    insert = load("03_Grid")
    check_grid(insert)
    for name, rise in (("01_Tray", 0), ("Tray_M2", 15)):
        print(name)
        tray = load(name).translate((0, 0, -rise))
        check_joint(tray, lid)
        check_guides(tray, lid)
        check_controls(tray)
        check_dc_exit(tray, bool(rise))
        if rise == 0:
            check_vent(tray)
        check_ports(tray, lid)
        check_end_fit(tray, lid)
        check_entry(tray, bool(rise))
        original = tray.translate((0, 0, rise))
        check_drop(original, insert)
        check_insert(original, insert)
        check_screws(original, insert)


if __name__ == "__main__":
    main()
