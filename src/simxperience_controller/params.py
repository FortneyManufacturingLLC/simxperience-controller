# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the SimXperience controller reference model depends on.

Units are millimetres unless noted. :class:`ControllerSpec` describes the
"classic" SimXperience controller enclosure used across the AccuForce
(V1/V2), GS-5 G-Seat, G-Belt (AccuMotion) and Stage series - the same plastic
box with product-specific face plates and an integrated mounting flange along
its bottom.

Variants (``VARIANT_NAMES``):

* ``accuforce`` - AccuForce V1 / V2 controller (SimXperience drawing)
* ``gseat``     - GS-5 G-Seat controller (4 identical panel ports)
* ``gbelt``     - G-Belt / AccuMotion controller (4 drive ports + power switch)

Geometry (from SimXperience's "Controller Mounting Flange Dimensions" drawing,
which is a bottom view of the enclosure):

* the enclosure body is **258 x 156 mm** with R12.5 corners, rising from the
  flange top (z 10) to the lid (z 80); overall envelope with the flange ears
  is **290 x 156 x 80 mm** (11.4 x 6.2 x 3.1 in);
* the **integrated mounting flange** is the bottom 10 mm of the enclosure
  (z 0..10). At each end it forms a trapezoidal ear reaching out to x=+-145
  (290 mm overall, half-width 54.7 mm at the tip, 45 deg shoulders tangent to
  the R12.5 corner arcs), carrying the mounting holes at
  **10.75 x 4.0 in on centre** (+-136.525, +-50.8 mm);
* the underside of the flange carries 6 grommet/feet holes (4 corner at
  +-4.585, +-2.585 in, concentric with the corner arcs, + 2 mid at
  0, +-2.585 in; 4 of them with a 45 deg corner notch), 8 base-plate screws
  at (+-4.25, +-2.25) and (+-0.375, +-2.25) in, and the centre hole.

Model frame (all models): **+X** along the 290 mm length (left -145 .. right
+145), **+Y** across the 156 mm width (front -78 .. back +78), **+Z** up from
the bottom face (0 .. 80). Connector/vent face: the **-Y** long side;
IEC / motor / encoder end: the **-X** end face.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

IN = 25.4

#: Variant keys in viewer / export order.
VARIANTS: tuple[str, ...] = ("accuforce", "gseat", "gbelt")

VARIANT_NAMES: dict[str, str] = {
    "accuforce": "AccuForce V1 / V2",
    "gseat": "GS-5 G-Seat",
    "gbelt": "G-Belt (AccuMotion)",
}


@dataclass(frozen=True)
class ControllerSpec:
    """Dimensions and panel layouts of the SimXperience controller enclosure."""

    key: str = "simxperience-controller"
    name: str = "SimXperience Controller"

    # --- published envelope (SimXperience "Controller Plug Descriptions and Dimensions") ---
    length_mm: float = 290.0  # 11.4 in overall, including the flange ears
    width_mm: float = 156.0  # 6.2 in
    height_mm: float = 80.0  # 3.1 in

    # --- enclosure body above the flange (SimXperience "Controller Mounting Flange Dimensions") ---
    body_length_mm: float = 258.0  # 2 x 129 mm; ears add 16 mm each end
    corner_radius_mm: float = 12.5
    top_edge_fillet_mm: float = 2.0

    # lid: recessed panel in the top face + 6 lid screws in the rim
    lid_length_mm: float = 236.0
    lid_width_mm: float = 134.0
    lid_radius_mm: float = 8.0
    lid_recess_depth_mm: float = 0.8
    lid_screw_centres: tuple[tuple[float, float], ...] = (
        (-116.0, -65.5),
        (116.0, -65.5),
        (-116.0, 65.5),
        (116.0, 65.5),
        (0.0, -70.5),
        (0.0, 70.5),
    )
    lid_screw_recess_dia_mm: float = 6.2
    lid_screw_recess_depth_mm: float = 1.5

    # seams: shallow groove around the perimeter (lid joint)
    lid_seam_z_mm: float = 72.5
    seam_depth_mm: float = 0.6
    seam_width_mm: float = 0.8

    # --- integrated mounting flange: bottom of the enclosure, z = 0 .. 10 --------
    # The flange is flush with the 258 x 156 body on the long sides and forms a
    # trapezoidal mounting ear at each end (out to x = +-145).
    flange_height_mm: float = 10.0
    flange_bottom_chamfer_mm: float = 1.0
    flange_ear_fillet_mm: float = 2.0

    # 4 mounting holes, 10.75 x 4.0 in on centre (+-5.375, +-2.0 in); hole size
    # scaled from the drawing: O4.78 mm = 3/16 in (0.1875 in)
    mount_pitch_x_mm: float = 10.75 * IN  # 273.05
    mount_pitch_y_mm: float = 4.0 * IN  # 101.6
    mount_hole_dia_mm: float = 0.1875 * IN  # 4.7625

    # 6 grommets / rubber feet: 4 corner at +-4.585, +-2.585 in + 2 mid at 0, +-2.585 in
    # (drawing circles: pad O17, body O10, centre hole O5; scaled from the drawing)
    grommet_x_mm: float = 4.585 * IN  # 116.459
    grommet_y_mm: float = 2.585 * IN  # 65.659
    grommet_hole_dia_mm: float = 10.0
    grommet_counterbore_dia_mm: float = 17.0
    grommet_counterbore_depth_mm: float = 1.2
    grommet_notch_width_mm: float = 3.0  # 45 deg corner notch on the 4 corner grommets
    grommet_notch_length_mm: float = 12.0

    # 8 base-plate screws: dimensioned O0.086 in I.D. / O0.250 in O.D. (8 PLACES)
    plate_screw_x_mm: tuple[float, ...] = (4.25 * IN, 0.375 * IN)
    plate_screw_y_mm: tuple[float, ...] = (2.25 * IN,)
    plate_screw_hole_dia_mm: float = 0.086 * IN
    plate_screw_cbore_dia_mm: float = 0.250 * IN
    plate_screw_cbore_depth_mm: float = 1.2

    # centre hole on the centreline (scaled from the drawing: O4.37 hole, O7.01 head)
    centre_hole_dia_mm: float = 4.4
    centre_hole_cbore_dia_mm: float = 7.0
    centre_hole_cbore_depth_mm: float = 1.2

    # --- ventilation (common to all variants) --------------------------------------
    side_vent_x_mm: tuple[float, ...] = (20.0, 35.0, 50.0, 65.0, 80.0, 95.0, 110.0)
    side_vent_bottom_z_mm: float = 30.0
    side_vent_top_z_mm: tuple[float, ...] = (46.0, 51.0, 56.0, 60.0, 64.0, 67.0, 70.0)
    side_vent_width_mm: float = 4.6
    side_vent_depth_mm: float = 3.0
    top_vent_x_mm: tuple[float, ...] = (50.0, 57.5, 65.0, 72.5, 80.0, 87.5, 95.0)
    top_vent_length_mm: tuple[float, ...] = (18.0, 24.0, 30.0, 36.0, 42.0, 48.0, 54.0)
    top_vent_y_center_mm: float = -15.0
    top_vent_width_mm: float = 4.0
    top_vent_depth_mm: float = 3.0

    # === AccuForce V1 / V2 panel layout (SimXperience drawing) ====================
    port_z_mm: float = 27.5
    usb_b_x_mm: tuple[float, ...] = (-106.0, -36.0)
    usb_b_size_mm: tuple[float, float] = (13.5, 14.5)
    usb_b_depth_mm: float = 9.0
    analog_x_mm: float = -68.0
    analog_size_mm: tuple[float, float] = (32.0, 12.5)
    analog_depth_mm: float = 10.0
    analog_pin_pitch_mm: float = 2.54
    analog_pin_cols: int = 5
    analog_pin_rows: int = 2
    analog_pin_dia_mm: float = 1.3
    analog_pin_depth_mm: float = 5.0
    acc_rect_x_mm: tuple[float, ...] = (-6.0, 28.0)
    acc_rect_size_mm: tuple[float, float] = (10.0, 8.0)
    acc_round_x_mm: float = 11.0
    acc_round_dia_mm: float = 6.2
    acc_depth_mm: float = 9.0

    # === GS-5 G-Seat / G-Belt drive-port face =====================================
    # 4 identical panel ports across the -Y face (GS-5 quick start guide and
    # SimXperience AccuMotion controller photos): each port is a 10-pin 2x5
    # header pocket with a narrow latch-slot pocket directly beside it.
    drive_port_x_mm: tuple[float, ...] = (-82.5, -27.5, 27.5, 82.5)
    drive_port_z_mm: float = 20.0
    drive_latch_size_mm: tuple[float, float] = (16.0, 8.0)  # latch slot, left of the pins
    drive_latch_offset_x_mm: float = -12.0  # relative to the port centre
    drive_latch_depth_mm: float = 8.0
    drive_10pin_size_mm: tuple[float, float] = (24.0, 10.0)  # 10-pin header pocket
    drive_10pin_offset_x_mm: float = 8.0  # relative to the port centre
    drive_10pin_cols: int = 5
    drive_10pin_rows: int = 2
    drive_10pin_pitch_mm: float = 2.54
    drive_10pin_dia_mm: float = 1.3
    drive_depth_mm: float = 10.0
    drive_pin_depth_mm: float = 5.0

    gseat_end_usb_y_mm: float = -38.0
    gbelt_end_usb_y_mm: float = -44.0
    rocker_center_y_mm: float = -2.0
    rocker_center_z_mm: float = 42.0
    rocker_size_mm: tuple[float, float] = (24.0, 20.0)
    rocker_depth_mm: float = 4.0
    rocker_key_size_mm: tuple[float, float] = (16.0, 12.0)
    rocker_key_depth_mm: float = 7.0

    # --- end face: IEC C14 inlet (common), motor power header, encoder jack ---------
    iec_center_y_mm: float = 34.0
    iec_center_z_mm: float = 42.0
    iec_flange_mm: tuple[float, float] = (50.0, 30.0)
    iec_flange_depth_mm: float = 1.6
    iec_flange_screw_pitch_mm: float = 40.0
    iec_flange_screw_dia_mm: float = 3.4
    iec_cavity_mm: tuple[float, float] = (28.0, 20.0)
    iec_cavity_depth_mm: float = 14.0
    iec_pin_slots: tuple[tuple[float, float, float, float], ...] = (
        (-6.5, -3.5, 4.2, 9.0),
        (6.5, -3.5, 4.2, 9.0),
        (0.0, 6.0, 12.0, 4.2),
    )
    iec_pin_depth_mm: float = 8.0
    motor_center_y_mm: float = -12.0
    motor_center_z_mm: float = 30.0
    motor_size_mm: tuple[float, float] = (32.0, 15.0)
    motor_depth_mm: float = 10.0
    motor_pin_pitch_mm: float = 4.2
    motor_pin_cols: int = 4
    motor_pin_rows: int = 2
    motor_pin_dia_mm: float = 2.6
    motor_pin_depth_mm: float = 5.0
    encoder_center_y_mm: float = -52.0
    encoder_center_z_mm: float = 30.0
    encoder_size_mm: tuple[float, float] = (14.0, 11.0)
    encoder_depth_mm: float = 9.0

    # --- provenance ---------------------------------------------------------------
    source_url: str = "https://www.simxperience.com/slides/slide/controller-plug-descriptions-and-dimensions-20"
    flange_url: str = "https://www.simxperience.com/slides/slide/controller-mounting-flange-dimensions-102"
    notes: tuple[str, ...] = field(
        default=(
            "Envelope 290 x 156 x 80 mm (11.4 x 6.2 x 3.1 in): SimXperience plug drawing.",
            "Mounting flange, body outline, grommets, plate screws, mounting holes 10.75 x 4.0 in "
            "on centre: SimXperience flange drawing (applies to AccuForce V1/V2, AccuMotion/G-Belt "
            "and GS-5 controllers).",
            "AccuForce port layout: SimXperience plug drawing. The 4-port face of the GS-5 / "
            "G-Belt (AccuMotion) controller is from the SimXperience quick start guides and "
            "product photos; exact port sizes/positions and the rocker switch are estimated.",
        )
    )

    # --- derived ------------------------------------------------------------------
    @property
    def body_half_length_mm(self) -> float:
        return self.body_length_mm / 2.0

    @property
    def flange_ear_length_mm(self) -> float:
        """How far each flange ear projects past the body (16 mm)."""
        return (self.length_mm - self.body_length_mm) / 2.0

    @property
    def flange_shoulder_c(self) -> float:
        """Diagonal shoulder constant: |x| + |y| = c for the flange ear edges.

        The 45 deg shoulder is tangent to the R corner arc of the body at the
        corner centre + R/sqrt(2), so the flange ear blends smoothly into the body.
        """
        r = self.corner_radius_mm
        return (
            (self.body_half_length_mm - r)
            + (self.width_mm / 2.0 - r)
            + 2.0 * r / math.sqrt(2.0)
        )

    @property
    def flange_tip_half_width_mm(self) -> float:
        """Half-width of the flange ear at its tip (54.7 mm)."""
        return self.flange_shoulder_c - self.length_mm / 2.0

    @property
    def mount_hole_centers(self) -> tuple[tuple[float, float], ...]:
        """The four 10.75 x 4.0 in on-centre mounting holes in the flange ears."""
        hx, hy = self.mount_pitch_x_mm / 2.0, self.mount_pitch_y_mm / 2.0
        return ((-hx, -hy), (hx, -hy), (-hx, hy), (hx, hy))

    @property
    def corner_grommet_centers(self) -> tuple[tuple[float, float], ...]:
        """4 corner grommets - concentric with the R corner arcs of the body."""
        gx, gy = self.grommet_x_mm, self.grommet_y_mm
        return ((-gx, -gy), (gx, -gy), (-gx, gy), (gx, gy))

    @property
    def mid_grommet_centers(self) -> tuple[tuple[float, float], ...]:
        """2 mid grommets on the centreline."""
        gy = self.grommet_y_mm
        return ((0.0, -gy), (0.0, gy))

    @property
    def grommet_centers(self) -> tuple[tuple[float, float], ...]:
        """All 6 grommet / foot holes (4 corner + 2 mid)."""
        return self.corner_grommet_centers + self.mid_grommet_centers

    @property
    def plate_screw_centers(self) -> tuple[tuple[float, float], ...]:
        pts = []
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                for px in self.plate_screw_x_mm:
                    for py in self.plate_screw_y_mm:
                        pts.append((sx * px, sy * py))
        return tuple(sorted(set(pts)))


SPEC = ControllerSpec()
