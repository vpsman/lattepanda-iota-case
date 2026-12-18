"""Reduced quasi-static model of pressing two Full snaps into a 6 by 6 panel.

Coordinates in mm, N and MPa. X points up the wall, Y across the panel.
The two hooks have already engaged. See Grid_flex.md for scope and assumptions.
"""

import os
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

if __name__ == "__main__":
    # These are many tiny, dense projected problems.
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import lil_matrix, bmat, csc_matrix
from scipy.sparse.linalg import splu

E = 1610.0
D = 6.8
P = 28
ANGLE = np.tan(np.deg2rad(35))
# Measurements of the Full symmetric snap at the maximum radius.
RADIUS = 12.795
CREST = 1.97626
TIP = 2.83374
LIP = 1.4
LAND = 0.4
# Central load stiffness of one fixed-ended beam, used only as a scale.
SPRING = 192 * E * (5.6 * 0.7**3 / 12) / 12.4**3


@dataclass(frozen=True)
class Case:
    layout: str = "full"
    offset: int = 14
    support: str = "raised"
    modulus: float = E
    spring: float = SPRING
    gap: float = 99
    error: float = 0
    setback: float = 0
    friction: float = .15


@dataclass(frozen=True)
class Push:
    """Normal drive on the tray or directly on the insert, in assembly axes."""
    x: float = -28.
    y: float = 0.
    direct: bool = False
    twist_stiffness: float = 40.  # N/mm at x=-28, y=30


def section(distance, edge):
    # Integrate the two symmetric halves of the profiled rib. At a grid
    # intersection include the material at the octagonal cell corners.
    z = (np.arange(100) + 0.5) * D / 200
    flat = np.interp(z, [0, .4, 1.4, 2.4], [12.9, 12.5, 12.5, 13.2])
    diagonal = np.sqrt(2) * (14.229 + np.maximum(1.4 - z, 0))
    width = np.maximum(14 - flat, 28 - distance - diagonal) * (1 if edge else 2)
    inertia = D * np.mean(width * (D / 2 - z)**2)
    # Saint-Venant torsion approximation using an equal-area rectangle.
    a, b = sorted([width.mean(), D])
    torsion = b * a**3 / 3 * (1 - 0.63 * a/b + 0.052 * (a/b)**5)
    return inertia, torsion


def grillage(divisions=16):
    """Euler-Bernoulli members, with displacement and two slopes per joint."""
    if divisions < 2 or divisions % 2:
        raise ValueError("Use an even number of elements per pitch")
    step = P / divisions
    nodes = [(i, j) for i, j in product(range(6*divisions + 1), repeat=2)
             if not i % divisions or not j % divisions]
    ids = {p: 3*i for i, p in enumerate(nodes)}
    K = lil_matrix((3*len(ids), 3*len(ids)))
    h = step
    bending = np.array([[12, 6*h, -12, 6*h], [6*h, 4*h*h, -6*h, 2*h*h],
                        [-12, -6*h, 12, -6*h], [6*h, 2*h*h, -6*h, 4*h*h]]) / h**3
    for p, start in ids.items():
        for axis in (0, 1):
            other = p[1-axis]
            if other % divisions or p[axis] == 6*divisions:
                continue
            end = ids[p[0]+(axis==0), p[1]+(axis==1)]
            d = abs((p[axis] + .5) % divisions - divisions/2) * step
            I, J = section(14 - d, other in (0, 6*divisions))
            b = [start, start+1+axis, end, end+1+axis]
            t = [start+2-axis, end+2-axis]
            K[np.ix_(b,b)] += E * I * bending
            K[np.ix_(t,t)] += E / 2.7 * J / h * np.array([[1,-1],[-1,1]])
    probes = {(round(i*step)-84, round(j*step)-84): k for (i,j),k in ids.items()
              if not i % (divisions//2) and not j % (divisions//2)}
    return K.tocsc(), probes


def cell_ring(x, y):
    return [(x+dx,y+dy) for dx,dy in product((-14,0,14),repeat=2) if dx or dy]


def compliance(model, case):
    K, ids = model
    centers = list(product((-70,70), repeat=2))
    if case.support not in ("raised", "corners", "adjacent", "one_side"):
        raise ValueError(case.support)
    if case.support == "adjacent":
        centers += [(case.offset-28, y) for y in (-42,42)]
    if case.support == "one_side":
        centers.append((case.offset-28, 42))
    fixed = set()
    constraints = []
    # One normal reaction per raised mount distributed over its cell.
    # This leaves rocking free, whereas clamping each ring suppresses it.
    if case.support in ("raised", "adjacent", "one_side"):
        for x,y in centers:
            row = np.zeros(K.shape[0])
            row[[ids[p] for p in cell_ring(x,y)]] = 1/8
            constraints.append(row)
        centers = []
    for x, y in centers:
        fixed.update(ids[p] for p in cell_ring(x, y))
    free = np.setdiff1d(np.arange(K.shape[0]), list(fixed))
    xyz = np.array(list(ids))
    dof = np.array(list(ids.values()))
    load = np.zeros((K.shape[0],len(dof)))
    load[dof,np.arange(len(dof))] = 1
    load = load[free]
    matrix = K[free][:,free]
    if constraints:
        R = csc_matrix(constraints)[:,free]
        matrix = bmat([[matrix,R.T],[R,None]],format="csc")
        load = np.pad(load,((0,len(constraints)),(0,0)))
    lu = splu(matrix)
    C = load.T @ lu.solve(load)
    assert np.allclose(C,C.T,atol=1e-9)
    return xyz, C * (E / case.modulus)


def contacts(xyz, case):
    """Couple a rigid case rotating at the top to local moving lip positions."""
    if case.layout not in ("full", "stock_flush", "flush"):
        raise ValueError(case.layout)
    xy = xyz - [case.offset, 0]
    x,y = xy.T
    index = {tuple(p):i for i,p in enumerate(xy)}
    top = [index[42,v] for v in (-14,14)]
    # Sleeve, grid rib and pad faces are sampled on a 14 mm lattice.
    # Midpoints on a rib bordering a snap are 1.5 mm outside the land.
    inside = (abs(x) <= 42) & (abs(y) <= 28)
    clearance = np.full(len(x),1.2 if case.layout=="full" else 0.)
    if case.layout=="full":
        # The lower pad extends to x=-41.2, |y|=27 and reaches the edges
        # of the surrounding 3 mm ribs, especially at their intersections.
        clearance[(x<=-14)&inside] = 0
        clearance[(x==14)&(abs(y)==14)] = .6
        clearance[(x==42)&inside] = 0
    inside[top] = False
    pads = np.where(inside)[0]
    springs = [index[-28+i,j+k] for j in (-14,14)
               for i,k in ((-14,0),(14,0),(0,-14),(0,14))]
    contacts = np.r_[springs,pads]
    transform = np.eye(len(x))[contacts]
    ratio = (42-x[contacts])/70
    transform[:,top] -= (1-ratio[:,None])/2
    offsets = np.r_[np.full(8,case.setback),clearance[pads]]
    return transform,ratio,offsets,top,springs


def solve(model, case, stop=.5, inc=.025, hand=40, *, footprint=None, push_at=None):
    """Press with a compression-only spring, then withdraw it to zero load."""
    xyz, C = compliance(model, case)
    A, t, offsets, top, lips = contacts(xyz,case)
    # Use modal compliance coordinates so free panel energy is ||u||^2/2.
    lam, V = np.linalg.eigh(C)
    positive = lam > 1e-10
    modes = V[:,positive] * np.sqrt(lam[positive])
    if push_at is not None:
        if footprint is None:
            raise ValueError("An off-axis press requires the tray and insert footprint")
        # A unit elastic coordinate for tray twist, in addition to the
        # pitch coordinate appended below. Neither moves the insert.
        modes = np.column_stack((modes, np.zeros(len(xyz))))
    scale = 0.1
    drive = np.zeros(modes.shape[1]+1)
    drive[-1] = scale
    if footprint is not None:
        # Replace the coarse USB-end stops with separate tray and insert
        # contacts. One extra elastic mode lets the tray rock relative to
        # the insert. It has no direct effect on the grid or snap tips.
        keep = (np.arange(len(t)) < 8) | (t < 0.7)
        # The two hook probes average to Y=0, so A preserves the Y
        # coordinate of each lip or upper contact.
        y = np.r_[A[keep] @ xyz[:, 1], footprint.xy[:, 1]]
        A, t, offsets = A[keep], t[keep], offsets[keep]
        start_pad = len(t)
        start_rim = start_pad + len(footprint.pad)
        f = footprint
        ratio = (42 - f.xy[:, 0]) / 70
        rows = f.weights.copy()
        rows[:, top] -= (1-ratio[:, None])/2
        A, t = np.vstack((A, rows)), np.r_[t, ratio]
        offsets = np.r_[offsets, np.zeros(len(f.pad)), f.rim_gaps]
        modes = np.column_stack((modes, np.zeros(len(xyz))))
        compliance_scale = 1 / np.sqrt(f.stiffness)
        drive = np.insert(drive, -1, compliance_scale)
    M = np.column_stack((A @ modes, -t*scale))
    if footprint is not None:
        M[start_rim:, -2] = -t[start_rim:]*compliance_scale
    # Both rows reach the back of a nominal Full panel. Also check the
    # wall through the openings. The pad and the panel are separate stops.
    # Use the same linearised pitch about x=42 as the moving lip model.
    upper = [32., 40.26] if case.layout == "full" else [16.4, 40.4]
    lower = [-39.89, -15.66] if case.layout == "flush" else [-40.4, -15.6]
    ratio = (42 - np.array(upper + lower)) / 70
    tips = np.column_stack(((1-ratio[:, None])*modes[top].mean(axis=0), ratio*scale))
    stops = case.gap + np.array([0., 0., case.setback, case.setback])
    if push_at is not None:
        # Both hooks remain seated. The difference between their moving
        # bearing lines sets the roll of the insert and tray together.
        roll = np.r_[(modes[top[1]] - modes[top[0]]) / 28, 0.]
        M -= y[:, None]*roll
        twist_scale = 1 / np.sqrt(push_at.twist_stiffness)
        M[start_rim:, -3] = -t[start_rim:]*y[start_rim:]*twist_scale/30
        a = (42-push_at.x)/70
        drive = np.r_[(1-a)*modes[top].mean(axis=0), a*scale] + push_at.y*roll
        if not push_at.direct:
            drive[-2] = a*compliance_scale
            drive[-3] = a*push_at.y*twist_scale/30
        # Rear wall checks at both ends of each row of tips.
        extent = np.array([20.5, 20.5, 21., 21.])
        tips = np.vstack([tips + sign*extent[:, None]*roll for sign in (-1, 1)])
        stops = np.tile(stops, 2)
    return press_cycle(case, stop, inc, hand, modes, M, offsets, drive, tips, stops,
                       top, lips, scale, footprint, push_at,
                       (start_pad, start_rim, compliance_scale) if footprint is not None else None,
                       (roll, twist_scale) if push_at is not None else None)


def press_cycle(case, stop, inc, hand, modes, M, offsets, drive, tips, stops,
                top, lips, scale, footprint=None, push_at=None, rim_data=None,
                twist_data=None, n=8):
    """Incremental spring, sliding and contact work for either mounting path."""
    if rim_data is not None:
        start_pad, start_rim, compliance_scale = rim_data
    if twist_data is not None:
        roll, twist_scale = twist_data
    crest = CREST + (.4 if case.layout=="flush" else 0)
    tip = TIP + (.4 if case.layout=="flush" else 0)
    interference = RADIUS - 12.5 + case.error - (.06 if case.layout=="flush" else 0)
    # Published dimensions refer to a flat face. g is the gap between
    # the moving lip and the corresponding seat on the insert.
    start = crest - LIP
    end = tip - LAND
    ramp = interference/ANGLE

    def sliding(g):
        # Integral of the piecewise-linear radial deflection with axial
        # travel, and its derivative, for incremental frictional work.
        a = np.clip(g-start+ramp,0,ramp)
        b = np.clip(g-start,0,end-start)
        c = np.clip(g-end,0,ramp)
        return (.5*ANGLE*(a*a-c*c)+interference*(b+c), ANGLE*(a-c))

    def energy(u,target,previous):
        g = M @ u + offsets
        on = g[:n] - start
        off = end - g[:n]
        near = np.minimum(on,off)
        smooth = np.sqrt(near**2 + .02**2)
        squeeze = np.maximum(0,interference + ANGLE*.5*(near-smooth))
        deriv = ANGLE * .5 * (1-near/smooth) * np.sign(off-on)
        contact = np.minimum(0,g[n:])
        wall = np.maximum(0,modes @ u[:-1] - case.gap)
        rear = np.maximum(0, tips @ u - stops)
        push = max(0, target-drive@u)
        work, radial = sliding(g[:n])
        delta = work - previous
        travel = np.sqrt(delta**2 + .0002**2)
        friction = case.friction*radial*delta/travel
        # Penalty contact, in N/mm. No penetration penalty on open space.
        penalty = 1500
        value = .5*(u[:-1]@u[:-1] + penalty*(contact@contact + wall@wall + rear@rear)
                    + hand*push**2 + case.spring*(squeeze@squeeze))
        value += case.spring*case.friction*travel.sum()
        gradient = M.T @ np.r_[case.spring*(squeeze*deriv+friction),penalty*contact]
        gradient += penalty * (tips.T @ rear)
        gradient[:-1] += u[:-1] + penalty*modes.T @ wall
        gradient -= hand*push*drive
        return value,gradient

    u = np.zeros(M.shape[1])
    u[-1] = -4.5 / scale
    records = []
    targets = np.linspace(-4.5,stop,round((stop+4.5)/inc)+1)
    for i, target in enumerate(np.r_[targets,targets[-2::-1]]):
        previous = sliding((M@u+offsets)[:n])[0]
        sol = minimize(energy,u,args=(target,previous),jac=True,method='L-BFGS-B',
                       options=dict(ftol=1e-13,gtol=1e-7,maxiter=1500,maxls=60))
        assert sol.success and max(abs(sol.jac))<.002, (sol.message,target,max(abs(sol.jac)))
        u = sol.x
        w = modes @ u[:-1]
        clearances = M@u+offsets
        gaps = clearances[:n]
        force = hand*max(0,target-drive@u)
        records.append(dict(target=target,force=force,hand=u[-1]*scale,top=w[top].mean(),
                            bottom=w[lips].mean(),peak=w.max(),gaps=gaps,w=w,
                            lip_motion=w[lips], rear=max(0., max(tips @ u - stops)),
                            passed=int(sum(gaps<start)),relaxed=int(sum(gaps<start-ramp))))
        if footprint is not None:
            rim = clearances[start_rim:]
            records[-1].update(pad=clearances[start_pad:start_rim].min(),
                               rim=rim.min(), location=footprint.rim[rim.argmin()],
                               flex=u[-2]*compliance_scale)
        if push_at is not None:
            records[-1].update(roll=roll@u, twist=u[-3]*twist_scale)
        if i >= len(targets) and force < 1e-5:
            break
    return records


def panel_test(model, case, force=20):
    """Separate load test with the panel alone. No hook or tray reactions."""
    if case.gap == 0:
        # All eight normal loads are applied directly over the rigid backing.
        return 0., 0., 0.
    xyz, C = compliance(model, case)
    _, _, _, top, lips = contacts(xyz, case)
    w = force * C[:, lips].mean(axis=1)
    lookup = dict(zip(map(tuple, xyz), w))
    assert all(abs(v - lookup[x, -y]) < 1e-8 for (x, y), v in lookup.items())
    return w[top].mean(), w[lips].mean(), w.max()


def backed_scenarios():
    # Standard flush original, intermediate trial and current Full insert.
    for layout, offset in product(("stock_flush", "flush", "full"), (14, -14)):
        base = Case(layout=layout, offset=offset, gap=0)
        yield "direct", base, .5, 40
        yield "compliant", base, .5, 20
        yield "shorter", base, 0, 40
        yield "more_flex", base, .5, 10
        for field, value in (("friction", .30), ("error", .05), ("spring", 1.5*SPRING)):
            yield field, replace(base, **{field: value}), .5, 20


def scenarios():
    # Test the two nearest-to-centre positions of a 3-row footprint.
    for offset, support in product((14, -14), ("raised", "corners", "adjacent")):
        base = Case(offset=offset, support=support)
        yield "direct", base, .5, 40
        yield "compliant", base, .5, 20
        yield "shorter", base, 0, 40
        if support == "raised":
            yield "extra_travel", base, 1, 20
            yield "flush_stock", replace(base, layout="stock_flush"), .5, 20
            yield "earlier_trial", replace(base, layout="flush"), .5, 20
    # Change one input at a time. The magnitudes are hypothetical.
    for field, values in [
        ("modulus", (1000, 2500)), ("friction", (0, .30)),
        ("spring", (.5*SPRING, 1.5*SPRING)), ("gap", (.5, 1, 2)),
        ("error", (-.05, .05)),
    ]:
        for value in values:
            for support in ("raised", "adjacent"):
                yield field, Case(support=support, **{field: value}), .5, 20
    for setback in (.2, .4, .55, .65):
        yield "lost_depth", Case(support="adjacent", setback=setback), .5, 20


def lower_shoulder_limits(history):
    """Bounds on vertical slide at the rigid 24.8 mm lower shoulders.

    One-way geometry check on converged axial states. Take the average
    slope between the two opposing lips of each lower cell. Rotate its
    cross-section about the displaced mid-plane. Slide is measured along
    that local grid face, relative to a pivot fixed in X at the top.
    """
    top = np.array([a["top"] for a in history])
    q = np.array([a["hand"] for a in history])
    lips = np.array([a["lip_motion"] for a in history]).reshape(-1, 2, 4)
    st = (top-q)/70
    ct = np.sqrt(1-st**2)
    low, high = lips[:, :, 0], lips[:, :, 1]
    centre = (low+high)/2
    phi = np.arctan((high-low)/28)
    cp, sp = np.cos(phi), np.sin(phi)
    limits = []
    for side in (-1, 1):
        # Rigid face from the base to the tip, outside each spring slot.
        dx = side*12.4 - 70
        x = (70 + dx*ct)[:,None]
        z = (top + dx*st)[:,None] - centre - D/2
        x0 = cp*x + sp*z
        z0 = D/2 + cp*z - sp*x
        slope = (sp*ct[:,None] - cp*st[:,None])
        depth = cp*ct[:,None] + sp*st[:,None]
        # Piecewise-linear lip and rear ramp. The limiting contact lies
        # at a profile break or at one of the shoulder endpoints.
        z1 = z0+D*depth
        cuts = np.clip(np.array([0,.4,1.4,2.4,4.4,5.4,6.4,D]),
                       z0[:,:,None],z1[:,:,None])
        half = np.interp(np.minimum(cuts,D-cuts),[0,.4,1.4,2.4],[12.9,12.5,12.5,13.2])
        face = x0[:,:,None] + (cuts-z0[:,:,None])*(slope/depth)[:,:,None]
        allowance = half-side*face
        allowance[(cuts<0)|(cuts>D)] = np.inf
        limits.append(side*allowance.min(axis=(1,2)))
    return np.degrees(np.arcsin(st)), limits[0], limits[1]


def sweep_scenarios():
    """Compare the same stroke across wall gaps and both centre placements."""
    for gap in (0, .25, .5, 1, 1.5, 2, 99):
        for layout, offset in product(("full", "stock_flush", "flush"), (14, -14)):
            base = Case(layout=layout, offset=offset, gap=gap)
            yield "compliant", base, .5, 20
            yield "direct", base, .5, 40
            if gap in (2, 99) and layout == "full":
                for support in ("corners", "adjacent"):
                    yield "compliant", replace(base, support=support), .5, 20


def sweep_metrics(case, history):
    # The standard Full lower section is identical on the original and
    # current plates. The experimental flush trial has a different profile.
    end = int(np.argmax([a["target"] for a in history]))
    push = history[:end+1]
    result = dict(peak_lower_mm=max(a["bottom"] for a in push),
                  peak_row_difference_mm=max(a["bottom"]-a["top"] for a in push),
                  min_shoulder_margin_mm=None,
                  min_slide_at_stop_mm=None, max_slide_at_stop_mm=None)
    if case.layout != "flush":
        angle, low, high = lower_shoulder_limits(push)
        # Compare with the recentering path in check_fit.check_grid.
        slide = np.clip(.05*angle, 0, .2)
        result.update(min_shoulder_margin_mm=np.minimum(slide-low, high-slide).min(),
                      min_slide_at_stop_mm=low[-1], max_slide_at_stop_mm=high[-1])
    return result


def main():
    import argparse
    import csv
    from dataclasses import asdict

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--divisions", type=int, default=16, help="even elements per pitch")
    parser.add_argument("--step", type=float, default=.025, help="nominal press increment in mm")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sweep", action="store_true", help="compare flush, partial and free flex")
    mode.add_argument("--backed", action="store_true", help="solid surface flush with grid rear")
    parser.add_argument("--out", type=Path, help="Write CSVs directly to this directory in any mode")
    args = parser.parse_args()
    if args.out is None:
        args.out = Path(__file__).resolve().parents[1] / "build" / "flex"
        if args.backed or args.sweep:
            args.out /= "backed" if args.backed else "sweep"
    args.out.mkdir(parents=True, exist_ok=True)
    model = grillage(args.divisions)
    if not args.sweep:
        with (args.out / "panel.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["support", "offset", "hook_mm", "lower_mm", "difference_mm", "max_mm"])
            for support, offset in product(("raised", "corners", "adjacent"), (14, -14)):
                top, lower, peak = panel_test(model, Case(support=support, offset=offset,
                                                         gap=0 if args.backed else 99))
                writer.writerow([support, offset, top, lower, lower-top, peak])
                print(f"{support:10} {offset:+3} mm    upper {top:5.2f}    lower {lower:5.2f} mm")

    with (args.out / "cycles.csv").open("w", newline="") as stream:
        trials = sweep_scenarios() if args.sweep else backed_scenarios() if args.backed else scenarios()
        for i, (name, case, stop, hand) in enumerate(trials):
            history = solve(model, case, stop, args.step, hand)
            loaded = max(history, key=lambda a: a["target"])
            released = history[-1]
            assert released["force"] < 1e-5
            row = dict(test=name, **asdict(case), stop_mm=stop, drive_N_mm=hand,
                       force_at_stop_N=loaded["force"], peak_N=max(a["force"] for a in history),
                       max_panel_mm=max(a["peak"] for a in history),
                       tip_penetration_mm=max(a["rear"] for a in history),
                       lower_at_stop_mm=loaded["bottom"], upper_at_stop_mm=loaded["top"],
                       gap_min_mm=min(loaded["gaps"]), gap_max_mm=max(loaded["gaps"]),
                       past_lip_at_stop=loaded["passed"], past_lip_released=released["passed"],
                       relaxed_released=released["relaxed"], final_max_gap_mm=max(released["gaps"]))
            if args.sweep:
                row.update(sweep_metrics(case, history))
            if i == 0:
                writer = csv.DictWriter(stream, fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            print(f"{case.gap:5g} mm {name:15} {case.layout:12} {case.support:10} {case.offset:+3} mm    "
                  f"{released['passed']}/8 past lip, {released['relaxed']}/8 clear after release")


if __name__ == "__main__":
    main()
