# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience controller box open reference CAD (build123d) - three variants.

The "classic" SimXperience controller enclosure used across the AccuForce
(V1/V2), GS-5 G-Seat, G-Belt (AccuMotion) and Stage series: 290 x 156 x 80 mm
enclosure (11.4 x 6.2 x 3.1 in) on a 300 x 162 x 5 mm mounting flange with
10.75 x 4.0 in on-centre mounting holes. Variants share the box and flange and
differ in the connector cut-outs: ``accuforce``, ``gseat``, ``gbelt``.

Quick start::

    from simxperience_controller import (
        SPEC, VARIANTS, build_assembly, build_instances, build_unique_parts,
        check_simxperience_controller, envelopes,
    )

    box = build_assembly(variant="gseat")          # flange + GS-5 shell
    report = check_simxperience_controller(variant="gseat")
"""
from .body import (
    HEAD_NODES,
    build_flange,
    build_head_assembly,
    build_head_instances,
    build_shell,
    part_key,
)
from .fit import FitCheck, FitReport, check_simxperience_controller, envelopes
from .model import (
    NODES,
    NODE_ORDER,
    PART_NAMES,
    bom,
    bom_from_instances,
    build_assembly,
    build_instances,
    build_unique_parts,
    part_display_name,
)
from .params import SPEC, VARIANTS, VARIANT_NAMES, ControllerSpec

__all__ = [
    "HEAD_NODES",
    "NODES",
    "NODE_ORDER",
    "PART_NAMES",
    "SPEC",
    "VARIANTS",
    "VARIANT_NAMES",
    "ControllerSpec",
    "FitCheck",
    "FitReport",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_flange",
    "build_head_assembly",
    "build_head_instances",
    "build_instances",
    "build_shell",
    "build_unique_parts",
    "check_simxperience_controller",
    "envelopes",
    "part_display_name",
    "part_key",
]
