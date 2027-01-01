# SPDX-License-Identifier: GPL-3.0-only
"""Regenerate the committed CAD exports for the SimXperience controller reference model.

Run from the repository root:

    uv run python -m simxperience_controller.export

Writes under ``exports/``:

* ``simxperience-controller-<variant>.step`` - full model per variant
  (accuforce, gseat, gbelt): one solid, the enclosure with its integrated
  bottom mounting flange and the variant's connector cut-outs
* ``parts/shell-<variant>.step`` - the 3 unique variant shells
* ``fit/fit-report.json``     - drawing-spec check report for all variants + datums
* ``bom.json``, ``metrics.json`` - BOM (accuforce) and geometry metrics

The reusable CAD workflow reruns this module and fails when the committed
files differ, so all outputs are deterministic.
"""
from __future__ import annotations

import json
from pathlib import Path

from build123d import Compound
from fortney_cad import export_step, shape_metrics

from .fit import check_simxperience_controller
from .model import bom_from_instances, build_instances, build_unique_parts
from .params import SPEC, VARIANTS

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

    # --- one STEP per unique part (flange + 3 variant shells) -------------------
    part_metrics: dict[str, dict] = {}
    for key, part in sorted(build_unique_parts(spec).items()):
        export_step(part, PARTS / f"{key}.step")
        part_metrics[key] = shape_metrics(part)
        print(f"wrote exports/parts/{key}.step ({part_metrics[key]['volume_mm3']:.1f} mm^3)")

    # --- per-variant assembly + spec check ------------------------------------------
    cases: dict[str, dict] = {}
    variant_metrics: dict[str, dict] = {}
    for variant in VARIANTS:
        instances = build_instances(spec, variant)
        assembly = Compound(
            children=[inst.body for inst in instances],
            label=f"simxperience-controller-{variant}",
        )
        export_step(assembly, EXPORTS / f"simxperience-controller-{variant}.step")
        variant_metrics[variant] = shape_metrics(assembly)
        report = check_simxperience_controller(spec, variant, instances=instances)
        cases[variant] = report.to_dict()
        print(
            f"wrote exports/simxperience-controller-{variant}.step ({len(assembly.solids())} solids), "
            f"fit {'ok' if report.ok else 'ERRORS'}"
        )
        for check in report.checks:
            if not check.ok:
                print(f"  [FAIL] {check.name}: {check.detail}")

    _write_json(
        FIT / "fit-report.json",
        {"case": spec.key, "ok": all(c["ok"] for c in cases.values()), "variants": cases},
    )
    print("wrote exports/fit/fit-report.json")

    _write_json(EXPORTS / "bom.json", bom_from_instances(build_instances(spec, "accuforce")))
    metrics = {"variants": variant_metrics, "parts": part_metrics}
    _write_json(EXPORTS / "metrics.json", metrics)
    print("wrote exports/bom.json and exports/metrics.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
