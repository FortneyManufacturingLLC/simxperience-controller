# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience controller enclosure geometry (the "classic" AccuForce / GS-5 / G-Belt box).

All dimensions come from :class:`simxperience_controller.params.ControllerSpec`.
Frame: +X along the long axis (290 mm), +Y across the width (156 mm), +Z up
from the bottom (0..80). Connector/vent face: -Y long side. IEC / motor /
encoder end: -X end face.
"""
from __future__ import annotations

from build123d import (
    Axis,
    Box,
    Circle,
    Compound,
    Plane,
    Pos,
    RectangleRounded,
    Rot,
    SlotOverall,
    chamfer,
    extrude,
    fillet,
)

from .geom import AssemblyInstance, cyl
from .params import SPEC, ControllerSpec

#: Viewer / export node order (one layer per node).
HEAD_NODES: tuple[str, ...] = ("shell",)

#: -Y long face plane: local u -> +X, local v -> +Z, local +z -> -Y (outward).
FRONT_PLANE = Plane(origin=(0, -78.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
#: -X end face plane: local u -> -Y, local v -> +Z, local +z -> -X (outward).
END_PLANE = Plane(origin=(-145.0, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))


def _sx(spec: ControllerSpec) -> float:
    return -spec.width_mm / 2.0


def _ex(spec: ControllerSpec) -> float:
    return -spec.length_mm / 2.0


def _front_plane(spec: ControllerSpec) -> Plane:
    return Plane(origin=(0, _sx(spec), 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


def _end_plane(spec: ControllerSpec) -> Plane:
    return Plane(origin=(_ex(spec), 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))


def _cut_front(plane: Plane, u: float, v: float, sketch, depth: float):
    """Pocket of ``depth`` from the -Y face inward, sketch centred at local (u, v)."""
    return plane * (Pos(u, v) * extrude(sketch, amount=-depth))


def _seam_ring(spec: ControllerSpec):
    r = spec.corner_radius_mm
    d = spec.seam_depth_mm
    outer = RectangleRounded(spec.length_mm, spec.width_mm, r)
    inner = RectangleRounded(spec.length_mm - 2 * d, spec.width_mm - 2 * d, max(r - d, 0.1))
    return outer - inner


def build_shell(spec: ControllerSpec = SPEC):
    """The complete controller enclosure as a single solid."""
    L, W, H = spec.length_mm, spec.width_mm, spec.height_mm
    R = spec.corner_radius_mm

    # --- enclosure body ---------------------------------------------------------
    body = extrude(RectangleRounded(L, W, R), amount=H)
    body = chamfer(
        body.edges().filter_by_position(Axis.Z, -0.01, 0.01), spec.bottom_edge_chamfer_mm
    )
    body = fillet(
        body.edges().filter_by_position(Axis.Z, H - 0.01, H + 0.01), spec.top_edge_fillet_mm
    )

    # --- perimeter seams (base plate joint + lid joint) ---------------------------
    for zc in (spec.base_seam_z_mm, spec.lid_seam_z_mm):
        groove = Pos(0, 0, zc - 0.4) * extrude(_seam_ring(spec), amount=0.8 + spec.seam_depth_mm)
        body = body - groove

    # --- lid recess on the top face ----------------------------------------------
    lid = Pos(0, 0, H - spec.lid_recess_depth_mm) * extrude(
        RectangleRounded(spec.lid_length_mm, spec.lid_width_mm, spec.lid_radius_mm),
        amount=spec.lid_recess_depth_mm + 1.0,
    )
    body = body - lid

    # --- lid screws: 6 shallow counterbores in the rim ----------------------------
    for sx, sy in spec.lid_screw_centres:
        body = body - cyl(
            sx, sy, spec.lid_screw_recess_dia_mm, H - spec.lid_screw_recess_depth_mm, H + 1.0
        )

    # --- top vents: 7 slots along Y, lengths growing toward +X -------------------
    for x, length in zip(spec.top_vent_x_mm, spec.top_vent_length_mm):
        cut = Pos(x, spec.top_vent_y_center_mm, H - spec.top_vent_depth_mm) * Rot(0, 0, 90) * extrude(
            SlotOverall(length, spec.top_vent_width_mm), amount=spec.top_vent_depth_mm + 0.8
        )
        body = body - cut

    # --- bottom: 4 corner mounting holes (10.75 x 4.0 in on centre) --------------
    for x, y in spec.mount_hole_centers:
        body = body - cyl(x, y, spec.mount_counterbore_dia_mm, -1.0, spec.mount_counterbore_depth_mm)
        body = body - cyl(x, y, spec.mount_hole_dia_mm, -1.0, spec.mount_hole_depth_mm)

    # --- bottom: 8 base-plate screw holes + centre hole ---------------------------
    for x, y in spec.plate_screw_centers:
        body = body - cyl(
            x, y, spec.plate_screw_cbore_dia_mm, -1.0, spec.plate_screw_cbore_depth_mm
        )
        body = body - cyl(x, y, spec.plate_screw_hole_dia_mm, -1.0, spec.plate_screw_hole_depth_mm)
    body = body - cyl(0, 0, spec.centre_hole_cbore_dia_mm, -1.0, 1.5)
    body = body - cyl(0, 0, spec.centre_hole_dia_mm, -1.0, 3.0)

    # --- -Y face: ventilation slots ------------------------------------------------
    fp = _front_plane(spec)
    for x, top in zip(spec.side_vent_x_mm, spec.side_vent_top_z_mm):
        h = top - spec.side_vent_bottom_z_mm
        zc = spec.side_vent_bottom_z_mm + h / 2.0
        sk = Rot(0, 0, 90) * SlotOverall(h, spec.side_vent_width_mm)
        body = body - _cut_front(fp, x, zc, sk, spec.side_vent_depth_mm)

    # --- -Y face: USB-B ports, analog header, accessory jacks ---------------------
    zc = spec.port_z_mm
    for x in spec.usb_b_x_mm:
        w, h = spec.usb_b_size_mm
        sk = RectangleRounded(w, h, 1.2)
        body = body - _cut_front(fp, x, zc, sk, spec.usb_b_depth_mm)

    w, h = spec.analog_size_mm
    body = body - _cut_front(fp, spec.analog_x_mm, zc, RectangleRounded(w, h, 1.2), spec.analog_depth_mm)
    for i in range(spec.analog_pin_cols):
        for j in range(spec.analog_pin_rows):
            u = spec.analog_x_mm + (i - (spec.analog_pin_cols - 1) / 2.0) * spec.analog_pin_pitch_mm
            v = zc + (j - (spec.analog_pin_rows - 1) / 2.0) * spec.analog_pin_pitch_mm
            body = body - _cut_front(
                fp, u, v, Circle(spec.analog_pin_dia_mm / 2.0),
                spec.analog_depth_mm + spec.analog_pin_depth_mm,
            )

    aw, ah = spec.acc_rect_size_mm
    for x in spec.acc_rect_x_mm:
        body = body - _cut_front(fp, x, zc, RectangleRounded(aw, ah, 1.0), spec.acc_depth_mm)
    body = body - _cut_front(fp, spec.acc_round_x_mm, zc, Circle(spec.acc_round_dia_mm / 2.0), spec.acc_depth_mm)

    # --- -X end face: IEC inlet, motor power, encoder ------------------------------
    ep = _end_plane(spec)
    ex = _ex(spec)

    def end_cut(world_y: float, world_z: float, sketch, depth: float):
        # END_PLANE local u = -(world y + ex_origin) ; plane origin sits at x = ex, u = 0 -> y = 0
        return _cut_front(ep, -world_y, world_z, sketch, depth)

    # IEC C14 inlet with flange recess
    fw, fh = spec.iec_flange_mm
    iy, iz = spec.iec_center_y_mm, spec.iec_center_z_mm
    body = body - end_cut(iy, iz, RectangleRounded(fw, fh, 2.5), spec.iec_flange_depth_mm)
    cw, ch = spec.iec_cavity_mm
    body = body - end_cut(iy, iz, RectangleRounded(cw, ch, 2.0), spec.iec_cavity_depth_mm)
    for dy, dz, sw, sh in spec.iec_pin_slots:
        body = body - end_cut(
            iy + dy, iz + dz, RectangleRounded(sw, sh, 1.0),
            spec.iec_cavity_depth_mm + spec.iec_pin_depth_mm,
        )
    for sy in (-1.0, 1.0):
        body = body - end_cut(
            iy + sy * spec.iec_flange_screw_pitch_mm / 2.0, iz,
            Circle(spec.iec_flange_screw_dia_mm / 2.0), 8.0,
        )

    # Motor power: Molex 2x4 power header
    mw, mh = spec.motor_size_mm
    my, mz = spec.motor_center_y_mm, spec.motor_center_z_mm
    body = body - end_cut(my, mz, RectangleRounded(mw, mh, 2.0), spec.motor_depth_mm)
    for i in range(spec.motor_pin_cols):
        for j in range(spec.motor_pin_rows):
            u = my + (i - (spec.motor_pin_cols - 1) / 2.0) * spec.motor_pin_pitch_mm
            v = mz + (j - (spec.motor_pin_rows - 1) / 2.0) * spec.motor_pin_pitch_mm
            body = body - end_cut(
                u, v, Circle(spec.motor_pin_dia_mm / 2.0),
                spec.motor_depth_mm + spec.motor_pin_depth_mm,
            )

    # Encoder: RJ-style jack
    ew, eh = spec.encoder_size_mm
    body = body - end_cut(
        spec.encoder_center_y_mm, spec.encoder_center_z_mm, RectangleRounded(ew, eh, 1.2),
        spec.encoder_depth_mm,
    )
    return body


def build_head_instances(spec: ControllerSpec = SPEC) -> list[AssemblyInstance]:
    """The enclosure body in the model frame (single viewer node)."""
    return [AssemblyInstance("shell", "shell", "shell", build_shell(spec))]


def build_head_assembly(spec: ControllerSpec = SPEC) -> Compound:
    """The complete controller reference model as one compound."""
    return Compound(
        children=[inst.body for inst in build_head_instances(spec)],
        label="simxperience-controller",
    )


__all__ = ["HEAD_NODES", "build_head_assembly", "build_head_instances", "build_shell"]
