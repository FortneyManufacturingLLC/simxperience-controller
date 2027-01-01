# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the interactive hardware-viewer asset, manifest and exports."""
from __future__ import annotations

import json
import struct
from pathlib import Path

from simxperience_controller.model import NODES, NODE_ORDER

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "viewer.json"
MODELS = ROOT / "models"


def _glb_node_names(path: Path) -> set[str]:
    blob = path.read_bytes()
    assert blob[:4] == b"glTF", f"{path} is not a binary GLB"
    chunk_length = struct.unpack_from("<I", blob, 12)[0]
    document = json.loads(blob[20 : 20 + chunk_length])
    return {node.get("name") for node in document.get("nodes", []) if node.get("name")}


def test_glb_contains_all_nodes():
    glb = MODELS / "simxperience-controller.glb"
    assert glb.is_file()
    names = _glb_node_names(glb)
    assert set(NODE_ORDER) == set(NODES) == {"shell"}
    assert names >= set(NODE_ORDER)
    assert "simxperience_controller" in names


def test_manifest_covers_all_nodes():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "fortney.hardware-viewer/v1"
    controls = {c["id"]: c for c in manifest["controls"]}
    assert set(controls) == {f"show_{node}" for node in NODE_ORDER}
    for node in NODE_ORDER:
        control = controls[f"show_{node}"]
        assert control["type"] == "checkbox"
        assert control["default"] is True
        assert control["label"] and control["section"]
    layers = manifest["layers"]
    assert len(layers) == len(NODE_ORDER)
    for layer in layers:
        assert layer["node"] in NODE_ORDER
        assert layer["glb"] == "models/simxperience-controller.glb"
        assert layer["when"] == {f"show_{layer['node']}": True}
    assert manifest["build"]["outputs"] == [
        "docs/index.html",
        "exports/simxperience-controller-viewer.html",
    ]


def test_presets_are_valid_control_values():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    controls = {c["id"] for c in manifest["controls"]}
    presets = {p["id"]: p for p in manifest["presets"]}
    assert len(presets) >= 5
    for preset in presets.values():
        assert set(preset["controls"]) == controls
        assert all(isinstance(v, bool) for v in preset["controls"].values())
    assert all(presets["sx-controller-complete"]["controls"].values())
    assert presets["sx-controller-face"]["view"] == "front"
    assert presets["sx-controller-end"]["view"] == "end"
    assert presets["sx-controller-bottom"]["view"] == "bottom"


def test_built_viewer_pages_exist():
    for rel in ("docs/index.html", "exports/simxperience-controller-viewer.html"):
        page = ROOT / rel
        assert page.is_file() and page.stat().st_size > 200_000, rel
        text = page.read_text(encoding="utf-8", errors="ignore")
        assert "SimXperience" in text
        assert "viewer" in text.lower()


def test_exports_exist():
    exports = ROOT / "exports"
    for rel, minimum in (
        ("simxperience-controller.step", 200_000),
        ("bom.json", 100),
        ("metrics.json", 100),
        ("fit/fit-report.json", 100),
    ):
        path = exports / rel
        assert path.is_file() and path.stat().st_size > minimum, f"missing export {rel}"
    fit = json.loads((exports / "fit" / "fit-report.json").read_text(encoding="utf-8"))
    assert fit["ok"] is True
    parts = sorted(p.stem for p in (exports / "parts").glob("*.step"))
    assert parts == ["shell"]
    bom = json.loads((exports / "bom.json").read_text(encoding="utf-8"))
    assert len(bom) == 1 and bom[0]["part_key"] == "shell" and bom[0]["qty"] == 1
    metrics = json.loads((exports / "metrics.json").read_text(encoding="utf-8"))
    size = metrics["simxperience-controller"]["size_mm"]
    assert abs(size[0] - 290.0) < 0.01 and abs(size[1] - 156.0) < 0.01 and abs(size[2] - 80.0) < 0.01
