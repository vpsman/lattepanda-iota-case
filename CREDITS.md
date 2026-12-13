# References and credits

## LattePanda

The [official LattePanda IOTA mechanical files](https://github.com/LattePandaTeam/LattePanda-3D-Models/tree/master/LattePanda%20IOTA) provided dimensional references for the board, FIT1027 cooler and port openings. These include the simplified model contributed by DaysSinceTheDoor. The board and cooler files are external references.

See the [board layout](https://docs.lattepanda.com/content/iota_edition/io_playability/) and [button functions](https://docs.lattepanda.com/content/iota_edition/io_playability_External/).

## openGrid

[David D. created openGrid](https://www.printables.com/model/1214361-opengrid-walldesk-mounting-framework-and-ecosystem). The snap geometry uses [mitufy’s openGrid snap generator](https://github.com/mitufy/opengrid-projects/tree/04e2277a71c54a832e38062953845a590fbd80ca/lib), licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).

The three library files in [Source/snaps/lib](Source/snaps/lib/) match upstream commit `04e2277a71c54a832e38062953845a590fbd80ca`. The original notices credit BlackjackDuck’s [QuackWorks](https://github.com/AndyLevesque/QuackWorks) and [Jan’s openGrid work](https://github.com/jp-embedded/opengrid) as inspiration.

The [OpenSCAD wrapper](Source/snaps/snap.scad) selects standard 6.8 mm directional or symmetric profiles, omits the face text and retains the removal notch. The input meshes are tessellated and cleaned. The case generator rotates the profiles, places two directional hooks and two spring snaps, and joins them to the removable insert. These adapted profiles are present in the input STLs, the insert STL and STEP, and plate 2 of the 3MF.

To edit the individual profiles, use OpenSCAD with [BOSL2](https://github.com/BelfrySCAD/BOSL2) on its library path. Set `hook=true` or `hook=false` in the wrapper. Keep the 6.8 mm height. Check that each exported mesh is watertight before replacing the corresponding input in `Source/snaps/`. The Python build works with the included meshes without OpenSCAD.

The [MIT licence](LICENSE) covers the original Vane 10 work. When sharing the insert or the 3MF, keep the CC BY 4.0 attribution and description of changes above with the openGrid material.
