# SPDX-License-Identifier: GPL-3.0-only
"""Geometry regression tests for the SimXperience controller reference model."""
from __future__ import annotations

from simxperience_controller.body import HEAD_NODES, part_key
from simxperience_controller.model import build_unique_parts
from simxperience_controller.params import SPEC, VARIANTS


def test_variant_instances(variant_instances):
    for v in VARIANTS:
        insts = variant_instances[v]
        assert tuple(i.group for i in insts) == ("flange", "shell")
        assert {i.part_key for i in insts} == {"flange", part_key(v)}


def test_enclosure_and_flange_envelopes(accuforce_parts, variant_assemblies):
    shell = accuforce_parts["shell"]
    flange = accuforce_parts["flange"]
    sb = shell.bounding_box()
    assert abs(sb.size.X - 290.0) < 0.01 and abs(sb.size.Y - 156.0) < 0.01 and abs(sb.size.Z - 80.0) < 0.01
    assert abs(sb.min.Z) < 0.01 and abs(sb.max.Z - 80.0) < 0.01
    fb = flange.bounding_box()
    assert abs(fb.size.X - 300.0) < 0.01 and abs(fb.size.Y - 162.0) < 0.01 and abs(fb.size.Z - 5.0) < 0.01
    assert abs(fb.min.Z + 5.0) < 0.01 and abs(fb.max.Z) < 0.01
    ab = variant_assemblies["accuforce"].bounding_box()
    assert abs(ab.size.X - 300.0) < 0.01 and abs(ab.size.Y - 162.0) < 0.01 and abs(ab.size.Z - 85.0) < 0.01


def test_solids_are_valid(accuforce_parts, variant_instances):
    for name in ("shell", "flange"):
        assert accuforce_parts[name].is_valid and len(accuforce_parts[name].solids()) == 1
    for v in VARIANTS:
        for inst in variant_instances[v]:
            assert inst.body.is_valid


def test_unique_parts():
    parts = build_unique_parts(SPEC)
    assert set(parts) == {"flange", "shell-accuforce", "shell-gseat", "shell-gbelt"}


def test_mount_hole_centres_follow_published_pattern():
    centres = SPEC.mount_hole_centers
    assert len(centres) == 4
    xs = sorted({round(c[0], 3) for c in centres})
    ys = sorted({round(c[1], 3) for c in centres})
    assert abs((xs[-1] - xs[0]) - 10.75 * 25.4) < 1e-6
    assert abs((ys[-1] - ys[0]) - 4.0 * 25.4) < 1e-6
    assert abs(xs[1] - 136.525) < 1e-6 and abs(ys[1] - 50.8) < 1e-6
    grommets = SPEC.grommet_centers
    assert len(grommets) == 6
    assert (0.0, -50.8) in [(round(x, 3), round(y, 3)) for x, y in grommets]
    assert (0.0, 50.8) in [(round(x, 3), round(y, 3)) for x, y in grommets]


def test_plate_screw_centres():
    pts = [(round(x, 3), round(y, 3)) for x, y in SPEC.plate_screw_centers]
    assert len(pts) == 8
    assert (107.95, 57.15) in pts
    assert (9.525, 57.15) in pts
