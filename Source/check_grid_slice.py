"""Probe the saved A1 mini plate 2 layout in plain Bambu Studio G-code."""
import argparse
from pathlib import Path

from shapely.geometry import LineString, MultiLineString, Point

from check_slice import extrusions


def check_paths(path):
    layers = extrusions(path, 1, 61)
    for z, segments in layers.items():
        lines = MultiLineString(segments)
        if z <= 2.4:
            for side in (-1, 1):
                gap = LineString([(90+x, 90+side*y) for x, y in
                                  [(-10.8, 24.35), (11, 24.35), (11, 27.2)]])
                assert lines.distance(gap) > .9, ("side clip", z, side)
        # Pad roots at 2.4 + 3.0 mm. Confirm both full-width pads at the
        # saved bed position before checking the two different snap profiles.
        if 4.2 <= z <= 5.4:
            for x in (62, 118):
                for sign in (-1, 1):
                    assert lines.distance(Point(x + sign*12.99, 90)) < .03, ("pad", z, x)
                    assert lines.distance(Point(x, 90 + sign*26.79)) < .03, ("pad", z, x)
        if z < 6.2:
            continue
        depth = z - 5.4
        for y in (76, 104):
            for x in (62, 118):
                upper = x == 118
                # The +X face is solid on each directional snap. Follow the
                # slanted opposite spring as it retreats 0.8 mm towards the tip.
                if upper and 8.2 <= z <= 9.6:
                    assert lines.distance(Point(x+13.195-.21, y)) < .03, ("hook", z, y)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if upper and dx == 1:
                        continue
                    r = 11.4
                    if upper and dx == -1:
                        r -= max(0, depth-.1-3.4)*.8/3.4

                    def point(k, radius=r, x=x, dx=dx, dy=dy, y=y):
                        return x+radius*dx+k*dy, y+radius*dy+k*dx

                    where = z, x, y, dx, dy
                    gap = LineString([point(-5.4), point(5.4)])
                    assert lines.distance(gap) > .48, ("blocked spring", where)
                    if z >= 6.8:
                        assert lines.distance(Point(point(4, r+.51))) < .10, ("leaf", where)
                    if 7.8 <= z <= 8.2:
                        assert lines.distance(Point(point(0, 12.585))) < .03, ("crest", where)
    print("61 layers checked. Both pads, hooks, side clips and 14 spring slots passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gcode", type=Path)
    check_paths(parser.parse_args().gcode)
