"""Paired tray-versus-rim tests on the 6 x 6 Full grid, including off-axis loads."""
import os
if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import argparse
import csv
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from grid_flex import Case, Push, grillage, solve, SPRING, CREST, LIP
from grid_rim import ROOT, Footprint, faces, weights


@dataclass(frozen=True)
class Trial:
    name: str
    push: Push = Push()
    support: str = "raised"
    warp: float = 0.      # out-of-plane corner error at x=-42, y=+39
    obstruction: float = 0.
    stiffness: float = 40.
    stop: float = .5
    friction: float = .15
    spring: float = SPRING


def trials():
    yield Trial("centre")
    yield Trial("insert", Push(direct=True))
    yield Trial("edge", Push(-42, 0))
    yield Trial("corner", Push(-42, 32))
    yield Trial("over_snap", Push(-28, 14))
    yield Trial("warp", warp=.6)
    yield Trial("corner_high", Push(-42, 32), warp=.6)
    yield Trial("corner_low", Push(-42, -32), warp=.6)
    yield Trial("extra_support", support="one_side")
    yield Trial("supported_corner", Push(-42, 32), support="one_side")
    yield Trial("opposite_corner", Push(-42, -32), support="one_side")
    yield Trial("braced", support="adjacent")
    yield Trial("stiff_transfer", stiffness=80.)
    yield Trial("extra_stroke", stop=1.)
    yield Trial("obstruction_control", obstruction=2.1)


def variations():
    for location, push, support in (
        ("centre", Push(), "raised"), ("corner", Push(-42, 32), "raised"),
        ("edge", Push(-42, 0), "raised"), ("insert", Push(direct=True), "raised"),
        ("braced", Push(), "adjacent"), ("braced_insert", Push(direct=True), "adjacent"),
    ):
        for field, values in (("friction", (.1, .2)), ("stiffness", (20., 80.)),
                              ("spring", (.75*SPRING, 1.25*SPRING)), ("stop", (0., 1.))):
            for value in values:
                yield Trial(location, push, support, **{field: value})


@lru_cache(maxsize=1)
def setup(divisions, spacing, original):
    model = grillage(divisions)
    rim, pads = faces(spacing, original)
    matrices = {(key, off): weights(np.vstack((pad, rim)), model[1], off)
                for key, pad in pads.items() for off in (14, -14)}
    return model, rim, pads, matrices


def result(job):
    layout, off, gap, trial, step, divisions, spacing, original = job
    model, rim, pads, matrices = setup(divisions, spacing, original)
    case = Case(layout, off, trial.support, gap=gap,
                spring=trial.spring, friction=trial.friction)
    # Opposite corners warp in opposite directions, tapering to zero
    # at the upper pivot. Keep the pressure input unchanged between runs.
    warp = trial.warp*(42-rim[:, 0])/84*rim[:, 1]/39
    f = Footprint(pads[layout], rim, matrices[layout, off],
                  (1.2 if layout == "full" else 0.)-warp,
                  trial.stiffness, trial.obstruction)

    def simulate(plate):
        return solve(model, case, trial.stop, step, footprint=plate, push_at=trial.push)

    def score(history):
        assert history[-1]["force"] < 1e-5
        sides = (history[-1]["gaps"].reshape(2, 4) < CREST-LIP).sum(axis=1)
        return tuple(map(int, sides))

    records = simulate(f)
    left, right = score(records)
    nearest = min(records, key=lambda a: a["rim"])
    at_touch = next((a for a in records if a["rim"] <= .01), None)
    # Disable only the rim reaction, leaving every other load and stop
    # unchanged. Run the pair even when the rim was clear in a failed trial.
    repeat = at_touch is not None or left+right < 8
    control = simulate(replace(f, clearance=f.clearance+100)) if repeat else records
    left_free, right_free = score(control)
    return dict(layout=layout, offset=off, gap_mm=gap, test=trial.name,
                support=case.support, x_mm=trial.push.x, y_mm=trial.push.y,
                direct=trial.push.direct, warp_mm=trial.warp, obstruction_mm=trial.obstruction,
                stiffness=trial.stiffness, stop_mm=trial.stop, friction=case.friction,
                spring_N_mm=case.spring,
                left=left, right=right, paired=repeat, left_no_rim=left_free,
                right_no_rim=right_free, rim_min_mm=nearest["rim"],
                passed_at_contact=None if at_touch is None else at_touch["passed"],
                pad_min_mm=min(a["pad"] for a in records),
                max_twist_mm=max(abs(a["twist"]) for a in records),
                max_roll_deg=np.degrees(max(abs(a["roll"]) for a in records)),
                peak_force_N=max(a["force"] for a in records),
                peak_lower_mm=max(a["bottom"] for a in records))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--original", type=Path)
    parser.add_argument("--step", type=float, default=.05)
    parser.add_argument("--spacing", type=float, default=2.)
    parser.add_argument("--divisions", type=int, default=8)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--variations", action="store_true", help="Full insert sensitivity checks")
    parser.add_argument("--tests", nargs="+",
                        choices=sorted({t.name for t in (*trials(), *variations())}))
    args = parser.parse_args()
    if args.out is None:
        filename = "asymmetric-variations.csv" if args.variations else "asymmetric.csv"
        args.out = ROOT / "build/flex" / filename
    args.out.parent.mkdir(parents=True, exist_ok=True)
    layouts = ("full",) if args.variations else ("full", "stock_flush")
    scenarios = variations() if args.variations else trials()
    jobs = [(layout, off, gap, trial, args.step, args.divisions, args.spacing, args.original)
            for layout, gap, off, trial in product(layouts, (0, 1, 2, 99), (14, -14), scenarios)
            if (not args.tests or trial.name in args.tests)]
    with Pool(args.workers) as pool, args.out.open("w", newline="") as stream:
        writer = None
        for row in pool.imap_unordered(result, jobs):
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            stream.flush()
    print(f"Wrote {len(jobs)} trials to {args.out}")


if __name__ == "__main__":
    main()
