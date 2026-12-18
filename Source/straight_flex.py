"""Simulate a guided, parallel push and release on a 6 x 6 Full panel."""
import os
if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import argparse
import csv
from itertools import product
from pathlib import Path
import numpy as np

import trimesh
from grid_rim import ROOT, plane, rib_land, sample, weights
from grid_flex import CREST, LIP, Case, compliance, contacts, grillage, press_cycle


def straight(model, case, stop, step, hand, rim):
    xyz, C = compliance(model, case)
    _, _, _, top, lower = contacts(xyz, case)
    # The upper bearings are now two moving spring contacts, not pivots.
    # Both full-width pads reach the intersections on the bordering ribs.
    x, y = (xyz - [case.offset, 0]).T
    pads = np.where((abs(x) >= 14) & (abs(x) <= 42) & (abs(y) <= 28))[0]
    # The recessed ribs bridge open cells. Their ends share the grid
    # lines at x = +/-14 with the pads, which contact the grid first.
    probes = np.r_[lower, top, pads]
    clear = np.zeros(len(probes))
    lam, V = np.linalg.eigh(C)
    positive = lam > 1e-10
    modes = V[:,positive] * np.sqrt(lam[positive])
    # Parallel translation against the moving lips. No upper latch is
    # prescribed. Use an effective drive stiffness at the insert.
    scale = .1
    drive = np.r_[np.zeros(modes.shape[1]), scale]
    M = np.column_stack((modes[probes], np.full(len(probes), -scale)))
    tips = np.tile(drive, (4,1))
    history = press_cycle(case, stop, step, hand, modes, M, clear, drive, tips,
                          np.full(4, case.gap), top, lower, scale, n=10)
    # Check that the rigid USB rim stays clear throughout the path. If it
    # touches, the model would also need the resulting contact reaction.
    W = weights(rim, xyz, case.offset)
    minimum = min(2.0 + (W @ a["w"]).min() - a["hand"] for a in history)
    assert minimum > 0, (case, minimum)
    return history, minimum


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", type=float, default=.025)
    parser.add_argument("--divisions", type=int, default=16)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1]/"build/flex/straight.csv")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    model = grillage(args.divisions)
    tray = trimesh.load(ROOT / "Print/01_Tray.stl")
    rim = sample(plane(tray, 0), rib_land(), 1)
    with args.out.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["gap", "offset", "support", "drive_N_mm", "target_mm",
                         "lower_cleared", "upper_cleared", "relaxed", "peak_N", "peak_bow_mm", "usb_clearance_mm"])
        for gap, off, support, hand, stop in product(
                (99, 2, 1, 0), (14, -14), ("raised", "adjacent"), (20, 40), (.5, 1.5, 2.5)):
            if stop > .5 and (not gap or support == "adjacent"):
                continue
            if not gap and support == "adjacent":
                continue
            case = Case(offset=off, support=support, gap=gap)
            history, minimum = straight(model, case, stop, args.step, hand, rim)
            last = history[-1]
            assert last["force"] < 1e-5
            passed = last["gaps"] < CREST-LIP
            writer.writerow([gap, off, support, hand, stop, passed[:8].sum(), passed[8:].sum(),
                             last["relaxed"], max(a["force"] for a in history),
                             max(a["peak"] for a in history), minimum])
            stream.flush()


if __name__ == "__main__":
    main()
