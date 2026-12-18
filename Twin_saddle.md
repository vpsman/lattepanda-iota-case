# Low-profile two-post DC saddle for R4.3

[Full three-plate A1 mini project](Bambu_Studio/IOTA_R4_3_Twin_Closed_A1_mini.3mf) · [Saddle only](Bambu_Studio/IOTA_Twin_Closed_A1_mini.3mf) · [STL](Print/05_Twin.stl) · [STEP](CAD/05_Twin.step)

Use this saddle in the standard R4.2 or R4.3 tray with the four-hole insert. Keep both shells, insert, posts and screws. The tall DFR1250 tray uses a different cable exit.

## Choose what to print

Open the 3MF as a project in Bambu Studio. It uses the A1 mini with a 0.4 mm nozzle, Bambu PETG Translucent, textured PEI and 0.20 mm layers. The full project replaces the single-post saddle on plate 1. It contains one saddle and no test pieces.

| Plate | Contents | Estimate | PETG |
| --- | --- | ---: | ---: |
| 1 | Standard tray, R4.3 lid and closed-hex saddle | 3 h 50 min | 29.84 g |
| 2 | [openGrid Full insert, 6.8 mm lower snaps](README.md#hook-first-insert) | 2 h 20 min | 20.71 g |
| 3 | Optional DFR1250 tray and four spacers | 3 h 01 min | 21.42 g |

For an existing standard build, print just the saddle. Disable the tray and lid on plate 1 or use the saddle-only project (19 minutes, 1.33 g). Keep the web flat on the bed and the cable seat up. Leave supports off.

## Check the hardware

Both 3 mm collars have **closed 4.90 mm hex sockets**. The estimated post width is **4.76 mm across opposite parallel faces**, based on a single edge of about 2.75 mm. A true 5 mm across-flats post is too large. Test both posts by hand before tightening anything. A little rotational play is expected before the flats engage. Stop if a post spins freely or binds. Never use the screws to pull the posts into the sockets.

The post centres are 63 mm apart. The bridge is 4.5 mm wide and 1.6 mm thick at the centre. The cable seat rises to 9.2 mm to match the opening below USB-C. The tie tunnel, 4.8 × 2.8 mm sleeved lead and 10.2 × 5.0 mm plug clear the digital fit checks. The closed sockets and cable restraint still need a physical test.

## Fit the saddle

Use these steps in place of the single-post instructions on page 5 of the [case guide](Build_guide.pdf).

1. Disconnect power and unplug cables. For a new case, test the lid on the empty tray, remove it and seat the insert. For an existing case, use the pick release on page 3, remove the board and carefully cut the old tie clear of the wires. Remove both 18 mm standoffs at the Ethernet and USB-C end and lift out the old saddle.
2. Test each loose post in its socket, then remove it. Thread a fresh 2.5 mm nylon tie through the tunnel with its head on the microSD side. Leave it open.
3. Lower the saddle slightly inboard of the port wall, raised seat at USB-C. Slide the tab into the existing slot beneath USB-C. The bridge should lie flat on the insert.
4. Align a flat of each hex with the port wall. Slide both posts through the collars until the metal rests directly on the insert. Start both original M3 × 6 mm screws from below before tightening either. Tighten evenly by hand. Fit the remaining posts if needed and check that all four tops are level.
5. Check the saddle for swivel and lift. Feed the four-pin plug through the empty USB-C opening before installing the board. Lay the sleeved pair flat on the seat. Leave enough slack to connect and tilt the board. Snug the tie without denting the insulation and trim the tail flush.
6. With the lead disconnected, gently pull the outside lead. Stop if the lead slips or the saddle lifts. Check polarity and connect the fan and DC lead. Fit the board jack first. Check Ethernet clearance, board seating and cable clearance below USB-C. Repeat the lid checks before mounting.

## Rebuild

From the repository root with the [project dependencies](Source/requirements.txt) installed, run the following commands. The first command regenerates the standard parts and the two-post saddle.

```sh
python Source/sweep.py Tray Lid Grid Expansion Twin
python Source/project.py --twin
python Source/project.py --twin-only
python Source/check_twin.py
```

After slicing the full project, run `python Source/check_slice.py path/to/plate_1.gcode` to check the lid slots.
