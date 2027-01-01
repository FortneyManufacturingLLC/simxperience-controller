# SPDX-License-Identifier: GPL-3.0-only
"""Generate the GLB asset and viewer manifest for the SimXperience controller reference model.

Run from the repository root::

    uv run python tools/generate_viewer.py
    python ../hardware-viewer/tools/build_viewer.py viewer.json

Writes ``models/simxperience-controller.glb`` (1 toggleable node) and
``viewer.json``. The manifest's ``build.outputs`` point the shared
hardware-viewer builder at ``docs/index.html`` and
``exports/simxperience-controller-viewer.html``.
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

from simxperience_controller.body import build_head_instances
from simxperience_controller.model import NODES
from simxperience_controller.params import SPEC

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
MANIFEST = ROOT / "viewer.json"

# node -> (material name, linear RGB, metallic, roughness)
MATERIALS: dict[str, tuple[str, tuple[float, float, float], float, float]] = {
    "shell": ("sx_controller_black_plastic", (0.040, 0.042, 0.048), 0.08, 0.50),
}

EXPLODE: dict[str, float] = {"shell": 0.0}

NODE_CONTROLS: dict[str, tuple[str, str]] = {
    "shell": (
        "SimXperience controller - enclosure",
        "Shell - 290 x 156 x 80 mm body, lid recess + screws, vents, IEC / motor / encoder end, USB / analog face, mounting holes",
    ),
}


def _node_shapes() -> dict[str, list]:
    """Model-frame bodies for every viewer node."""
    shapes: dict[str, list] = {name: [] for name in NODES}
    for inst in build_head_instances(SPEC):
        shapes[inst.group].append(inst.body)
    return shapes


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


def write_glb(path: Path, linear_mm: float, angular: float) -> None:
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

    node_shapes = _node_shapes()
    root_children = []
    tri_total = 0
    for node_name in NODES:
        mat_name, rgb, metallic, roughness = MATERIALS[node_name]
        pos, nrm = _tessellate(node_shapes[node_name], linear_mm, angular)
        tri_total += len(pos) // 3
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
        g.accessors.append(
            Accessor(bufferView=nv, componentType=5126, count=len(nrm), type="VEC3")
        )
        g.materials.append(
            Material(
                name=mat_name,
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
                name=f"{node_name}_mesh",
                primitives=[
                    Primitive(
                        attributes=Attributes(
                            POSITION=len(g.accessors) - 2, NORMAL=len(g.accessors) - 1
                        ),
                        material=len(g.materials) - 1,
                        mode=4,
                    )
                ],
            )
        )
        g.nodes.append(Node(name=node_name, mesh=len(g.meshes) - 1))
        root_children.append(len(g.nodes) - 1)

    root_index = len(g.nodes)
    g.nodes.append(
        Node(
            name="simxperience_controller",
            children=root_children,
            extras={"product": "SimXperience Controller", "layout": "simxperience-controller"},
        )
    )
    g.scenes.append(Scene(name="simxperience_controller", nodes=[root_index]))
    g.scene = 0
    g.assets = [Asset(version="2.0", generator="simxperience-controller tools/generate_viewer.py")]
    g.buffers = [Buffer(byteLength=len(blob))]
    g.set_binary_blob(bytes(blob))
    path.parent.mkdir(parents=True, exist_ok=True)
    g.save_binary(str(path))
    print(
        f"wrote {path.relative_to(ROOT)} ({len(blob) / 1e6:.2f} MB, "
        f"{tri_total} triangles, {len(root_children)} nodes)"
    )


def _manifest() -> dict:
    controls: list[dict] = []
    for node in NODES:
        section, label = NODE_CONTROLS[node]
        controls.append(
            {
                "id": f"show_{node}",
                "type": "checkbox",
                "label": label,
                "section": section,
                "default": True,
            }
        )

    layers = [
        {
            "id": f"{node}_simxperience_controller",
            "glb": "models/simxperience-controller.glb",
            "node": node,
            "when": {f"show_{node}": True},
            "explode": EXPLODE[node],
        }
        for node in NODES
    ]

    def preset(pid: str, label: str, description: str, view: str = "iso") -> dict:
        return {
            "id": pid,
            "label": label,
            "description": description,
            "view": view,
            "controls": {f"show_{node}": True for node in NODES},
        }

    presets = [
        preset(
            "sx-controller-complete",
            "Controller - complete (3/4 view)",
            "The classic SimXperience controller box: 290 x 156 x 80 mm (11.4 x 6.2 x 3.1 in).",
        ),
        preset(
            "sx-controller-face",
            "Connector face - USB, analog, vents",
            "The -Y long face: hub USB, pedals/analog header, primary USB, accessory jacks and 7 vent slots.",
            "front",
        ),
        preset(
            "sx-controller-end",
            "End face - IEC, motor power, encoder",
            "The -X end face: IEC C14 inlet, motor power header to the AccuForce base unit, encoder jack.",
            "end",
        ),
        preset(
            "sx-controller-top",
            "Top - lid and vent slots",
            "The lid recess, 6 lid screws and the graduated top vent slots.",
            "top",
        ),
        preset(
            "sx-controller-bottom",
            "Bottom - mounting holes",
            "Four mounting holes at 10.75 x 4.0 in on centre, 8 base-plate screws and the centre hole.",
            "bottom",
        ),
        preset(
            "sx-controller-back",
            "Back face",
            "The plain +Y long face.",
            "back",
        ),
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
                "&mdash; the enclosure used across the AccuForce (V1/V2), GS-5 G-Seat, "
                "G-Belt (AccuMotion) and Stage series. The 290 &times; 156 &times; 80 mm "
                "(11.4 &times; 6.2 &times; 3.1 in) envelope and the four 10.75 &times; 4.0 in "
                "on-centre mounting holes follow SimXperience's published line drawings; the "
                "lid, vents, seams and connector layouts are reconstructed from those drawings "
                "&mdash; a planning reference, <strong>not for fabrication</strong>."
            ),
            "specs": [
                {"label": "Envelope", "value": "290 &times; 156 &times; 80 mm (11.4 &times; 6.2 &times; 3.1 in)"},
                {"label": "Mounting holes", "value": "10.75 &times; 4.0 in on centre"},
                {"label": "Connector face", "value": "2 &times; USB-B &middot; analog header &middot; 3 jacks"},
                {"label": "End face", "value": "IEC C14 &middot; motor power &middot; encoder"},
            ],
            "hints": [
                "Drag to orbit",
                "Scroll to zoom",
                "Pick a preset for the faces",
            ],
            "mark_html": "FortneyMFG <span class=\"sep\">/</span> SimXperience Controller",
            "note_html": (
                "<strong>Unofficial community reference</strong> &mdash; not affiliated with, sponsored by or "
                "endorsed by SimXperience. The 290 &times; 156 &times; 80 mm envelope and the 10.75 &times; 4.0 in "
                "mounting pattern are SimXperience's published numbers (Controller Plug Descriptions and "
                "Dimensions; Controller Mounting Flange Dimensions). Vent slot lengths, lid details and the "
                "unlabelled accessory jacks are this repository's reconstruction from those drawings &mdash; "
                "verify before cutting metal. Datums live in <code>simxperience_controller.fit</code>; see "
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
    write_glb(MODELS / "simxperience-controller.glb", args.linear, args.angular)
    MANIFEST.write_text(json.dumps(_manifest(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {MANIFEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
