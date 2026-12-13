# Vane 10 Sweep

A thin, single-colour case for the **LattePanda IOTA and FIT1027 active cooler**. The cooler exhaust opens directly upward. Two recessed fingertip buttons sit in the sidewall, and a removable insert mounts the case on standard 6.8 mm openGrid.

[Download the Bambu Studio project](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) · [Illustrated assembly guide](Build_guide.pdf) · [Printable STLs](Print/) · [STEP models](CAD/) · [Design prompt](PROMPT.md)

<p>
  <img src="Views/Recessed.png" width="46%" alt="Vane 10 with the spiral grille facing forward and Ethernet edge up">
  <img src="Views/Controls.png" width="52%" alt="Right edge with reset above power and engraved symbols on the lid">
</p>

The standard case measures **94 × 79 × 35.6 mm** above the grid. The images are CAD renders with the electronics omitted. The project has passed digital geometry and slicing checks.

> **Lid fit under investigation** — On one print, the lid felt loose and came off easily with the tray empty. Fit with the board installed is still unknown. See [issue #2](https://github.com/vpsman/lattepanda-iota-case/issues/2) and the [lid fit check](#check-the-lid-fit).

## Choose the plates

Open the [3MF](Bambu_Studio/IOTA_Vane_10_A1_mini.3mf) **as a project** in Bambu Studio. Use **Slice plate** and **Print plate** for the plates you need.

| Plate | Parts | Estimated time | PETG |
| --- | --- | ---: | ---: |
| 1 | Standard tray with integrated buttons and Sweep lid | 3 h 32 min | 27.89 g |
| 2 | Removable standard openGrid insert | 2 h 18 min | 20.15 g |
| 3 | Optional DFR1250 tray and four spacers | 3 h 04 min | 21.72 g |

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

**Keep 100% fill and zero separate shell layers together on the case.** They produce five aligned solid layers across the 1 mm lid panel. Broad side panels are 0.86 mm thick. The 1.4 mm grille is integral to the lid. Expect a frosted finish on the bed-facing surface.

## Assemble and mount

1. Disconnect power. Seat the insert from inside the tray with its snaps facing through the floor and its arrow towards Ethernet. Check both catches and all four corner holes.
2. Fit the cooler with the fins towards Ethernet and connect the fan. On a standard build, use the 18 mm standoffs and four M3 × 6 mm 90° countersunk screws from underneath. The screws also clamp the four insert ears. The lid uses six printed clips.
3. With Ethernet up, the lower right pad is **power** and the upper pad is **reset**. They sit 0.50 and 0.76 mm below the wall, respectively. Try a normal grip, then press each pad separately. Both should spring back freely. Stop and check alignment if a switch clicks under a normal grip or stays pressed.
4. Align the open exhaust slot and seat the lid. Repeat the button check and verify fan clearance. Engage the two upper hooks first, then the lower springs. Check retention with an empty case before mounting the electronics. Support the case when releasing the lower springs.

The optional tray adds 15 mm for a DFR1250. Remove the spacer brims. The two 13.4 mm spacers sit under the 1.6 mm expansion board on the HDMI and USB-C side. The two 15 mm spacers go opposite. Verify M3 × 20 mm screw engagement. The design accounts for the bare expansion board outline. Check the ribbon and populated SSD separately.

## Check the lid fit

Compare the same lid and tray on a bench, first empty and then with the board, cooler, standoffs and four screws fitted. Keep power disconnected. Leave the openGrid insert seated for both checks and note any differences in the hardware. The board screws clamp the floor and insert. The six lid clips provide the retention.

1. Align the exhaust with the Ethernet end. Press along both long edges at the three clip positions on each side. Note any gaps or corners that spring back up.
2. Support the tray from below. Gently slide the lid sideways, then press opposite corners in turn. Record any sliding or rocking while the lid stays seated.
3. With the tray still supported, check whether a light lift at an edge away from the release notches opens the seam. Record which edge releases first. Stop if it opens.

The lid should stay seated during normal handling and release deliberately at the notches. Report both results in [issue #2](https://github.com/vpsman/lattepanda-iota-case/issues/2), including which catches engaged and whether installing the board changed the fit.

## Rebuild the design

Use Python 3.13 from the repository root. The following commands write to `build/` and leave the supplied files intact.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r Source/requirements.txt
python Source/sweep.py
python Source/project.py
```

- [sweep.py](Source/sweep.py) generates all six unique solids. For a partial rebuild, pass one or more of `Tray`, `Lid`, `Grid` and `Expansion`. The expansion job includes both spacer sizes. STEP uses assembly coordinates with +X towards Ethernet. Raise the lid by 15 mm for the expanded assembly. STL uses print coordinates.
- [project.py](Source/project.py) reads the complete set of rebuilt STLs and uses the checked-in 3MF as the template for Bambu settings and placement. It updates meshes and thumbnails in `build/IOTA_Vane_10_A1_mini.3mf`. Review the plates and slice again after edits.
- [Source/snaps](Source/snaps/) contains the two matching 6.8 mm input meshes and their OpenSCAD source. The Python build uses those meshes directly. See [credits and dependencies](CREDITS.md) for source details.

The six STLs were reproduced byte for byte in the development environment. The STEP geometry also matched. Bambu Studio 02.09.02.65 sliced all three plates of the supplied and rebuilt projects with matching material estimates. These are software checks. The 0.40 mm resting switch clearance and 0.60 mm gap behind each hidden spring are nominal dimensions.

## Licence

The original Vane 10 code, designs and documentation are available under the [MIT licence](LICENSE). The openGrid libraries and snap geometry retain their [CC BY 4.0 terms and attribution](CREDITS.md#opengrid).
