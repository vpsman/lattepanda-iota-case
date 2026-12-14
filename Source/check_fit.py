"""Check generated STEP geometry. These gauges do not predict clip forces."""

from itertools import product

import cadquery as cq
import sweep as s

# Sample overmoulds, in mm. These are clearance targets, not connector specs.
# Name, end, centre Y and Z, width, height, corner radius.
PLUGS = (
    ("lower USB-A", -1, -20.37, 8.04, 16.5, 7.5, 1.3),
    ("upper USB-A", -1, -20.37, 15.91, 16.5, 7.5, 1.3),
    ("single USB-A", -1, -0.58, 17.46, 15.5, 9.5, 1.5),
    ("HDMI", -1, 20.0, 17.0, 20.5, 10.0, 1.5),
    ("Ethernet", 1, -18.52, 13.8, 18.0, 16.0, 1.6),
    ("audio", 1, -4.50, 18.12, 9.0, 9.0, 4.49),
    ("card access", 1, 8.35, 19.1, 13.0, 5.0, 1.0),
    ("USB-C", 1, 22.23, 18.65, 13.5, 8.0, 1.5),
)


def load(name, folder=s.ROOT / "build" / "CAD"):
    return cq.importers.importStep(str(folder / (name + ".step"))).val()


def check_joint(tray, lid):
    # Only the six uncompressed hooks should intersect a fully seated tray.
    clashes = tray.intersect(lid).Solids()
    assert len(clashes) == 6, [solid.Center() for solid in clashes]
    for x, side in product(s.CLIPS, (-1, 1)):
        assert any(abs(a.Center().x - x) < 0.01 and a.Center().y * side > 37.7 for a in clashes)
        rail = tray.intersect(s.box(x, side * 38, 12, 10, 20.5, 5.5))
        for lift in (0, 0.2, 0.6, 1.8):
            d = min(0.40 + lift / 0.8, 1.15)
            # Both sides of contact must agree within 0.02 mm.
            for delta in (0, -0.02):
                tab = s.lid_tab(x, side, d + delta).translate((0, 0, lift))
                contact = rail.intersect(tab).Volume() > 1e-5
                assert contact == (delta < 0), (x, side, lift, delta)
    print("All six hooks clear the ramps at the expected displacement.")


def check_insert(tray, insert):
    # The only overlap before the insert springs flex should be at the teeth.
    clashes = tray.intersect(insert).Solids()
    assert len(clashes) == 2
    for side in (-1, 1):
        assert any(abs(a.Center().x - 6.75) < 0.01 and a.Center().y * side > 27 for a in clashes)
        region = s.box(7, side * 27.5, 8.4, 3.4, -0.5, 5)
        tooth = insert.intersect(region)
        lip = tray.intersect(region)
        for lift, travel in ((0, 0.34), (0.4, 0.74), (0.8, 1.0)):
            for delta in (0, -0.02):
                gauge = tooth.translate((0, -side * (travel + delta), lift))
                contact = lip.intersect(gauge).Volume() > 1e-5
                assert contact == (delta < 0), (side, lift, delta)
    print("Both insert teeth engage. The fixed plate and ears clear the tray.")


def check_ports(tray, lid):
    for name, sign, y, z, w, h, r in PLUGS:
        plug = (
            cq.Workplane("YZ", origin=(sign * 44, y, z))
            .rect(w, h)
            .extrude(sign * 7)
            .edges("|X")
            .fillet(r)
            .val()
        )
        gap = min(tray.distance(plug), lid.distance(plug))
        print(f"{name} clearance {gap:.2f} mm")
        assert gap > 0.24, name
        if name in ("upper USB-A", "single USB-A", "HDMI", "Ethernet", "USB-C"):
            # A second gauge flares out over the 3 mm behind the socket.
            sections = []
            for x, width, height in [(44, w - 0.8, h - 0.8), (47, w, h + 1)]:
                wire = cq.Workplane("YZ", origin=(sign * x, y, z)).rect(width, height).val()
                sections.append(wire.fillet2D(r, wire.Vertices()))
            shoulder = cq.Solid.makeLoft(sections, ruled=True)
            assert min(tray.distance(shoulder), lid.distance(shoulder)) > 0.24, name


def main():
    lid = load("02_Sweep")
    insert = load("03_Grid")
    for name, rise in (("01_Tray", 0), ("Tray_M2", 15)):
        print(name)
        tray = load(name).translate((0, 0, -rise))
        check_joint(tray, lid)
        check_ports(tray, lid)
        check_insert(tray.translate((0, 0, rise)), insert)


if __name__ == "__main__":
    main()
