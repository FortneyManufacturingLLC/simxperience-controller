# SPDX-License-Identifier: GPL-3.0-only
"""Regenerate the committed CAD exports for the SimXperience controller reference model.

Run from the repository root:

    uv run python -m simxperience_controller.export

Writes under ``exports/``:

* ``simxperience-controller.step`` - full controller reference model (1 solid)
* ``parts/<part-key>.step``         - one STEP per unique part key (1 file)
* ``fit/fit-report.json``           - drawing-spec check report + datums
* ``bom.json``, ``metrics.json``    - bill of materials and geometry metrics

The reusable CAD workflow reruns this module and fails when the committed
files differ, so all outputs are deterministic.
"""
from __future__ import annotations

import json
from pathlib import Path

from build123d import Compound
from fortney_cad import export_step, shape_metrics

from .fit import check_simxperience_controller
from .model import bom_from_instances, build_instances
from .params import SPEC

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "exports"
PARTS = EXPORTS / "parts"
FIT = EXPORTS / "fit"


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    spec = SPEC
    EXPORTS.mkdir(parents=True, exist_ok=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    FIT.mkdir(parents=True, exist_ok=True)

    instances = build_instances(spec)
    parts: dict[str, object] = {}
    for inst in instances:
        parts.setdefault(inst.part_key, inst.body)

    part_metrics: dict[str, dict] = {}
    for key in sorted(parts):
        part = parts[key]
        export_step(part, PARTS / f"{key}.step")
        part_metrics[key] = shape_metrics(part)
        print(f"wrote exports/parts/{key}.step ({part_metrics[key]['volume_mm3']:.1f} mm^3)")

    assembly = Compound(children=[inst.body for inst in instances], label="simxperience-controller")
    export_step(assembly, EXPORTS / "simxperience-controller.step")
    print(f"wrote exports/simxperience-controller.step ({len(assembly.solids())} solids)")

    report = check_simxperience_controller(spec, instances=instances)
    _write_json(FIT / "fit-report.json", report.to_dict())
    print(f"wrote exports/fit/fit-report.json ({'ok' if report.ok else 'ERRORS'})")
    for check in report.checks:
        print(f"  [{'ok' if check.ok else 'FAIL'}] {check.name}: {check.detail}")

    _write_json(EXPORTS / "bom.json", bom_from_instances(instances))
    metrics = {"simxperience-controller": shape_metrics(assembly), "parts": part_metrics}
    _write_json(EXPORTS / "metrics.json", metrics)
    print("wrote exports/bom.json and exports/metrics.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
