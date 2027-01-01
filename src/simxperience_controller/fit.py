# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Drawing-spec checks and datums for the SimXperience controller reference model.

:func:`envelopes` exposes the boxes and hole patterns a rig or mount design
needs (enclosure, mounting flange, 10.75 x 4.0 in hole pattern, grommets,
plate screws). :func:`check_simxperience_controller` checks one variant's
built geometry against the published drawings.
"""
from __future__ import annotations

from dataclasses import dataclass

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT

from .model import build_instances
from .params import SPEC, VARIANTS, ControllerSpec


@dataclass(frozen=True)
class FitCheck:
    """One pass/fail published-spec check."""

    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class FitReport:
    """Result of checking one variant against the drawings."""

    spec_key: str
    variant: str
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
            "variant": self.variant,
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
    """Derived boxes in the model frame (X length, Y width, Z up; flange below z=0)."""
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    FL, FW, FT = spec.flange_length_mm, spec.flange_width_mm, spec.flange_thickness_mm
    return {
        "overall": _box(-FL / 2.0, FL / 2.0, -FW / 2.0, FW / 2.0, -FT, H),
        "enclosure": _box(-L / 2.0, L / 2.0, -W / 2.0, W / 2.0, 0.0, H),
        "mounting_flange": _box(-FL / 2.0, FL / 2.0, -FW / 2.0, FW / 2.0, -FT, 0.0),
        "top_lid_recess": _box(
            -spec.lid_length_mm / 2.0, spec.lid_length_mm / 2.0,
            -spec.lid_width_mm / 2.0, spec.lid_width_mm / 2.0,
            H - spec.lid_recess_depth_mm, H,
        ),
        "mount_holes": {
            "pitch_mm": [round(spec.mount_pitch_x_mm, 3), round(spec.mount_pitch_y_mm, 3)],
            "pitch_in": [10.75, 4.0],
            "centres_xy_mm": [[round(x, 3), round(y, 3)] for x, y in spec.mount_hole_centers],
            "grommet_centres_xy_mm": [[round(x, 3), round(y, 3)] for x, y in spec.grommet_centers],
            "grommet_hole_dia_mm": spec.grommet_hole_dia_mm,
            "grommet_counterbore_dia_mm": spec.grommet_counterbore_dia_mm,
            "grommet_counterbore_depth_mm": spec.grommet_counterbore_depth_mm,
        },
        "connector_face_y": -W / 2.0,
        "iec_end_face_x": -L / 2.0,
    }


def _datums(spec: ControllerSpec) -> dict:
    return {
        "frame": "X length (-145..145), Y width (-78..78), Z up; enclosure z 0..80, flange z -5..0; mm",
        "enclosure_mm": [spec.length_mm, spec.width_mm, spec.height_mm],
        "enclosure_in": [11.4, 6.2, 3.1],
        "flange_mm": [spec.flange_length_mm, spec.flange_width_mm, spec.flange_thickness_mm],
        "overall_with_flange_mm": [spec.flange_length_mm, spec.flange_width_mm, spec.height_mm + spec.flange_thickness_mm],
        "mount_holes_in": {"pitch": [10.75, 4.0], "note": "4 corner grommets on centre + 2 mid grommets"},
        "connector_face": "Y = -78",
        "iec_end_face": "X = -145",
        "lid_screws": [[round(x, 3), round(y, 3)] for x, y in spec.lid_screw_centres],
    }


def check_simxperience_controller(
    spec: ControllerSpec = SPEC, variant: str = "accuforce", instances=None
) -> FitReport:
    """Check one variant's built geometry against SimXperience's published drawings."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    insts = instances if instances is not None else build_instances(spec, variant)
    by_group = {inst.group: inst.body for inst in insts}
    shell = by_group["shell"]
    flange = by_group["flange"]
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    checks: list[FitCheck] = []

    # --- 1. enclosure envelope ------------------------------------------------------
    bb = shell.bounding_box()
    ok = (
        abs(bb.size.X - L) < 0.05 and abs(bb.size.Y - W) < 0.05 and abs(bb.size.Z - H) < 0.05
        and abs(bb.min.Z) < 0.01 and abs(bb.max.Z - H) < 0.01
    )
    checks.append(
        FitCheck(
            "enclosure_envelope", ok,
            f"shell bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, z {bb.min.Z:.2f}..{bb.max.Z:.2f} "
            f"(drawing 11.4 x 6.2 x 3.1 in = {L:g} x {W:g} x {H:g} mm)",
        )
    )

    # --- 2. mounting flange envelope ---------------------------------------------------
    fb = flange.bounding_box()
    FT = spec.flange_thickness_mm
    ok = (
        abs(fb.size.X - spec.flange_length_mm) < 0.05
        and abs(fb.size.Y - spec.flange_width_mm) < 0.05
        and abs(fb.size.Z - FT) < 0.05
        and abs(fb.min.Z + FT) < 0.01 and abs(fb.max.Z) < 0.01
    )
    checks.append(
        FitCheck(
            "mounting_flange_envelope", ok,
            f"flange bbox {fb.size.X:.2f} x {fb.size.Y:.2f} x {fb.size.Z:.2f} mm, z {fb.min.Z:.2f}..{fb.max.Z:.2f} "
            f"(flange under the enclosure, protruding past the 290 x 156 shell)",
        )
    )

    # --- 3. mounting holes 10.75 x 4.0 in on centre, through the flange --------------
    zc = -FT / 2.0
    ok = True
    details = []
    for cx, cy in spec.mount_hole_centers:
        s_hole = _state(flange, cx, cy, zc)
        s_wall = _state(flange, cx + spec.grommet_hole_dia_mm / 2.0 + 1.5, cy, zc)
        # counterbore from below: r 8 void at z = -FT + 0.6 ; material just outside
        s_cb_in = _state(flange, cx + 6.5, cy, -FT + 0.6)
        s_cb_out = _state(flange, cx + 9.5, cy, -FT + 0.6)
        good = s_hole == "out" and s_wall == "in" and s_cb_in == "out" and s_cb_out == "in"
        ok = ok and good
        details.append(f"({cx:.2f},{cy:.2f}):{s_hole}/{s_wall}/{s_cb_in}/{s_cb_out}")
    checks.append(
        FitCheck(
            "mount_holes_10.75x4.0in", ok,
            f"pitch {spec.mount_pitch_x_mm:.2f} x {spec.mount_pitch_y_mm:.2f} mm (10.75 x 4.0 in) on centre; probes: "
            + "; ".join(details),
        )
    )

    # --- 4. flange grommets (2 mid), keyhole slots, plate screws, centre hole --------
    ok = True
    hy = spec.mount_pitch_y_mm / 2.0
    for gy in (-hy, hy):
        if _state(flange, 0.0, gy, zc) != "out" or _state(flange, 0.0, gy + 8.0, zc) != "in":
            ok = False
    # corner keyhole slot: a point between the corner grommet and the plate corner is void
    for cx, cy in spec.mount_hole_centers:
        sx = 1.0 if cx > 0 else -1.0
        sy = 1.0 if cy > 0 else -1.0
        px, py = cx + sx * 8.0, cy + sy * 8.0
        if _state(flange, px, py, zc) != "out":
            ok = False
    for x, y in spec.plate_screw_centers:
        if _state(flange, x, y, zc) != "out" or _state(flange, x + 4.0, y, zc) != "in":
            ok = False
    if _state(flange, 0.0, 0.0, zc) != "out" or _state(flange, 0.0, 8.0, zc) != "in":
        ok = False
    checks.append(
        FitCheck(
            "flange_grommets_slots_screws", ok,
            "2 mid grommets at (0, +-50.8); 4 corner keyhole slots; 8 plate screws at (+-4.25, +-2.25) in and "
            "(+-0.375, +-2.25) in; centre hole",
        )
    )

    # --- 5. lid recess on the top face ----------------------------------------------
    s_recess = _state(shell, 0.0, 0.0, H - 0.3)
    s_floor = _state(shell, 0.0, 0.0, H - 1.2)
    s_rim = _state(shell, L / 2.0 - 4.0, 20.0, H - 0.3)
    ok = s_recess == "out" and s_floor == "in" and s_rim == "in"
    checks.append(
        FitCheck(
            "lid_recess", ok,
            f"recess at z>{H - spec.lid_recess_depth_mm:.1f}: centre {s_recess}, below {s_floor}, rim {s_rim}",
        )
    )

    # --- 6. connector face openings (-Y), per variant --------------------------------
    y_face = -W / 2.0
    tf = (0.5, 1e9)  # probe just inside the face

    def front_out(x, z):
        return _state(shell, x, y_face + 0.5, z)

    probes = []
    if variant == "accuforce":
        for x in spec.usb_b_x_mm:
            probes.append((f"usb@{x:g}", front_out(x, spec.port_z_mm)))
        probes.append(("analog", front_out(spec.analog_x_mm, spec.port_z_mm)))
        probes.append(("acc_rect", front_out(spec.acc_rect_x_mm[0], spec.port_z_mm)))
        probes.append(("acc_round", front_out(spec.acc_round_x_mm, spec.port_z_mm)))
        probes.append(("wall_between", front_out(-51.0, spec.port_z_mm)))
    else:
        groups = spec.gseat_group_x_mm if variant == "gseat" else spec.gbelt_group_x_mm
        for gx in groups:
            probes.append((f"10pin@{gx:g}", front_out(gx, spec.gseat_10pin_z_mm)))
            probes.append((f"big@{gx:g}", front_out(gx, spec.gseat_big_z_mm)))
        probes.append(("wall_above", front_out(groups[0], 62.0)))
        probes.append(("wall_between", front_out((groups[0] + groups[1]) / 2.0, spec.gseat_big_z_mm)))
    ok = all(s == "out" for n, s in probes if not n.startswith("wall")) and all(
        s == "in" for n, s in probes if n.startswith("wall")
    )
    checks.append(
        FitCheck("connector_face_openings", ok, f"[{variant}] " + "; ".join(f"{n}={s}" for n, s in probes))
    )

    # --- 7. side + top vent slots ------------------------------------------------------
    probes = []
    x, top = spec.side_vent_x_mm[3], spec.side_vent_top_z_mm[3]
    probes.append(("side_vent", _state(shell, x, y_face + 0.5, (spec.side_vent_bottom_z_mm + top) / 2.0), "out"))
    probes.append(("side_rib", _state(shell, (spec.side_vent_x_mm[3] + spec.side_vent_x_mm[4]) / 2.0, y_face + 0.5, 50.0), "in"))
    x, ln = spec.top_vent_x_mm[-1], spec.top_vent_length_mm[-1]
    probes.append(("top_vent", _state(shell, x, spec.top_vent_y_center_mm, H - 1.0), "out"))
    probes.append(("top_web", _state(shell, (spec.top_vent_x_mm[-2] + spec.top_vent_x_mm[-1]) / 2.0, spec.top_vent_y_center_mm, H - 1.0), "in"))
    ok = all(s == want for _, s, want in probes)
    checks.append(FitCheck("vent_slots", ok, "; ".join(f"{n}={s}" for n, s, _ in probes)))

    # --- 8. end face (-X) openings, per variant ----------------------------------------
    x_face = -L / 2.0

    def end_out(y, z):
        return _state(shell, x_face + 1.0, y, z)

    probes = [
        ("iec_cavity", end_out(spec.iec_center_y_mm, spec.iec_center_z_mm), "out"),
        ("iec_wall", end_out(spec.iec_center_y_mm, spec.iec_center_z_mm + 18.0), "in"),
    ]
    if variant == "accuforce":
        probes += [
            ("motor_cavity", end_out(spec.motor_center_y_mm, spec.motor_center_z_mm), "out"),
            ("motor_wall", end_out(spec.motor_center_y_mm, spec.motor_center_z_mm + 12.0), "in"),
            ("encoder", end_out(spec.encoder_center_y_mm, spec.encoder_center_z_mm), "out"),
            ("encoder_wall", end_out(spec.encoder_center_y_mm + 12.0, spec.encoder_center_z_mm), "in"),
        ]
    elif variant == "gseat":
        probes += [
            ("usb", end_out(spec.gseat_end_usb_y_mm, spec.port_z_mm), "out"),
            ("usb_wall", end_out(spec.gseat_end_usb_y_mm + 14.0, spec.port_z_mm), "in"),
        ]
    else:
        probes += [
            ("rocker", end_out(spec.rocker_center_y_mm, spec.rocker_center_z_mm), "out"),
            ("rocker_wall", end_out(spec.rocker_center_y_mm, spec.rocker_center_z_mm + 14.0), "in"),
            ("usb", end_out(spec.gbelt_end_usb_y_mm, spec.port_z_mm), "out"),
        ]
    ok = all(s == want for _, s, want in probes)
    checks.append(
        FitCheck("iec_end_face_openings", ok, f"[{variant}] " + "; ".join(f"{n}={s}" for n, s, _ in probes))
    )

    return FitReport(
        spec_key=spec.key,
        variant=variant,
        checks=tuple(checks),
        envelopes_mm=envelopes(spec),
        datums_mm=_datums(spec),
    )


__all__ = ["FitCheck", "FitReport", "check_simxperience_controller", "envelopes"]
