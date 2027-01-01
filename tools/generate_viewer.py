# SPDX-License-Identifier: GPL-3.0-only
"""Generate the GLB assets and viewer manifest for the SimXperience controller variants.

Run from the repository root::

    uv run python tools/generate_viewer.py
    python ../hardware-viewer/tools/build_viewer.py viewer.json

Writes ``models/sx-controller-<variant>.glb`` (variant = accuforce, gseat,
gbelt; each contains the flange + shell) and ``viewer.json``.
"""
from __future__ import annotations

import argparse
import json
import struct
import tempfile
from pathlib import Path

import numpy as np
from build123d import export_stl
from pygltflib import (
    GLTF2,
    Accessor,
    Asset,
    Attributes,
    Buffer,
    BufferView,
    Material,
    Mesh,
    Node,
    PbrMetallicRoughness,
    Primitive,
    Scene,
)

from simxperience_controller.model import build_instances
from simxperience_controller.params import SPEC, VARIANTS, VARIANT_NAMES

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
MANIFEST = ROOT / "viewer.json"

# material name, linear RGB, metallic, roughness
MATERIAL = ("sx_controller_black_plastic", (0.040, 0.042, 0.048), 0.08, 0.50)

VARIANT_LABEL = {
    "accuforce": "AccuForce V1 / V2 - IEC + motor power + encoder end; hub / analog / primary USB face",
    "gseat": "GS-5 G-Seat - 4 identical panel ports (latch slot + 10-pin pair) on the drive face; IEC + USB-B end",
    "gbelt": "G-Belt (AccuMotion) - 4 drive ports on the drive face; IEC + rocker power switch + USB-B end",
}


def _variant_shapes(variant: str) -> list:
    return [inst.body for inst in build_instances(SPEC, variant)]


def _tessellate(shapes, linear_mm: float, angular: float):
    """Return (positions Nx3, normals Nx3) in the glTF Y-up metre frame."""
    positions = []
    normals = []
    solids: list = []
    for shape in shapes:
        solid_list = shape.solids()
        solids.extend(solid_list if solid_list else [shape])
    with tempfile.TemporaryDirectory(prefix="sx-controller-viewer-") as tmp:
        for index, solid in enumerate(solids):
            stl_path = Path(tmp) / f"shape_{index}.stl"
            export_stl(solid, str(stl_path), tolerance=linear_mm, angular_tolerance=angular)
            blob = stl_path.read_bytes()
            count = struct.unpack_from("<I", blob, 80)[0]
            records = np.frombuffer(
                blob,
                dtype=np.dtype(
                    [("normal", "<f4", (3,)), ("verts", "<f4", (3, 3)), ("attr", "<u2")]
                ),
                count=count,
                offset=84,
            )
            pts = records["verts"].astype(np.float64).reshape(-1, 3)
            nrm = records["normal"].astype(np.float64)
            # model mm (X length, Y width, Z up) -> glTF metres (Y up, +Z = -Y face)
            gpts = np.column_stack([pts[:, 0], pts[:, 2], -pts[:, 1]]) / 1000.0
            gn = np.column_stack([nrm[:, 0], nrm[:, 2], -nrm[:, 1]])
            positions.append(gpts)
            normals.append(np.repeat(gn, 3, axis=0))
    pos = np.vstack(positions).astype(np.float32)
    nrm = np.vstack(normals).astype(np.float32)
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    return pos, nrm.astype(np.float32)


def write_glb(path: Path, variant: str, linear_mm: float, angular: float) -> None:
    g = GLTF2()
    blob = bytearray()

    def add_view(data: bytes, target: int) -> int:
        while len(blob) % 4:
            blob.append(0)
        offset = len(blob)
        blob.extend(data)
        g.bufferViews.append(
            BufferView(buffer=0, byteOffset=offset, byteLength=len(data), target=target)
        )
        return len(g.bufferViews) - 1

    pos, nrm = _tessellate(_variant_shapes(variant), linear_mm, angular)
    tri_total = len(pos) // 3
    pv = add_view(pos.tobytes(), 34962)
    nv = add_view(nrm.tobytes(), 34962)
    g.accessors.append(
        Accessor(
            bufferView=pv,
            componentType=5126,
            count=len(pos),
            type="VEC3",
            min=[float(v) for v in pos.min(axis=0)],
            max=[float(v) for v in pos.max(axis=0)],
        )
    )
    g.accessors.append(Accessor(bufferView=nv, componentType=5126, count=len(nrm), type="VEC3"))
    mat_name, rgb, metallic, roughness = MATERIAL
    g.materials.append(
        Material(
            name=f"{mat_name}_{variant}",
            pbrMetallicRoughness=PbrMetallicRoughness(
                baseColorFactor=[rgb[0], rgb[1], rgb[2], 1.0],
                metallicFactor=metallic,
                roughnessFactor=roughness,
            ),
            doubleSided=True,
        )
    )
    g.meshes.append(
        Mesh(
            name=f"{variant}_mesh",
            primitives=[
                Primitive(
                    attributes=Attributes(POSITION=len(g.accessors) - 2, NORMAL=len(g.accessors) - 1),
                    material=len(g.materials) - 1,
                    mode=4,
                )
            ],
        )
    )
    g.nodes.append(Node(name=variant, mesh=len(g.meshes) - 1))
    root_index = len(g.nodes)
    g.nodes.append(
        Node(
            name=f"simxperience_controller_{variant}",
            children=[0],
            extras={"product": VARIANT_NAMES[variant], "layout": "simxperience-controller"},
        )
    )
    g.scenes.append(Scene(name=f"simxperience_controller_{variant}", nodes=[root_index]))
    g.scene = 0
    g.assets = [Asset(version="2.0", generator="simxperience-controller tools/generate_viewer.py")]
    g.buffers = [Buffer(byteLength=len(blob))]
    g.set_binary_blob(bytes(blob))
    path.parent.mkdir(parents=True, exist_ok=True)
    g.save_binary(str(path))
    print(f"wrote {path.relative_to(ROOT)} ({len(blob) / 1e6:.2f} MB, {tri_total} triangles)")


def _manifest() -> dict:
    controls = [
        {
            "id": f"show_{v}",
            "type": "checkbox",
            "label": f"{VARIANT_NAMES[v]} - {VARIANT_LABEL[v]}",
            "section": "SimXperience controller - variants",
            "default": (v == "accuforce"),
        }
        for v in VARIANTS
    ]
    layers = [
        {
            "id": f"{v}_simxperience_controller",
            "glb": f"models/sx-controller-{v}.glb",
            "node": v,
            "when": {f"show_{v}": True},
            "explode": 0.0,
        }
        for v in VARIANTS
    ]

    def preset(pid: str, label: str, description: str, variant: str, view: str = "iso") -> dict:
        return {
            "id": pid,
            "label": label,
            "description": description,
            "view": view,
            "controls": {f"show_{v}": (v == variant) for v in VARIANTS},
        }

    presets = [
        preset("accuforce-complete", "AccuForce - complete (3/4 view)",
               "AccuForce V1/V2: IEC + motor power + encoder end, hub / analog / primary USB face, integrated bottom mounting flange.", "accuforce"),
        preset("accuforce-end", "AccuForce - IEC / motor / encoder end",
               "The -X end face of the AccuForce variant.", "accuforce", "end"),
        preset("accuforce-face", "AccuForce - USB / analog face",
               "The -Y drive face of the AccuForce variant: hub USB, pedals/analog header, primary USB, accessory jacks.", "accuforce", "front"),
        preset("gseat-complete", "GS-5 G-Seat - complete (3/4 view)",
               "GS-5 G-Seat variant: 4 identical panel ports (latch slot + 10-pin header) on the drive face, IEC + USB-B on the end.", "gseat"),
        preset("gseat-face", "GS-5 G-Seat - panel-port face",
               "The -Y face of the GS-5 variant: 4 interchangeable panel ports.", "gseat", "front"),
        preset("gseat-end", "GS-5 G-Seat - IEC / USB end",
               "The -X end face of the GS-5 variant.", "gseat", "end"),
        preset("gbelt-complete", "G-Belt (AccuMotion) - complete (3/4 view)",
               "G-Belt variant: 4 drive ports on the drive face, IEC + rocker power switch + USB-B on the end.", "gbelt"),
        preset("gbelt-face", "G-Belt - drive-port face",
               "The -Y face of the G-Belt / AccuMotion variant: four drive ports (latch slot + 10-pin header).", "gbelt", "front"),
        preset("gbelt-end", "G-Belt - IEC / switch / USB end",
               "The -X end face of the G-Belt variant: IEC inlet, rocker power switch, USB-B.", "gbelt", "end"),
        preset("bottom", "Bottom - integrated mounting flange", "Underside: integrated bottom flange with trapezoidal ears, 4 mounting holes (10.75 x 4.0 in on centre), 6 grommets, 8 plate screws, centre hole.", "accuforce", "bottom"),
    ]

    return {
        "schema": "fortney.hardware-viewer/v1",
        "page": {
            "title": "SimXperience Controller - Interactive Reference | FortneyMFG",
            "eyebrow": ["Open reference", "build123d", "CERN-OHL-S-2.0"],
            "kicker": "SIMXPERIENCE / CONTROLLER ENCLOSURE",
            "heading_html": "SimXperience <span>Controller</span>",
            "lead_html": (
                "Open reference model of the <strong>SimXperience controller box</strong> "
                "&mdash; the enclosure used across the AccuForce (V1/V2), GS-5 G-Seat and "
                "G-Belt (AccuMotion) controllers. Overall envelope 290 &times; 156 &times; 80 mm "
                "(11.4 &times; 6.2 &times; 3.1 in): a 258 &times; 156 mm enclosure body on an "
                "integrated bottom mounting flange whose trapezoidal end ears carry the "
                "10.75 &times; 4.0 in on-centre mounting holes, with 6 grommets, 8 base-plate "
                "screws and the centre hole underneath. Three connector variants are included: "
                "<strong>AccuForce</strong>, <strong>GS-5 G-Seat</strong> and <strong>G-Belt</strong>. "
                "The envelope, the bottom flange / hole pattern and the AccuForce port layout follow "
                "SimXperience's published drawings; the GS-5 / G-Belt port face is reconstructed from "
                "the quick start guides and product photos &mdash; a planning reference, "
                "<strong>not for fabrication</strong>."
            ),
            "specs": [
                {"label": "Overall envelope", "value": "290 &times; 156 &times; 80 mm (11.4 &times; 6.2 &times; 3.1 in)"},
                {"label": "Body / flange", "value": "258 &times; 156 mm body on an integrated 290 &times; 156 mm bottom flange"},
                {"label": "Mounting holes", "value": "10.75 &times; 4.0 in on centre &middot; 4 in the flange ears"},
                {"label": "Variants", "value": "AccuForce &middot; GS-5 G-Seat &middot; G-Belt"},
            ],
            "hints": [
                "Drag to orbit",
                "Scroll to zoom",
                "Pick a variant or a face preset",
            ],
            "mark_html": "FortneyMFG <span class=\"sep\">/</span> SimXperience Controller",
            "note_html": (
                "<strong>Unofficial community reference</strong> &mdash; not affiliated with, sponsored by or "
                "endorsed by SimXperience. The 290 &times; 156 &times; 80 mm envelope, the integrated bottom "
                "mounting flange (body outline, mounting holes at 10.75 &times; 4.0 in, 6 grommets, 8 plate "
                "screws, centre hole) and the AccuForce port layout are from SimXperience's drawings. "
                "Grommet / notch detail, lid, vent slots, the 4-port GS-5 / G-Belt drive face and the G-Belt "
                "rocker switch are this repository's reconstruction &mdash; verify before cutting metal. "
                "Datums live in <code>simxperience_controller.fit</code>; see "
                "<code>docs/PRODUCT_RESEARCH.md</code>."
            ),
            "count_noun": "bodies visible",
            "stage_badge": "SimXperience Controller / build123d / open reference",
        },
        "controls": controls,
        "layers": layers,
        "presets": presets,
        "explode": {"enabled": False},
        "camera": {
            "fov": 30,
            "default_view": "iso",
            "views": {
                "end": {"label": "End (IEC)", "theta": -1.57, "phi": 0.22, "zoom": 1.0},
                "back": {"label": "Back", "theta": 3.14159, "phi": 0.28, "zoom": 1.0},
            },
            "view_order": ["iso", "front", "end", "top", "bottom", "back"],
            "auto_fit_controls": True,
            "zoom_min_m": 0.05,
            "zoom_max_m": 8.0,
        },
        "build": {
            "outputs": ["docs/index.html", "exports/simxperience-controller-viewer.html"],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--linear", type=float, default=0.3, help="linear tessellation tolerance (mm)")
    parser.add_argument("--angular", type=float, default=0.4, help="angular tolerance (rad)")
    args = parser.parse_args()
    for variant in VARIANTS:
        write_glb(MODELS / f"sx-controller-{variant}.glb", variant, args.linear, args.angular)
    MANIFEST.write_text(json.dumps(_manifest(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
