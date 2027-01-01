# SPDX-License-Identifier: CERN-OHL-S-2.0
"""SimXperience controller enclosure + mounting flange geometry.

Variants share the same 290 x 156 x 80 mm enclosure and 300 x 162 mm mounting
flange; only the connector cut-outs differ (``variant`` = accuforce | gseat |
gbelt). All dimensions come from :class:`simxperience_controller.params.ControllerSpec`.

Frame: +X along the long axis, +Y across the width, +Z up; the enclosure
occupies z 0..80 and the flange z -5..0. Connector/vent face: -Y long side.
IEC end face: -X.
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
from .params import SPEC, VARIANTS, ControllerSpec

#: Viewer / export node order (one layer per node).
HEAD_NODES: tuple[str, ...] = ("flange", "shell")

#: Part keys per variant.
def part_key(variant: str) -> str:
    return f"shell-{variant}"


def _front_plane(spec: ControllerSpec) -> Plane:
    return Plane(origin=(0, -spec.width_mm / 2.0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


def _end_plane(spec: ControllerSpec) -> Plane:
    return Plane(origin=(-spec.length_mm / 2.0, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))


def _cut_front(plane: Plane, u: float, v: float, sketch, depth: float):
    """Pocket of ``depth`` from the -Y face inward, sketch centred at local (u, v)."""
    return plane * (Pos(u, v) * extrude(sketch, amount=-depth))


def _seam_ring(spec: ControllerSpec):
    r = spec.corner_radius_mm
    d = spec.seam_depth_mm
    outer = RectangleRounded(spec.length_mm, spec.width_mm, r)
    inner = RectangleRounded(spec.length_mm - 2 * d, spec.width_mm - 2 * d, max(r - d, 0.1))
    return outer - inner


def _pin_array(sketch_size, cols, rows, pitch, dia, z, base_depth):
    """Cuts for a cols x rows pin field in a pocket whose floor is ``base_depth`` deep."""
    out = []
    w, h = sketch_size
    for i in range(cols):
        for j in range(rows):
            du = (i - (cols - 1) / 2.0) * pitch
            dv = (j - (rows - 1) / 2.0) * pitch
            out.append((du, dv, dia))
    return out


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


def _iec_cut(plane, spec: ControllerSpec, end_cut):
    iy, iz = spec.iec_center_y_mm, spec.iec_center_z_mm
    body = end_cut(iy, iz, RectangleRounded(spec.iec_flange_mm[0], spec.iec_flange_mm[1], 2.5), spec.iec_flange_depth_mm)
    body = body + end_cut(iy, iz, RectangleRounded(spec.iec_cavity_mm[0], spec.iec_cavity_mm[1], 2.0), spec.iec_cavity_depth_mm)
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


def build_shell(spec: ControllerSpec = SPEC, variant: str = "accuforce"):
    """The enclosure with the connector cut-outs of ``variant`` (z 0..80)."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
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

    # --- perimeter seams (base joint + lid joint) ---------------------------------
    for zc in (spec.base_seam_z_mm, spec.lid_seam_z_mm):
        groove = Pos(0, 0, zc - 0.4) * extrude(_seam_ring(spec), amount=0.8 + spec.seam_depth_mm)
        body = body - groove

    # --- lid recess on the top face ----------------------------------------------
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
        # END_PLANE local u = -world y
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
        body = body - _iec_cut(fp, spec, end_cut)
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

    elif variant == "gseat":
        # 4 identical panel ports: 10-pin header + larger 2x4 latch connector
        for gx in spec.gseat_group_x_mm:
            body = body - _header(
                fp, gx, spec.gseat_10pin_z_mm, spec.gseat_10pin_size_mm,
                spec.pair_10pin_cols, spec.pair_10pin_rows, spec.pair_10pin_pitch_mm,
                spec.pair_10pin_dia_mm, spec.pair_depth_mm, spec.pair_pin_depth_mm,
            )
            body = body - _header(
                fp, gx, spec.gseat_big_z_mm, spec.gseat_big_size_mm,
                spec.pair_big_cols, spec.pair_big_rows, spec.pair_big_pitch_mm,
                spec.pair_big_dia_mm, spec.pair_depth_mm, spec.pair_pin_depth_mm,
            )
        # end face: IEC inlet + USB-B to PC
        body = body - _iec_cut(fp, spec, end_cut)
        body = body - end_cut(
            spec.gseat_end_usb_y_mm, spec.port_z_mm,
            RectangleRounded(spec.usb_b_size_mm[0], spec.usb_b_size_mm[1], 1.2), spec.usb_b_depth_mm,
        )

    else:  # gbelt
        # 2 motor port pairs: 10-pin header + larger 2x4 connector
        for gx in spec.gbelt_group_x_mm:
            body = body - _header(
                fp, gx, spec.gseat_10pin_z_mm, spec.gseat_10pin_size_mm,
                spec.pair_10pin_cols, spec.pair_10pin_rows, spec.pair_10pin_pitch_mm,
                spec.pair_10pin_dia_mm, spec.pair_depth_mm, spec.pair_pin_depth_mm,
            )
            body = body - _header(
                fp, gx, spec.gseat_big_z_mm, spec.gseat_big_size_mm,
                spec.pair_big_cols, spec.pair_big_rows, spec.pair_big_pitch_mm,
                spec.pair_big_dia_mm, spec.pair_depth_mm, spec.pair_pin_depth_mm,
            )
        # end face: IEC inlet, rocker power switch, USB-B to PC
        body = body - _iec_cut(fp, spec, end_cut)
        ry, rz = spec.rocker_center_y_mm, spec.rocker_center_z_mm
        body = body - end_cut(
            ry, rz, RectangleRounded(spec.rocker_size_mm[0], spec.rocker_size_mm[1], 2.5),
            spec.rocker_depth_mm,
        )
        body = body - end_cut(
            ry, rz, RectangleRounded(spec.rocker_key_size_mm[0], spec.rocker_key_size_mm[1], 1.5),
            spec.rocker_key_depth_mm,
        )
        body = body - end_cut(
            spec.gbelt_end_usb_y_mm, spec.port_z_mm,
            RectangleRounded(spec.usb_b_size_mm[0], spec.usb_b_size_mm[1], 1.2), spec.usb_b_depth_mm,
        )
    return body


def build_flange(spec: ControllerSpec = SPEC):
    """The 300 x 162 x 5 mm mounting flange under the enclosure (z -5..0)."""
    t = spec.flange_thickness_mm
    z0 = -t
    L, W = spec.flange_length_mm, spec.flange_width_mm
    body = Pos(0, 0, z0) * extrude(RectangleRounded(L, W, spec.flange_corner_radius_mm), amount=t)
    try:
        body = chamfer(
            body.edges().filter_by_position(Axis.Z, -0.01, 0.01), 1.0
        )
    except Exception:
        pass

    # --- 6 grommet / mounting holes (4 corner at 10.75 x 4.0 in on centre + 2 mid) ----
    for x, y in spec.grommet_centers:
        body = body - cyl(x, y, spec.grommet_hole_dia_mm, z0 - 1.0, 1.0)
        body = body - cyl(
            x, y, spec.grommet_counterbore_dia_mm, z0 - 1.0, z0 + spec.grommet_counterbore_depth_mm
        )
    # --- corner keyhole slots from the 4 corner grommets to the plate edge ------------
    sw = spec.keyhole_slot_width_mm
    sl = spec.keyhole_slot_length_mm
    for x, y in spec.mount_hole_centers:
        ang = 45.0 if x > 0 else 135.0
        if y < 0:
            ang = -ang
        # slot runs outward from the hole centre along the corner diagonal
        cut = (
            Pos(x, y, z0 + t / 2.0)
            * Rot(0, 0, ang)
            * Pos(sl / 2.0 - 2.0, 0, 0)
            * Box(sl, sw, t + 2.0)
        )
        body = body - cut

    # --- 8 base-plate screw holes + centre hole ---------------------------------------
    for x, y in spec.plate_screw_centers:
        body = body - cyl(x, y, spec.plate_screw_hole_dia_mm, z0 - 1.0, 1.0)
        body = body - cyl(
            x, y, spec.plate_screw_cbore_dia_mm, z0 - 1.0, z0 + spec.plate_screw_cbore_depth_mm
        )
    body = body - cyl(0, 0, spec.centre_hole_dia_mm, z0 - 1.0, 1.0)
    body = body - cyl(0, 0, spec.centre_hole_cbore_dia_mm, z0 - 1.0, z0 + 1.2)
    return body


def build_head_instances(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> list[AssemblyInstance]:
    """The flange + variant shell in the model frame."""
    return [
        AssemblyInstance("flange", "flange", "flange", build_flange(spec)),
        AssemblyInstance(part_key(variant), part_key(variant), "shell", build_shell(spec, variant)),
    ]


def build_head_assembly(spec: ControllerSpec = SPEC, variant: str = "accuforce") -> Compound:
    """The complete variant assembly (flange + shell) as one compound."""
    return Compound(
        children=[inst.body for inst in build_head_instances(spec, variant)],
        label=f"simxperience-controller-{variant}",
    )


__all__ = [
    "HEAD_NODES",
    "build_flange",
    "build_head_assembly",
    "build_head_instances",
    "build_shell",
    "part_key",
]
