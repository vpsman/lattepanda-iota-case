# Two-post DC saddle for the LattePanda IOTA case

[A1 mini project](Bambu_Studio/IOTA_Case_A1_mini.3mf) · [STL](Print/05_Twin.stl) · [STEP](CAD/05_Twin.step)

The saddle spans both posts at the Ethernet end and works with either [openGrid insert](README.md#test-the-opengrid-insert).

## Choose what to print

Open the 3MF as a project in Bambu Studio. Use plate 1 for the case and choose either plate 2 for straight entry or plate 3 for hook-first mounting. See [plate settings and estimates](README.md#choose-your-plates).

For the saddle alone, disable the tray and lid on plate 1. Keep the bridge flat on the bed and the cable seat up. Leave supports off.

## Check the hardware

Both 3 mm collars have **closed 4.90 mm hex sockets**. The estimated post width is **4.76 mm across opposite parallel faces**, based on a single edge of about 2.75 mm. A true 5 mm across-flats post is too large. Test both posts by hand before tightening anything. A little rotational play is expected before the flats engage. Stop if a post spins freely or binds. Never use the screws to pull the posts into the sockets.

The post centres are 63 mm apart. The bridge is 4.5 mm wide and 1.6 mm thick at the centre. The cable seat rises to 9.2 mm to match the opening below USB-C. The tie tunnel, 4.8 × 2.8 mm sleeved lead and 10.2 × 5.0 mm plug clear the digital fit checks. The closed sockets and cable restraint still need a physical test.

## Fit the saddle

The [illustrated guide](Build_guide.pdf#page=5) shows the cable route. Follow the steps below for the two closed sockets.

1. Disconnect power and unplug cables. Test the lid on the empty tray, remove it and seat the insert. If the case is assembled, [release the lid](Build_guide.pdf#page=3), remove the board and cut any tie clear of the wires. Remove the two 18 mm posts at the Ethernet end and lift out any fitted saddle.
2. Test each loose post in its socket, then remove it. Thread a fresh 2.5 mm nylon tie through the tunnel with its head on the microSD side. Leave it open.
3. Lower the saddle slightly inboard of the port wall, raised seat at USB-C. Slide the tab into the slot beneath USB-C. The bridge should lie flat on the insert.
4. Align a flat of each hex with the port wall. Slide both posts through the collars until the metal rests directly on the insert. Start both M3 × 6 mm screws from below before tightening either. Tighten evenly by hand. Fit the remaining posts if needed and check that all four tops are level.
5. Check the saddle for swivel and lift. Feed the four-pin plug through the empty USB-C opening before installing the board. Lay the sleeved pair flat on the seat. Leave enough slack to connect and tilt the board. Snug the tie without denting the insulation and trim the tail flush.
6. With the lead disconnected, gently pull the outside lead. Stop if the lead slips or the saddle lifts. Check [polarity](https://docs.lattepanda.com/content/iota_edition/powering/) and connect the fan and DC lead. Fit the board jack first. Check Ethernet clearance, board seating and cable clearance below USB-C. Repeat the [lid and button checks](README.md#assemble-and-mount) before mounting.

## Rebuild

Follow the [case rebuild steps](README.md#rebuild-the-design). To regenerate just the saddle, run `python Source/sweep.py Twin` and `python Source/check_twin.py`.
