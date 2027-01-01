# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the SimXperience controller model."""
from __future__ import annotations

from build123d import Compound

from .body import HEAD_NODES, build_head_assembly, build_head_instances, build_flange, build_shell, part_key
from .geom import AssemblyInstance
from .params import SPEC, VARIANTS, ControllerSpec

NODES: tuple[str, ...] = HEAD_NODES
NODE_ORDER: tuple[str, ...] = NODES

PART_NAMES: dict[str, str] = {
    "flange": "Mounting flange / base plate 300 x 162 x 5 mm: 6 grommet holes (10.75 x 4.0 in "
    "on centre + 2 mid), corner keyhole slots, 8 base-plate screws, centre hole",
    **{
        part_key(v): f"SimXperience controller enclosure shell ({v}) - 290 x 156 x 80 mm, lid, vents, "
        f"{v} connector face"
        for v in VARIANTS
    },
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
    """One representative body per unique part key across all variants."""
    parts: dict[str, object] = {"flange": build_flange(spec)}
    for v in VARIANTS:
        parts[part_key(v)] = build_shell(spec, v)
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
