# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the SimXperience controller model."""
from __future__ import annotations

from build123d import Compound

from .body import build_head_assembly, build_head_instances, build_shell, part_key, HEAD_NODES
from .geom import AssemblyInstance
from .params import SPEC, VARIANTS, ControllerSpec

NODES: tuple[str, ...] = HEAD_NODES
NODE_ORDER: tuple[str, ...] = NODES

PART_NAMES: dict[str, str] = {
    **{
        part_key(v): f"SimXperience controller enclosure ({v}) - 258 x 156 x 80 mm body on an integrated "
        f"bottom mounting flange with trapezoidal ears (290 x 156 mm overall, z 0..10), lid, vents, "
        f"{v} connector face"
        for v in VARIANTS
    }
}


def part_display_name(part_key_name: str) -> str:
    """Human name for a BOM part key."""
    return PART_NAMES.get(part_key_name, part_key_name)


def build_instances(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> list[AssemblyInstance]:
    """Flange + variant shell in the model frame, grouped by viewer/export node."""
    return build_head_instances(spec, variant)


def build_assembly(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> Compound:
    """The complete variant assembly (flange + shell) as one compound."""
    return build_head_assembly(spec, variant)


def build_unique_parts(spec: ControllerSpec = SPEC) -> dict[str, object]:
    """One representative body per unique part key (one shell per variant)."""
    return {part_key(v): build_shell(spec, v) for v in VARIANTS}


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


def bom(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> list[dict]:
    """Full BOM of one variant assembly."""
    return bom_from_instances(build_head_instances(spec, variant))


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
