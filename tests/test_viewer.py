# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the interactive hardware-viewer assets, manifest and exports."""
from __future__ import annotations

import json
import struct
from pathlib import Path

from simxperience_controller.params import VARIANTS

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "viewer.json"
MODELS = ROOT / "models"


def _glb_node_names(path: Path) -> set[str]:
    blob = path.read_bytes()
    assert blob[:4] == b"glTF", f"{path} is not a binary GLB"
    chunk_length = struct.unpack_from("<I", blob, 12)[0]
    document = json.loads(blob[20 : 20 + chunk_length])
    return {node.get("name") for node in document.get("nodes", []) if node.get("name")}


def test_glb_contains_all_variants():
    for v in VARIANTS:
        glb = MODELS / f"sx-controller-{v}.glb"
        assert glb.is_file()
        names = _glb_node_names(glb)
        assert v in names and f"simxperience_controller_{v}" in names


def test_manifest_covers_all_variants():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "fortney.hardware-viewer/v1"
    controls = {c["id"]: c for c in manifest["controls"]}
    assert set(controls) == {f"show_{v}" for v in VARIANTS}
    for v in VARIANTS:
        control = controls[f"show_{v}"]
        assert control["type"] == "checkbox"
        assert control["default"] is (v == "accuforce")
        assert control["label"] and control["section"]
    layers = {layer["node"]: layer for layer in manifest["layers"]}
    assert set(layers) == set(VARIANTS)
    for v in VARIANTS:
        assert layers[v]["glb"] == f"models/sx-controller-{v}.glb"
        assert layers[v]["when"] == {f"show_{v}": True}
    assert manifest["build"]["outputs"] == [
        "docs/index.html",
        "exports/simxperience-controller-viewer.html",
    ]


def test_presets_are_valid_control_values():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    controls = {c["id"] for c in manifest["controls"]}
    presets = {p["id"]: p for p in manifest["presets"]}
    assert len(presets) >= 6
    for preset in presets.values():
        assert set(preset["controls"]) == controls
        assert all(isinstance(v, bool) for v in preset["controls"].values())
    assert presets["accuforce-complete"]["controls"]["show_accuforce"] is True
    assert presets["accuforce-complete"]["controls"]["show_gseat"] is False
    assert presets["gseat-complete"]["controls"]["show_gseat"] is True
    assert presets["gseat-complete"]["controls"]["show_accuforce"] is False
    assert presets["gseat-face"]["view"] == "front"
    assert presets["gbelt-complete"]["controls"]["show_gbelt"] is True
    assert presets["accuforce-end"]["view"] == "end"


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
        ("simxperience-controller-accuforce.step", 200_000),
        ("simxperience-controller-gseat.step", 200_000),
        ("simxperience-controller-gbelt.step", 200_000),
        ("bom.json", 100),
        ("metrics.json", 100),
        ("fit/fit-report.json", 100),
    ):
        path = exports / rel
        assert path.is_file() and path.stat().st_size > minimum, f"missing export {rel}"
    fit = json.loads((exports / "fit" / "fit-report.json").read_text(encoding="utf-8"))
    assert fit["ok"] is True
    assert set(fit["variants"]) == set(VARIANTS)
    assert all(case["ok"] for case in fit["variants"].values())
    parts = sorted(p.stem for p in (exports / "parts").glob("*.step"))
    assert parts == ["flange", "shell-accuforce", "shell-gbelt", "shell-gseat"]
    bom = json.loads((exports / "bom.json").read_text(encoding="utf-8"))
    keys = {row["part_key"]: row for row in bom}
    assert set(keys) == {"flange", "shell-accuforce"}
    metrics = json.loads((exports / "metrics.json").read_text(encoding="utf-8"))
    assert set(metrics["variants"]) == set(VARIANTS)
    size = metrics["variants"]["accuforce"]["size_mm"]
    assert abs(size[0] - 300.0) < 0.01 and abs(size[1] - 162.0) < 0.01 and abs(size[2] - 85.0) < 0.01
