# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience controller enclosure geometry, three connector variants.

One enclosure: a 258 x 156 mm body rising from an integrated bottom mounting
flange (z 0..10) whose trapezoidal ears reach the 290 x 156 mm overall
envelope; the flange underside carries the 10.75 x 4.0 in mounting holes, six
grommet/feet holes, eight base-plate screws and the centre hole. Only the
connector cut-outs differ between the variants (``variant`` = accuforce |
gseat | gbelt). All dimensions come from
:class:`simxperience_controller.params.ControllerSpec`.

Frame: +X along the long axis (-145..145), +Y across the width (-78..78),
+Z up from the bottom face (0..80). Connector/vent face: -Y long side.
IEC end face: -X.
"""
from __future__ import annotations

import math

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

from .geom import AssemblyInstance, cyl, polygon, rrect, slab
from .params import SPEC, VARIANTS, ControllerSpec

#: Viewer / export node order (one layer per node).
HEAD_NODES: tuple[str, ...] = ("shell",)


def part_key(variant: str) -> str:
    """Part key of one variant (``shell-<variant>``)."""
    return f"shell-{variant}"


def _front_plane(spec: ControllerSpec) -> Plane:
    return Plane(origin=(0, -spec.width_mm / 2.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


def _end_plane(spec: ControllerSpec) -> Plane:
    return Plane(origin=(-spec.body_half_length_mm, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))


def _cut_front(plane: Plane, u: float, v: float, sketch, depth: float):
    """Pocket of ``depth`` from the -Y face inward, sketch centred at local (u, v)."""
    return plane * (Pos(u, v) * extrude(sketch, amount=-depth))


def _seam_ring(spec: ControllerSpec):
    r = spec.corner_radius_mm
    d = spec.seam_depth_mm
    L, W = spec.body_length_mm, spec.width_mm
    outer = RectangleRounded(L, W, r)
    inner = RectangleRounded(L - 2 * d, W - 2 * d, max(r - d, 0.1))
    return outer - inner


def _header(plane, cx, cz, size, cols, rows, pitch, pin_dia, depth, pin_depth):
    """Pocket + pin holes for a rectangular header."""
    cuts = _cut_front(plane, cx, cz, RectangleRounded(size[0], size[1], 1.2), depth)
    for i in range(cols):
        for j in range(rows):
            du = (i - (cols - 1) / 2.0) * pitch
            dv = (j - (rows - 1) / 2.0) * pitch
            cuts = cuts + _cut_front(
                plane, cx + du, cz + dv, Circle(pin_dia / 2.0), depth + pin_depth
            )
    return cuts


def _iec_cut(spec: ControllerSpec, end_cut):
    iy, iz = spec.iec_center_y_mm, spec.iec_center_z_mm
    body = end_cut(
        iy, iz, RectangleRounded(spec.iec_flange_mm[0], spec.iec_flange_mm[1], 2.5),
        spec.iec_flange_depth_mm,
    )
    body = body + end_cut(
        iy, iz, RectangleRounded(spec.iec_cavity_mm[0], spec.iec_cavity_mm[1], 2.0),
        spec.iec_cavity_depth_mm,
    )
    for dy, dz, sw, sh in spec.iec_pin_slots:
        body = body + end_cut(
            iy + dy, iz + dz, RectangleRounded(sw, sh, 1.0),
            spec.iec_cavity_depth_mm + spec.iec_pin_depth_mm,
        )
    for sy in (-1.0, 1.0):
        body = body + end_cut(
            iy + sy * spec.iec_flange_screw_pitch_mm / 2.0, iz,
            Circle(spec.iec_flange_screw_dia_mm / 2.0), 8.0,
        )
    return body


def _flange_solid(spec: ControllerSpec):
    """The integrated bottom flange band (z 0..fh): body plan + trapezoidal end ears."""
    BL, W, R = spec.body_length_mm, spec.width_mm, spec.corner_radius_mm
    L, fh = spec.length_mm, spec.flange_height_mm
    base = slab(rrect(-BL / 2.0, BL / 2.0, -W / 2.0, W / 2.0, R), (0, 0, 0), fh)
    tx = BL / 2.0 - R + R / math.sqrt(2.0)
    ty = W / 2.0 - R + R / math.sqrt(2.0)
    w = spec.flange_tip_half_width_mm
    for sx in (-1.0, 1.0):
        # 45 deg shoulders tangent to the corner arcs, out to the 290 mm tip
        pts = [
            (sx * BL / 2.0, 0.0),
            (sx * tx, ty),
            (sx * L / 2.0, w),
            (sx * L / 2.0, -w),
            (sx * tx, -ty),
        ]
        base = base + slab(polygon(pts), (0, 0, 0), fh)
    # round the two tip corners (vertical edges at x = +-L/2)
    tip_edges = [
        e for e in base.edges().filter_by(Axis.Z)
        if abs(e.center().X) > L / 2.0 - 0.5
    ]
    if tip_edges:
        try:
            base = fillet(tip_edges, spec.flange_ear_fillet_mm)
        except Exception:
            pass
    return base


def build_shell(spec: ControllerSpec = SPEC, variant: str = "accuforce"):
    """The enclosure (body + integrated mounting flange) with ``variant``'s ports."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    BL, W, H, R = spec.body_length_mm, spec.width_mm, spec.height_mm, spec.corner_radius_mm
    fh = spec.flange_height_mm

    # --- integrated flange band (z 0..fh) + body above it (z fh..H) -----------------
    body = _flange_solid(spec) + slab(
        rrect(-BL / 2.0, BL / 2.0, -W / 2.0, W / 2.0, R), (0, 0, fh), H - fh
    )
    body = chamfer(
        body.edges().filter_by_position(Axis.Z, -0.01, 0.01), spec.flange_bottom_chamfer_mm
    )
    body = fillet(
        body.edges().filter_by_position(Axis.Z, H - 0.01, H + 0.01), spec.top_edge_fillet_mm
    )
    # soften the top edge of the flange ears (x = +-L/2 at z = fh)
    ear_top = [
        e for e in body.edges().filter_by_position(Axis.Z, fh - 0.01, fh + 0.01)
        if abs(e.center().X) > spec.length_mm / 2.0 - 1.0
    ]
    if ear_top:
        try:
            body = fillet(ear_top, spec.flange_ear_fillet_mm)
        except Exception:
            pass

    # --- perimeter seam (lid joint) ---------------------------------------------------
    groove = Pos(0, 0, spec.lid_seam_z_mm - 0.4) * extrude(
        _seam_ring(spec), amount=0.8 + spec.seam_depth_mm
    )
    body = body - groove

    # --- underside of the flange: grommets, notches, plate screws, mount holes --------
    for x, y in spec.grommet_centers:
        body = body - cyl(x, y, spec.grommet_hole_dia_mm, -1.0, fh + 1.0)
        body = body - cyl(
            x, y, spec.grommet_counterbore_dia_mm, -1.0, spec.grommet_counterbore_depth_mm
        )
    # 45 deg corner notch on the 4 corner grommets (toward the body corner)
    nl, nw = spec.grommet_notch_length_mm, spec.grommet_notch_width_mm
    for x, y in spec.corner_grommet_centers:
        ang = math.degrees(math.atan2(1.0 if y > 0 else -1.0, 1.0 if x > 0 else -1.0))
        notch = (
            Pos(x, y, fh / 2.0)
            * Rot(0, 0, ang)
            * Pos(nl / 2.0, 0, 0)
            * Box(nl, nw, fh + 2.0)
        )
        body = body - notch
    for x, y in spec.plate_screw_centers:
        body = body - cyl(x, y, spec.plate_screw_hole_dia_mm, -1.0, fh + 1.0)
        body = body - cyl(
            x, y, spec.plate_screw_cbore_dia_mm, -1.0, spec.plate_screw_cbore_depth_mm
        )
    body = body - cyl(0, 0, spec.centre_hole_dia_mm, -1.0, fh + 1.0)
    body = body - cyl(
        0, 0, spec.centre_hole_cbore_dia_mm, -1.0, spec.centre_hole_cbore_depth_mm
    )
    for x, y in spec.mount_hole_centers:
        body = body - cyl(x, y, spec.mount_hole_dia_mm, -1.0, fh + 1.0)

    # --- lid recess on the top face ------------------------------------------------
    lid = Pos(0, 0, H - spec.lid_recess_depth_mm) * extrude(
        RectangleRounded(spec.lid_length_mm, spec.lid_width_mm, spec.lid_radius_mm),
        amount=spec.lid_recess_depth_mm + 1.0,
    )
    body = body - lid

    # --- lid screws: 6 shallow recesses in the rim --------------------------------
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

    # --- -Y face: ventilation slots (common) ---------------------------------------
    fp = _front_plane(spec)
    for x, top in zip(spec.side_vent_x_mm, spec.side_vent_top_z_mm):
        h = top - spec.side_vent_bottom_z_mm
        zc = spec.side_vent_bottom_z_mm + h / 2.0
        sk = Rot(0, 0, 90) * SlotOverall(h, spec.side_vent_width_mm)
        body = body - _cut_front(fp, x, zc, sk, spec.side_vent_depth_mm)

    # --- end face plane / helper ------------------------------------------------------
    ep = _end_plane(spec)

    def end_cut(world_y: float, world_z: float, sketch, depth: float):
        # END plane local u = -world y
        return _cut_front(ep, -world_y, world_z, sketch, depth)

    # =================================================================================
    # variant-specific connector cut-outs
    # =================================================================================
    if variant == "accuforce":
        zc = spec.port_z_mm
        for x in spec.usb_b_x_mm:
            w, h = spec.usb_b_size_mm
            body = body - _cut_front(fp, x, zc, RectangleRounded(w, h, 1.2), spec.usb_b_depth_mm)
        w, h = spec.analog_size_mm
        body = body - _header(
            fp, spec.analog_x_mm, zc, (w, h), spec.analog_pin_cols, spec.analog_pin_rows,
            spec.analog_pin_pitch_mm, spec.analog_pin_dia_mm, spec.analog_depth_mm,
            spec.analog_pin_depth_mm,
        )
        aw, ah = spec.acc_rect_size_mm
        for x in spec.acc_rect_x_mm:
            body = body - _cut_front(fp, x, zc, RectangleRounded(aw, ah, 1.0), spec.acc_depth_mm)
        body = body - _cut_front(
            fp, spec.acc_round_x_mm, zc, Circle(spec.acc_round_dia_mm / 2.0), spec.acc_depth_mm
        )
        # end face: IEC, 2x4 motor power header, encoder jack
        body = body - _iec_cut(spec, end_cut)
        mw, mh = spec.motor_size_mm
        body = body - _header(
            ep, -spec.motor_center_y_mm, spec.motor_center_z_mm, (mw, mh),
            spec.motor_pin_cols, spec.motor_pin_rows, spec.motor_pin_pitch_mm,
            spec.motor_pin_dia_mm, spec.motor_depth_mm, spec.motor_pin_depth_mm,
        )
        body = body - end_cut(
            spec.encoder_center_y_mm, spec.encoder_center_z_mm,
            RectangleRounded(spec.encoder_size_mm[0], spec.encoder_size_mm[1], 1.2),
            spec.encoder_depth_mm,
        )

    else:
        # GS-5 G-Seat and G-Belt / AccuMotion: 4 identical drive ports, each a
        # 10-pin 2x5 header pocket with a narrow latch-slot pocket beside it
        zc = spec.drive_port_z_mm
        lw, lh = spec.drive_latch_size_mm
        pw, ph = spec.drive_10pin_size_mm
        for gx in spec.drive_port_x_mm:
            body = body - _cut_front(
                fp, gx + spec.drive_latch_offset_x_mm, zc,
                RectangleRounded(lw, lh, 1.0), spec.drive_latch_depth_mm,
            )
            body = body - _header(
                fp, gx + spec.drive_10pin_offset_x_mm, zc, (pw, ph),
                spec.drive_10pin_cols, spec.drive_10pin_rows, spec.drive_10pin_pitch_mm,
                spec.drive_10pin_dia_mm, spec.drive_depth_mm, spec.drive_pin_depth_mm,
            )
        # end face: IEC inlet (common), USB-B to PC, plus rocker switch on G-Belt
        body = body - _iec_cut(spec, end_cut)
        usb_y = spec.gseat_end_usb_y_mm if variant == "gseat" else spec.gbelt_end_usb_y_mm
        body = body - end_cut(
            usb_y, spec.port_z_mm,
            RectangleRounded(spec.usb_b_size_mm[0], spec.usb_b_size_mm[1], 1.2),
            spec.usb_b_depth_mm,
        )
        if variant == "gbelt":
            ry, rz = spec.rocker_center_y_mm, spec.rocker_center_z_mm
            body = body - end_cut(
                ry, rz, RectangleRounded(spec.rocker_size_mm[0], spec.rocker_size_mm[1], 2.5),
                spec.rocker_depth_mm,
            )
            body = body - end_cut(
                ry, rz,
                RectangleRounded(spec.rocker_key_size_mm[0], spec.rocker_key_size_mm[1], 1.5),
                spec.rocker_key_depth_mm,
            )
    return body


def build_head_instances(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> list[AssemblyInstance]:
    """The variant shell (enclosure with integrated mounting flange)."""
    return [AssemblyInstance(part_key(variant), part_key(variant), "shell", build_shell(spec, variant))]


def build_head_assembly(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> Compound:
    """The complete variant assembly (one solid) as one compound."""
    return Compound(
        children=[inst.body for inst in build_head_instances(spec, variant)],
        label=f"simxperience-controller-{variant}",
    )


__all__ = [
    "HEAD_NODES",
    "build_head_assembly",
    "build_head_instances",
    "build_shell",
    "part_key",
]
