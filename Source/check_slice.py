"""Check the hook slots in plain Bambu Studio G-code at the supplied 0.2 mm settings."""

import argparse
import re
from collections import defaultdict
from pathlib import Path

from shapely.geometry import LineString, MultiLineString, Point


def extrusions(path):
    """Read absolute XY, relative E and linear extrusions from the stock project."""
    x = y = z = 0.0
    layers = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("; Z_HEIGHT:"):
                z = float(line.split(":")[1])
                if z > 9.6:
                    break
            if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
                continue
            fields = re.findall(r"([XYE])([-+.0-9]+)", line.partition(";")[0])
            move = {key: float(value) for key, value in fields}
            end = (move.get("X", x), move.get("Y", y))
            if z >= 1.4 and move.get("E", 0) > 0:
                if line.startswith(("G2 ", "G3 ")):
                    raise ValueError("Slice with arc fitting disabled")
                if end != (x, y):
                    layers[z].append(((x, y), end))
            x, y = end
    # Check the three relief layers and all 39 stem layers through the seam.
    assert sorted(layers) == [n / 5 for n in range(7, 49)], (
        "Expected 1.4–9.6 mm in 0.2 mm steps"
    )
    return layers


def check_slots(path, centre_y):
    layers = extrusions(path)
    # The stock layout places the tray and saddle entirely below Y=90.
    # Verify the lid outline at print Z=2 before probing specific slots.
    lid = [seg for seg in layers[2.0] if centre_y == 90 or min(a[1] for a in seg) > 90]
    # Centre lines sit half a 0.45 mm extrusion inside the 91.2 × 79 mm rim.
    expected = (44.625, centre_y - 39.275, 135.375, centre_y + 39.275)
    if not lid or any(
        abs(a - b) > 0.05 for a, b in zip(MultiLineString(lid).bounds, expected, strict=True)
    ):
        raise ValueError(
            "Unexpected placement. Restore the stock plate layout and use "
            "--lid-only for the centred spare."
        )
    for z, segments in layers.items():
        lines = MultiLineString(segments)
        for cx in (61, 106):
            for side in (-1, 1):

                def point(dx, radius, cx=cx, side=side):
                    return cx + dx, centre_y + side * radius

                # The root flares towards the wall on the first three
                # layers. Follow its rear slot out to the flanks.
                start, end = (35.3, 37.76) if z < 2 else (34, 37.67)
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
