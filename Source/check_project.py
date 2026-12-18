"""Check the shipped Bambu project against the print STLs, including actual mesh data."""

import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np
import trimesh
from project import PLATES, PROD, ROOT, TEMPLATE, meta


def check_project(path, stls):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        settings = ET.fromstring(archive.read("Metadata/model_settings.config"))
        model = ET.fromstring(archive.read("3D/3dmodel.model"))
        build = {
            node.get("objectid"): node for node in model.findall("{*}build/{*}item")
        }
        used = set()
        for plate, (_, expected) in zip(settings.findall("plate"), PLATES, strict=True):
            files = []
            for instance in plate.findall("model_instance"):
                uid = meta(instance, "object_id").get("value")
                assert uid not in used and build[uid].get("printable") == "1"
                used.add(uid)
                part = settings.find(f"object[@id='{uid}']/part")
                name = meta(part, "source_file").get("value")
                files.append(name)
                (component,) = model.findall(
                    f".//{{*}}object[@id='{uid}']/{{*}}components/{{*}}component"
                )
                source = component.get(f"{{{PROD}}}path").lstrip("/")
                resource = ET.fromstring(archive.read(source))
                mesh = resource.find(
                    f".//{{*}}object[@id='{component.get('objectid')}']/{{*}}mesh"
                )
                vertices = [
                    [float(v.get(k)) for k in "xyz"]
                    for v in mesh.findall(".//{*}vertex")
                ]
                faces = [
                    [int(f.get(k)) for k in ("v1", "v2", "v3")]
                    for f in mesh.findall(".//{*}triangle")
                ]
                ref = trimesh.load(stls / name)
                assert ref.is_volume and ref.body_count == 1
                np.testing.assert_allclose(
                    vertices, ref.vertices - ref.bounds.mean(axis=0), atol=1e-5
                )
                np.testing.assert_array_equal(faces, ref.faces)
            assert sorted(files) == sorted(expected), (files, expected)
            print(meta(plate, "plater_name").get("value"), files)
        assert used == set(build)


if __name__ == "__main__":
    assert list(TEMPLATE.parent.glob("*.3mf")) == [TEMPLATE], (
        "Ship one editable project"
    )
    check_project(TEMPLATE, ROOT / "Print")
