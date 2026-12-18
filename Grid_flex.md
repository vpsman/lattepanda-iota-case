# Will both lower snaps catch in the middle of a 6 × 6 panel?

## Straight-entry replacement

The [optional insert](README.md#straight-entry-replacement) removes the upper slide and lower swing. The two upper faces flex during a square press. The lower pair still uses all eight spring faces of the stock 6.8 mm Full snaps. Both pads stand 2 mm proud of the case. The results below this section for the hook-first designs assume that the top hooks are already engaged.

The [straight-entry simulation](Source/straight_flex.py) drives all ten spring faces together. The case and insert stay parallel to the nominal panel, while individual grid ribs can bend. The simulation includes pad stops, a wall stop behind each tip and movement of both upper lips. The insert's recessed ribs span open cells. Their ends sit 0.8 mm behind the pads on the same grid lines, so only the pads act as stops there. The model samples the USB rim of the standard tray against the grid throughout each press and release. **The closest USB rim clearance was 1.71 mm** across the 52 runs. The rigid-case assumption excludes case twist and print warp.

Separate [CAD probes](Source/check_straight.py) hold the insert at fixed angles about the centre of its pad plane. Each angle was tested in both directions. At 0.15° of in-plane rotation (about 0.15 mm at a case corner), the rigid sections cleared the grid with 6.4 and 0.4 mm left to travel, but both lower snaps contacted it at full seating. At 0.30° both caught with 6.4 mm left. With 5 mm left, a 0.5° tilt about either principal in-plane axis cleared, while 1° caused contact at both lower snaps. These samples exclude the flexible bumps and allow no recentring. They illustrate why a square approach matters. They cannot establish a permissible installation angle or predict whether the tips will guide a real print into alignment.

Each group of four combines the two nearest centre positions of a 6 × 6 grid with effective drive stiffnesses of 20 and 40 N/mm. A pass requires all ten faces to clear their lips after unloading. Travel here is the target of an elastic drive relative to nominal seating. It includes deflection of the panel and drive. These values are simulation inputs only. Never force the case past its stops.

| Grid support | 0.5 mm target | 1.5 mm target | 2.5 mm target |
| --- | ---: | ---: | ---: |
| Flush solid backing | 4/4 | — | — |
| Four raised corners, 1 mm to backing | 2/4 | 4/4 | 4/4 |
| Four raised corners, 2 mm to backing | 1/4 | 4/4 | 4/4 |
| Four raised corners, free to bow | 0/4 | 3/4 | 4/4 |
| Two additional supports beside the lower row, all three nonzero gaps | 12/12 | — | — |

The unrestricted panel can absorb the press before the springs clear. The borderline 1.5 mm result changed to 4/4 when the travel increment was halved. The other outcomes agreed in a second 52-run sweep using half the increment and eight beam elements per pitch. These are sensitivity checks, not success probabilities. The simulation assumes centred tips and uses the same estimated stiffness per spring as the earlier model. It cannot establish holding strength, actual installation force or resistance to wear.

Run `python Source/straight_flex.py` for the table in `build/flex/straight.csv` (99 mm denotes unrestricted travel). Repeat with `--step .0125 --divisions 8 --out build/flex/straight-repeat.csv` for the second sweep. The [CAD and slice checks](Source/check_straight.py) independently verify both tray interfaces, unchanged lower profiles, straight entry of the rigid sections at 16 depths, contact under fixed skew and tilt, nominal withdrawal interference, insert placement and open spring slots in the sliced paths.

## What actually prevented engagement?

**Keep the current tray rim for now.** For the Full insert with 1.2 mm pads, disabling contact with the rim rescued none of the 35 failed trials in the main series. The only runs excluded from that count were controls with a deliberately added 2.1 mm obstruction. A grid that flexes under the lower row and an insert that cannot move into alignment remain separate failure mechanisms.

### Isolate the rim

The [off-centre press model](Source/grid_asym.py) runs each miss and each rim touch a second time with the rim reaction disabled. The insert, panel, supports, pressure location and stroke are unchanged. Each lower snap must have all four spring faces beyond the lips when the load is removed.

| Main series, excluding deliberate obstructions | Both cleared | Failed | Failures resolved by disabling rim contact |
| --- | ---: | ---: | ---: |
| Original flush insert | 75 | 37 | 2 |
| Current Full insert | 77 | 35 | 0 |

The original insert's two rim-caused misses had a 1 mm wall gap, centred pressure and imposed corner warp of +0.6 mm on one side and −0.6 mm on the other. The current insert cleared in both matched cases. The smallest rim clearance across its 112 trials was about 0.17 mm. The separate positive controls deliberately projected the USB rim 2.1 mm towards the wall. Removing that interference restored seating for both layouts on flush and 1 mm backing. At 2 mm and unrestricted bow, the flexible centred push still failed.

The model allows the insert to roll with the two upper bearing points and the tray to twist relative to the insert. It assumes 40 N/mm resistance to a relative corner movement measured 30 mm off centre at the lower row. Off-centre runs include a load 32 mm to one side at the USB end, pressure over one snap, an extra support on just one side and a load on either side of that support. All are hypothetical. The two hooks are already engaged. The upper and lower body alignment check below is a separate calculation.

### What changes the result on a flexible grid?

Six scenarios were each repeated with two central placements, four rear clearances and eight one-at-a-time parameter changes. Clearance means space behind the grid. The counts below are successful runs out of 16 for each column.

| Press and mounting | Flush | 1 mm | 2 mm | Free to bow |
| --- | ---: | ---: | ---: | ---: |
| USB corner | 16 | 6 | 1 | 1 |
| Tray centred over lower pair | 16 | 8 | 8 | 8 |
| Centre of USB edge | 16 | 9 | 8 | 8 |
| Directly on the insert | 16 | 14 | 10 | 10 |
| Tray centred, with two side supports | 16 | 16 | 16 | 16 |
| Directly on the insert, with two side supports | 16 | 16 | 16 | 16 |

The two extra supports constrain the cells immediately left and right of the lower pair, in columns 2 and 5 of row 4 or 5. They leave the openings for the snaps clear. These are attached supports which resist motion in either direction. A loose spacer can behave differently. Bracing gave the most consistent improvement. Pressure on a single corner was particularly sensitive to flex. These are selected comparisons, not probabilities.

The sensitivity runs varied friction from 0.10 to 0.20, relative tray stiffness from 20 to 80 N/mm, spring stiffness by ±25% and the press endpoint from 0 to 1 mm relative to nominal seating. The first mesh used eight elements per grid pitch and 0.05 mm increments. The 128 main-series checks repeated with 16 elements and 0.025 mm steps gave the same release counts with and without rim contact. All 64 braced tray trials also cleared on the finer settings. None of these aligned runs establish what happened on a particular print.

### Why a nearly flat case can still bind

The [shoulder calculation](Source/grid_alignment.py) checks 601 tilt positions per scenario. It allows arbitrary upward or downward slide at each tilt and checks the outer rigid shoulders of both lower snaps. With no skew, the narrowest common interval is about 0.08 mm wide at 3.78° tilt. At a fixed 0.15° rotation in the plane of the grid the two limits cross, so no vertical slide clears those shoulders there. The assumed path pivots about the upper pad. Another pivot, rotation or elastic deflection can change the result.

The [STEP check](Source/check_fit.py) also finds collisions on both lower bodies at **0.75° from flat** with a fixed 0.15° skew about the upper bearing and 0.04 mm upward slide. The same pose clears at zero skew. At this tilt the USB edge is only about 1.1 mm farther out than at full seating. Neither skew nor warp was measured. An insert pushed on its own may have more freedom to square up. A design change for this mode should preserve that movement through the upper hooks and the tray interface.

### Reproduce the off-centre runs

```sh
python Source/grid_asym.py
python Source/grid_asym.py --variations
python Source/grid_asym.py --step .025 --divisions 16 --tests corner centre edge insert warp corner_high stiff_transfer obstruction_control --out build/flex/asymmetric-check.csv
python Source/grid_asym.py --variations --tests braced --step .025 --divisions 16 --out build/flex/fine.csv
python Source/grid_alignment.py
```

The main and sensitivity CSVs are in `build/flex/`. The `paired` column identifies reruns with the rim disabled. The remaining rows passed without contact and show the original counts in the control columns. Gap 99 represents free bow. Set `--original` to the original 9.2 mm high STL if the reference Git revision is unavailable.

## Can the USB end touch the grid before the insert?

**Yes for the original flush insert in some trials.** The USB corners can reach the grid slightly before the insert's lower bearing face. All eight spring faces had cleared their lips by the first sampled rim contact in those runs. With the current Full insert, the rim stayed at least 0.88 mm away in all 24 nominal trials. In the four runs where both lower snaps missed, neither the rim nor the lower pad reached the grid.

| Insert | Rim first | Same step | Insert first | Neither touched |
| --- | ---: | ---: | ---: | ---: |
| Original flush | 11 | 9 | 0 | 4 |
| Current Full, 1.2 mm pads | 0 | 0 | 20 | 4 |

The [rim test](Source/grid_rim.py) uses the planar bearing surfaces of the tray and insert STLs. The original pressure model sampled only to 28 mm either side of the centreline. The tray's flat back reaches 39.28 mm either side and 45.38 mm towards USB. The new test intersects the lower faces with the grid's front rib lands, then samples the resulting boundaries. It interpolates movement from the nearest rib and lets edge contact react against the panel. It models the final press after hook engagement. Contact within 0.01 mm counts as touching.

The 48 trials use the two central placements, both inserts, rear gaps of 0, 0.5, 1, 1.5 and 2 mm plus unrestricted bow, and either rigid transfer or a 40 N/mm spring between tray and insert. The 40 N/mm push acts over the lower row. Relative motion increases with distance from the upper pivot. These assumptions allow the case and insert to move differently under pressure. This is a simplified model of rocking, with symmetric loading and a fixed in-plane footprint. It does not resolve corner twist, printing distortion, screw heads, clip play or differences between individual grid cells. Halving the boundary spacing from 2 mm to 1 mm preserved all contact-order and release classifications.

**Obstruction check.** A separate set of 12 trials deliberately moved just the USB rim beyond the insert pocket towards the grid. An imposed 1.8 mm protrusion blocked both snaps with a 1 mm rear gap, while they still cleared with flush backing. At 2.1 mm they missed in both setups. These deliberately large offsets test whether the model detects a hard stop. They are neither measurements of the print nor proposed design changes.

Run `python Source/grid_rim.py` and `python Source/grid_rim.py --obstruction` for `build/flex/rim.csv` and `build/flex/rim-obstruction.csv`. The original insert comes from Git revision `0153f80`. Outside that history supply the original insert STL with `--original`.

## From flush backing to a flexible panel

**Keep grid flex in the diagnosis.** With four corner mounts free to rock and the same push through a flexible load path, the original stock insert and the current Full insert both missed when there was room for the lower grid cells to move about 2 mm. Both caught when those cells were supported. The 1.2 mm pads on the current insert did not eliminate this failure.

The table gives peak movement of the grid at the lower lips during the push, averaged across the eight spring sites. The time of peak movement can differ from the end of the push. Both positions use columns 3 and 4. Each outcome is the same for both placements and both stock Full lower profiles.

| Space behind grid | Rows 2 and 4 | Rows 3 and 5 | More flex in the push | Direct push |
| --- | ---: | ---: | --- | --- |
| Flush | <0.01 mm | <0.01 mm | Both clear | Both clear |
| 0.25 mm | 0.25 mm | 0.25 mm | Both clear | Both clear |
| 0.5 mm | 0.50 mm | 0.50 mm | Both clear | Both clear |
| 1 mm | 0.98 mm | 0.96 mm | Both clear | Both clear |
| 1.5 mm | 1.44 mm | 1.42 mm | Borderline, both clear by release | Both clear |
| 2 mm | 1.90 mm | 1.85 mm | Both miss | Both clear |
| Free to bow | 2.02 mm | 1.99 mm | Both miss | Both clear |

Movements shown are for the more flexible push. The two drives use the same stroke and different assumed stiffnesses, 20 and 40 N/mm. The stiffer drive can develop more force for the same displacement. These represent possible differences in how motion reaches the insert. Neither value has been measured on the case. At 1.5 mm the exact timing of engagement changed with numerical settings. The wall gaps are test cases, not a universal cutoff.

**What failed at 2 mm.** The lower grid lips moved roughly 1.0–1.2 mm farther towards the wall than the upper bearing during the flexible push. At the end of that push, the local gaps at the lower snaps were still 2.0–2.7 mm. None of the eight spring faces got past a lip, even after release. The simulated miss leaves a sizeable gap. If the actual lower pad is touching all the way around both cells, look for a separate alignment or fit problem.

**What changed the result.** With the same flexible push on the current Full insert, supporting the two cells immediately beside the lower pair reduced peak movement to 0.21–0.26 mm. Holding the four corner cells flat also worked. The intermediate experimental flush profile cleared in the matched trials, so this model does not reproduce every reported failure. Clearing the lips is a geometric proxy for latching. It does not measure holding force.

**Alignment during flex.** For the stock lower profiles the solver also checks the rigid 24.8 mm shoulders at each sampled press position. It estimates the tilt of each lower cell from the deflection of opposite lips and checks the slide used in the CAD test against that local section. The shoulders had clearance on this recentring path even in the failed runs. Flex can therefore cost enough travel to miss without the shoulder catching in this model. This is a one-way check on the calculated motion. It excludes diagonal corners, sideways twist and feedback from shoulder contact into the forces. The separate CAD test below covers a case held too far up.

Run `python Source/grid_flex.py --sweep` to generate `build/flex/sweep/cycles.csv`. The 92 cycles cover seven rear gaps, three insert versions, two placements and two drives, plus eight support comparisons. A gap of 99 in the file puts the wall out of reach. The release counts matched when repeated with eight elements per pitch and half the step size. Peak lower movement differed by less than 0.04 mm. This comparison checks numerical consistency, not physical accuracy.

## Grid flush against a solid surface

**The backed-panel simulation did not reproduce a missed latch when the snaps were aligned.** A continuous solid surface prevents the middle of the grid from bowing towards the wall. This result applies only where the grid has full backing.

The [press model](Source/grid_flex.py) ran 42 cycles with zero rear clearance, including contact between the snap ends and the backing through the openings. The original flush insert, the intermediate flush trial and the current Full insert each ran in both central positions. Each placement had seven trials varying the press, friction, radial fit and spring stiffness. In all 42, all eight modelled lower spring faces passed the lips and relaxed after release. Repeating those trials with eight elements per pitch and half the press increment gave the same release counts. The penalty contact approximation allowed less than 0.01 mm of numerical penetration. The nominal tips just touch the backing when seated. A thinner printed panel, a raised spot on the wall or excess tip height could consume travel. The bare insert fitting on the same cells would make a wall obstruction alone less likely.

The press model assumes centred snaps and seated upper hooks. It cannot catch interference during alignment. The [separate CAD check](Source/check_fit.py) tests the current Full insert on the way in, with a solid rear plane, a 41.2 mm pivot measured from the insert centre and the spring projections excluded. It checks the shoulders beyond the spring slots on both lower snaps.

| Tilt remaining | Upward offset from centred position | CAD result |
| --- | ---: | --- |
| 4° | 0.20 mm | Both lower bodies clear |
| 4° | 0.16 mm | Both lower shoulders hit |
| 0.75° | 0.12 mm | Both lower shoulders hit |
| 0.75° | 0.0375 mm | Both lower bodies clear |
| Flat | 0 mm | Both snaps seat with zero nominal rear clearance |

These are sample positions, not tolerances to aim for by hand. At 0.75° the lower centres are still about 0.91 mm from their seats. The main crests only start clearing the lips in the last 0.58 mm. This gives a plausible way for the case to look almost flat and still miss both catches. Printed parts may deform or slide past an interference. The exact point of contact on a print remains unknown.

**Test the existing print.** Use the same four cells for the bare insert and empty tray. Guide the upper hooks into place with Ethernet up. Let the lower tips enter, then ease the upward pressure while supporting the weight. Let the case find its own height and press straight in over the lower snaps. If pressing the tray fails, try pressing directly on the insert from inside the empty tray, above each lower snap. If that works, the tray may be flexing or failing to transfer the push. If only the bare insert works, inspect how the insert sits in the tray and look for rubbing on the rigid shoulders. Check each corner separately after release before fitting electronics.

Run `python Source/grid_flex.py --backed` for the backed trials. The results are in `build/flex/backed/cycles.csv`. The `raised` support label describes how the four corner cells can rock. The `gap` column is zero, so the entire rear surface has a solid stop. The separate CAD check runs as part of `python Source/check_fit.py` on regenerated STEP geometry.

## Alternative installation with free space behind the grid

With room behind the panel, the simulation can reproduce a missed latch after both upper hooks are seated. The panel retreats under the lower snaps and some of the hand motion goes into bending. The catches can still face the narrow part of the opening when pressure comes off. A 1.2 mm spacer behind the insert clears the case, but the lower spring and its seating pad move together. The spacer adds no travel past the lip.

The simulated failure with flexible supports leaves a sizeable local gap. If the **lower pad itself** really touches the grid around both cells, that particular result cannot explain the failure. A flat-looking case alone does not establish pad contact.

### Test a panel on spacers

Use the empty tray, support its weight throughout and keep the same four cells for both trials. Seat both upper hooks. Press over the lower pair and check each lower corner after release. Repeat with the grid supported from behind beside the two lower cells, leaving the snap openings clear. Count rows from the top and columns from the left.

| Hooks | Lower pair | Temporary supports |
| --- | --- | --- |
| Row 2, columns 3 and 4 | Row 4, columns 3 and 4 | Row 4, columns 2 and 5 |
| Row 3, columns 3 and 4 | Row 5, columns 3 and 4 | Row 5, columns 2 and 5 |

Remove the temporary supports before checking retention. If both corners now hold, support during insertion helped. If they release with the supports, the seated fit is also sensitive to bow. If neither catches even while braced, compare the bare insert and the tray in those same cells. Check for a gap under the lower pad, a flange lifted in the tray, contact marks elsewhere on the tray, or a lower body catching on an edge. Avoid forcing the fit or hanging electronics on a partial latch.

### Panel alone

A separate static test distributes 20 N equally across the eight lower lip sites. No upper-hook or tray forces act in this test. Each distance is toward the wall. The upper reading is at the hook bearing line. The lower reading averages the eight sites. Neither the load nor the support stiffness was measured on the print.

| Support | Hook and snap rows | Upper (mm) | Lower (mm) | Lower minus upper (mm) |
| --- | --- | ---: | ---: | ---: |
| Four raised corner cells free to rock | 2 and 4 | 1.16 | 2.24 | 1.08 |
| Four raised corner cells free to rock | 3 and 5 | 1.20 | 2.24 | 1.04 |
| Four corner cells held flat | 2 and 4 | 0.13 | 0.57 | 0.44 |
| Four corner cells held flat | 3 and 5 | 0.17 | 0.40 | 0.22 |
| Rocking corners plus two side supports | 2 and 4 | 0.08 | 0.27 | 0.19 |
| Rocking corners plus two side supports | 3 and 5 | −0.05 | 0.23 | 0.28 |

The two rows can move together and the case can rotate. Subtracting these panel deflections from the snap depth would give a misleading answer.

### Press and release with room to bow

A second simulation rotates the insert around the moving upper bearing line. A compression spring represents the path from the push point to the lower pair. It advances from 4.5 mm out to a chosen endpoint, then withdraws to zero force. Zero position means the nominal seat on an undeformed grid. A positive endpoint is **actuator travel** beyond that reference, including elastic deflection. It is not a suggested amount to push a print. The solver calculates the local separation at each lip, including the movement of the insert.

| Trial with standard Full lower snaps | Drive stiffness (N/mm) | Endpoint (mm) | Lower spring faces past lip after release, both placements |
| --- | ---: | ---: | ---: |
| Rocking corners, direct press | 40 | +0.5 | 8 of 8 |
| Rocking corners, more flex in the load path | 20 | +0.5 | 0 of 8 |
| Same flexible press, corner cells held flat | 20 | +0.5 | 8 of 8 |
| Same flexible press, added side supports | 20 | +0.5 | 8 of 8 |
| Rocking corners, longer flexible press | 20 | +1.0 | 8 of 8 |
| Rocking corners, shorter direct press | 40 | 0 | 0 of 8 |

The two drive stiffnesses illustrate a 40 N/mm press alone and a second 40 N/mm compliance in series. These are hypothetical. There is no detailed model of the tray bending. In the failed flexible trial on rows 2 and 4 the local gaps at the stop were 2.16–2.69 mm. Both the flush backing with stock Full snaps and the raised backing missed. The earlier experimental flush profile with a deeper, narrower catch passed in this trial. If that is the failed print, the baseline model does **not** reproduce that print's failure. This historical comparison only changes the lower profile and backing, with the upper hooks assumed seated throughout.

For the current Full profile the main crest begins 1.976 mm into the cell. The lip ends at 1.4 mm. At **about 0.58 mm short of seating** the main crest starts to clear the lip. The nominal 0.295 mm radial interference takes another 0.42 mm of travel along the ramp to relax completely. These are geometric estimates. The removal notch locally changes the profile. A count of eight means all four modelled spring faces on each snap passed their lips. The model cannot predict sound, retention force, or how the print will hold under load.

In a separate braced test, imposing a persistent 0.65 mm loss of reach relative to the bearing pad prevented all eight faces from clearing. At 0.20, 0.40 and 0.55 mm all passed but remained partly compressed. This tests an obstruction or registration error without assuming the print has one. The 1.2 mm tray clearance is already in the model and is separate from this loss of reach.

## Method and uncertainty

- The [solver](Source/grid_flex.py) represents a 168 × 168 × 6.8 mm panel with 28 mm pitch as intersecting Euler–Bernoulli beams with torsion. Each member has 16 subdivisions per pitch. Section properties integrate the [nominal openGrid rib profile](https://github.com/morganp/OpenSCAD_opengrid#the-interface-in-numbers) used by the [CAD gauge](Source/check_fit.py). The starting elastic modulus of 1,610 MPa is an example from the [Bambu PETG Translucent data sheet](https://store.bblcdn.com/s6/default/1331c568c30c46c89ec1e8fdfe50aec7/Bambu_PETG_Translucent_Technical_Data_Sheet.pdf#page=2). Poisson's ratio is assumed to be 0.35.
- The raised support fixes mean normal displacement at eight points around each corner cell. The cell can rock. The firm alternative fixes all eight normal displacements separately. The side supports use the mean constraint. The default spacer trials have room to bow without hitting a wall. The backed trials add a unilateral stop at zero depth behind the grid. Real mount play, preload and wall spacing are unknown.
- The upper pivot is 70 mm above the lower centres. Local contact with pads, ribs, case back and wall uses 1,500 N/mm penalty springs sampled every 14 mm. Each lower spring uses the main [Full profile](Source/snaps/symmetric.stl) and a nominal 26 N/mm radial stiffness from a fixed-ended beam estimate. The incremental friction approximation uses 0.15 times radial spring load. The solver follows local energy minima. Rapid transitions and the exact switching force are uncertain.
- In the flexible trial, varying one input at a time changed the corner-only result. The panel modulus ranged from 1,000 to 2,500 MPa, friction from 0 to 0.30, spring stiffness from half to 1.5 times nominal, radial fit error from −0.05 to +0.05 mm and wall clearance from 0.5 to 2 mm. All 11 corresponding braced trials cleared all eight faces. These are selected sensitivity tests, not probabilities.
- Both snaps are aligned and loaded symmetrically. Uneven hand pressure, hook slip, in-plane binding, local distortion, real print tolerances, material anisotropy, creep, gravity and dynamic rebound could change the result. Inspect the physical fit before changing parts.

## Reproduce

From the repository root with NumPy and SciPy installed, run the following commands.

```sh
python Source/grid_flex.py
python Source/grid_flex.py --divisions 8 --step .0125 --out build/flex-check
```

The default outputs are `build/flex/panel.csv` and `build/flex/cycles.csv`. With `grid_flex.py`, an explicit `--out` sets the exact directory for the CSVs, including in `--backed` and `--sweep` mode. Use a separate directory for each run to keep earlier results. The two runs gave the same released pass and relaxation counts for all 50 trials. Meshes with 8, 16 and 24 elements per pitch agreed within 0.01 mm for mean lower displacement under 20 N. The solver checks compliance symmetry, left/right response, optimisation residuals and removal of the pressing force. Numerical agreement does not validate the assumed physical properties.
