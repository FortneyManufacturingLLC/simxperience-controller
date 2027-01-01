# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience controller box open reference CAD (build123d).

The "classic" SimXperience controller enclosure used across the AccuForce
(V1/V2), GS-5 G-Seat, G-Belt (AccuMotion) and Stage series: 290 x 156 x 80 mm
(11.4 x 6.2 x 3.1 in), with 10.75 x 4.0 in mounting holes on centre.

Quick start::

    from simxperience_controller import (
        SPEC, build_assembly, build_instances, build_unique_parts,
        check_simxperience_controller, envelopes,
    )

    box = build_assembly()                    # 290 x 156 x 80 mm, 1 solid
    env = envelopes()                         # overall, lid recess, mounting holes
    report = check_simxperience_controller()  # drawing-spec checks
"""
from .body import HEAD_NODES, build_head_assembly, build_head_instances, build_shell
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
from .params import SPEC, ControllerSpec

__all__ = [
    "HEAD_NODES",
    "NODES",
    "NODE_ORDER",
    "PART_NAMES",
    "SPEC",
    "ControllerSpec",
    "FitCheck",
    "FitReport",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_head_assembly",
    "build_head_instances",
    "build_instances",
    "build_shell",
    "build_unique_parts",
    "check_simxperience_controller",
    "envelopes",
    "part_display_name",
]
