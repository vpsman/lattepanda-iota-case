"""Repack the three plates using the editable Bambu project as the settings template.

Run sweep.py first. This preserves per-object settings, including the four sleeve
brims, and never writes into the original project. It does not generate G-code.
"""

import argparse
import io
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import trimesh
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "Bambu_Studio" / "IOTA_Case_A1_mini.3mf"
BUILD = ROOT / "build"
BED = 180
# Plate origins in the saved three-plate A1 mini workspace.
ORIGINS = [(0, 0), (216, 0), (0, -216)]
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("", CORE)
ET.register_namespace("p", PROD)


def meta(node, key):
    return node.find(f"metadata[@key='{key}']")


def xml(node):
    if node.tag == f"{{{CORE}}}model":
        node.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
    return ET.tostring(node, encoding="utf-8", xml_declaration=True)


def update_geometry(data, model, obj, mesh):
    """Use the existing object UUIDs and centre new geometry on the same bed position."""
    part = obj.find("part")
    component = model.find(f".//{{*}}object[@id='{obj.get('id')}']/{{*}}components/{{*}}component")
    path = component.attrib[f"{{{PROD}}}path"].lstrip("/")
    doc = ET.fromstring(data[path])
    node = doc.find(".//{*}mesh")
    node.clear()
    centre = mesh.bounds.mean(axis=0)
    vertices = ET.SubElement(node, "vertices")
    for vertex in mesh.vertices - centre:
        ET.SubElement(
            vertices, "vertex", {k: f"{v:.9g}" for k, v in zip("xyz", vertex, strict=True)}
        )
    triangles = ET.SubElement(node, "triangles")
    for a, b, c in mesh.faces:
        ET.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
    data[path] = xml(doc)
    x, y, z = centre
    component.set("transform", f"1 0 0 0 1 0 0 0 1 0 0 {z}")
    meta(part, "matrix").set("value", f"1 0 0 {x} 0 1 0 {y} 0 0 1 {z} 0 0 0 1")
    for axis, value in zip("xyz", centre, strict=True):
        meta(part, "source_offset_" + axis).set("value", str(value))
    for count in obj.findall(".//*[@face_count]"):
        count.set("face_count", str(len(mesh.faces)))


def draw_part(image, mesh):
    draw = ImageDraw.Draw(image)
    scale = image.width / BED
    xy = np.rint(mesh.triangles[:, :, :2] * [scale, -scale] + [0, image.height]).astype(int)
    heights = mesh.triangles[:, :, 2].mean(axis=1)
    for i in np.argsort(heights):
        if mesh.face_normals[i, 2] < 0.001:
            continue
        light = 0.64 + 0.36 * heights[i] / mesh.extents[2]
        draw.polygon(list(map(tuple, xy[i])), fill=tuple(int(v * light) for v in (182, 218, 221)))


def keep_one(data, model, settings, filename, label, description):
    """Centre a single accessory on plate one, retaining its stock print settings."""
    obj = next(
        obj
        for obj in settings.findall("object")
        if meta(obj.find("part"), "source_file").get("value") == filename
    )
    uid = obj.get("id")
    part_id = obj.find("part").get("id")
    selected = next(
        item for item in settings.findall("plate/model_instance")
        if meta(item, "object_id").get("value") == uid
    )
    plate, *others = settings.findall("plate")
    for other in others:
        settings.remove(other)
        i = meta(other, "plater_id").get("value")
        for suffix in ("", "_small"):
            del data[f"Metadata/plate_{i}{suffix}.png"]
    for instance in plate.findall("model_instance"):
        plate.remove(instance)
    plate.append(selected)
    meta(plate, "plater_name").set("value", label)
    cuts = ET.fromstring(data["Metadata/cut_information.xml"])
    for parent, key, keep in (
        (model.find("{*}resources"), "id", uid),
        (model.find("{*}build"), "objectid", uid),
        (settings, "id", uid),
        (cuts, "id", part_id),
    ):
        for node in list(parent):
            if node.get(key) not in (None, keep):
                parent.remove(node)
    data["Metadata/cut_information.xml"] = xml(cuts)
    model.find(".//{*}item").set("transform", "1 0 0 0 1 0 0 0 1 90 90 0")
    path = model.find(".//{*}component").get(f"{{{PROD}}}path")
    relfile = "3D/_rels/3dmodel.model.rels"
    rels = ET.fromstring(data[relfile])
    for rel in list(rels):
        if rel.get("Target") != path:
            del data[rel.get("Target").lstrip("/")]
            rels.remove(rel)
    # Bambu Studio expects unprefixed relationship elements.
    ET.register_namespace("", "http://schemas.openxmlformats.org/package/2006/relationships")
    data[relfile] = xml(rels)
    ET.register_namespace("", CORE)
    sequence = json.loads(data["Metadata/filament_sequence.json"])
    data["Metadata/filament_sequence.json"] = json.dumps({"plate_1": sequence["plate_1"]})
    config = json.loads(data["Metadata/project_settings.config"])
    for field in ("wipe_tower_x", "wipe_tower_y"):
        config[field] = config[field][:1]
    data["Metadata/project_settings.config"] = json.dumps(config, indent=4)
    for name in ("Description", "ProfileDescription"):
        model.find(f"{{*}}metadata[@name='{name}']").text = description


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    single = parser.add_mutually_exclusive_group()
    single.add_argument(
        "--twin", action="store_true", help="Full three plates with closed-hex saddle"
    )
    single.add_argument(
        "--twin-only", action="store_true", help="Closed-hex two-post DC saddle only"
    )
    single.add_argument(
        "--lid-only",
        action="store_true",
        help="Package a spare lid for either tray",
    )
    single.add_argument(
        "--grid-only", action="store_true", help="Full 6.8 mm openGrid insert only"
    )
    single.add_argument("--straight", action="store_true", help="Three plates with straight-entry Full insert")
    single.add_argument("--straight-only", action="store_true", help="Straight-entry Full insert only")
    args = parser.parse_args()
    with ZipFile(TEMPLATE) as template:
        data = {name: template.read(name) for name in template.namelist()}
    model = ET.fromstring(data["3D/3dmodel.model"])
    settings = ET.fromstring(data["Metadata/model_settings.config"])
    title = "LattePanda IOTA case · Hook first"
    meta(settings.findall("plate")[2], "plater_name").set("value", "DFR1250 tray + spacers")
    filename_out = TEMPLATE.name
    origins = ORIGINS
    if args.twin or args.twin_only:
        label = "Two-post DC saddle - 4.90 mm closed hex"
        description = (
            "Standard tray only. Use two 18 mm M3 posts, estimated 4.76 mm "
            "across flats, and one 2.5 mm cable tie. Test both posts by hand first. "
            "Fit the tab under USB-C before installing the USB-C and Ethernet posts."
        )
        if args.twin_only:
            model.find("{*}metadata[@name='ModificationDate']").text = "2026-12-15"
            title = "LattePanda IOTA · Two-post DC saddle"
            filename_out = "IOTA_Twin_Closed_A1_mini.3mf"
            origins = ORIGINS[:1]
            keep_one(data, model, settings, "04_Saddle.stl", label, description)
        else:
            title += " · Two-post DC saddle"
            filename_out = "IOTA_Case_Twin_Closed_A1_mini.3mf"
            meta(settings.find("plate"), "plater_name").set(
                "value", "Tray + two-post saddle + lid"
            )
            for name in ("Description", "ProfileDescription"):
                field = model.find(f"{{*}}metadata[@name='{name}']")
                field.text = (field.text or "").replace("optional DC saddle", "two-post DC saddle")
                field.text += " " + description
        part = next(part for part in settings.findall("object/part")
                    if meta(part, "source_file").get("value") == "04_Saddle.stl")
        meta(part, "source_file").set("value", "05_Twin.stl")
    elif args.straight or args.straight_only:
        title = "LattePanda IOTA case · Straight entry"
        model.find("{*}metadata[@name='ModificationDate']").text = "2026-12-18"
        label = "Straight entry - openGrid Full"
        description = (
            "Seat the insert with the arrow towards Ethernet. Align all four tips squarely "
            "and press towards the panel evenly. Check all four catches before loading. "
            "Two single-spring upper catches and two stock 6.8 mm Full lower snaps. "
            "Adapted from mitufy https://github.com/mitufy/opengrid-projects "
            "under CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ for openGrid by David D."
        )
        if args.straight_only:
            title = "LattePanda IOTA · Straight-entry openGrid insert"
            filename_out = "IOTA_Grid_Straight_Full_A1_mini.3mf"
            origins = ORIGINS[:1]
            keep_one(
                data, model, settings, "03_Grid.stl", label,
                "Insert only. Print snaps up. " + description,
            )
        else:
            filename_out = "IOTA_Case_Straight_A1_mini.3mf"
            meta(settings.findall("plate")[1], "plater_name").set("value", label)
            for name in ("Description", "ProfileDescription"):
                model.find(f"{{*}}metadata[@name='{name}']").text = (
                    "Plate 1 contains the standard tray, DC saddle and lid. "
                    "Plate 2 contains the straight-entry openGrid insert. "
                    "Plate 3 contains the optional DFR1250 tray and four spacers. "
                    "Keep the saved orientations. " + description
                )
        part = next(part for part in settings.findall("object/part")
                    if meta(part, "source_file").get("value") == "03_Grid.stl")
        meta(part, "source_file").set("value", "03_Grid_Straight.stl")
    elif args.grid_only:
        title = "LattePanda IOTA · Hook-first openGrid insert"
        filename_out = "IOTA_Grid_Full_6_8_A1_mini.3mf"
        origins = ORIGINS[:1]
        keep_one(
            data, model, settings, "03_Grid.stl", "openGrid Full - 6.8 mm lower snaps",
            "Standard 6.8 mm openGrid. Test the empty tray first with Ethernet up. "
            "Two 1.2 mm pads space the case off the grid. Print snaps up. "
            "Tilt the USB edge out about 16 mm, engage the upper hooks, slide up about 1 mm, "
            "ease off the upward pressure and press the bottom in. "
            "Modified upper hooks and stock 6.8 mm symmetric lower snaps. "
            "Adapted from mitufy https://github.com/mitufy/opengrid-projects "
            "under CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ "
            "for openGrid by David D.",
        )
    elif args.lid_only:
        model.find("{*}metadata[@name='ModificationDate']").text = "2026-12-14"
        keep_one(
            data,
            model,
            settings,
            "02_Sweep.stl",
            "Sweep lid only",
            "27 mm hub. Spare lid for either tray. Print grille down.",
        )
        title = "LattePanda IOTA · Sweep lid"
        filename_out = "IOTA_Sweep_Lid_only.3mf"
        origins = ORIGINS[:1]
    else:
        meta(settings.find("plate"), "plater_name").set(
            "value", "Tray + DC saddle + lid"
        )
    model.find("{*}metadata[@name='Title']").text = title + " | A1 mini"
    names = {
        "03_Grid_Straight.stl": "Straight entry - openGrid Full",
        "02_Sweep.stl": "Sweep lid - 27 mm hub",
        "01_Tray.stl": "Standard tray",
        "05_Twin.stl": "Two-post DC saddle - 4.90 mm closed hex",
        "04_Saddle.stl": "DC saddle - 2.5 mm cable tie",
        "Tray_M2.stl": "DFR1250 tray +15 mm",
    }
    for i, (plate, origin) in enumerate(zip(settings.findall("plate"), origins, strict=True), 1):
        image = Image.new("RGB", (1440, 1440), "#142c39")
        boxes = []
        for instance in plate.findall("model_instance"):
            uid = meta(instance, "object_id").get("value")
            obj = settings.find(f"object[@id='{uid}']")
            filename = meta(obj.find("part"), "source_file").get("value")
            if filename in names:
                for node in (obj, obj.find("part")):
                    meta(node, "name").set("value", names[filename])
            mesh = trimesh.load(BUILD / "Print" / filename)
            if not mesh.is_volume or mesh.body_count != 1 or abs(mesh.bounds[0, 2]) > 0.0001:
                raise ValueError(f"Check geometry and print orientation for {filename}")
            update_geometry(data, model, obj, mesh)
            item = model.find(f".//{{*}}item[@objectid='{uid}']")
            centre = np.array(item.get("transform").split()[9:11], dtype=float) - origin
            mesh.apply_translation([*(centre - mesh.bounds.mean(axis=0)[:2]), 0])
            margin = (
                float(meta(obj, "brim_width").get("value"))
                if meta(obj, "brim_width") is not None
                else 0
            )
            lo, hi = mesh.bounds[:, :2] + np.array([[-margin], [margin]])
            if lo.min() < 0 or hi.max() > BED or mesh.bounds[1, 2] > 180:
                raise ValueError(f"Plate {i}: {filename} exceeds the build volume")
            if any(np.all(hi > a) and np.all(lo < b) for a, b in boxes):
                raise ValueError(f"Plate {i}: overlapping part bounds at {filename}")
            boxes.append((lo, hi))
            draw_part(image, mesh)
        for suffix, size in [("", 512), ("_small", 128)]:
            buf = io.BytesIO()
            image.resize((size, size), Image.Resampling.LANCZOS).save(buf, format="PNG")
            data[f"Metadata/plate_{i}{suffix}.png"] = buf.getvalue()
    data["3D/3dmodel.model"] = xml(model)
    data["Metadata/model_settings.config"] = xml(settings)
    path = BUILD / filename_out
    with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=7) as output:
        for name, body in data.items():
            output.writestr(name, body)
    print(path)


if __name__ == "__main__":
    main()
