# Vane 10 Sweep R2

A thin, single-colour case for the **LattePanda IOTA and FIT1027 active cooler**. The cooler exhaust opens directly upward. Two recessed fingertip buttons sit in the sidewall, and a removable insert mounts the case on standard 6.8 mm openGrid.

[Download the Bambu Studio project](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) · [Illustrated assembly guide](Build_guide.pdf) · [Printable STLs](Print/) · [STEP models](CAD/) · [Design prompt](PROMPT.md)

<p>
  <img src="Views/Recessed.png" width="46%" alt="Vane 10 with the spiral grille facing forward and Ethernet edge up">
  <img src="Views/Controls.png" width="52%" alt="Right edge with reset above power and engraved symbols on the lid">
</p>

The standard case measures **94 × 79 × 35.4 mm** above the grid. The images are CAD renders with the electronics omitted. The project has passed digital geometry and slicing checks.

> **Upgrading from Vane 10?** Keep the four-hole openGrid insert and print plate 1. For the lid fix alone, disable the tray on plate 1. The original lid still released easily with the board installed. R2 needs a physical fit check before wall mounting. See [issue #2](https://github.com/vpsman/lattepanda-iota-case/issues/2).

## Choose the plates

Open the [3MF](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) **as a project** in Bambu Studio. Use **Slice plate** and **Print plate** for the plates you need.

| Plate | Parts | Estimated time | PETG |
| --- | --- | ---: | ---: |
| 1 | Standard tray with integrated buttons and Sweep lid | 3 h 36 min | 28.32 g |
| 2 | Removable standard openGrid insert | 2 h 18 min | 20.15 g |
| 3 | Optional DFR1250 tray and four spacers | 3 h 11 min | 22.67 g |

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

## Fit changes in R2

- **Lid** — All six hooks reach 0.75 mm into the original pockets when seated, up from 0.50 mm. The tapered arms have thicker roots and 0.40 mm nominal inward deflection, up from 0.20 mm. Holding force requires a physical test.
- **Insert** — The tray has deeper lips on its two catches. The four-hole Vane 08 insert and the current insert have identical geometry. Nominal spring deflection rises from 0.14 to 0.34 mm. The four screws still clamp the corners after assembly.
- **Intake** — The 42 mm grille follows the 41.03 mm opening in [LattePanda’s FIT1027 model](https://github.com/LattePandaTeam/LattePanda-3D-Models/blob/master/LattePanda%20IOTA/FIT1027%20Active%20Cooler.stp). Twelve swept ribs leave the intake open around the motor. The upward exhaust remains 59.6 × 9.2 mm.
- **Ports** — The openings narrow towards the sockets. The lid closes the space above USB-A and HDMI. The two dividers are each 1.74 mm wide at the outside face. The thinner divider grew towards USB, preserving the HDMI side.

<img src="Views/Ports.png" width="65%" alt="Cable openings with the lid fitted. HDMI is on the left, single USB-A in the middle and stacked USB-A on the right.">

The [fit checks](Source/check_fit.py) use rounded plug bodies, including 20.5 × 10 mm HDMI, 15.5 × 9.5 mm single USB-A, 16.5 × 7.5 mm stacked USB-A and 13.5 × 8 mm USB-C. These are sample dimensions. Square corners, right-angle boots and oversized adapters can need more space. Check that each plug seats fully without pressing on the plastic.

## Assemble and mount

1. Disconnect power. Seat the insert from inside the tray with its snaps facing through the floor and its arrow towards Ethernet. Guide both spring tabs inwards if needed. Check that both catches return, the flange sits flat and all four holes line up. Test on the grid with the tray empty before fitting the electronics.
2. Fit the cooler with the fins towards Ethernet and connect the fan. On a standard build, use the 18 mm standoffs and four M3 × 6 mm 90° countersunk screws from underneath. The screws also clamp the four insert ears. The lid uses six printed clips.
3. With Ethernet up, the lower right pad is **power** and the upper pad is **reset**. They sit 0.50 and 0.76 mm below the wall, respectively. Try a normal grip, then press each pad separately. Both should spring back freely. Stop and check alignment if a switch clicks under a normal grip or stays pressed.
4. Align the open exhaust slot with Ethernet. [Check the lid fit](#check-the-lid-fit), repeat the button check and verify fan clearance. To mount, engage the two upper hooks first, then the lower springs. Support the tray when releasing the lower springs.

The optional tray adds 15 mm for a DFR1250. Remove the spacer brims. The two 13.4 mm spacers sit under the 1.6 mm expansion board on the HDMI and USB-C side. The two 15 mm spacers go opposite. Verify M3 × 20 mm screw engagement. The design accounts for the bare expansion board outline. Check the ribbon and populated SSD separately.

## Check the lid fit

Keep power disconnected and support the tray on a bench.

1. Align the three short returns above USB and HDMI. Press the rim over each opposing pair of clips. Keep pressure off the face and grille.
2. Check that the seam is closed all the way around. Press opposite corners in turn and check for rocking or sliding. A light lift at an edge away from the release notches should leave the lid seated.
3. For removal, ease up the two seam notches at the USB end with a plastic pick, then release one pair at a time. Always lift the case by the tray.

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
- [project.py](Source/project.py) reads the complete set of rebuilt STLs and uses the checked-in 3MF as the template for Bambu settings and placement. It updates meshes and thumbnails in `build/IOTA_Vane_10_A1_mini.3mf`. Use `python Source/project.py --lid-only` for a centred, single-plate replacement lid. Review the plates and slice again after edits.
- [Source/snaps](Source/snaps/) contains the two matching 6.8 mm input meshes and their OpenSCAD source. The Python build uses those meshes directly. See [credits and dependencies](CREDITS.md) for source details.

Bambu Studio 02.09.02.65 sliced all three plates and the separate lid build. The CAD checks compare the uncompressed hooks with the pockets, use displaced tips to check travel, and test straight and flared cable housings. They do not predict print tolerances, grip force, fatigue or cooling performance.

## Licence

The original Vane 10 code, designs and documentation are available under the [MIT licence](LICENSE). The openGrid libraries and snap geometry retain their [CC BY 4.0 terms and attribution](CREDITS.md#opengrid).
