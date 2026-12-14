# Vane 10 Sweep R4

A thin, single-colour case for the **LattePanda IOTA and FIT1027 active cooler**. The cooler exhaust opens directly upward. Two recessed fingertip buttons sit in the sidewall, and a removable insert mounts the case on standard 6.8 mm openGrid.

[Download the Bambu Studio project](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) · [Illustrated assembly guide](Build_guide.pdf) · [Printable STLs](Print/) · [STEP models](CAD/) · [Design prompt](PROMPT.md)

<p>
  <img src="Views/Recessed.png" width="46%" alt="Vane 10 with the spiral grille facing forward and Ethernet edge up">
  <img src="Views/Controls.png" width="52%" alt="Right edge with reset above power and engraved symbols on the lid">
</p>

The standard case measures **91.2 × 79 × 35.4 mm** above the grid. The end views include the reference connectors and cooler. The other CAD views show the printed parts. The project has passed digital geometry and slicing checks.

> **Print both R4 parts on plate 1.** Keep your four-hole openGrid insert. Earlier lids and trays have different end dimensions. Try the locks on the empty case before fitting the board. Physical retention remains to be verified in [issue #2](https://github.com/vpsman/lattepanda-iota-case/issues/2).

## Choose the plates

Open the [3MF](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) **as a project** in Bambu Studio. Use **Slice plate** and **Print plate** for the plates you need.

| Plate | Parts | Estimated time | PETG |
| --- | --- | ---: | ---: |
| 1 | Standard tray with integrated buttons and Sweep lid | 3 h 19 min | 25.92 g |
| 2 | Removable standard openGrid insert | 2 h 18 min | 20.15 g |
| 3 | Optional DFR1250 tray and four spacers | 2 h 49 min | 19.81 g |

- **New standard build** — print plates 1 and 2.
- **Already have the Vane 08 insert** — print plate 1 only. The compatible insert has four corner screw holes and an arrow.
- **DFR1250 build** — print plate 3, the lid from plate 1 and the insert from plate 2 if needed. In Bambu Studio, disable the standard tray on plate 1 before slicing. Plate 3 replaces that tray.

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

Four hooks snap under flat ledges in the tray. A straight lift brings the faces together with **0.64 mm of nominal overlap** after 0.20 mm of travel. The sloped sides of each hook and two centre springs draw the lid down. Six tapered side keys and two end keys locate the halves. The release slots let you push each hook inward to clear the ledge. See the [cutaway on page 3](Build_guide.pdf#page=3).

## Insert, intake and cables

- **Insert** — The tray has deeper lips on its two catches. The four-hole Vane 08 insert and the current insert have identical geometry. Nominal spring deflection rises from 0.14 to 0.34 mm. The four screws still clamp the corners after assembly.
- **Intake** — The 42 mm grille follows the 41.03 mm opening in [LattePanda’s FIT1027 model](https://github.com/LattePandaTeam/LattePanda-3D-Models/blob/master/LattePanda%20IOTA/FIT1027%20Active%20Cooler.stp). The solid centre measures 27 mm across to match the 26.97 mm motor face. Twelve shorter swept ribs leave 83.6% of the ring between the motor and the intake lip open in projection. Actual cooling depends on the installed fan and case. The single 59.6 × 9.2 mm exhaust is unobstructed.
- **Flat ends** — Both port faces and all four corners moved in by 1.4 mm from R3. The 0.9 mm end walls leave 0.50 mm per end for the existing insert. The seam runs 24.8 mm above the back, leaving a 10.6 mm lid. The tray surrounds every port, including a closed circle for the jack.
- **Port fit** — USB-A, HDMI, Ethernet and USB-C sit about 1.6–1.7 mm behind the exterior. Each window flares by 0.08 mm per edge. The HDMI divider is 4.84 mm wide at the mouth. The microSD and USB-C ports have separate openings. Leave the thin bridge above stacked USB intact. The relief behind it lets the board tilt past the rim.
- **Audio** — The 3.5 mm socket has a 5 mm outer barrel in the [reference model](CREDITS.md#lattepanda). It projects about 0.4 mm through a 5.9 mm hole.

<p>
  <img src="Views/Ports.png" width="49%" alt="Lower end with HDMI, single USB-A and stacked USB-A from left to right">
  <img src="Views/Ethernet.png" width="49%" alt="Upper end with exhaust, Ethernet, audio jack, card slot and USB-C">
</p>

**Check the first 2 mm behind the plug tip before printing.** The [fit checks](Source/check_fit.py) pass rounded slim plug bodies of 16 × 6.6 mm for HDMI, 13.9 × 6.9 mm for single USB-A, 13.7 × 6.8 mm per stacked USB-A, 16.8 × 13.4 mm for Ethernet and 10.6 × 5.2 mm for USB-C. The larger flat shoulders used for R3 do hit these tighter openings. The same cable can work if its narrow neck reaches through the wall. See the [port views and gauge sizes](Build_guide.pdf#page=4).

## Assemble and mount

1. Disconnect power. Seat the insert from inside the tray with its snaps facing through the floor and its arrow towards Ethernet. Guide both spring tabs inwards if needed. Check that both catches return, the flange sits flat and all four holes line up. Test on the grid with the tray empty before fitting the electronics.
2. Start the four M3 × 6 mm 90° countersunk screws from underneath into the 18 mm standoffs on the insert ears. For the checked entry path, the standoffs sit in the tray before the board goes in. Connect the fan with the fins towards Ethernet. Raise the USB end about 16°, slide the jack into its hole and gently lower the USB end while guiding the board towards Ethernet. Stop if it catches. Align the mounting holes and secure the board. Tighten evenly by hand. The lid needs no screws.
3. With Ethernet up, the lower right pad is **power** and the upper pad is **reset**. They sit 0.50 and 0.76 mm below the wall, respectively. Try a normal grip, then press each pad separately. Both should spring back freely. Stop and check alignment if a switch clicks under a normal grip or stays pressed.
4. Align the exhaust with Ethernet. [Check the lid fit](#check-the-lid-fit), repeat the button check and verify fan clearance. To mount, engage the two upper hooks first, then the lower springs. Support the tray when releasing the lower springs.

**Smaller screw heads** — The 90° seats now start at 6.2 mm instead of 6.6 mm. The taper leaves 0.20 mm more plastic all around each hole. The M3 shank and the insert are unchanged. Ideal 5.4–6.0 mm heads sit 0.40–0.10 mm below the surface. Real screw rims vary. Tighten evenly by hand and check that the ears clamp before the screws bottom out. Stop if the plastic whitens or a head stands proud.

The optional tray adds 15 mm for a DFR1250. Remove the spacer brims. The two 13.4 mm spacers sit under the 1.6 mm expansion board on the HDMI and USB-C side. The two 15 mm spacers go opposite. Verify M3 × 20 mm screw engagement. The design accounts for the bare expansion board outline. Check the ribbon and populated SSD separately.

## Check the lid fit

Try this first with an empty tray, then repeat with the board installed. Keep power disconnected and support the tray on a bench.

1. Align the exhaust and the tapered keys. Press the rim above each opposing pair of locks and the two centre springs. Confirm a hook is visible through every release slot. Keep pressure off the face and grille.
2. Check that the seam is closed all the way around. Press opposite corners in turn and check for rocking or sliding. A light lift at an edge away from the release notches should leave the lid seated.
3. To open the lid, remove the case from the grid and unplug cables. Start at the USB end. Push a thin, blunt plastic pick straight into a short horizontal slot just below the seam. Press the hook inward about 1 mm and gently lift that corner. A thin plastic shim at the seam can keep it from catching again.
4. Release the opposite USB-end hook, then the two nearer Ethernet. Lift the lid evenly past the centre springs. If it resists, recheck the four slots. Prying at a seam notch alone can damage a locked hook.

If a corner springs back, the plastic whitens or a catch binds, stop and check for print debris and alignment. Please report the result in [issue #2](https://github.com/vpsman/lattepanda-iota-case/issues/2) with the tray version and affected edge.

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

- [sweep.py](Source/sweep.py) generates all six unique solids. For a partial rebuild, pass one or more of `Tray`, `Lid`, `Grid` and `Expansion`. The expansion job includes both spacer sizes. STEP uses assembly coordinates with +X towards Ethernet. Raise the lid by 15 mm for the expanded assembly. STL uses print coordinates.
- [project.py](Source/project.py) reads the complete set of rebuilt STLs and uses the checked-in 3MF as the template for Bambu settings and placement. It updates meshes and thumbnails in `build/IOTA_Vane_10_A1_mini.3mf`. Use `python Source/project.py --lid-only` for a centred spare lid only if you already have an R4 tray. Review the plates and slice again after edits.
- [Source/snaps](Source/snaps/) contains the two matching 6.8 mm input meshes and their OpenSCAD source. The Python build uses those meshes directly. See [credits and dependencies](CREDITS.md) for source details.

Bambu Studio 02.09.02.65 sliced all three plates and the separate lid build. The CAD checks verify that a straight lift encounters the flat stops and a depressed hook clears them. They also check pick access, the insert’s straight drop, sampled angled board entry, latch engagement, the jack, four head sizes, standoff clearance and straight and flared cable housings. They do not predict print tolerances, grip force, fatigue or cooling performance.

## Licence

The original Vane 10 code, designs and documentation are available under the [MIT licence](LICENSE). The openGrid libraries and snap geometry retain their [CC BY 4.0 terms and attribution](CREDITS.md#opengrid).
