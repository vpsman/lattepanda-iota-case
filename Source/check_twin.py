"""Fit checks for the optional two-post saddle, in assembly coordinates (mm)."""

from itertools import product

import check_fit as fit
import sweep as s


def overlap(a, b):
    return a.intersect(b).Volume()


def main():
    tray = fit.load("01_Tray", s.ROOT / "CAD")
    insert = fit.load("03_Grid", s.ROOT / "CAD")
    free = fit.load("05_Twin")
    assert free.isValid() and len(free.Solids()) == 1
    assert abs(free.BoundingBox().zmin - insert.BoundingBox().zmax) < 1e-5
    # Check lowering the unpopulated part, then pushing the key into its slot.
    for z in (22, 18, 14, 10, 6, 3, 0):
        assert overlap(free.translate((-2, 0, z)), tray) < 1e-6, z
    for x in (-2, -1, -0.5, 0):
        part = free.translate((x, 0, 0))
        assert overlap(part, tray) < 1e-6 and overlap(part, insert) < 1e-6
    for move in ((0, 0, 0.25), (0, 0.25, 0), (0, -0.25, 0), (0.3, 0, 0)):
        assert overlap(free.translate(move), tray) > 0.01, move
    print("Drop, key engagement, floor seating and wall stops passed.", flush=True)

    centre = free.intersect(s.box(s.POST_X, 0, 12, 30, 0, 15)).BoundingBox()
    assert abs(centre.xlen - 4.5) < 1e-5 and abs(centre.zlen - 1.6) < 1e-5
    seated = free
    posts = [s.post_hex(y, s.POST_AF, s.FLOOR, s.STAND) for y in s.POST_Y]
    for y, post in zip(s.POST_Y, posts, strict=True):
        ring = free.intersect(s.box(s.POST_X, y, 10, 9, 0, 15))
        assert abs(ring.BoundingBox().zlen - 3.0) < 1e-5
        assert abs(post.distance(free) - 0.07) < 1e-5
        # All six faces must stop rotation. A loose post with a 5 mm
        # corner-to-corner dimension must also hit a flat before it can spin.
        axis = (s.POST_X, y, 0), (s.POST_X, y, 1)
        small = s.post_hex(y, 5 * 3**0.5 / 2, s.FLOOR, s.STAND)
        for sign in (-1, 1):
            assert overlap(free, post.rotate(*axis, sign * 4)) > 0.001
            assert overlap(free, small.rotate(*axis, sign * 30)) > 0.001
        # Check the full outer end of each collar, including both bevels.
        sign = 1 if y > 0 else -1
        cap = s.box(s.POST_X, y + sign * 3.92, 1.2, 0.8, s.FLOOR, 3)
        assert abs(overlap(cap, free) - cap.Volume()) < 1e-6
        screw = s.cyl(s.POST_X, y, 1.5, 0, 8)
        assert screw.distance(free) > 0.94
    print("Closed collars, nominal post fit, rotation stops and screw paths passed.", flush=True)

    # Rigid-body probes for the original rocking motion and sideways swing.
    for y, sign in product(s.POST_Y, (-1, 1)):
        pivot = (s.POST_X, y, 0)
        swing = seated.rotate(pivot, (s.POST_X, y, 1), sign)
        assert sum(overlap(swing, post) for post in posts) > 0.1
    tilt = seated.rotate((0, 19.23, s.FLOOR), (1, 19.23, s.FLOOR), 4)
    assert overlap(tilt, insert) > 0.1
    print("Previous tilt and one-degree swivel probes blocked.", flush=True)

    # Window gauge, flat sleeved lead and tie path from R4.3. Envelope the
    # full RJ45 body through to the PCB, including the part behind the wall.
    plug = s.box(42, s.DC_Y, 20, 10.2, 16.14, 5)
    assert seated.distance(plug) > 1.5 and tray.distance(plug) > 0.24
    assert seated.distance(fit.tie_envelope()) > 0.29
    assert overlap(seated, fit.flat_lead(5.64)) < 1e-6
    rj45 = s.box(36, -18.52, 17, 16.5, 7.20, 13.2)
    assert seated.distance(rj45) > 0.80
    # For the tilt check, an entire bounding box rotated about the jack
    # overestimates the real port at the front edge.
    for angle in range(17):
        moved = rj45.rotate((46, 0, 18.35), (46, 1, 18.35), angle).translate(
            (0, 0, -0.125)
        )
        assert seated.distance(moved) > 0.80
    print("Ethernet, four-pin plug, 2.5 mm tie and flat lead clear.")


if __name__ == "__main__":
    main()
