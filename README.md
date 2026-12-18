# Vane 10 Sweep R4.3

A thin, single-colour case for the **LattePanda IOTA and FIT1027 active cooler**. The cooler exhaust opens directly upward. Two recessed fingertip buttons sit in the sidewall, and a removable insert mounts the case on standard 6.8 mm openGrid.

[Bambu Studio, hook-first](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) · [Bambu Studio, straight entry](Bambu_Studio/IOTA_Vane_10_Straight_A1_mini.3mf) · [Illustrated assembly guide](Build_guide.pdf) · [Printable STLs](Print/) · [STEP models](CAD/) · [Design prompt](PROMPT.md)

<p>
  <img src="Views/Recessed.png" width="46%" alt="Vane 10 with the spiral grille facing forward and Ethernet edge up">
  <img src="Views/Controls.png" width="52%" alt="Right edge with reset above power and engraved symbols on the lid">
</p>

The standard case measures **91.2 × 79 × 34.4 mm**. With the hook-first insert, the lid sits **35.6 mm above the grid face**. The end views include the reference connectors and cooler. The other CAD views show the printed parts. The project has passed digital geometry and slicing checks.

> **Print plate 1 for the standard case.** Reuse your four-hole openGrid insert if it seats securely. If the lower snaps refuse to click after the upper hooks engage, see the [straight-entry replacement](#straight-entry-replacement). If you have an R4.1 or R4.2 tray and the jack fits, print just the R4.3 lid. The only change to the tray since R4.2 is a slightly larger round jack opening. The DC saddle needs the R4.2 or R4.3 standard tray.
>
> The R4.3 lid sits 1 mm lower. Replace the earlier R4.1 lid because its USB-end hooks can fuse to the guides. R4 and older lids lack the matching guide pockets. Try the locks on the empty tray before fitting the board. The printed R4.3 lid and tray now clip together snugly after the [loose fit reported in #2](https://github.com/vpsman/lattepanda-iota-case/issues/2).

> **Closed-hex saddle option** — [Download all three plates with the two-post saddle](Bambu_Studio/IOTA_R4_3_Twin_Closed_A1_mini.3mf). Plate 1 takes about 3 h 50 min and 29.84 g. The two 4.90 mm sockets target posts measuring about 4.76 mm across flats. See the [fit and installation instructions](Twin_saddle.md) before printing.

## Choose the plates

Open the [hook-first 3MF](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) **as a project** in Bambu Studio. Use **Slice plate** and **Print plate** for the plates you need.

| Plate | Parts | Estimated time | PETG |
| --- | --- | ---: | ---: |
| 1 | Standard tray, DC saddle and Sweep lid | 3 h 46 min | 29.25 g |
| 2 | Hook-first openGrid Full insert, 6.8 mm lower snaps | 2 h 20 min | 20.71 g |
| 3 | Optional DFR1250 tray and four spacers | 3 h 01 min | 21.42 g |

- **New standard build** — print plates 1 and 2.
- **Already have a Vane 08 insert that fits the grid** — print plate 1 only. The compatible insert has four corner screw holes and an arrow.
- **Lid only** — On plate 1, disable the standard tray and DC saddle in Bambu Studio. Leave the lid grille down in its saved position, then slice and print plate 1.
- **DFR1250 build** — print plate 3, the lid from plate 1 and the insert from plate 2 if needed. In Bambu Studio, disable the standard tray and DC saddle on plate 1 before slicing. Plate 3 replaces that tray.

## Print setup

The saved project targets a **Bambu Lab A1 mini**, the **0.4 mm nozzle**, **Bambu PETG Translucent** and a **textured PEI plate**. Confirm those choices before sending the print. One spool covers the whole case.

| Setting | Saved value |
| --- | --- |
| Nozzle and bed | 250 °C on layer one, then 245 °C. Bed at 70 °C throughout |
| Layers | Fixed 0.20 mm including layer one |
| Case walls | Classic, 3 loops, 0.45 mm inner and outer lines |
| Speeds | 22 mm/s on layer one, 25 mm/s outer walls, 30 mm/s inner walls and fill |
| Case fill | 100% aligned rectilinear at 0° with zero separate top and bottom shell layers |
| Insert override | 25% grid fill, 5 top and 3 bottom layers, 0.42 mm outer lines |
| Adhesion | No supports. Only the four small spacers have brims |

**Keep 100% fill and zero separate shell layers together on the case.** They produce four aligned solid layers across the 0.8 mm face. The engraved areas keep 1 mm of stock before engraving. Broad side panels are 0.86 mm thick. The 1.4 mm grille is integral to the lid. Expect a frosted finish on the bed-facing surface.

## How the lid locks

Four hooks snap under 7.6 mm wide flat ledges. After 0.20 mm of lift the hooks have **0.82 mm of nominal overlap**, up from 0.64 mm in R3.1 and R4. The sloped sides and two centre springs draw the lid down. Each hook can be released with a thin plastic pick through its own slot. See the [cutaway on page 3](Build_guide.pdf#page=3).

Eight short tongues on the tray engage 3.2 mm into pockets in the lid. Two tongues flank each hook, so squeezing either long wall loads both halves together. Each guide has 0.18 mm lateral clearance per face. Separate 0.40 mm slots on either side of each hook let its spring flex independently of the guide blocks.

Recesses at the four hook roots recover 0.60 mm of flex length and leave 1.20 mm of roof. The distance from the end of the root taper to the bearing face is 10.1 mm, down from 10.5 mm on R4.1. Each spring leaf tapers from 1.66 mm at the root to 1.20 mm near the shoulder. The thinner leaves should take less force to release, but they may also flex out of engagement more easily under a lifting load. The flat ledges and 0.82 mm overlap stay the same. The two centre springs may feel stiffer on this lower lid. Check both hook pairs for lift and squeeze resistance on your print. The thicker band above the vents and the guide supports reduce flex locally while leaving room for the switch pads and the four-hole insert. Port positions, seam height and footprint are unchanged from R4.

## Insert, intake and cables

- **Insert** — The Vane 08 four-hole insert still fits. The revised insert extends each side tooth by 0.12 mm to grip the tray more firmly. Nominal seated deflection rises from 0.34 to 0.46 mm per spring. Each tooth still needs another 0.66 mm of inward movement to clear the lip. The four screws clamp the corners after assembly.
- **Intake** — The 42 mm grille follows the 41.03 mm opening in [LattePanda’s FIT1027 model](https://github.com/LattePandaTeam/LattePanda-3D-Models/blob/master/LattePanda%20IOTA/FIT1027%20Active%20Cooler.stp). The solid centre measures 27 mm across to match the 26.97 mm motor face. Twelve shorter swept ribs leave 83.6% of the ring between the motor and the intake lip open in projection. Actual cooling depends on the installed fan and case. The single 59.6 × 8.2 mm exhaust is unobstructed.
- **Lid clearance** — The 1.4 mm grille sits 0.95 mm above the FIT1027 intake rim and 1.55 mm above the modelled fan. The closest fixed step has 0.55 mm clearance. These are nominal CAD values with the standard hardware. Check that the lid seats freely without bowing or touching the cooler before applying power.
- **Flat ends** — Both port faces and all four corners moved in by 1.4 mm from R3. The 0.9 mm end walls leave 0.50 mm per end for the existing insert. The seam runs 24.8 mm above the back, leaving a 9.6 mm lid. The tray surrounds every port, including a closed circle for the jack.
- **Port fit** — USB-A, HDMI, Ethernet and USB-C sit about 1.6–1.7 mm behind the exterior. Each window flares by 0.08 mm per edge. The HDMI divider is 4.84 mm wide at the mouth. The microSD and USB-C ports have separate openings. Leave the thin bridge above stacked USB intact. The relief behind it lets the board tilt past the rim.
- **Audio** — The 3.5 mm socket has a 5 mm outer barrel in the [reference model](CREDITS.md#lattepanda). It projects about 0.4 mm through a circular opening. Both R4.3 trays keep the bottom edge in place and increase the diameter from 5.9 to 6.0 mm. This raises the first layer spanning the hole by 0.20 mm. The stepped opening model gives about 0.27 mm minimum clearance when you guide the jack just below centre and about 0.16 mm with no downward guidance. Print sag can reduce either margin. Keep an earlier tray if the jack already fits.

<p>
  <img src="Views/Ports.png" width="49%" alt="Lower end with HDMI, single USB-A and stacked USB-A from left to right">
  <img src="Views/Ethernet.png" width="49%" alt="Upper end with exhaust, Ethernet, audio jack, card slot and USB-C">
</p>

**Check the first 2 mm behind the plug tip before printing.** The [fit checks](Source/check_fit.py) pass rounded slim plug bodies of 16 × 6.6 mm for HDMI, 13.9 × 6.9 mm for single USB-A, 13.7 × 6.8 mm per stacked USB-A, 16.8 × 13.4 mm for Ethernet and 10.6 × 5.2 mm for USB-C. The larger flat shoulders used for R3 do hit these tighter openings. The same cable can work if its narrow neck reaches through the wall. See the [port views and gauge sizes](Build_guide.pdf#page=4).

## DC cable exit

> **Two-post version** — Follow the [closed-hex saddle instructions](Twin_saddle.md#fit-the-saddle) instead of the single-post steps below.

For the **standard R4.2 or R4.3 tray**, use the printed saddle and one **2.5 mm nylon cable tie** around the heat-shrunk pair. The saddle rests on the insert. Its tab fits the small slot under USB-C and its ring surrounds the corner post. A straight pull bears on the tray wall. Leave slack at the board connector and keep the sleeve clear of the USB-C socket. See [page 5](Build_guide.pdf#page=5).

<p>
  <img src="Views/Key.png" width="46%" alt="Saddle seated at the USB-C corner before installing the standoff">
  <img src="Views/Saddle.png" width="50%" alt="A tie through the printed saddle holds the flat cable with the head towards microSD">
</p>

1. Disconnect power. Complete [assembly step 1](#assemble-and-mount) first, including the empty-tray lid test and insert installation. Thread the tie through the saddle from the microSD side, leaving the loop open. Slide the small foot tab into the slot at floor level. Fit the USB-C corner standoff through the ring onto the insert and start its screw from below. The ring goes **around** the post. Keep the original screw and standoff lengths. Fit the remaining three standoffs.
2. Feed the assembled JST plug from outside through the empty USB-C window, wide edge parallel to the board. Lay the sleeved pair flat on the saddle. Allow enough slack to connect, tilt and later lift the board. Check the actual bend before tightening the tie.
3. Seat the tie head low on the microSD side. Snug the tie by hand over the sleeve and trim the tail flush. Avoid marking or flattening the insulation. With the board disconnected, pull gently on the outside lead. If the sleeve or wires slip, or the saddle lifts, stop and correct the fit.
4. Connect the fan and DC lead, then tilt the board in jack first. Check for clearance at the socket, the post and the tie head. The board should rest flat. For removal disconnect power, lift the board and unplug the lead. Remove the tie before withdrawing the cable.

**Fit limits.** The 11.30 × 5.92 mm window clears a 10.2 × 5.0 mm rectangular gauge. The 5.4 mm wide flat-bottomed extension was checked with a rounded 4.8 × 2.8 mm sleeve. The 7 mm ring was checked with a standoff measuring 6.5 mm across its widest points. Use a mini tie up to 1.1 mm thick with a head within 5 × 5 × 5.8 mm. Verify the physical fit before use. Pull resistance, cable flexibility and printed tolerances remain untested. The separate DFR1250 tray retains the R4.1 round seat and needs independent cable restraint.

The [FIT0903 photo](https://dfimg.dfrobot.com/enshop/FIT0903/FIT0903_Main_01.jpg) shows two leads. The [IOTA power guide](https://docs.lattepanda.com/content/iota_edition/powering/) describes parallel contact pairs on the board. Check polarity before applying power.

## Test the openGrid insert

### Straight-entry replacement

If the bare insert fits but the lower pair misses with the case attached, print **only** the [straight-entry A1 mini project](Bambu_Studio/IOTA_Grid_Straight_Full_A1_mini.3mf) or [03_Grid_Straight.stl](Print/03_Grid_Straight.stl) with the snaps up. The saved PETG slice takes about 2 h 32 min and 22.39 g. The [complete straight-entry project](Bambu_Studio/IOTA_Vane_10_Straight_A1_mini.3mf) includes this insert on **plate 2** alongside the standard case on plate 1 and the optional DFR1250 parts on plate 3. The original standard and two-post projects still use the hook-first insert.

The two upper catches each have one flexible retaining face. This lets all four tips enter together without the upward slide and swing. Both lower snaps retain the complete 6.8 mm Full profile. The 2 mm pads give the USB rim another 0.8 mm of clearance and put the lid 36.4 mm above the grid. The 2.4 mm plate, side clips, screw seats and arrow fit the existing case.

#### Swapping the insert in an assembled case

1. Disconnect power and external cables. Take the case off the grid and [release the lid](#check-the-lid-fit). Undo the board fasteners. Lift the USB end first, disconnect the internal leads as you lift and ease the jack out of its opening.
2. Remove the four countersunk screws from underneath and lift out the standoffs. Free the DC saddle or expansion board and spacers if fitted. Keep the hardware in order. Press both side clips inward and lift the old insert out from inside the tray.
3. Seat the replacement from inside, arrow towards Ethernet. Check that both clips return, the plate sits flat and all four holes line up. Check the fit on the grid with the empty tray, then [refit the hardware, board and lid](#assemble-and-mount) and repeat the button, lid and fan checks.

#### Mounting the straight-entry insert

1. Hold Ethernet up with the case parallel to the panel. Line up all four tips with the grid and keep the case edges square to the rows. A slight twist can bind the bottom pair even after the tips enter. Skip the hook-first slide and swing in the assembly guide.
2. Press evenly over both rows, straight towards the panel. Keep pressure off the fan grille. If the panel bows away, support it beside the lower pair if accessible. If one corner stops, back off and realign all four tips before pressing again.
3. Support the case and check that all four corners hold before letting it carry weight. To remove it, support both ends and ease them straight out together.

The replacement has passed [digital checks](Grid_flex.md#straight-entry-replacement) only. Its holding strength is unverified. A flexible panel can still move away before the catches seat.

### Hook-first insert

For standard 6.8 mm openGrid, use the [hook-first insert only](Bambu_Studio/IOTA_Grid_Full_6_8_A1_mini.3mf), plate 2 of the standard or two-post project, or the [STL](Print/03_Grid.stl) with the snaps up. Keep the existing tray, lid and hardware. **Check the shape in the slicer.** Look for two cross-shaped upper hooks and two full-width lower snaps of equal height. Each lower snap has all four spring slots and the removal notch.

### Mount on the grid

1. Disconnect power and test with the empty tray. Seat the insert with the arrow pointing towards Ethernet. Check that the flange sits flat, both side catches return and all four holes line up.
2. Hold Ethernet up. On a grid mounted on spacers, try cells near a support or brace the panel from behind if accessible. Hold the USB edge about **16 mm away from the grid** (about 10°). Keep the lower pair clear while you insert both upper hooks just below their final position.
3. Slide the case upwards about **1 mm** to catch both upper lips. Guide the USB edge in until the lower tips enter. **Ease off the upward pressure** while supporting the weight. Let the case settle slightly as you press straight towards the grid over both lower snaps. If it stops, back off and realign. Avoid forcing it.
4. Release the pressure while supporting the case. Gently tug each corner separately. Both upper hooks and both lower snaps must hold without rocking or stress marks. Repeat after fitting the posts. Keep the case off the wall if any corner releases.
5. For removal, support the case, release the lower pair, tilt the USB edge out, then slide down to disengage the upper hooks.

If the lower snaps miss, test the empty tray in the same four cells as the bare insert. If the grid can bow, temporarily support it beside both lower snaps and repeat. Keep the openings clear and remove the supports before testing retention. On solid backing, try pressing directly on the insert from inside the empty tray above the lower pair. See the [flex and flush-wall tests](Grid_flex.md).

Both rows reach 6.8 mm into the grid. The lower snaps use the original Full symmetric profile unchanged. Only the upper hooks have a modified profile, with a sloping heel, side guide and 0.14 mm of additional clearance for the upward slide. The 1.2 mm pads space the tray off the grid. Two recessed ribs stiffen the span between rows.

At 10° of tilt the lower tips clear a flat panel by **3.17 mm** while the upper hooks slide into place. At 6° the lower tips reach the grid too soon. The CAD checks sample entry, seating and withdrawal with parallel rows offset by 1.2 mm in either direction. A lower row that stays 2 mm closer to the case can bind during the swing. If the panel bows, support it near the lower row or move to cells closer to a mount. These checks do not predict spring force, allowable flex or fatigue life. Test the empty tray on the mounted panel first.

## Assemble and mount

1. Disconnect power. [Test the R4.3 lid on the empty tray](#check-the-lid-fit), then remove the lid. Seat the insert from inside the tray with its snaps facing through the floor and its arrow towards Ethernet. Guide both spring tabs inwards if needed. Check that both catches return, the flange sits flat and all four holes line up. Test on the grid with the tray empty before fitting the electronics.
2. Choose the hardware for your tray before installing the 18 mm standoffs.
   - **Standard tray** — For internal DC power, [fit the saddle before the corner post](#dc-cable-exit). Start four M3 × 6 mm 90° countersunk screws from underneath into the standoffs on the insert ears.
   - **DFR1250 tray** — Remove the spacer brims. Place two 13.4 mm spacers under the 1.6 mm expansion board on the HDMI and USB-C side and two 15 mm spacers opposite. Use M3 × 20 mm screws through the stack and verify thread engagement in the standoffs. Check the ribbon and populated SSD separately. This tray needs its own cable restraint.
3. With all four posts in place, connect the fan and any internal DC lead. Point the fins towards Ethernet. Raise the USB end about 16°, guide the jack just below the centre of its hole and gently lower the USB end while guiding the board towards Ethernet. If the jack catches, withdraw the board and check the upper edge of the round opening for sag. Lightly remove any stray plastic with the electronics out. Never force the tilt. Align the mounting holes and secure the board. Tighten evenly by hand. The lid needs no screws.
4. With Ethernet up, the lower right pad is **power** and the upper pad is **reset**. They sit 0.50 and 0.76 mm below the wall, respectively. Try a normal grip, then press each pad separately. Both should spring back freely. Stop and check alignment if a switch clicks under a normal grip or stays pressed.
5. Align the lid exhaust with Ethernet. [Repeat the lid tests with the board installed](#check-the-lid-fit), repeat the button check and verify fan clearance. Follow the mounting steps for the [straight-entry replacement](#mounting-the-straight-entry-insert) or [hook-first insert](#mount-on-the-grid) and support the tray during removal.

**Smaller screw heads** — The 90° seats now start at 6.2 mm instead of 6.6 mm. The taper leaves 0.20 mm more plastic all around each hole. The M3 shank and the screw holes in the insert are unchanged. Ideal 5.4–6.0 mm heads sit 0.40–0.10 mm below the surface. Real screw rims vary. Tighten evenly by hand and check that the ears clamp before the screws bottom out. Stop if the plastic whitens or a head stands proud.

## Check the lid fit

Try this first with an empty tray, then repeat with the board installed. Keep power disconnected and support the tray on a bench.

1. Check that all four hooks flex independently before assembly. Remove any stringing. Stop if a hook is fused to its neighbour. Align the lid exhaust with Ethernet. Line up both end keys and all eight side guides. Lower the lid squarely. Press the rim above each opposing pair of locks and the two centre springs. Keep pressure off the face and grille. Confirm a hook is visible through every release slot. If a slot looks empty, release latched hooks with a plastic pick as described in steps 3–4 below. Reseat once. Stop if any slot still looks empty.
2. Check that the seam is closed all the way around. Press opposite corners in turn and check for rocking or sliding. Grip both long walls near the seam at each pair of hooks and at the centre. Check that squeezing does not lift the lid or release a corner. Hold the tray down and gently lift the rim beside the USB-end hook pair, then the Ethernet-end pair. Keep clear of the release slots. Neither pair should let go.
3. To open the lid, remove the case from the grid and unplug cables. Start at the USB end. Push a thin, blunt plastic pick straight into a short horizontal slot just below the seam. Press only until the hook clears, then gently lift that corner. Stop if a hook binds or shows white stress marks. A thin plastic shim at the seam can keep it from catching again.
4. Release the opposite USB-end hook, then the two nearer Ethernet. Lift the lid evenly past the centre springs. If it resists, recheck the four slots. Prying at a seam notch alone can damage a locked hook.

Use firm, steady pressure and check that each hook springs back when you remove the pick. Never force a stuck hook. Inspect the roots of all four hooks and both centre springs. Stop immediately if any bind, crack, turn white or fail to return. If the first cycle goes smoothly, inspect all six roots again after 5–10 opening and closing cycles. If the lid comes loose, [report the fit](https://github.com/vpsman/lattepanda-iota-case/issues/new) with the tray version, affected edge, PETG brand, nozzle temperature and print orientation. Include how many cycles you tried and whether each pair resisted lifting, released easily with the pick and returned fully.

## Rebuild the design

Use Python 3.13 from the repository root. The following commands write to `build/` and leave the supplied files intact.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r Source/requirements.txt
python Source/sweep.py
python Source/project.py
python Source/check_fit.py
```

Finish the rebuild by slicing the regenerated project in Bambu Studio and [checking the toolpaths](#check-a-bambu-studio-slice). Run the slice check after each re-slice of a lid, including a separate spare if you build one.

- [sweep.py](Source/sweep.py) generates seven unique solids. The standard tray job includes the single-post saddle. For the optional eighth solid and matching three-plate project, follow the [two-post rebuild steps](Twin_saddle.md#rebuild). For a partial rebuild, pass one or more of `Tray`, `Lid`, `Grid` and `Expansion`. The expansion job includes both spacer sizes. STEP uses assembly coordinates with +X towards Ethernet. Raise the lid by 15 mm for the expanded assembly. STL uses print coordinates.
- For the standalone [straight-entry STEP](CAD/03_Grid_Straight.step), STL and project, run `python Source/sweep.py Straight`, then `python Source/project.py --straight-only`. With the standard parts also built, use `python Source/project.py --straight` for the complete three-plate version. Run `python Source/check_straight.py` to check the rebuilt STEP against the existing case. See the [slice checks](#check-a-bambu-studio-slice) for the corresponding insert plate.
- [project.py](Source/project.py) reads the complete set of rebuilt STLs and uses the checked-in 3MF as the template for Bambu settings and placement. It updates meshes and thumbnails in `build/IOTA_Vane_10_A1_mini.3mf`. Use `python Source/project.py --grid-only` for the hook-first insert alone or `python Source/project.py --lid-only` for a centred spare lid if you already have an R4.1, R4.2 or R4.3 tray. Review the plates and slice again after edits.
- [Source/snaps](Source/snaps/) contains the two matching 6.8 mm input meshes and their OpenSCAD source. The Python build modifies the upper hooks, preserves the lower profiles and adds the pads and ribs. See [credits and dependencies](CREDITS.md) for source details.

Bambu Studio 02.09.02.65 sliced all 11 plates across the standard, two-post and straight-entry projects and both standalone inserts. The separate lid build also sliced successfully. The CAD checks verify that a straight lift encounters the flat stops and a depressed hook clears them. They also check the guide faces, switch gaps, pick access, the insert’s straight drop, sampled angled board entry, latch engagement, the jack, four head sizes, standoff clearance and straight and flared cable housings. They do not predict print tolerances, grip force, fatigue or cooling performance.

### Check a Bambu Studio slice

Export plain G-code with the saved placement, 0.20 mm layers and stock line widths. Keep arc fitting off.

| Part | Project and plate | Command |
| --- | --- | --- |
| Straight-entry insert | Standalone straight-entry project, plate 1 | `python Source/check_straight.py --gcode path/to/plate_1.gcode` |
| Straight-entry insert | Complete straight-entry project, plate 2 | `python Source/check_straight.py --gcode path/to/plate_2.gcode` |
| Lid | Any three-plate case project, plate 1 | `python Source/check_slice.py path/to/plate_1.gcode` |
| Lid | Centred spare lid project, plate 1 | `python Source/check_slice.py path/to/plate_1.gcode --lid-only` |

Keep the straight-entry insert centred at X = 90 mm, Y = 90 mm with the Full lower snaps on the left of the plate. The checker uses the rebuilt STEP and checks the sliced pad outline and a lower snap crest before probing both side clips and all ten spring slots. The lid check verifies the lid placement and compares extrusion centre lines with the hook slots on the three recessed layers and the next 39 layers through the seam. It also checks for a printed edge on each side of each hook. Check the printed part separately for stringing or stuck hooks.

## Licence

The original Vane 10 code, designs and documentation are available under the [MIT licence](LICENSE). The openGrid libraries and snap geometry retain their [CC BY 4.0 terms and attribution](CREDITS.md#opengrid).
