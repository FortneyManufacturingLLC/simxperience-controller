# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Drawing-spec checks and datums for the SimXperience controller reference model.

:func:`envelopes` exposes the boxes and hole patterns a rig or mount design
needs (overall envelope, enclosure body, integrated mounting flange, 10.75 x
4.0 in hole pattern, grommets, plate screws). :func:`check_simxperience_controller`
checks one variant's built geometry against the published drawings.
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
    """Derived boxes in the model frame (X length, Y width, Z up)."""
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    BL, FH = spec.body_length_mm, spec.flange_height_mm
    return {
        "overall": _box(-L / 2.0, L / 2.0, -W / 2.0, W / 2.0, 0.0, H),
        "enclosure_body": _box(-BL / 2.0, BL / 2.0, -W / 2.0, W / 2.0, FH, H),
        "mounting_flange": _box(-L / 2.0, L / 2.0, -W / 2.0, W / 2.0, 0.0, FH),
        "flange_ear": {
            "tip_x_mm": round(L / 2.0, 3),
            "tip_half_width_mm": round(spec.flange_tip_half_width_mm, 3),
            "shoulder": "45 deg, tangent to the R body corner arcs",
            "note": "integrated bottom band of the enclosure (z 0..flange_height); "
            "flush with the 258 x 156 body on the long sides, ears reach 290 mm overall",
        },
        "top_lid_recess": _box(
            -spec.lid_length_mm / 2.0, spec.lid_length_mm / 2.0,
            -spec.lid_width_mm / 2.0, spec.lid_width_mm / 2.0,
            H - spec.lid_recess_depth_mm, H,
        ),
        "mount_holes": {
            "pitch_mm": [round(spec.mount_pitch_x_mm, 3), round(spec.mount_pitch_y_mm, 3)],
            "pitch_in": [10.75, 4.0],
            "hole_dia_mm": spec.mount_hole_dia_mm,
            "centres_xy_mm": [[round(x, 3), round(y, 3)] for x, y in spec.mount_hole_centers],
            "grommet_centres_xy_mm": [[round(x, 3), round(y, 3)] for x, y in spec.grommet_centers],
            "grommet_hole_dia_mm": spec.grommet_hole_dia_mm,
            "grommet_counterbore_dia_mm": spec.grommet_counterbore_dia_mm,
            "grommet_counterbore_depth_mm": spec.grommet_counterbore_depth_mm,
        },
        "connector_face_y": -W / 2.0,
        "iec_end_face_x": -BL / 2.0,
    }


def _datums(spec: ControllerSpec) -> dict:
    return {
        "frame": "X length (-145..145 flange, -129..129 body), Y width (-78..78), Z up 0..80; mm",
        "overall_mm": [spec.length_mm, spec.width_mm, spec.height_mm],
        "overall_in": [11.4, 6.2, 3.1],
        "body_mm": [spec.body_length_mm, spec.width_mm, spec.height_mm - spec.flange_height_mm],
        "flange_band_mm": [spec.length_mm, spec.width_mm, spec.flange_height_mm],
        "flange_ear_tip_half_width_mm": round(spec.flange_tip_half_width_mm, 3),
        "mount_holes_in": {
            "pitch": [10.75, 4.0],
            "note": "4 holes in the integrated flange ears + 6 bottom grommets",
        },
        "connector_face": "Y = -78 (body x -129..129)",
        "iec_end_face": "X = -129",
        "lid_screws": [[round(x, 3), round(y, 3)] for x, y in spec.lid_screw_centres],
    }


def check_simxperience_controller(
    spec: ControllerSpec = SPEC, variant: str = "accuforce", instances=None
) -> FitReport:
    """Check one variant's built geometry against SimXperience's published drawings."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    insts = instances if instances is not None else build_instances(spec, variant)
    shell = insts[0].body
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    BL, FH, R = spec.body_length_mm, spec.flange_height_mm, spec.corner_radius_mm
    checks: list[FitCheck] = []

    # --- 1. overall envelope (290 x 156 x 80) ----------------------------------------
    bb = shell.bounding_box()
    ok = (
        abs(bb.size.X - L) < 0.05 and abs(bb.size.Y - W) < 0.05 and abs(bb.size.Z - H) < 0.05
        and abs(bb.min.Z) < 0.01 and abs(bb.max.Z - H) < 0.01
    )
    checks.append(
        FitCheck(
            "overall_envelope", ok,
            f"bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm, z {bb.min.Z:.2f}..{bb.max.Z:.2f} "
            f"(drawing 11.4 x 6.2 x 3.1 in = {L:g} x {W:g} x {H:g} mm)",
        )
    )

    # --- 2. 258 x 156 body on the integrated bottom mounting flange -------------------
    probes = [
        ("body_wall_in", _state(shell, BL / 2.0 - 2.0, 0.0, 40.0), "in"),
        ("body_above_flange_in", _state(shell, -(BL / 2.0 - 4.0), 60.0, 40.0), "in"),
        ("corner_in", _state(shell, -(BL / 2.0 - 6.0), W / 2.0 - 8.0, 40.0), "in"),
        ("corner_out", _state(shell, -(BL / 2.0 - 0.7), W / 2.0 - 0.7, 40.0), "out"),
        ("flange_ear_in", _state(shell, -(L / 2.0 - 5.0), 0.0, FH / 2.0), "in"),
        ("flange_ear_tip_in", _state(shell, -(L / 2.0 - 2.0), 50.0, FH / 2.0), "in"),
        ("above_ear_out", _state(shell, -(L / 2.0 - 5.0), 0.0, FH + 5.0), "out"),
        ("shoulder_out", _state(shell, -(L / 2.0 - 5.0), 62.0, FH / 2.0), "out"),
        ("flange_flush_in", _state(shell, BL / 2.0 - 4.0, 60.0, FH / 2.0), "in"),
        ("body_beyond_flange_out", _state(shell, -(BL / 2.0 + 6.0), 70.0, 40.0), "out"),
    ]
    ok = all(s == want for _, s, want in probes)
    checks.append(
        FitCheck(
            "body_and_integrated_flange", ok,
            f"body {BL:g} x {W:g} mm (z {FH:g}..{H:g}) on an integrated {FH:g} mm bottom flange with "
            f"trapezoidal end ears to {L:g} mm (tip half-width {spec.flange_tip_half_width_mm:.1f}); "
            + "; ".join(f"{n}={s}" for n, s, _ in probes),
        )
    )

    # --- 3. mounting holes 10.75 x 4.0 in on centre, through the flange ears ---------
    zc = FH / 2.0
    ok = True
    details = []
    for cx, cy in spec.mount_hole_centers:
        sx = 1.0 if cx > 0 else -1.0
        s_hole = _state(shell, cx, cy, zc)
        s_wall = _state(shell, cx - sx * (spec.mount_hole_dia_mm / 2.0 + 1.5), cy, zc)
        s_tip = _state(shell, cx + sx * (spec.mount_hole_dia_mm / 2.0 + 2.5), cy, zc)
        good = s_hole == "out" and s_wall == "in" and s_tip == "in"
        ok = ok and good
        details.append(f"({cx:.2f},{cy:.2f}):{s_hole}/{s_wall}/{s_tip}")
    checks.append(
        FitCheck(
            "mount_holes_10.75x4.0in", ok,
            f"pitch {spec.mount_pitch_x_mm:.2f} x {spec.mount_pitch_y_mm:.2f} mm (10.75 x 4.0 in) on centre, "
            f"O{spec.mount_hole_dia_mm:.2f} (3/16 in) in the flange ears; probes: " + "; ".join(details),
        )
    )

    # --- 4. flange underside: grommets, notches, plate screws, centre hole ------------
    ok = True
    for cx, cy in spec.grommet_centers:
        s_hole = _state(shell, cx, cy, zc)
        s_cb = _state(shell, cx, cy - 7.0, 0.6)       # inside O17 x 1.2 counterbore from below
        s_cb_out = _state(shell, cx, cy - 10.0, 0.6)  # material outside the counterbore
        s_deep = _state(shell, cx, cy - 6.5, 2.5)     # above the counterbore, inside O10 bore ring
        if not (s_hole == "out" and s_cb == "out" and s_cb_out == "in" and s_deep == "in"):
            ok = False
    # 4 corner notches (45 deg toward the corners) + mid grommets without notch
    d = 8.0 / (2.0 ** 0.5)
    for cx, cy in spec.corner_grommet_centers:
        if _state(shell, cx + (d if cx > 0 else -d), cy + (d if cy > 0 else -d), zc) != "out":
            ok = False
    if _state(shell, 0.0, spec.grommet_y_mm + 7.0, zc) != "in":
        ok = False
    # 8 base-plate screws (O2.2 hole, O6.35 counterbore)
    for x, y in spec.plate_screw_centers:
        if _state(shell, x, y, zc) != "out" or _state(shell, x + 4.0, y, zc) != "in":
            ok = False
        if _state(shell, x + 2.5, y, 0.6) != "out" or _state(shell, x + 2.5, y, 2.5) != "in":
            ok = False
    # centre hole (O4.4 + O7.0 counterbore)
    if _state(shell, 0.0, 0.0, zc) != "out" or _state(shell, 0.0, 4.0, zc) != "in":
        ok = False
    if _state(shell, 2.8, 0.0, 0.6) != "out" or _state(shell, 2.8, 0.0, 2.5) != "in":
        ok = False
    checks.append(
        FitCheck(
            "flange_underside_grommets_screws", ok,
            "6 grommets O10 + O17 x 1.2 counterbore at (+-4.585, +-2.585) and (0, +-2.585) in, "
            "4 corner notches; 8 plate screws O0.086 in (2.184) + O0.250 in (6.35) counterbore at "
            "(+-4.25, +-2.25) and (+-0.375, +-2.25) in; centre hole O4.4 + O7.0 counterbore",
        )
    )

    # --- 5. lid recess on the top face ----------------------------------------------
    s_recess = _state(shell, 0.0, 0.0, H - 0.3)
    s_floor = _state(shell, 0.0, 0.0, H - 1.2)
    s_rim_x = _state(shell, BL / 2.0 - 5.0, 20.0, H - 0.3)
    s_rim_y = _state(shell, 0.0, W / 2.0 - 4.0, H - 0.3)
    ok = s_recess == "out" and s_floor == "in" and s_rim_x == "in" and s_rim_y == "in"
    checks.append(
        FitCheck(
            "lid_recess", ok,
            f"recess at z>{H - spec.lid_recess_depth_mm:.1f}: centre {s_recess}, below {s_floor}, "
            f"rim x {s_rim_x}, rim y {s_rim_y}",
        )
    )

    # --- 6. connector face openings (-Y), per variant --------------------------------
    y_face = -W / 2.0

    def front_out(x, z):
        return _state(shell, x, y_face + 0.5, z)

    probes = []
    if variant == "accuforce":
        pz = spec.port_z_mm
        for x in spec.usb_b_x_mm:
            probes.append((f"usb@{x:g}", front_out(x, pz), "out"))
        probes.append(("analog", front_out(spec.analog_x_mm, pz), "out"))
        for x in spec.acc_rect_x_mm:
            probes.append((f"acc_rect@{x:g}", front_out(x, pz), "out"))
        probes.append(("acc_round", front_out(spec.acc_round_x_mm, pz), "out"))
        probes.append(("wall_between", front_out(-51.0, pz), "in"))
        probes.append(("wall_above", front_out(-106.0, 60.0), "in"))
    else:
        pz = spec.drive_port_z_mm
        groups = spec.drive_port_x_mm
        for gx in groups:
            probes.append((f"latch@{gx:g}", front_out(gx + spec.drive_latch_offset_x_mm, pz), "out"))
            probes.append((f"10pin@{gx:g}", front_out(gx + spec.drive_10pin_offset_x_mm, pz), "out"))
        probes.append(("wall_above", front_out(groups[0] + spec.drive_10pin_offset_x_mm, 50.0), "in"))
        probes.append(
            ("wall_between", front_out((groups[0] + groups[1]) / 2.0, pz), "in")
        )
    ok = all(s == want for _, s, want in probes)
    checks.append(
        FitCheck(
            "connector_face_openings", ok,
            f"[{variant}] " + "; ".join(f"{n}={s}" for n, s, _ in probes),
        )
    )

    # --- 7. side + top vent slots ------------------------------------------------------
    probes = []
    x, top = spec.side_vent_x_mm[3], spec.side_vent_top_z_mm[3]
    probes.append(
        ("side_vent", _state(shell, x, y_face + 0.5, (spec.side_vent_bottom_z_mm + top) / 2.0), "out")
    )
    probes.append(
        ("side_rib", _state(shell, (spec.side_vent_x_mm[3] + spec.side_vent_x_mm[4]) / 2.0, y_face + 0.5, 50.0), "in")
    )
    x = spec.top_vent_x_mm[-1]
    probes.append(("top_vent", _state(shell, x, spec.top_vent_y_center_mm, H - 1.0), "out"))
    probes.append(
        ("top_web", _state(shell, (spec.top_vent_x_mm[-2] + spec.top_vent_x_mm[-1]) / 2.0, spec.top_vent_y_center_mm, H - 1.0), "in")
    )
    ok = all(s == want for _, s, want in probes)
    checks.append(FitCheck("vent_slots", ok, "; ".join(f"{n}={s}" for n, s, _ in probes)))

    # --- 8. end face (-X) openings, per variant ----------------------------------------
    x_face = -BL / 2.0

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
            ("usb", end_out(spec.gbelt_end_usb_y_mm, spec.port_z_mm), "out"),
            ("usb_wall", end_out(spec.gbelt_end_usb_y_mm + 14.0, spec.port_z_mm), "in"),
            ("rocker", end_out(spec.rocker_center_y_mm, spec.rocker_center_z_mm), "out"),
            ("rocker_wall", end_out(spec.rocker_center_y_mm, spec.rocker_center_z_mm + 14.0), "in"),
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
