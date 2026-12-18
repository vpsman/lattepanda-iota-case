# LattePanda IOTA case

A single-colour PETG enclosure for the **LattePanda IOTA with the FIT1027 active cooler**. Mount it on 6.8 mm openGrid Full with Ethernet and the exhaust at the top. Power and reset sit recessed in the right wall.

[Illustrated build guide](Build_guide.pdf) · [Print projects](Bambu_Studio/) · [Printable STLs](Print/) · [STEP models](CAD/) · [Design prompt](PROMPT.md)

<p>
  <img src="Views/Recessed.png" width="46%" alt="Case with the spiral grille facing forward and Ethernet edge up">
  <img src="Views/Controls.png" width="52%" alt="Right edge with reset above power and engraved symbols on the lid">
</p>

The standard case measures **91.2 × 79 × 34.4 mm**. The DFR1250 tray adds 15 mm of depth. Both trays use the same Sweep lid and four-hole insert. The end views show the reference connectors and cooler.

## Choose a print project

For a complete standard case, **print plates 1 and 2** of one project. Choose how you want to mount it and whether you need the [two-post DC saddle](Twin_saddle.md). The last column gives the distance from the grid face to the standard lid.

| A1 mini project | Plate 1 · tray, lid and saddle | Plate 2 · openGrid insert | Depth |
| --- | --- | --- | ---: |
| [Straight entry](Bambu_Studio/IOTA_Case_Straight_A1_mini.3mf) | Single-post saddle | Press all four catches straight in | 36.4 mm |
| [Hook first](Bambu_Studio/IOTA_Case_A1_mini.3mf) | Single-post saddle | Hook the top, then swing in the bottom | 35.6 mm |
| [Two-post saddle](Bambu_Studio/IOTA_Case_Twin_Closed_A1_mini.3mf) | Closed hex sockets for posts about 4.76 mm across flats | Hook first | 35.6 mm |

Open the 3MF **as a project** in Bambu Studio. Use **Slice plate** and **Print plate** for each plate you need. The insert forms part of the floor and supports the standoffs. Fit it even when testing the case on a bench. The saddle is only needed for a lead through the opening below USB-C.

| Plate | Parts and print orientation | Estimated time | PETG |
| --- | --- | ---: | ---: |
| 1 | Standard tray open side up, single-post saddle flat, lid grille down | 3 h 46 min | 29.25 g |
| 1 | Standard tray, two-post saddle and lid in the same orientations | 3 h 50 min | 29.84 g |
| 2 | [Straight-entry insert](Print/03_Grid_Straight.stl), snaps up | 2 h 32 min | 22.39 g |
| 2 | [Hook-first insert](Print/03_Grid.stl), snaps up | 2 h 20 min | 20.71 g |
| 3 | DFR1250 tray open side up and four upright spacers | 3 h 01 min | 21.42 g |

- **DFR1250 expansion board** — Print plate 3, the lid from plate 1 and the insert from plate 2. Disable the standard tray and saddle on plate 1 before slicing. The expansion tray needs independent cable restraint.
- **Two-post saddle with straight entry** — Print plate 1 of the two-post project and the [straight-entry insert alone](Bambu_Studio/IOTA_Grid_Straight_Full_A1_mini.3mf).
- **Individual parts** — Use the [hook-first insert](Bambu_Studio/IOTA_Grid_Full_6_8_A1_mini.3mf), [straight-entry insert](Bambu_Studio/IOTA_Grid_Straight_Full_A1_mini.3mf) or [two-post saddle](Bambu_Studio/IOTA_Twin_Closed_A1_mini.3mf) project. For a spare lid, disable the tray and saddle on plate 1 and keep the lid in its saved position.

## Hardware

- **Both trays** — Four 18 mm M3 standoffs, board fasteners and a thin, blunt plastic pick for releasing the lid.
- **Standard tray** — Four M3 × 6 mm 90° countersunk screws. For an internal DC lead, add one 2.5 mm nylon cable tie and one saddle.
- **DFR1250 tray** — Four M3 × 20 mm screws, the four printed spacers and independent restraint for any internal DC lead.

Check [plug sizes](#ports-and-cooling) and, for the two-post saddle, [post width](Twin_saddle.md#check-the-hardware) before printing. Test the [lid](#check-the-lid-fit) and [grid mount](#test-the-opengrid-insert) on the empty tray before installing electronics.

## Print setup

The saved projects target a **Bambu Lab A1 mini**, the **0.4 mm nozzle**, **Bambu PETG Translucent** and a **textured PEI plate**. Confirm those choices before sending the print. One spool covers the whole case.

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

## Ports and cooling

- **Intake** — The 42 mm grille follows the 41.03 mm opening in [LattePanda’s FIT1027 model](https://github.com/LattePandaTeam/LattePanda-3D-Models/blob/master/LattePanda%20IOTA/FIT1027%20Active%20Cooler.stp). The solid centre measures 27 mm across to match the 26.97 mm motor face. Twelve swept ribs leave 83.6% of the ring between the motor and the intake lip open in projection. Actual cooling depends on the installed fan and case. The single 59.6 × 8.2 mm exhaust is unobstructed.
- **Lid clearance** — The 1.4 mm grille sits 0.95 mm above the FIT1027 intake rim and 1.55 mm above the modelled fan. The closest fixed step has 0.55 mm clearance. These are nominal CAD values with the standard hardware. Check that the lid seats freely without bowing or touching the cooler before applying power.
- **Flat ends** — The 0.9 mm end walls leave 0.50 mm of clearance at each end of the insert. The seam runs 24.8 mm above the back, leaving a 9.6 mm lid. The tray surrounds every port.
- **Port fit** — USB-A, HDMI, Ethernet and USB-C sit about 1.6–1.7 mm behind the exterior. Each window flares by 0.08 mm per edge. The HDMI divider is 4.84 mm wide at the mouth. The microSD and USB-C ports have separate openings. Leave the thin bridge above stacked USB intact. The relief behind it lets the board tilt past the rim.
- **Audio** — The 3.5 mm socket has a 5 mm outer barrel in the [reference model](CREDITS.md#lattepanda). It projects about 0.4 mm through a circular opening. Both trays have a 6.0 mm hole centred 0.05 mm above the barrel axis. The stepped opening model gives about 0.27 mm minimum clearance when you guide the jack just below centre and about 0.16 mm with no downward guidance. Print sag can reduce either margin.

<p>
  <img src="Views/Ports.png" width="49%" alt="Lower end with HDMI, single USB-A and stacked USB-A from left to right">
  <img src="Views/Ethernet.png" width="49%" alt="Upper end with exhaust, Ethernet, audio jack, card slot and USB-C">
</p>

**Check the first 2 mm behind the plug tip before printing.** The [fit checks](Source/check_fit.py) pass rounded slim plug bodies of 16 × 6.6 mm for HDMI, 13.9 × 6.9 mm for single USB-A, 13.7 × 6.8 mm per stacked USB-A, 16.8 × 13.4 mm for Ethernet and 10.6 × 5.2 mm for USB-C. Wide, flat shoulders can catch on the wall. A narrow neck needs to reach through it. See the [port views and gauge sizes](Build_guide.pdf#page=4).

## DC cable exit

For the **two-post saddle**, follow the [closed-hex installation steps](Twin_saddle.md#fit-the-saddle). Both saddles fit only the standard tray. Check polarity against the [IOTA power guide](https://docs.lattepanda.com/content/iota_edition/powering/) before applying power.

For the **single-post saddle**, use one **2.5 mm nylon cable tie** around the heat-shrunk pair. The saddle rests on the insert. Its tab fits the small slot under USB-C and its ring surrounds the corner post. A straight pull bears on the tray wall. Leave slack at the board connector and keep the sleeve clear of the USB-C socket. See [page 5](Build_guide.pdf#page=5).

<p>
  <img src="Views/Key.png" width="46%" alt="Saddle seated at the USB-C corner before installing the standoff">
  <img src="Views/Saddle.png" width="50%" alt="A tie through the printed saddle holds the flat cable with the head towards microSD">
</p>

1. Disconnect power. Complete [assembly step 1](#assemble-and-mount) first, including the empty-tray lid test and insert installation. Thread the tie through the saddle from the microSD side, leaving the loop open. Slide the small foot tab into the slot at floor level. Fit the USB-C corner standoff through the ring onto the insert and start its screw from below. The ring goes **around** the post. Use an M3 × 6 mm screw and an 18 mm standoff. Fit the remaining three standoffs.
2. Feed the assembled JST plug from outside through the empty USB-C window, wide edge parallel to the board. Lay the sleeved pair flat on the saddle. Allow enough slack to connect, tilt and later lift the board. Check the actual bend before tightening the tie.
3. Seat the tie head low on the microSD side. Snug the tie by hand over the sleeve and trim the tail flush. Avoid marking or flattening the insulation. With the board disconnected, pull gently on the outside lead. If the sleeve or wires slip, or the saddle lifts, stop and correct the fit.
4. Connect the fan and DC lead, then tilt the board in jack first. Check for clearance at the socket, the post and the tie head. The board should rest flat. For removal disconnect power, lift the board and unplug the lead. Remove the tie before withdrawing the cable.

**Fit limits.** The 11.30 × 5.92 mm window clears a 10.2 × 5.0 mm rectangular gauge. The 5.4 mm wide flat-bottomed extension was checked with a rounded 4.8 × 2.8 mm sleeve. The 7 mm ring was checked with a standoff measuring 6.5 mm across its widest points. Use a mini tie up to 1.1 mm thick with a head within 5 × 5 × 5.8 mm. Verify the physical fit before use. Pull resistance, cable flexibility and printed tolerances remain untested. The DFR1250 tray has a round cable exit and needs independent restraint.

## Test the openGrid insert

Disconnect power. Seat the insert from inside the empty tray, snaps through the floor and arrow towards Ethernet. Check that the flange sits flat, both side catches return and all four holes line up. Test the mount, remove it, then repeat with the posts fitted. Keep the case off the wall if any corner releases.

See [page 6 of the illustrated guide](Build_guide.pdf#page=6) to identify the two mounting methods. Both inserts have a 2.4 mm plate and two Full symmetric lower snaps with four spring slots and a removal notch on each. Each side clip deflects 0.46 mm when seated and needs another 0.66 mm of inward movement to clear the lip. The four screws clamp the corners.

### Straight-entry insert

The two upper catches each have a single flexible retaining face. Both rows stand on 2 mm pads. [CAD and flex checks](Grid_flex.md#straight-entry-insert) cover alignment and panel movement. Holding strength still needs a physical test.

1. Hold Ethernet up with the case parallel to the panel. Line up all four tips with the grid and keep the case edges square to the rows. A slight twist can bind the bottom pair even after the tips enter.
2. Press evenly over both rows, straight towards the panel. Keep pressure off the fan grille. If the panel bows away, support it beside the lower pair if accessible. If one corner stops, back off and realign all four tips before pressing again.
3. Support the case and check that all four corners hold before letting it carry weight. To remove it, support both ends and ease them straight out together.

### Hook-first insert

Look for two cross-shaped upper hooks. Both rows reach 6.8 mm into the grid. The upper hooks have a sloping heel, side guide and 0.14 mm of relief for the upward slide. The 1.2 mm pads space the tray off the grid. Two recessed ribs stiffen the span between rows.

1. Hold Ethernet up. On a grid mounted on spacers, try cells near a support or brace the panel from behind if accessible. Hold the USB edge about **16 mm away from the grid** (about 10°). Keep the lower pair clear while you insert both upper hooks just below their final position.
2. Slide the case upwards about **1 mm** to catch both upper lips. Guide the USB edge in until the lower tips enter. **Ease off the upward pressure** while supporting the weight. Let the case settle slightly as you press straight towards the grid over both lower snaps. If it stops, back off and realign. Avoid forcing it.
3. Release the pressure while supporting the case. Gently tug each corner separately. Both upper hooks and both lower snaps must hold without rocking or stress marks. Repeat after fitting the posts. Keep the case off the wall if any corner releases.
4. For removal, support the case, release the lower pair, tilt the USB edge out, then slide down to disengage the upper hooks.

If the lower snaps miss, test the empty tray in the same four cells as the bare insert. If the grid can bow, temporarily support it beside both lower snaps and repeat. Keep the openings clear and remove the supports before testing retention. On solid backing, try pressing directly on the insert from inside the empty tray above the lower pair. See the [flex and flush-wall tests](Grid_flex.md).

At 10° of tilt the lower tips clear a flat panel by **3.17 mm** while the upper hooks slide into place. At 6° the lower tips reach the grid too soon. The CAD checks sample entry, seating and withdrawal with parallel rows offset by 1.2 mm in either direction. A lower row that stays 2 mm closer to the case can bind during the swing. If the panel bows, support it near the lower row or move to cells closer to a mount. These checks do not predict spring force, allowable flex or fatigue life. Test the empty tray on the mounted panel first.

### Swap the insert

1. Disconnect power and external cables. Take the case off the grid and [release the lid](#check-the-lid-fit). Undo the board fasteners. Lift the USB end first, disconnect the internal leads as you lift and ease the jack out of its opening.
2. Remove the four countersunk screws from underneath and lift out the standoffs. Free the DC saddle or expansion board and spacers if fitted. Keep the hardware in order. Press both side clips inward and lift the insert out from inside the tray.
3. Seat the chosen insert from inside, arrow towards Ethernet. Check that both clips return, the plate sits flat and all four holes line up. Check the fit on the grid with the empty tray, then [refit the hardware, board and lid](#assemble-and-mount) and repeat the button, lid and fan checks.

## Assemble and mount

1. Disconnect power. [Test the lid on the empty tray](#check-the-lid-fit), remove it and [fit and test the insert](#test-the-opengrid-insert). Take the tray off the panel before fitting the posts.
2. Choose the hardware for your tray before installing the 18 mm standoffs.
   - **Standard tray** — For internal DC power, [fit the saddle before the corner post](#dc-cable-exit). Start four M3 × 6 mm 90° countersunk screws from underneath into the standoffs on the insert ears.
   - **DFR1250 tray** — Remove the spacer brims. Place two 13.4 mm spacers under the 1.6 mm expansion board on the HDMI and USB-C side and two 15 mm spacers opposite. Use M3 × 20 mm screws through the stack and verify thread engagement in the standoffs. Check the ribbon and populated SSD separately. This tray needs its own cable restraint.
3. With all four posts in place, connect the fan and any internal DC lead. Point the fins towards Ethernet. Raise the USB end about 16°, guide the jack just below the centre of its hole and gently lower the USB end while guiding the board towards Ethernet. If the jack catches, withdraw the board and check the upper edge of the round opening for sag. Lightly remove any stray plastic with the electronics out. Never force the tilt. Align the mounting holes and secure the board. Tighten evenly by hand. The lid needs no screws.
4. With Ethernet up, the lower right pad is **power** and the upper pad is **reset**. They sit 0.50 and 0.76 mm below the wall, respectively. Try a normal grip, then press each pad separately. Both should spring back freely. Stop and check alignment if a switch clicks under a normal grip or stays pressed.
5. Align the lid exhaust with Ethernet. [Repeat the lid tests with the board installed](#check-the-lid-fit), repeat the button check and verify fan clearance. Follow the mounting steps for the [straight-entry insert](#straight-entry-insert) or [hook-first insert](#hook-first-insert) and support the tray during removal.

**Screw heads** — The 90° countersinks have 6.2 mm mouths. Ideal 5.4–6.0 mm heads sit 0.40–0.10 mm below the surface. Real screw rims vary. Tighten evenly by hand and check that the ears clamp before the screws bottom out. Stop if the plastic whitens or a head stands proud.

## Check the lid fit

Four hooks catch under 7.6 mm flat ledges with **0.82 mm of overlap** after 0.20 mm of lift. Two centre springs pull the seam closed. Eight tray guides engage 3.2 mm into lid pockets with 0.18 mm clearance per face. Each hook has a 0.40 mm slot on either side so it can flex independently. See the [release slots and cutaway](Build_guide.pdf#page=3).

Try this first with an empty tray, then repeat with the board installed. Keep power disconnected and support the tray on a bench.

1. Check that all four hooks flex independently before assembly. Remove any stringing. Stop if a hook is fused to its neighbour. Align the lid exhaust with Ethernet. Line up both end keys and all eight side guides. Lower the lid squarely. Press the rim above each opposing pair of locks and the two centre springs. Keep pressure off the face and grille. Confirm a hook is visible through every release slot. If a slot looks empty, release latched hooks with a plastic pick as described in steps 3–4 below. Reseat once. Stop if any slot still looks empty.
2. Check that the seam is closed all the way around. Press opposite corners in turn and check for rocking or sliding. Grip both long walls near the seam at each pair of hooks and at the centre. Check that squeezing does not lift the lid or release a corner. Hold the tray down and gently lift the rim beside the USB-end hook pair, then the Ethernet-end pair. Keep clear of the release slots. Neither pair should let go.
3. To open the lid, remove the case from the grid and unplug cables. Start at the USB end. Push a thin, blunt plastic pick straight into a short horizontal slot just below the seam. Press only until the hook clears, then gently lift that corner. Stop if a hook binds or shows white stress marks. A thin plastic shim at the seam can keep it from catching again.
4. Release the opposite USB-end hook, then the two nearer Ethernet. Lift the lid evenly past the centre springs. If it resists, recheck the four slots. Prying at a seam notch alone can damage a locked hook.

Use firm, steady pressure and check that each hook springs back when you remove the pick. Never force a stuck hook. Inspect the roots of all four hooks and both centre springs. Stop immediately if any bind, crack, turn white or fail to return. If the first cycle goes smoothly, inspect all six roots again after 5–10 opening and closing cycles. If the lid comes loose, [report the fit](https://github.com/vpsman/lattepanda-iota-case/issues/new) with the tray type, affected edge, PETG brand, nozzle temperature and print orientation. Include how many cycles you tried and whether each pair resisted lifting, released easily with the pick and returned fully.

## Rebuild the design

From the repository root, use Python 3.13 to generate all nine parts and check their fit. Generated files go in `build/`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r Source/requirements.txt
python Source/sweep.py Tray Lid Grid Straight Expansion Twin
python Source/check_fit.py
python Source/check_straight.py
python Source/check_twin.py
```

With no arguments, [sweep.py](Source/sweep.py) builds the seven parts in `Tray Lid Grid Expansion`. The tray job includes the single-post saddle. The expansion job includes both spacer sizes. STEP files use assembly coordinates with +X towards Ethernet. Raise the lid by 15 mm for the expansion assembly. STLs use print coordinates.

[project.py](Source/project.py) reads the rebuilt STLs, checks that the parts fit on the bed and writes new meshes and thumbnails using the [hook-first project](Bambu_Studio/IOTA_Case_A1_mini.3mf) as its settings and placement template.

| To package | Run |
| --- | --- |
| Hook-first case | `python Source/project.py` |
| Straight-entry case | `python Source/project.py --straight` |
| Case with two-post saddle | `python Source/project.py --twin` |
| Hook-first insert | `python Source/project.py --grid-only` |
| Straight-entry insert | `python Source/project.py --straight-only` |
| Two-post saddle | `python Source/project.py --twin-only` |
| Centred spare lid | `python Source/project.py --lid-only` |

See [credits and dependencies](CREDITS.md) for the [snap meshes and OpenSCAD source](Source/snaps/) and [grid fit tests](Grid_flex.md) for the simulation commands. Slice the projects in Bambu Studio after each rebuild, then [check the toolpaths](#check-a-bambu-studio-slice).

The three complete projects, two standalone inserts, standalone two-post saddle and spare lid have been sliced in Bambu Studio. The CAD checks verify that a straight lift encounters the flat stops and a depressed hook clears them. They also check the guide faces, switch gaps, pick access, the insert’s straight drop, sampled angled board entry, latch engagement, the jack, four head sizes, standoff clearance and straight and flared cable housings. They do not predict print tolerances, grip force, fatigue or cooling performance.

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

The original case code, designs and documentation are available under the [MIT licence](LICENSE). The openGrid libraries and snap geometry retain their [CC BY 4.0 terms and attribution](CREDITS.md#opengrid).
