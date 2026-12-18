"""Test lower tray rim and insert contact on the same flexible grid."""
import os
from dataclasses import dataclass
from io import BytesIO
from itertools import product
from pathlib import Path
import argparse
import csv
import subprocess

if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
import shapely as sh
import trimesh as tm

from grid_flex import Case, grillage, solve

ROOT = Path(__file__).resolve().parents[1]


def plane(mesh, z):
    """Planar bearing faces, excluding holes, chamfers and raised snaps."""
    tri = mesh.triangles
    on_face = np.max(abs(tri[:, :, 2]-z), axis=1) < 1e-4
    return sh.union_all(sh.polygons(tri[on_face, :, :2]))


def rib_land():
    # Nominal front of the repeating 28 mm octagonal cell. The lower
    # bearing face and USB rim lie entirely within this group of cells.
    a = 12.9
    b = 15.629*np.sqrt(2)-a
    octagon = np.array([[a,b],[b,a],[-b,a],[-a,b],[-a,-b],[-b,-a],[b,-a],[a,-b]])
    cells = product((-56,-28,0), (-42,-14,14,42))
    return sh.box(-46,-40,-7,40) - sh.union_all(
        [sh.Polygon(octagon + [x,y]) for x,y in cells]
    )


def sample(face, land, spacing):
    # Include polygon corners as well as regular samples on every boundary.
    overlap = sh.intersection(face, land)
    return np.unique(sh.get_coordinates(sh.segmentize(overlap, spacing)), axis=0)


def weights(points, ids, offset):
    """Project each contact onto the nearest rib and interpolate its movement."""
    index = {(x-offset,y): i for i,(x,y) in enumerate(ids)}
    matrix = np.zeros((len(points),len(ids)))
    for i,(x,y) in enumerate(points):
        xx = round((x-14)/28)*28+14
        yy = round(y/28)*28
        if abs(x-xx) < abs(y-yy):
            d = (y-yy)/14
            other = xx, yy+14*np.sign(d)
        else:
            d = (x-xx)/14
            other = xx+14*np.sign(d), yy
        matrix[i,index[xx,yy]] = 1-abs(d)
        matrix[i,index[other]] += abs(d)
    assert np.allclose(matrix.sum(axis=1), 1)
    return matrix


@dataclass
class Footprint:
    pad: np.ndarray
    rim: np.ndarray
    weights: np.ndarray
    clearance: float
    stiffness: float
    usb_high_spot: float = 0.

    @property
    def xy(self):
        return np.vstack((self.pad, self.rim))

    @property
    def rim_gaps(self):
        # Optional obstruction confined to the USB end beyond the insert.
        return self.clearance - self.usb_high_spot * (self.rim[:,0] < -41.85)


def faces(spacing, original):
    land = rib_land()
    tray = tm.load(ROOT / "Print/01_Tray.stl")
    full = tm.load(ROOT / "Print/03_Grid.stl")
    if original is None:
        data = subprocess.check_output(["git","show","0153f80:Print/03_Grid.stl"], cwd=ROOT)
        stock = tm.load(BytesIO(data), file_type="stl")
    else:
        stock = tm.load(original)
    assert np.isclose(full.bounds[1,2], 10.4) and np.isclose(stock.bounds[1,2], 9.2)
    return sample(plane(tray,0), land, spacing), {
        "full": sample(plane(full,3.6), land, spacing),
        "stock_flush": sample(plane(stock,2.4), land, spacing),
    }


def run(model, case, footprint, step, stop=.5):
    history = solve(model, case, stop, step, 40, footprint=footprint)
    loaded = max(history, key=lambda a: a["target"])
    released = history[-1]
    assert released["force"] < 1e-5
    nearest = min(history, key=lambda a: a["rim"])
    # Sub-micron numerical penalty overlap is not meaningful. Use a
    # common 0.01 mm contact band and resolve ties as the same step.
    def first(key):
        return next((i for i,a in enumerate(history) if a[key] <= .01), len(history))
    i, j = first("rim"), first("pad")
    order = ("neither" if i == j == len(history) else "same step" if i == j else
             "rim" if i < j else "pad")
    return dict(layout=case.layout, offset=case.offset, gap_mm=case.gap,
                stiffness=footprint.stiffness, clearance_mm=footprint.clearance,
                usb_high_spot_mm=footprint.usb_high_spot,
                first=order, rim_min_mm=nearest["rim"], x_mm=nearest["location"][0],
                y_mm=nearest["location"][1], pad_min_mm=min(a["pad"] for a in history),
                pad_at_rim_contact_mm=history[i]["pad"] if i < len(history) else None,
                passed_at_rim_contact=history[i]["passed"] if i < len(history) else None,
                flex_max_mm=max(a["flex"] for a in history),
                passed_at_stop=loaded["passed"], passed_released=released["passed"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, help="stock 9.2 mm insert STL outside Git")
    parser.add_argument("--step", type=float, default=.025)
    parser.add_argument("--spacing", type=float, default=2)
    parser.add_argument("--divisions", type=int, default=16)
    parser.add_argument("--obstruction", action="store_true", help="test a proud USB rim")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out is None:
        filename = "rim-obstruction.csv" if args.obstruction else "rim.csv"
        args.out = ROOT / "build/flex" / filename
    args.out.parent.mkdir(parents=True, exist_ok=True)
    model = grillage(args.divisions)
    rim, pads = faces(args.spacing, args.original)
    with args.out.open("w", newline="") as stream:
        writer = None
        for layout, offset in product(pads, (14,-14)):
            if args.obstruction and (layout != "full" or offset != -14):
                continue
            pad = pads[layout]
            matrix = weights(np.vstack((pad,rim)), model[1], offset)
            trials = product((40.,np.inf), (99,2,1.5,1,.5,0), (0.,))
            if args.obstruction:
                trials = product((40.,), (0,1), (0.,1.2,1.5,1.8,2.1,2.4))
            for stiffness, gap, proud in trials:
                f = Footprint(pad,rim,matrix,1.2 if layout=="full" else 0.,stiffness,proud)
                row = run(model,Case(layout,offset,gap=gap),f,args.step)
                if writer is None:
                    writer = csv.DictWriter(stream, fieldnames=row)
                    writer.writeheader()
                writer.writerow(row)
                stream.flush()
                print(layout, offset, stiffness, gap, row["first"],
                      round(row["rim_min_mm"],3), row["passed_released"])


if __name__ == "__main__":
    main()
