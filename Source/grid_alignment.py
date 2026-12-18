"""Necessary clearance at the rigid shoulders of both Full lower snaps.

The upper row follows the hook-first pivot. Allow any vertical translation
at each tilt. An empty interval rules out that rigid pose even with free
translation. A nonempty interval alone cannot prove the whole assembly fits.
"""
from pathlib import Path
from itertools import product
import csv

import numpy as np
import trimesh as tm

ROOT = Path(__file__).resolve().parents[1]
PIVOT = 41.2
HALF = 12.4
DEPTH = 6.8


def check_sections():
    # Confirm that the two sampled side lines are outside the spring slots
    # and continuous at the specified radius on the original mesh.
    mesh = tm.load(ROOT / "Source/snaps/symmetric.stl")
    for x, sign in product((-7, 7), (-1, 1)):
        segments = tm.intersections.mesh_plane(mesh, [1, 0, 0], [x, 0, 0])
        on_flat = np.isclose(segments[:, :, 1], sign*HALF, atol=1e-5).all(axis=1)
        intervals = np.sort(segments[on_flat, :, 2], axis=1)
        end = 0.
        for lo, hi in sorted(intervals.tolist()):
            assert lo < end+1e-5
            end = max(end, hi)
        assert abs(end-DEPTH) < 1e-5


def limits(tilt, yaw=0., extra=0.):
    """Common allowed upward slide, in mm, for two four-sided snaps.

    Rotate about the hook pivot, then yaw in the wall plane. At each
    depth, only the most extreme shoulders (14 + 7 mm either side of
    centre) can govern the vertical limits. Check at each change of slope.
    """
    s, c = np.sin(np.radians(tilt)), np.cos(np.radians(tilt))
    cy = np.cos(np.radians(yaw))
    skew = 21*abs(np.sin(np.radians(yaw)))
    bounds = []
    for side in (-1, 1):
        dx = -28 + side*HALF - PIVOT
        start = dx*s
        depth = np.clip(np.array([0, .4, 1.4, 2.4, 4.4, 5.4, 6.4, DEPTH]),
                        start[..., None], (start+DEPTH*c)[..., None])
        local = (depth-start[..., None])/c[..., None]
        x = PIVOT+28 + cy*(dx*c[..., None]-local*s[..., None])
        half = np.interp(np.minimum(depth, DEPTH-depth), [0, .4, 1.4, 2.4],
                         [12.9, 12.5, 12.5, 13.2])
        margin = np.where((depth >= 0) & (depth <= DEPTH), half-extra-skew-side*x, np.inf)
        bounds.append(side*margin.min(axis=-1))
    return bounds


def main():
    check_sections()
    tilt = np.linspace(0, 6, 601)
    out = ROOT / "build/flex/alignment.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["yaw_deg", "extra_per_face_mm", "tightest_deg", "min_up_mm",
                         "max_up_mm", "width_mm", "blocked_samples"])
        for yaw, extra in product((0., .05, .1, .15, .2), (0., .02, .04, .06)):
            low, high = limits(tilt, yaw, extra)
            i = np.argmin(high-low)
            writer.writerow([yaw, extra, tilt[i], low[i], high[i], high[i]-low[i],
                             (high < low).sum()])
    lo, hi = limits(np.array([0, .75, 4]))
    assert np.allclose([lo[0], hi[0]], [-.1, .1])
    assert lo[1] < .0375 < hi[1] < .12
    assert .16 < lo[2] < .2 < hi[2]


if __name__ == "__main__":
    main()
