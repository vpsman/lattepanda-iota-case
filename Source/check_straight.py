"""Straight-entry Full insert checks against the existing tray and stock snaps."""
import argparse
from pathlib import Path

from shapely.geometry import LineString, MultiLineString, Point

import sweep as s
from check_fit import check_drop, check_insert, check_screws, grid_gauges, load
from check_slice import extrusions


def check_assembly(insert):
    assert insert.isValid() and len(insert.Solids()) == 1
    # Compare the case side with the revised hook-first insert. Both
    # variants have longer side teeth than the original flush insert.
    inside = insert.intersect(s.box(0, 0, 100, 80, 0, 3))
    hook_first = load("03_Grid", s.ROOT / "CAD").intersect(s.box(0, 0, 100, 80, 0, 3))
    assert inside.cut(hook_first).Volume() + hook_first.cut(inside).Volume() < 1e-5
    for name in ("01_Tray", "Tray_M2"):
        tray = load(name, s.ROOT / "CAD")
        check_drop(tray, insert)
        check_insert(tray, insert)
        check_screws(tray, insert)
    print("Both trays fit. Plate, ears, screw seats and side clips match the revised hook-first insert.")


def check_alignment(grid, cores):
    """Fixed rotations about the centre of the pad plane, without recentring."""
    def probe(axis, degrees, lift, expect_lower_contact):
        for (x, y), core in zip(s.SNAPS, cores, strict=True):
            part = core.rotate((0, 0, 0), axis, degrees).translate((0, 0, lift))
            assert part.BoundingBox().zmin >= -6.80001
            volume = grid.intersect(part).Volume()
            where = axis, degrees, lift, x, y, volume
            if not expect_lower_contact:
                assert volume < 1e-6, where
            elif x < 0:
                assert volume > 1e-5, where

    # A skew can clear initial entry and still bind at the lower corners.
    normal = (0, 0, 1)
    for sign in (-1, 1):
        probe(normal, sign * .15, 6.4, False)
        probe(normal, sign * .15, .4, False)
        probe(normal, sign * .15, 0, True)
        probe(normal, sign * .30, 6.4, True)
        # Tilt both ways since the upper and lower profiles differ.
        for axis in ((1, 0, 0), (0, 1, 0)):
            probe(axis, sign * .5, 5, False)
            probe(axis, sign, 5, True)
    print("Fixed skew and tilt reproduce contact at both lower snaps.")


def check_motion(insert):
    cell, grid = grid_gauges()
    seated = insert.translate((0, 0, s.STRAIGHT_GAP))
    assert abs(seated.BoundingBox().zmin + 6.8) < 1e-4
    assert seated.intersect(grid).Volume() < 1e-6
    for x in s.GRID_ROWS:
        pad = s.box(x, 0, 8, 2, 0, s.STRAIGHT_GAP)
        assert pad.cut(seated).Volume() < 1e-6
    stock = s.snap_profile("symmetric")
    # Keep every rigid shoulder and omit only the elastic bump projections.
    cores = []
    for x, y in s.SNAPS:
        part = seated.intersect(s.box(x, y, 28, 28, -7, 7)).translate((-x, -y, 0))
        assert abs(part.BoundingBox().zmin+6.8) < 1e-4
        if x < 0:
            assert stock.cut(part).Volume()+part.cut(stock).Volume() < 1e-5
        else:
            strip = s.box(12.5, 0, 2.8, 14.6, -7, 7)
            assert stock.cut(part).intersect(strip).Volume() < 1e-5
            assert part.cut(stock).intersect(strip).Volume() < 1e-5
            # Verify the heel limits downward motion while the upper catch
            # still opposes withdrawal at the end of the available play.
            assert cell.intersect(part.translate((-.14, 0, 0))).Volume() > 1e-4
            edge = cell.intersect(part.translate((-.12, 0, .8)))
            assert edge.Volume() > .001 and edge.Center().x > 12.5
        stops = cell.intersect(part.translate((0, 0, .8))).Solids()
        assert any(p.Center().x > 12.5 for p in stops)
        if x < 0:
            for side in (-1, 1):
                assert any(p.Center().x*side > 12.5 for p in stops)
                assert any(p.Center().y*side > 12.5 for p in stops)
        core = part.intersect(s.box(0, 0, 24.8, 24.8, -7, 7))
        cores.append(core.translate((x, y, 0)))
    print("Both lower profiles match stock. The upper spring strips match and all four catches oppose withdrawal.")
    for lift in (6.6, 6.4, 6, 5.4, 5, 4.4, 4, 3, 2.4, 2, 1.4, 1, .6, .4, .2, 0):
        for core in cores:
            assert grid.intersect(core.translate((0, 0, lift))).Volume() < 1e-6, lift
    print("All rigid shoulders clear at 16 straight-in depths. Full-depth tips stop at the backing plane.")
    check_alignment(grid, cores)


def check_paths(path):
    hint = (
        "Use straight-entry standalone plate 1 or complete project plate 2, "
        "centred at (90, 90) in the saved orientation."
    )
    try:
        layers = extrusions(path, 1, 56)
    except AssertionError as error:
        raise ValueError(f"{error}. {hint}") from error
    # At 4 mm the 82.4 x 54 mm pad outline is inset by half a 0.42 mm
    # line. A half-turn preserves it but swaps the Full and upper snaps.
    bounds = MultiLineString(layers[4.0]).bounds
    expected = (49.01, 63.21, 130.99, 116.79)
    crests = MultiLineString(layers[7.0])
    if (any(abs(a - b) > .02 for a, b in zip(bounds, expected, strict=True))
            or crests.distance(Point(62, 76 + 12.585)) > .03):
        raise ValueError(f"Unexpected pad outline or missing lower snap crest. {hint}")
    for z, segments in layers.items():
        lines = MultiLineString(segments)
        if z <= 2.4:
            for side in (-1, 1):
                gap = LineString([(90+x, 90+side*y) for x, y in
                                  [(-10.8, 24.35), (11, 24.35), (11, 27.2)]])
                assert lines.distance(gap) > .9, ("side clip", z, side)
        if z < 5.2:
            continue
        for x, y in s.SNAPS:
            faces = [(1, 0)] if x > 0 else [(1, 0), (-1, 0), (0, 1), (0, -1)]
            for dx, dy in faces:
                def point(k, radius=11.4):
                    return 90+x+radius*dx+k*dy, 90-y+radius*dy+k*dx

                where = (z, x, y, dx, dy)
                slot = LineString([point(-5.4), point(5.4)])
                assert lines.distance(slot) > .48, ("blocked spring", where)
                if z >= 5.8:
                    assert lines.distance(Point(point(4, 11.91))) < .10, ("leaf", where)
                if 6.8 <= z <= 7.2:
                    assert lines.distance(Point(point(0, 12.585))) < .03, ("crest", where)
    print("56 layers checked. Two side clearances and all ten spring slots open.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gcode", type=Path,
        help="Straight-entry insert G-code from standalone plate 1 or complete project plate 2",
    )
    args = parser.parse_args()
    if args.gcode:
        check_paths(args.gcode)
    insert = load("03_Grid_Straight")
    check_assembly(insert)
    check_motion(insert)


if __name__ == "__main__":
    main()
