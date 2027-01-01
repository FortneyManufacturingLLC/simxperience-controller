# SPDX-License-Identifier: GPL-3.0-only
"""Geometry regression tests for the SimXperience controller reference model."""
from __future__ import annotations

from simxperience_controller.body import HEAD_NODES, part_key
from simxperience_controller.fit import _state
from simxperience_controller.model import build_unique_parts
from simxperience_controller.params import SPEC, VARIANTS


def test_variant_instances(variant_instances):
    for v in VARIANTS:
        insts = variant_instances[v]
        assert tuple(i.group for i in insts) == ("shell",)
        assert {i.part_key for i in insts} == {part_key(v)}
        assert HEAD_NODES == ("shell",)


def test_overall_envelope_is_published_size(accuforce_shell, variant_assemblies):
    for body in (accuforce_shell, variant_assemblies["accuforce"]):
        bb = body.bounding_box()
        assert abs(bb.size.X - 290.0) < 0.01 and abs(bb.size.Y - 156.0) < 0.01 and abs(bb.size.Z - 80.0) < 0.01
        assert abs(bb.min.Z) < 0.01 and abs(bb.max.Z - 80.0) < 0.01


def test_solids_are_valid(variant_instances):
    for v in VARIANTS:
        inst = variant_instances[v][0]
        assert inst.body.is_valid and len(inst.body.solids()) == 1


def test_unique_parts():
    parts = build_unique_parts(SPEC)
    assert set(parts) == {"shell-accuforce", "shell-gseat", "shell-gbelt"}


def test_mount_hole_centres_follow_published_pattern():
    centres = SPEC.mount_hole_centers
    assert len(centres) == 4
    xs = sorted({round(c[0], 3) for c in centres})
    ys = sorted({round(c[1], 3) for c in centres})
    assert abs((xs[-1] - xs[0]) - 10.75 * 25.4) < 1e-6
    assert abs((ys[-1] - ys[0]) - 4.0 * 25.4) < 1e-6
    assert abs(xs[1] - 136.525) < 1e-6 and abs(ys[1] - 50.8) < 1e-6
    grommets = [(round(x, 3), round(y, 3)) for x, y in SPEC.grommet_centers]
    assert len(grommets) == 6
    assert (0.0, -50.8) not in grommets
    assert all(abs(abs(y) - 2.585 * 25.4) < 1e-3 for _, y in grommets)
    assert (0.0, round(-2.585 * 25.4, 3)) in grommets and (0.0, round(2.585 * 25.4, 3)) in grommets
    corners = [(round(x, 3), round(y, 3)) for x, y in SPEC.corner_grommet_centers]
    assert (round(4.585 * 25.4, 3), round(2.585 * 25.4, 3)) in corners


def test_plate_screw_centres():
    pts = [(round(x, 3), round(y, 3)) for x, y in SPEC.plate_screw_centers]
    assert len(pts) == 8
    assert (107.95, 57.15) in pts
    assert (9.525, 57.15) in pts


def test_flange_hole_sizes_match_drawing_callouts():
    # dimensioned on the drawing: O0.086 in I.D. / O0.250 in O.D., 8 places
    assert abs(SPEC.plate_screw_hole_dia_mm - 0.086 * 25.4) < 1e-9
    assert abs(SPEC.plate_screw_cbore_dia_mm - 0.250 * 25.4) < 1e-9
    assert len(SPEC.plate_screw_centers) == 8
    # mounting hole pattern is dimensioned 10.75 x 4.0 in on centre; hole scaled 3/16 in
    assert abs(SPEC.mount_pitch_x_mm - 10.75 * 25.4) < 1e-9
    assert abs(SPEC.mount_pitch_y_mm - 4.0 * 25.4) < 1e-9
    assert abs(SPEC.mount_hole_dia_mm - 0.1875 * 25.4) < 1e-9
    # grommet rows dimensioned 2.585 in; columns 4.585 in; 6 places
    assert len(SPEC.grommet_centers) == 6
    for x, y in SPEC.grommet_centers:
        assert abs(abs(y) - 2.585 * 25.4) < 1e-9
        assert abs(x) in (0.0,) or abs(abs(x) - 4.585 * 25.4) < 1e-9
    assert SPEC.centre_hole_dia_mm < SPEC.centre_hole_cbore_dia_mm


def test_integrated_flange_ears_are_part_of_the_bottom():
    assert SPEC.body_length_mm + 2 * SPEC.flange_ear_length_mm == SPEC.length_mm
    assert SPEC.flange_ear_length_mm == 16.0
    assert 50.0 < SPEC.flange_tip_half_width_mm < 58.0
    # ears reach past the 258 mm body but only in the bottom flange band
    assert abs(SPEC.flange_shoulder_c - SPEC.length_mm / 2.0 - SPEC.flange_tip_half_width_mm) < 1e-9


def test_flange_ear_geometry_is_solid_at_bottom_and_open_above(accuforce_shell):
    fh = SPEC.flange_height_mm
    zc = fh / 2.0
    # material in the ear at the tip and at the mounting hole
    assert _state(accuforce_shell, -(SPEC.length_mm / 2.0 - 4.0), 0.0, zc) == "in"
    assert _state(accuforce_shell, 136.525, 50.8, zc) == "out"  # mounting hole
    assert _state(accuforce_shell, 141.0, 50.8, zc) == "in"
    # nothing above the ear: the body is only 258 mm long
    assert _state(accuforce_shell, -(SPEC.length_mm / 2.0 - 4.0), 0.0, fh + 5.0) == "out"
    # shoulder chamfer: at x = 140 the ear half-width is 199.68 - 140 = 59.68 mm
    assert _state(accuforce_shell, 140.0, 55.0, zc) == "in"
    assert _state(accuforce_shell, 140.0, 63.0, zc) == "out"
