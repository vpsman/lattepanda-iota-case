// Body from mitufy, CC BY 4.0, https://github.com/mitufy/opengrid-projects
// openGrid by David D. No arrow, notch retained. The two upper hooks point +X.
include <lib/opengrid_snap_lib.scad>
height=6.8;
hook=true;
base_snap(snapbody_cfg=snap_body_cfg(snap_thickness=height,snap_body_shape=hook?"Directional":"Symmetric"),disable_features=["snap_text"]);
