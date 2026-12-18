# Fitting the case to a 6 × 6 openGrid Full panel

**Test the empty tray first.** If the bare insert seats but the assembled case misses the lower catches, check the approach, panel movement and rim clearance separately. The [mounting instructions](README.md#test-the-opengrid-insert) show how to engage the directional pair first.

1. Use the same four cells for both tests. Point the arrow towards Ethernet. Check the flange lies flat, both side clips return and no screw head stands proud.
2. Start with the USB end tilted out about 20°. Hook both top snaps together. Let the case rise slightly, then ease off the upward pressure as the lower tips enter. If either corner binds, back off and square the case to the rows.
3. If the panel can bow, brace it beside the two lower cells and repeat. Keep the openings clear. On solid backing, try pressing directly on the insert from inside the empty tray, evenly over the lower pair.
4. Check for fused spring slots, rubbing on the rigid corners and high spots behind the panel. The tips have zero nominal clearance behind a 6.8 mm panel. Remove temporary supports and test each corner separately. Keep the case off the wall if any corner releases.

Count from the top left. These are the two central placements used in the simulations.

| Upper snaps | Lower snaps | Temporary supports |
| --- | --- | --- |
| Row 2, columns 3 and 4 | Row 4, columns 3 and 4 | Row 4, columns 2 and 5 |
| Row 3, columns 3 and 4 | Row 5, columns 3 and 4 | Row 5, columns 2 and 5 |

## Case clearance

The [STEP check](Source/check_fit.py) reproduces a collision between the Ethernet rim and a flat panel when the tray back is flush with the snap roots at 20° tilt. The [one-piece insert](CAD/03_Grid.step) raises both rows on integral 3 mm pads. A recessed 1.6 mm web stiffens the span between them. The case, side clips, screw seats and mounting pitch stay the same.

The tray extends 4.4 mm past the outside edge of the upper pad. With that edge against the panel, the clearance bound for the tray and lid is `3 cos(angle) − 4.4 sin(angle)` in millimetres. This uses the entire grid face as a plane, including areas outside the four sockets. The minimum over the 0–20° swing is **1.31 mm** at entry. The case sits **3 mm clear** when flat, with the lid 37.4 mm above the grid. This calculation assumes a rigid assembly and flat panel.

## Snap engagement

The gauges use the [nominal Full cell](https://github.com/morganp/OpenSCAD_opengrid#the-interface-in-numbers) and 28 mm pitch. Both upper snaps point towards Ethernet. Both lower snaps have four spring faces each.

- **Stock profiles.** The check subtracts the complete source mesh from each exported STEP snap and vice versa. Both differences must be below 0.00001 mm³. All four snaps seat in the nominal grid without overlap. Pulling out 0.8 mm gives contact on all four sides of each snap.
- **Upper pair.** The complete tips clear the grid at eight sampled approach depths at 20°. The standard corners and springs contact the grid as the case rolls flat. The [alignment check](Source/grid_alignment.py) samples 401 angles. With a fixed pivot the largest transverse overlap is 0.634 mm. Allowing a rise of up to 0.5 mm followed by recentring reduces it to 0.295 mm at the side springs and at most 0.281 mm at the corners. The model measures local overlap at each depth. It cannot establish how the snap and panel share that movement or how much force they need.
- **Lower pair.** The CAD swing excludes only the projecting spring bumps from the two 24.8 mm bodies. The shoulders clear on the sampled path, including a 0.2 mm rise at 4° tilt. At 4° with only 0.16 mm rise, or at 0.75° with 0.12 mm still held, both shoulders hit. Near 3.78° there is only about 0.08 mm of common vertical travel at the outer shoulders. A fixed 0.15° twist in the plane of the grid closes that window. These are diagnostic samples, not tolerances to aim for by hand.
- **Uneven rows.** With the lower row 1.2 mm closer or farther away, the case, pads and lower shoulders clear in sampled poses within 0.05 mm of lower pad contact. A simulated 0.8 mm pull gives interference at all four cells. This does not establish a fully flush seat on a warped panel.

The [slice check](Source/check_grid_slice.py) probes 61 layers of the saved placement, including the two side clips, both pads, both upper hooks and 14 snap spring slots. Slicer paths cannot reveal stringing, distortion, holding strength or fatigue.

## Panel movement during the lower press

The [press model](Source/grid_flex.py) starts with the upper pair already engaged. A pass requires all eight lower spring faces past the lips after release. Each column covers both placements. The drive stiffnesses and the 0.5 mm drive target beyond nominal seating are hypothetical and include elastic travel. Never force a print past its stops.

| Support and space behind the grid | 20 N/mm drive | 40 N/mm drive |
| --- | ---: | ---: |
| Flush solid backing | 2/2 | 2/2 |
| Raised corners, 0.25, 0.5, 1 or 1.5 mm gap (each) | 2/2 | 2/2 |
| Raised corners, 2 mm gap or unrestricted (each) | 0/2 | 2/2 |
| Two added side supports, 2 mm or unrestricted (each) | 2/2 | — |
| Corner cells held flat, 2 mm or unrestricted (each) | 2/2 | — |

All 14 separate flush-backing trials cleared. With space behind the grid, bow can absorb travel before the lower springs pass the lips. In the [USB rim model](Source/grid_rim.py), the closest clearance was 2.68 mm or more across 24 trials. The pad touched first in 20. Neither rim nor pad touched in the four misses.

The [off-centre model](Source/grid_asym.py) also allows twist. Excluding eight deliberate obstruction controls, both lower snaps cleared in 77 of 112 trials. The minimum rim clearance was about 1.97 mm. Removing the rim reaction resolved none of the 35 misses. These are sensitivity tests, not success probabilities. They show why extra case clearance alone cannot compensate for a moving panel or poor alignment.

The model represents a 168 × 168 × 6.8 mm panel as intersecting beams with torsion. It uses an example modulus of 1,610 MPa from the [Bambu PETG Translucent data sheet](https://store.bblcdn.com/s6/default/1331c568c30c46c89ec1e8fdfe50aec7/Bambu_PETG_Translucent_Technical_Data_Sheet.pdf#page=2), Poisson’s ratio 0.35, about 26 N/mm radial stiffness per spring and friction coefficient 0.15. Raised supports constrain the average motion of each supported cell and allow rocking. A loose spacer can behave differently. Upper contact during initial entry, hand alignment, print tolerances, material creep and retention under load need physical checks.

## Reproduce the checks

After [rebuilding the design](README.md#rebuild-the-design), run these commands from the repository root.

```sh
python Source/grid_alignment.py
python Source/grid_flex.py --sweep
python Source/grid_flex.py --backed
python Source/grid_flex.py
python Source/grid_rim.py
python Source/grid_rim.py --obstruction
python Source/grid_asym.py
```

Under `build/flex/`, `upper.csv` and `alignment.csv` cover directional contact and lower shoulder travel. The table uses `sweep/cycles.csv` (36 trials, 99 mm denotes unrestricted travel). The flush tests are in `backed/cycles.csv`. The default `cycles.csv` has 46 trials including support, parameter and lost-depth checks. See `rim.csv`, `rim-obstruction.csv` and `asymmetric.csv` for rim clearance and off-centre pressure.
