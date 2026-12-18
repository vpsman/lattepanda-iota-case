# References and credits

## LattePanda

The [official LattePanda IOTA mechanical files](https://github.com/LattePandaTeam/LattePanda-3D-Models/tree/master/LattePanda%20IOTA) provided dimensional references for the board, FIT1027 cooler and port openings. These include the simplified model contributed by DaysSinceTheDoor. The board and cooler files are external references.

For connector orientation and wiring, see the [IOTA power guide](https://docs.lattepanda.com/content/iota_edition/powering/), [FIT0903 lead photo](https://dfimg.dfrobot.com/enshop/FIT0903/FIT0903_Main_01.jpg), [board layout](https://docs.lattepanda.com/content/iota_edition/io_playability/) and [button functions](https://docs.lattepanda.com/content/iota_edition/io_playability_External/).

## openGrid

[David D. created openGrid](https://www.printables.com/model/1214361-opengrid-walldesk-mounting-framework-and-ecosystem). The snap geometry uses [mitufy’s openGrid snap generator](https://github.com/mitufy/opengrid-projects/tree/04e2277a71c54a832e38062953845a590fbd80ca/lib), licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).

The three library files in [Source/snaps/lib](Source/snaps/lib/) match upstream commit `04e2277a71c54a832e38062953845a590fbd80ca`. The original notices credit BlackjackDuck’s [QuackWorks](https://github.com/AndyLevesque/QuackWorks) and [Jan’s openGrid work](https://github.com/jp-embedded/opengrid) as inspiration.

The [OpenSCAD wrapper](Source/snaps/snap.scad) generates the directional and symmetric 6.8 mm source profiles without face text. The meshes are tessellated and cleaned.

For the [hook-first insert](Print/03_Grid.stl), the [case generator](Source/sweep.py) sets the upper directional hook face back by 0.14 mm and adds a sloped heel and lateral guide. Both lower snaps use the complete Full symmetric input mesh, including all four springs and the removal notch. The profiles are joined to the insert on 1.2 mm pads. This geometry appears in the [STEP](CAD/03_Grid.step), plate 2 of the [hook-first](Bambu_Studio/IOTA_Case_A1_mini.3mf) and [two-post](Bambu_Studio/IOTA_Case_Twin_Closed_A1_mini.3mf) projects and the [single-plate project](Bambu_Studio/IOTA_Grid_Full_6_8_A1_mini.3mf).

The separate [straight-entry insert](Print/03_Grid_Straight.stl), [STEP](CAD/03_Grid_Straight.step), [single-plate project](Bambu_Studio/IOTA_Grid_Straight_Full_A1_mini.3mf) and [three-plate project](Bambu_Studio/IOTA_Case_Straight_A1_mini.3mf) use the same CC BY 4.0 symmetric source. Each upper catch retains one spring face and its anchors with a new spine, tapered heel and side guide. Both lower snaps use the complete symmetric profile. Both rows sit on 2 mm pads.

The four-cell fit gauge uses [openGrid cell dimensions documented by morganp](https://github.com/morganp/OpenSCAD_opengrid#the-interface-in-numbers).

To edit the individual profiles, use OpenSCAD with [BOSL2](https://github.com/BelfrySCAD/BOSL2) on its library path. Set `hook=true` or `hook=false` in the wrapper. Keep the 6.8 mm height. Check that each exported mesh is watertight before replacing the corresponding input in `Source/snaps/`. The Python build works with the included meshes without OpenSCAD.

The [MIT licence](LICENSE) covers the original case design, code and documentation. When sharing either insert or a project containing it, keep the CC BY 4.0 attribution and description of changes above with the openGrid material.
