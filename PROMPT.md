# Design prompt for Vane 10 Sweep R4.3

This is a consolidated prompt for the final design, reconstructed from the decisions made during prototyping. The supplied CAD files define the exact geometry.

---

Design a slim, single-colour, 3D-printable case for a LattePanda IOTA with the FIT1027 active cooler. It should look good in translucent PETG, mount securely on a vertical standard 6.8 mm openGrid panel and allow access to the buttons and ports. Target a Bambu Lab A1 mini with the standard 0.4 mm nozzle and textured PEI plate.

## Fit and airflow

- Use the [official IOTA board and cooler models](https://github.com/LattePandaTeam/LattePanda-3D-Models/tree/master/LattePanda%20IOTA) to locate the ports, mounting holes, switches, fan and fins. Model in millimetres with the Ethernet edge at +X, uppermost when mounted.
- Aim for a 91.2 × 79 × 34.4 mm case above the grid. Expose the fins through a single 59.6 × 8.2 mm exhaust slot. Lower the lid by five 0.2 mm layers while retaining the tray seam, lock shoulders and 1.4 mm grille. Keep at least 0.5 mm under the closest fixed step, 0.9 mm at the cooler rim and 1.5 mm above the modelled fan. Integrate a flush, open 42 mm grille over the 41.03 mm intake, centred at (−10.8, 0) with 12 short swept spokes, a 27 mm solid centre over the 26.97 mm motor face and three recessed diagonal marks. Keep at least 81% of the intake ring open in projection. Omit dust mesh.
- Use 0.86 mm broad side panels, a 0.8 mm lid face with 1 mm stock behind the markings and a 1.4 mm grille. Retain thicker sections around the corners, clips, seams, button mechanisms and port openings. Recess the IOTA lettering and button symbols so the design works with one spool.
- Keep the entire Ethernet and USB ends flat through the corners, with 0.9 mm walls and no separate trim. Move both ends in by 1.4 mm from R3. Use a level seam 24.8 mm above the back. Surround each port with tray material. Use a closed 5.9 mm hole in the tray around the projecting 3.5 mm jack, with no tab on the lid. Keep microSD and USB-C separate. Check that the existing insert drops straight in and the board tilts in jack first. Allow clearance inside the rim for the cooler and stacked USB. Tighten the openings around slim cable noses with a small outward flare. Document the limits for bulky plugs.

- Feed the assembled PH plug through the empty USB-C window before installing the board. On the standard tray add a 5.4 mm wide opening below USB-C with a flat bottom and rounded edges. Hold the heat-shrunk pair with a 2.5 mm nylon tie through a printed saddle. Locate it with a flush tab at the foot of the end wall and a 7 mm ring around the existing corner post. Keep the sleeve and tie clear of the socket. Check a 10.2 × 5.0 mm plug gauge, a rounded 4.8 × 2.8 mm flat sleeve and the angled assembly path. Retain the separate R4.1 round exit on the expansion tray.

## Attachment and controls

- Make the tray, lid and openGrid insert independently printable. Keep the insert compatible with the Vane 08 pattern. Use two directional hooks at the top and two symmetric spring snaps below, on 56 × 28 mm centre spacing. Keep the original four corner ears and arrow pointing towards Ethernet.
- Seat the insert in the tray floor and clamp it with the four M3 × 6 mm countersunk board screws and 18 mm standoffs. Use 6.2 mm mouth diameters and 90° seats for smaller heads. Check ideal 5.4 to 6.0 mm heads. Keep the four-hole plate unchanged and give its two catches 0.34 mm nominal spring deflection through the tray geometry. Avoid separate lid and insert fasteners.
- Redesign the lid and tray as a matched pair. Add four positive locks with a flat shoulder under a 7.6 mm wide ledge. Retain at least 0.8 mm of nominal overlap when the stop engages. Recess the hook behind a release slot for a thin plastic pick. Support each printed shoulder at both ends. Use the sloped sides, two centre springs and tapered end keys to keep the seam seated and limit play. Check that an upward lift encounters a hard stop, that pushing the hook inward clears the stop and that the moving tips clear the board and cooler.
- Resist the long walls popping apart when squeezed near the seam. Flank each latch with captured straight guides, 3.2 mm deep with 0.18 mm clearance per side and tapered tips. Stiffen the band above the vents. Check the guides in both directions during initial lift. Leave 0.40 mm beside each hook leaf. Recess the four spring roots by 0.60 mm, leaving 1.2 mm of roof, to preserve flex length in the lower lid. Check separation from the guides and wall in the exported lid and in the sliced paths. Keep full button travel, the R4 ports and the existing openGrid insert.
- Print both fingertip buttons into the right side of the tray. Hide each spring behind the wall. Place power below reset when mounted. Recess power 0.50 mm and reset 0.76 mm. Keep the surrounding side flat, with no external guard or tool required.
- Centre the 5.4 × 6.6 mm keys over the switch faces at (25.795, −35.76, 19.49) and (33.740, −35.76, 19.49) in the standard assembly. Allow 0.40 mm free movement before contact, 0.60 mm clearance behind the outer wall and independent travel stops. Aim to prevent a normal grip from pressing either switch.
- Make a separate DFR1250 expansion tray, 15 mm deeper, retaining the same lid and insert. Include two 13.4 mm and two 15 mm spacer sleeves. Flag the need to verify the populated SSD and cable clearances.

## Print project and checks

Create one editable Bambu Studio 3MF with three labelled plates. Put the standard tray open side up, the saddle flat and the lid grille down on plate 1. Put the insert with its snaps up on plate 2. Put the optional expansion tray and four upright spacers on plate 3. Exclude test pieces and alternate lid designs.

Preset Bambu PETG Translucent, fixed 0.20 mm layers, three wall loops, 0.45 mm case wall lines, 250 °C on the first layer then 245 °C, and a 70 °C bed. Use 25 mm/s outer walls and 30 mm/s inner walls. For the translucent shell, use 100% aligned rectilinear fill at 0° and zero separate top and bottom layers. On the insert use 25% grid fill, five top and three bottom layers and 0.42 mm outer lines. Keep supports and colour changes off. Use small outer brims only on the four sleeves.

Supply editable CadQuery source, the two standard snap profiles with attribution, STEP files, print-oriented STLs, renders and assembly instructions. Check for one watertight solid per part, plate fit, clear ventilation and independent button movement. Slice every plate and inspect the spring gaps and lid fill. Distinguish CAD and slicer checks from physical testing.
