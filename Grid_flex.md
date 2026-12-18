# Fitting the case to a 6 × 6 openGrid Full panel

**Test the empty tray first.** If the bare insert seats but the tray does not, check alignment and panel movement separately. Both can prevent the lower snaps from engaging. The results here describe simulations of a 6.8 mm panel with 28 mm pitch. They do not establish safe loads, installation force, wear or retention on a print.

## Diagnose a missed catch

1. Use the same four cells for the bare insert and the empty tray. Orient the arrow towards Ethernet. Check the insert flange sits flat and both side clips return. Keep the case supported.
2. Follow the [straight-entry](README.md#straight-entry-insert) or [hook-first](README.md#hook-first-insert) motion. Stop if a corner binds. Check for rubbing on the rigid shoulders of the lower snaps. For hook-first entry, ease off the upward pressure as the lower tips enter.
3. If the panel can bow, brace the two cells beside the lower row without blocking the openings. Repeat the test, then remove the supports and check each corner separately.
4. If the panel is fully backed, try pressing directly on the insert from inside the empty tray, evenly over the lower pair. If that works, the tray may flex under the same push. Check the wall for high spots. The snap tips have zero nominal clearance behind the grid.

Count rows from the top and columns from the left. These are the two central placements used in the tests.

| Upper pair | Lower pair | Temporary supports |
| --- | --- | --- |
| Row 2, columns 3 and 4 | Row 4, columns 3 and 4 | Row 4, columns 2 and 5 |
| Row 3, columns 3 and 4 | Row 5, columns 3 and 4 | Row 5, columns 2 and 5 |

If bracing helps during installation, check that the catches still hold when the panel is free to move. A visible gap under the lower pad can indicate lost travel. If the pad touches both cells but the catches fail, inspect alignment and printed clearances. Keep the case off the wall if any corner releases.

## Straight-entry insert

The [straight-entry insert](Print/03_Grid_Straight.stl) has one flexible face on each upper catch and four on each lower snap. The pads stand 2 mm proud of the tray. All four tips enter together.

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

The unrestricted panel can absorb the press before the springs clear. The borderline 1.5 mm result changed to 4/4 when the travel increment was halved. The other outcomes agreed in a second 52-run sweep using half the increment and eight beam elements per pitch. These are sensitivity checks, not success probabilities. The simulation assumes centred tips and uses an estimated spring stiffness of 26 N/mm. It cannot establish holding strength, actual installation force or resistance to wear.

Run `python Source/straight_flex.py` for the table in `build/flex/straight.csv` (99 mm denotes unrestricted travel). Repeat with `--step .0125 --divisions 8 --out build/flex/straight-repeat.csv` for the second sweep. The [CAD and slice checks](Source/check_straight.py) independently verify both tray interfaces, Full lower profiles, straight entry of the rigid sections at 16 depths, contact under fixed skew and tilt, nominal withdrawal interference, insert placement and open spring slots in the sliced paths.

## Hook-first insert

The [hook-first insert](Print/03_Grid.stl) rests on 1.2 mm pads. The press simulations start with the upper hooks engaged. A pass requires all four spring faces on each lower snap to clear the grid lips after release. The alignment checks cover the swing into position.

### Alignment during the swing

The [shoulder calculation](Source/grid_alignment.py) checks 601 tilt positions per scenario. It allows arbitrary upward or downward slide at each tilt and checks the outer rigid shoulders of both lower snaps. With no skew, the narrowest common interval is about 0.08 mm wide at 3.78° tilt. At a fixed 0.15° rotation in the plane of the grid the two limits cross, so no vertical slide clears those shoulders there. The assumed path pivots about the upper pad. Another pivot, rotation or elastic deflection can change the result.

The [STEP check](Source/check_fit.py) also finds collisions on both lower bodies at **0.75° from flat** with a fixed 0.15° skew about the upper bearing and 0.04 mm upward slide. The same pose clears at zero skew. At this tilt the USB edge is only about 1.1 mm farther out than at full seating. Neither skew nor warp was measured. An insert pushed on its own may have more freedom to square up.

The [CAD check](Source/check_fit.py) samples the rigid shoulders with a solid rear plane, a 41.2 mm pivot measured from the insert centre and the spring projections excluded.

| Tilt remaining | Upward offset from centred position | CAD result |
| --- | ---: | --- |
| 4° | 0.20 mm | Both lower bodies clear |
| 4° | 0.16 mm | Both lower shoulders hit |
| 0.75° | 0.12 mm | Both lower shoulders hit |
| 0.75° | 0.0375 mm | Both lower bodies clear |
| Flat | 0 mm | Both snaps seat with zero nominal rear clearance |

These are sample positions, not tolerances to aim for by hand. At 0.75° the lower centres are still about 0.91 mm from their seats. The main crests only start clearing the lips in the last 0.58 mm. This gives a plausible way for the case to look almost flat and still miss both catches. Printed parts may deform or slide past an interference. The exact point of contact on a print remains unknown.

### Panel movement during the press

With solid backing, all eight lower spring faces cleared in **14 of 14 aligned trials**. Each placement had seven trials varying the press, friction, radial fit and spring stiffness. The numerical contact model allowed less than 0.01 mm of penetration. With room behind the grid, a flexible panel can move away before the catches pass the lips.

The following table shows peak movement of the lower grid lips during the more flexible push, averaged across the eight spring sites. The results in the last two columns apply to both placements. Four corner mounts allow the panel to rock.

| Space behind grid | Rows 2 and 4 | Rows 3 and 5 | More flex in the push | Direct push |
| --- | ---: | ---: | --- | --- |
| Flush | <0.01 mm | <0.01 mm | Both clear | Both clear |
| 0.25 mm | 0.25 mm | 0.25 mm | Both clear | Both clear |
| 0.5 mm | 0.50 mm | 0.50 mm | Both clear | Both clear |
| 1 mm | 0.98 mm | 0.96 mm | Both clear | Both clear |
| 1.5 mm | 1.44 mm | 1.42 mm | Borderline, both clear by release | Both clear |
| 2 mm | 1.90 mm | 1.85 mm | Both miss | Both clear |
| Free to bow | 2.02 mm | 1.99 mm | Both miss | Both clear |

The two drives use the same stroke and different assumed stiffnesses, 20 and 40 N/mm. The stiffer drive can develop more force for the same displacement. These represent possible differences in how motion reaches the insert. Neither value has been measured on the case. At 1.5 mm the exact timing of engagement changed with numerical settings. The wall gaps are test cases, not a universal cutoff.

**What failed at 2 mm.** The lower grid lips moved roughly 1.0–1.2 mm farther towards the wall than the upper bearing during the flexible push. At the end of that push, the local gaps at the lower snaps were still 2.0–2.7 mm. None of the eight spring faces got past a lip, even after release. The simulated miss leaves a sizeable gap. If the actual lower pad is touching all the way around both cells, look for a separate alignment or fit problem.

**What changed the result.** With the same flexible push on the hook-first insert, supporting the two cells immediately beside the lower pair reduced peak movement to 0.21–0.26 mm. Holding the four corner cells flat also worked.

**Alignment during flex.** For the stock lower profiles the solver also checks the rigid 24.8 mm shoulders at each sampled press position. It estimates the tilt of each lower cell from the deflection of opposite lips and checks the slide used in the CAD test against that local section. The shoulders had clearance on this recentring path even in the failed runs. Flex can therefore cost enough travel to miss without the shoulder catching in this model. This is a one-way check on the calculated motion. It excludes diagonal corners, sideways twist and feedback from shoulder contact into the forces.

### Rim contact and off-centre pressure

The [rim test](Source/grid_rim.py) samples the bearing faces of the tray and insert where they overlap the grid ribs. It treats gaps of 0.01 mm or less as contact. Across 24 trials with two placements, six rear clearances and two tray stiffnesses, the lower pad touched first in 20. Neither the pad nor the USB rim touched in the four misses. Minimum rim clearance was 0.89 mm. The separate obstruction test deliberately projects the rim towards the grid. A 1.8 mm protrusion blocked both snaps with a 1 mm rear gap. At 2.1 mm both missed even on a fully backed grid.

The [off-centre model](Source/grid_asym.py) allows the insert to roll and the tray to twist. It reruns each miss or rim contact with the rim reaction disabled. Excluding eight deliberate obstruction controls, both lower snaps cleared in **77 of 112 trials**. Disabling rim contact resolved none of the 35 misses. The smallest rim clearance was about 0.17 mm.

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

The sensitivity runs varied friction from 0.10 to 0.20, relative tray stiffness from 20 to 80 N/mm, spring stiffness by ±25% and the press endpoint from 0 to 1 mm relative to nominal seating.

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

The two drive stiffnesses illustrate a 40 N/mm press alone and a second 40 N/mm compliance in series. These are hypothetical. There is no detailed model of the tray bending. In the failed flexible trial on rows 2 and 4 the local gaps at the stop were 2.16–2.69 mm.

For the Full profile the main crest begins 1.976 mm into the cell. The lip ends at 1.4 mm. At **about 0.58 mm short of seating** the main crest starts to clear the lip. The nominal 0.295 mm radial interference takes another 0.42 mm of travel along the ramp to relax completely. These are geometric estimates. The removal notch locally changes the profile. A count of eight means all four modelled spring faces on each snap passed their lips. The model cannot predict sound, retention force, or how the print will hold under load.

In a separate braced test, imposing a persistent 0.65 mm loss of reach relative to the bearing pad prevented all eight faces from clearing. At 0.20, 0.40 and 0.55 mm all passed but remained partly compressed. This tests an obstruction or registration error without assuming the print has one. The 1.2 mm tray clearance is already in the model and is separate from this loss of reach.

## Method and uncertainty

- The [solver](Source/grid_flex.py) represents a 168 × 168 × 6.8 mm panel with 28 mm pitch as intersecting Euler–Bernoulli beams with torsion. Each member has 16 subdivisions per pitch. Section properties integrate the [nominal openGrid rib profile](https://github.com/morganp/OpenSCAD_opengrid#the-interface-in-numbers) used by the [CAD gauge](Source/check_fit.py). The starting elastic modulus of 1,610 MPa is an example from the [Bambu PETG Translucent data sheet](https://store.bblcdn.com/s6/default/1331c568c30c46c89ec1e8fdfe50aec7/Bambu_PETG_Translucent_Technical_Data_Sheet.pdf#page=2). Poisson's ratio is assumed to be 0.35.
- The raised support fixes mean normal displacement at eight points around each corner cell. The cell can rock. The firm alternative fixes all eight normal displacements separately. The side supports use the mean constraint. The default spacer trials have room to bow without hitting a wall. The backed trials add a unilateral stop at zero depth behind the grid. Real mount play, preload and wall spacing are unknown.
- For hook-first mounting, the upper pivot is 70 mm above the lower centres. Local contact with pads, ribs, case back and wall uses 1,500 N/mm penalty springs sampled every 14 mm. Each lower spring uses the main [Full profile](Source/snaps/symmetric.stl) and a nominal 26 N/mm radial stiffness from a fixed-ended beam estimate. The incremental friction approximation uses 0.15 times radial spring load. The solver follows local energy minima. Rapid transitions and the exact switching force are uncertain.
- In the flexible trial, varying one input at a time changed the corner-only result. The panel modulus ranged from 1,000 to 2,500 MPa, friction from 0 to 0.30, spring stiffness from half to 1.5 times nominal, radial fit error from −0.05 to +0.05 mm and wall clearance from 0.5 to 2 mm. All 11 corresponding braced trials cleared all eight faces. These are selected sensitivity tests, not probabilities.
- The centred press assumes symmetric loading. The off-centre tests vary the load position and allow twist. Uneven hand pressure, hook slip, in-plane binding, local distortion, real print tolerances, material anisotropy, creep, gravity and dynamic rebound could change the result. Inspect the physical fit before changing parts.

## Reproduce the hook-first tests

Install the [project dependencies](README.md#rebuild-the-design) and run these commands from the repository root. The tests use the supplied tray, insert and snap meshes. The CAD checks above also require the rebuilt STEP files.

```sh
python Source/grid_flex.py
python Source/grid_flex.py --backed
python Source/grid_flex.py --sweep
python Source/grid_alignment.py
python Source/grid_rim.py
python Source/grid_rim.py --obstruction
python Source/grid_asym.py
python Source/grid_asym.py --variations
```

All paths below are relative to `build/flex/`. A gap of 99 mm represents a panel free to bow. The drive targets are simulation inputs. Never force a print past its stops.

| Output | What to check |
| --- | --- |
| `panel.csv`, `cycles.csv` | Static panel deflections and 46 press trials, including support and lost-depth tests |
| `backed/cycles.csv` | 14 cycles with zero rear clearance |
| `sweep/cycles.csv` | 36 cycles across seven rear gaps, two placements and two drives, including eight support comparisons |
| `alignment.csv` | Minimum common slide interval at each skew and fit allowance |
| `rim.csv`, `rim-obstruction.csv` | 24 contact-order trials and 12 deliberate rim offsets |
| `asymmetric.csv` | 112 trials and eight obstruction controls. The `paired` column marks reruns without rim reaction |
| `asymmetric-variations.csv` | Six pressure and support scenarios with 64 trials each |

For a numerical sensitivity check, run `python Source/grid_flex.py --divisions 8 --step .0125 --out build/flex-check`. The solver checks compliance symmetry, left/right response, optimisation residuals and removal of the pressing force. Numerical agreement cannot validate the assumed physical properties.
