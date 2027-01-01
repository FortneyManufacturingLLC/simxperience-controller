# SPDX-License-Identifier: GPL-3.0-only
"""Geometry regression tests for the SimXperience controller reference model."""
from __future__ import annotations

from simxperience_controller.body import HEAD_NODES
from simxperience_controller.params import SPEC


def test_single_instance(controller_instances):
    assert tuple(i.group for i in controller_instances) == HEAD_NODES == ("shell",)
    assert controller_instances[0].part_key == "shell"


def test_overall_envelope(controller_assembly):
    bb = controller_assembly.bounding_box()
    assert abs(bb.size.X - 290.0) < 0.01
    assert abs(bb.size.Y - 156.0) < 0.01
    assert abs(bb.size.Z - 80.0) < 0.01
    assert abs(bb.min.Z) < 0.01 and abs(bb.max.Z - 80.0) < 0.01


def test_shell_is_one_valid_solid(shell):
    assert shell.is_valid
    assert len(shell.solids()) == 1


def test_mount_hole_centres_follow_published_pattern():
    centres = SPEC.mount_hole_centers
    assert len(centres) == 4
    xs = sorted({round(c[0], 3) for c in centres})
    ys = sorted({round(c[1], 3) for c in centres})
    assert abs((xs[-1] - xs[0]) - 10.75 * 25.4) < 1e-6
    assert abs((ys[-1] - ys[0]) - 4.0 * 25.4) < 1e-6
    assert abs(xs[1] - 136.525) < 1e-6 and abs(ys[1] - 50.8) < 1e-6


def test_plate_screw_centres():
    pts = [(round(x, 3), round(y, 3)) for x, y in SPEC.plate_screw_centers]
    assert len(pts) == 8
    assert (107.95, 57.15) in pts
    assert (9.525, 57.15) in pts
