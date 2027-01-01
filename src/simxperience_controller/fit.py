# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Published-spec checks and datums for the SimXperience controller reference model.

:func:`envelopes` exposes the boxes and hole patterns a rig or mount design
needs (overall envelope, 10.75 x 4.0 in mounting pattern, port positions).
:func:`check_simxperience_controller` checks the built geometry against
SimXperience's published drawings (290 x 156 x 80 mm envelope; mounting holes
10.75 x 4.0 in on centre) and reports the derived datums.
"""
from __future__ import annotations

from dataclasses import dataclass

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT

from .model import build_instances
from .params import SPEC, ControllerSpec


@dataclass(frozen=True)
class FitCheck:
    """One pass/fail published-spec check."""

    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class FitReport:
    """Result of checking the built model against the published drawings."""

    spec_key: str
    checks: tuple[FitCheck, ...]
    envelopes_mm: dict
    datums_mm: dict

    @property
    def ok(self) -> bool:
        return all(c.ok for c in self.checks)

    @property
    def errors(self) -> list[FitCheck]:
        return [c for c in self.checks if not c.ok]

    def to_dict(self) -> dict:
        return {
            "case": self.spec_key,
            "ok": self.ok,
            "checks": [{"name": c.name, "ok": c.ok, "detail": c.detail} for c in self.checks],
            "envelopes_mm": self.envelopes_mm,
            "datums_mm": self.datums_mm,
        }


def _state(shape, x: float, y: float, z: float) -> str:
    """Classify a point against a solid: 'in', 'out' or 'on'."""
    clf = BRepClass3d_SolidClassifier(shape.wrapped)
    clf.Perform(gp_Pnt(float(x), float(y), float(z)), 1e-6)
    state = clf.State()
    return "in" if state == TopAbs_IN else ("on" if state == TopAbs_ON else "out")


def _box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> dict:
    return {
        "min": [round(v, 3) for v in (x0, y0, z0)],
        "max": [round(v, 3) for v in (x1, y1, z1)],
    }


def envelopes(spec: ControllerSpec = SPEC) -> dict:
    """Derived boxes in the model frame (X length, Y width, Z up)."""
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    return {
        "overall": _box(-L / 2.0, L / 2.0, -W / 2.0, W / 2.0, 0.0, H),
        "top_lid_recess": _box(
            -spec.lid_length_mm / 2.0, spec.lid_length_mm / 2.0,
            -spec.lid_width_mm / 2.0, spec.lid_width_mm / 2.0,
            H - spec.lid_recess_depth_mm, H,
        ),
        "mount_holes": {
            "pitch_mm": [round(spec.mount_pitch_x_mm, 3), round(spec.mount_pitch_y_mm, 3)],
            "pitch_in": [10.75, 4.0],
            "centres_xy_mm": [
                [round(x, 3), round(y, 3)] for x, y in spec.mount_hole_centers
            ],
            "hole_dia_mm": spec.mount_hole_dia_mm,
            "counterbore_dia_mm": spec.mount_counterbore_dia_mm,
            "counterbore_depth_mm": spec.mount_counterbore_depth_mm,
        },
        "connector_face_y": -W / 2.0,
        "iec_end_face_x": -L / 2.0,
    }


def _datums(spec: ControllerSpec) -> dict:
    return {
        "frame": "X length (-145..145), Y width (-78..78), Z up (0..80); mm",
        "envelope_mm": [spec.length_mm, spec.width_mm, spec.height_mm],
        "envelope_in": [11.4, 6.2, 3.1],
        "mount_holes_in": {"pitch": [10.75, 4.0], "note": "on centre, 4 holes"},
        "connector_face": "Y = -78 (USB-B x2, analog header, accessory jacks, 7 side vents)",
        "iec_end_face": "X = -145 (IEC C14 inlet, motor power header, encoder jack)",
        "lid_screws": [[round(x, 3), round(y, 3)] for x, y in spec.lid_screw_centres],
    }


def check_simxperience_controller(
    spec: ControllerSpec = SPEC, instances=None
) -> FitReport:
    """Check the built model against SimXperience's published drawings."""
    insts = instances if instances is not None else build_instances(spec)
    shell = insts[0].body
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    checks: list[FitCheck] = []

    # --- 1. overall envelope -------------------------------------------------------
    bb = shell.bounding_box()
    ok = (
        abs(bb.size.X - L) < 0.05
        and abs(bb.size.Y - W) < 0.05
        and abs(bb.size.Z - H) < 0.05
        and abs(bb.min.Z) < 0.01
        and abs(bb.max.Z - H) < 0.01
    )
    checks.append(
        FitCheck(
            "overall_envelope",
            ok,
            f"bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm "
            f"(drawing 11.4 x 6.2 x 3.1 in = {L:g} x {W:g} x {H:g} mm)",
        )
    )

    # --- 2. mounting holes 10.75 x 4.0 in on centre, through bottom ---------------
    ok = True
    details = []
    for cx, cy in spec.mount_hole_centers:
        # centre of the hole is void just above the bottom face
        s_hole = _state(shell, cx, cy, 0.6)
        # inside the counterbore ring (r 5.5) at z 0.9 -> void; outside (r 6.0) -> material
        s_cb_in = _state(shell, cx + 5.0, cy, 0.9)
        s_cb_out = _state(shell, cx + 6.0, cy, 0.9)
        # below counterbore (z 2.5) only the O5 hole is void; r 3.2 is material
        s_hole_in = _state(shell, cx + 2.0, cy, 2.5)
        s_hole_out = _state(shell, cx + 3.5, cy, 2.5)
        good = (
            s_hole == "out" and s_cb_in == "out" and s_cb_out == "in"
            and s_hole_in == "out" and s_hole_out == "in"
        )
        ok = ok and good
        details.append(f"({cx:.2f},{cy:.2f}): {s_hole}/{s_cb_in}/{s_cb_out}/{s_hole_in}/{s_hole_out}")
    checks.append(
        FitCheck(
            "mount_holes_10.75x4.0in",
            ok,
            f"pitch {spec.mount_pitch_x_mm:.2f} x {spec.mount_pitch_y_mm:.2f} mm "
            f"(10.75 x 4.0 in) on centre; probes: " + "; ".join(details),
        )
    )

    # --- 3. base plate screw holes + centre hole (flange drawing) -------------------
    ok = True
    for x, y in spec.plate_screw_centers:
        if _state(shell, x, y, 0.6) != "out" or _state(shell, x + 4.0, y, 0.6) != "in":
            ok = False
    if _state(shell, 0.0, 0.0, 0.6) != "out" or _state(shell, 0.0, 7.0, 0.6) != "in":
        ok = False
    checks.append(
        FitCheck(
            "base_plate_screws",
            ok,
            "8 screw holes at (+-4.25, +-2.25) in and (+-0.375, +-2.25) in + centre hole",
        )
    )

    # --- 4. lid recess on the top face ----------------------------------------------
    s_recess = _state(shell, 0.0, 0.0, H - 0.3)  # inside recess (H-0.8..H) -> void
    s_floor = _state(shell, 0.0, 0.0, H - 1.2)  # below recess floor -> material
    s_rim = _state(shell, L / 2.0 - 4.0, 20.0, H - 0.3)  # rim -> material
    ok = s_recess == "out" and s_floor == "in" and s_rim == "in"
    checks.append(
        FitCheck(
            "lid_recess",
            ok,
            f"recess at z>{H - spec.lid_recess_depth_mm:.1f}: centre {s_recess}, below {s_floor}, "
            f"rim {s_rim}",
        )
    )

    # --- 5. connector face openings (-Y) ----------------------------------------------
    y_face = -W / 2.0
    probes = []
    for x in spec.usb_b_x_mm:
        probes.append((f"usb{spec.port_z_mm:.0f}@{x:g}", _state(shell, x, y_face + 0.5, spec.port_z_mm), "out"))
    probes.append(("analog", _state(shell, spec.analog_x_mm, y_face + 0.5, spec.port_z_mm), "out"))
    probes.append(("acc_rect", _state(shell, spec.acc_rect_x_mm[0], y_face + 0.5, spec.port_z_mm), "out"))
    probes.append(("acc_round", _state(shell, spec.acc_round_x_mm, y_face + 0.5, spec.port_z_mm), "out"))
    probes.append(("wall_between", _state(shell, -51.0, y_face + 0.5, spec.port_z_mm), "in"))
    probes.append(("wall_above_ports", _state(shell, spec.analog_x_mm, y_face + 0.5, 50.0), "in"))
    ok = all(s == want for _, s, want in probes)
    checks.append(
        FitCheck(
            "connector_face_openings",
            ok,
            "; ".join(f"{n}={s}" for n, s, _ in probes),
        )
    )

    # --- 6. side + top vent slots -----------------------------------------------------
    probes = []
    x, top = spec.side_vent_x_mm[3], spec.side_vent_top_z_mm[3]
    probes.append(("side_vent", _state(shell, x, y_face + 0.5, (spec.side_vent_bottom_z_mm + top) / 2.0), "out"))
    probes.append(("side_rib", _state(shell, (spec.side_vent_x_mm[3] + spec.side_vent_x_mm[4]) / 2.0, y_face + 0.5, 50.0), "in"))
    x, ln = spec.top_vent_x_mm[-1], spec.top_vent_length_mm[-1]
    probes.append(("top_vent", _state(shell, x, spec.top_vent_y_center_mm, H - 1.0), "out"))
    probes.append(("top_web", _state(shell, (spec.top_vent_x_mm[-2] + spec.top_vent_x_mm[-1]) / 2.0, spec.top_vent_y_center_mm, H - 1.0), "in"))
    ok = all(s == want for _, s, want in probes)
    checks.append(FitCheck("vent_slots", ok, "; ".join(f"{n}={s}" for n, s, _ in probes)))

    # --- 7. IEC / motor / encoder end face (-X) -----------------------------------------
    x_face = -L / 2.0
    probes = []
    probes.append(("iec_cavity", _state(shell, x_face + 1.0, spec.iec_center_y_mm, spec.iec_center_z_mm), "out"))
    probes.append(("iec_wall", _state(shell, x_face + 1.0, spec.iec_center_y_mm, spec.iec_center_z_mm + 18.0), "in"))
    probes.append(("motor_cavity", _state(shell, x_face + 1.0, spec.motor_center_y_mm, spec.motor_center_z_mm), "out"))
    probes.append(("motor_wall", _state(shell, x_face + 1.0, spec.motor_center_y_mm, spec.motor_center_z_mm + 12.0), "in"))
    probes.append(("encoder", _state(shell, x_face + 1.0, spec.encoder_center_y_mm, spec.encoder_center_z_mm), "out"))
    probes.append(("encoder_wall", _state(shell, x_face + 1.0, spec.encoder_center_y_mm + 12.0, spec.encoder_center_z_mm), "in"))
    ok = all(s == want for _, s, want in probes)
    checks.append(
        FitCheck("iec_motor_encoder_face", ok, "; ".join(f"{n}={s}" for n, s, _ in probes))
    )

    return FitReport(
        spec_key=spec.key,
        checks=tuple(checks),
        envelopes_mm=envelopes(spec),
        datums_mm=_datums(spec),
    )


__all__ = ["FitCheck", "FitReport", "check_simxperience_controller", "envelopes"]
