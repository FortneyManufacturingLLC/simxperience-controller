# SPDX-License-Identifier: GPL-3.0-only
"""Drawing-spec and datum checks for the SimXperience controller reference model."""
from __future__ import annotations

from simxperience_controller.fit import check_simxperience_controller, envelopes
from simxperience_controller.params import SPEC, VARIANTS


def test_all_fit_checks_pass_for_all_variants(variant_instances):
    for v in VARIANTS:
        report = check_simxperience_controller(SPEC, v, instances=variant_instances[v])
        failed = [c for c in report.checks if not c.ok]
        assert report.ok, (v, failed)
        assert report.variant == v
        assert {c.name for c in report.checks} == {
            "enclosure_envelope",
            "mounting_flange_envelope",
            "mount_holes_10.75x4.0in",
            "flange_grommets_slots_screws",
            "lid_recess",
            "connector_face_openings",
            "vent_slots",
            "iec_end_face_openings",
        }


def test_report_to_dict_shape(variant_instances):
    payload = check_simxperience_controller(SPEC, "gseat", instances=variant_instances["gseat"]).to_dict()
    assert payload["ok"] is True
    assert payload["case"] == "simxperience-controller" and payload["variant"] == "gseat"
    assert len(payload["checks"]) == 8
    assert payload["envelopes_mm"]["overall"]["min"] == [-150.0, -81.0, -5.0]
    assert payload["envelopes_mm"]["overall"]["max"] == [150.0, 81.0, 80.0]


def test_envelopes():
    env = envelopes(SPEC)
    assert env["enclosure"]["min"] == [-145.0, -78.0, 0.0]
    assert env["enclosure"]["max"] == [145.0, 78.0, 80.0]
    assert env["mounting_flange"]["min"] == [-150.0, -81.0, -5.0]
    assert env["mounting_flange"]["max"] == [150.0, 81.0, 0.0]
    mh = env["mount_holes"]
    assert mh["pitch_mm"] == [273.05, 101.6]
    assert mh["centres_xy_mm"] == [
        [-136.525, -50.8],
        [136.525, -50.8],
        [-136.525, 50.8],
        [136.525, 50.8],
    ]
    assert len(mh["grommet_centres_xy_mm"]) == 6
    assert env["connector_face_y"] == -78.0
    assert env["iec_end_face_x"] == -145.0
    lid = env["top_lid_recess"]
    assert lid["min"][2] == 79.2 and lid["max"][2] == 80.0
