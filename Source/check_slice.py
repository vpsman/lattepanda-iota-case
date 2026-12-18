"""Check the hook slots in plain Bambu Studio G-code at the supplied 0.2 mm settings."""

import argparse
import re
from collections import defaultdict
from itertools import product
from pathlib import Path

from shapely.geometry import LineString, MultiLineString, Point

HOOK_X = (61, 106)


def extrusions(path, first=7, last=48):
    """Read absolute XY, relative E and linear extrusions from the stock project."""
    x = y = z = 0.0
    layers = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("; Z_HEIGHT:"):
                z = float(line.split(":")[1])
                if z > last / 5:
                    break
            if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
                continue
            fields = re.findall(r"([XYE])([-+.0-9]+)", line.partition(";")[0])
            move = {key: float(value) for key, value in fields}
            end = (move.get("X", x), move.get("Y", y))
            if z >= first / 5 and move.get("E", 0) > 0:
                if line.startswith(("G2 ", "G3 ")):
                    raise ValueError("Slice with arc fitting disabled")
                if end != (x, y):
                    layers[z].append(((x, y), end))
            x, y = end
    # Default range covers three lid relief layers and 39 stem layers.
    assert sorted(layers) == [n / 5 for n in range(first, last + 1)], (
        f"Expected {first/5}–{last/5} mm in 0.2 mm steps"
    )
    return layers


def check_placement(layers, centre_y):
    # The stock layout places the tray and saddle entirely below Y=90.
    # Verify the lid outline at print Z=2 before probing specific slots.
    lid = [seg for seg in layers[2.0] if centre_y == 90 or min(a[1] for a in seg) > 90]
    # Centre lines sit half a 0.45 mm extrusion inside the 91.2 × 79 mm rim.
    expected = (44.625, centre_y - 39.275, 135.375, centre_y + 39.275)
    rim = MultiLineString(lid)
    # A half-turn leaves the outline unchanged. The hook pattern is asymmetric.
    misplaced = not lid or any(
        abs(a - b) > 0.02 for a, b in zip(rim.bounds, expected, strict=True)
    )
    if misplaced or any(
        rim.distance(Point(cx + dx, centre_y + side * 36.8)) >= 0.20
        for cx, dx, side in product(HOOK_X, (-5.36, 5.36), (-1, 1))
    ):
        raise ValueError(
            "Unexpected placement or missing hook edge. Restore the stock position "
            "and orientation. Use --lid-only for the centred spare."
        )


def check_slots(path, centre_y):
    layers = extrusions(path)
    check_placement(layers, centre_y)
    for z, segments in layers.items():
        lines = MultiLineString(segments)
        # Follow the rear gap as the wall steps inward at Z=1.8
        # and the root taper ends at Z=2.0 in the stock slices.
        start = 35.3 if z < 2 else 34
        end = {1.4: 38.10, 1.6: 38.10, 1.8: 37.70}.get(z, 37.67)
        for cx in HOOK_X:
            for side in (-1, 1):

                def point(dx, radius, cx=cx, side=side):
                    return cx + dx, centre_y + side * radius

                for sign in (-1, 1):
                    where = (z, cx, side, sign)
                    edge = sign * 5.8
                    slot = LineString([point(edge, start), point(edge, end)])
                    assert lines.distance(slot) > 0.33, ("blocked flank", where)
                    bead = Point(point(sign * 5.36, 36.8))
                    assert lines.distance(bead) < 0.20, ("missing hook edge", where)
                back = LineString([point(-5.8, end), point(5.8, end)])
                assert lines.distance(back) > 0.33, ("blocked back", z, cx, side)
    print("Four hooks clear on all 42 sampled layers.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gcode", type=Path)
    parser.add_argument(
        "--lid-only", action="store_true", help="Check the centred spare lid"
    )
    args = parser.parse_args()
    check_slots(args.gcode, 90 if args.lid_only else 133)
