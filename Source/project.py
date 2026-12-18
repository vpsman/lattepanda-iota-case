"""Repack both plates using the editable Bambu project as the settings template.

Run sweep.py first. Preserve the mount print settings and write a new file
under build/. The project stays editable and contains no G-code.
"""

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
# Plate origins in the saved two-plate A1 mini workspace.
ORIGINS = [(0, 0), (216, 0)]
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


PLATES = (
    ("Case + two-post DC saddle", ("01_Tray.stl", "02_Sweep.stl", "05_Twin.stl")),
    ("openGrid Full - one-piece insert", ("03_Grid.stl",)),
)


def main():
    with ZipFile(TEMPLATE) as template:
        data = {name: template.read(name) for name in template.namelist()}
    process = json.loads(data["Metadata/project_settings.config"])
    process["process_notes"] = (
        "Print both plates for a new build. For a replacement mount, print the insert "
        "on plate 2. Hook the Ethernet end first, then press in the USB end. "
        "Keep solid aligned infill and zero skin layers together on the case."
    )
    for key in ("wipe_tower_x", "wipe_tower_y"):
        process[key] = process[key][:len(PLATES)]
    data["Metadata/project_settings.config"] = json.dumps(process, indent=4).encode()
    model = ET.fromstring(data["3D/3dmodel.model"])
    settings = ET.fromstring(data["Metadata/model_settings.config"])
    description = (
        "Plate 1 contains the tray, Sweep lid and two-post DC saddle. Test the 4.90 mm "
        "hex sockets on both posts by hand. Plate 2 contains one removable insert. "
        "Point the arrow towards Ethernet. Hook both directional snaps at the top "
        "before pressing in the lower pair. "
        "Full 6.8 mm directional upper and symmetric lower snaps by mitufy "
        "https://github.com/mitufy/opengrid-projects under CC BY 4.0 "
        "https://creativecommons.org/licenses/by/4.0/ for openGrid by David D. "
        "Complete text-free profiles joined to 3 mm pads."
    )
    for name in ("Description", "ProfileDescription"):
        model.find(f"{{*}}metadata[@name='{name}']").text = description
    model.find("{*}metadata[@name='Title']").text = "LattePanda IOTA case | A1 mini"
    model.find("{*}metadata[@name='ModificationDate']").text = "2026-12-18"
    names = {
        "01_Tray.stl": "Standard tray",
        "02_Sweep.stl": "Sweep lid - 27 mm hub",
        "03_Grid.stl": "openGrid Full - directional top and symmetric bottom",
        "05_Twin.stl": "Two-post DC saddle - 4.90 mm closed hex",
    }
    layout = zip(settings.findall("plate"), ORIGINS, PLATES, strict=True)
    for i, (plate, origin, (label, expected)) in enumerate(layout, 1):
        meta(plate, "plater_name").set("value", label)
        files = []
        image = Image.new("RGB", (1440, 1440), "#142c39")
        boxes = []
        for instance in plate.findall("model_instance"):
            uid = meta(instance, "object_id").get("value")
            obj = settings.find(f"object[@id='{uid}']")
            filename = meta(obj.find("part"), "source_file").get("value")
            files.append(filename)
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
        if sorted(files) != sorted(expected):
            raise ValueError(f"Plate {i} requires {expected}, found {files}")
        for suffix, size in [("", 512), ("_small", 128)]:
            buf = io.BytesIO()
            image.resize((size, size), Image.Resampling.LANCZOS).save(buf, format="PNG")
            data[f"Metadata/plate_{i}{suffix}.png"] = buf.getvalue()
    data["3D/3dmodel.model"] = xml(model)
    data["Metadata/model_settings.config"] = xml(settings)
    path = BUILD / TEMPLATE.name
    with ZipFile(path, "w", ZIP_DEFLATED, compresslevel=7) as output:
        for name, body in data.items():
            output.writestr(name, body)
    print(path)


if __name__ == "__main__":
    main()
