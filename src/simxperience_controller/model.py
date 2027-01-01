# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the SimXperience controller model."""
from __future__ import annotations

from build123d import Compound

from .body import HEAD_NODES, build_head_assembly, build_head_instances
from .geom import AssemblyInstance
from .params import SPEC, ControllerSpec

NODES: tuple[str, ...] = HEAD_NODES
NODE_ORDER: tuple[str, ...] = NODES

PART_NAMES: dict[str, str] = {
    "shell": "SimXperience controller enclosure: 290 x 156 x 80 mm, lid, vents, "
    "IEC / motor / encoder end, USB / analog face, 10.75 x 4.0 in mounting holes",
}


def part_display_name(part_key: str) -> str:
    """Human name for a BOM part key."""
    return PART_NAMES.get(part_key, part_key)


def build_instances(spec: ControllerSpec = SPEC) -> list[AssemblyInstance]:
    """Every controller body in the model frame, grouped by viewer/export node."""
    return build_head_instances(spec)


def build_assembly(spec: ControllerSpec = SPEC) -> Compound:
    """The complete controller reference model as one compound."""
    return build_head_assembly(spec)


def build_unique_parts(spec: ControllerSpec = SPEC) -> dict[str, object]:
    """One representative body per unique part key."""
    parts: dict[str, object] = {}
    for inst in build_head_instances(spec):
        parts.setdefault(inst.part_key, inst.body)
    return parts


def bom_from_instances(instances: list[AssemblyInstance]) -> list[dict]:
    """Bill of materials aggregated by part key from placed instances."""
    rows: dict[str, dict] = {}
    for inst in sorted(instances, key=lambda i: (i.part_key, i.group)):
        row = rows.get(inst.part_key)
        if row is None:
            rows[inst.part_key] = {
                "part_key": inst.part_key,
                "name": part_display_name(inst.part_key),
                "group": inst.group,
                "qty": 1,
            }
        else:
            row["qty"] += 1
    return [rows[key] for key in sorted(rows)]


def bom(spec: ControllerSpec = SPEC) -> list[dict]:
    """Full BOM of the controller reference model."""
    return bom_from_instances(build_head_instances(spec))


__all__ = [
    "NODES",
    "NODE_ORDER",
    "PART_NAMES",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_instances",
    "build_unique_parts",
    "part_display_name",
]
