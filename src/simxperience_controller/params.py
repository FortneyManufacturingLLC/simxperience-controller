# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the SimXperience controller reference model depends on.

Units are millimetres unless noted. :class:`ControllerSpec` describes the
"classic" SimXperience controller enclosure used across the AccuForce
(V1/V2), GS-5 G-Seat, G-Belt (AccuMotion) and Stage series - the same plastic
box with product-specific face plates, sitting on a common mounting flange.

Variants (``VARIANT_NAMES``):

* ``accuforce`` - AccuForce V1 / V2 controller (SimXperience drawing)
* ``gseat``     - GS-5 G-Seat controller (4 identical panel ports)
* ``gbelt``     - G-Belt / AccuMotion controller (2 belt-motor port pairs + power switch)

Model frame (all models): **+X** along the 290 mm length (left -145 .. right
+145), **+Y** across the 156 mm width (front -78 .. back +78), **+Z** up from
the enclosure bottom (0 .. 80). The mounting flange sits BELOW that:
z from ``-flange_thickness_mm`` to 0. Connector/vent face: the **-Y** long
side; IEC / motor / encoder end: the **-X** end face.
"""
from __future__ import annotations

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
    length_mm: float = 290.0  # 11.4 in
    width_mm: float = 156.0  # 6.2 in
    height_mm: float = 80.0  # 3.1 in

    # --- reconstructed enclosure detail ------------------------------------------
    corner_radius_mm: float = 13.0
    top_edge_fillet_mm: float = 2.0
    bottom_edge_chamfer_mm: float = 1.5

    # lid: recessed panel in the top face + 6 lid screws in the rim
    lid_length_mm: float = 272.0
    lid_width_mm: float = 138.0
    lid_radius_mm: float = 8.0
    lid_recess_depth_mm: float = 0.8
    lid_screw_centres: tuple[tuple[float, float], ...] = (
        (-139.0, -72.0),
        (139.0, -72.0),
        (-139.0, 72.0),
        (139.0, 72.0),
        (0.0, -73.5),
        (0.0, 73.5),
    )
    lid_screw_recess_dia_mm: float = 6.2
    lid_screw_recess_depth_mm: float = 1.5

    # seams: shallow grooves around the perimeter (base plate joint + lid joint)
    base_seam_z_mm: float = 10.0
    lid_seam_z_mm: float = 72.5
    seam_depth_mm: float = 0.6
    seam_width_mm: float = 0.8

    # --- mounting flange / base plate (below the enclosure, z = -5 .. 0) ----------
    # Flange outline 300 x 162 mm (protrudes 5 mm past each end, 3 mm past each side);
    # mounting holes 10.75 x 4.0 in on centre; 8 plate screws + centre hole.
    flange_length_mm: float = 300.0
    flange_width_mm: float = 162.0
    flange_thickness_mm: float = 5.0
    flange_corner_radius_mm: float = 16.0
    mount_pitch_x_mm: float = 10.75 * IN  # 273.05
    mount_pitch_y_mm: float = 4.0 * IN  # 101.6
    grommet_hole_dia_mm: float = 10.0
    grommet_counterbore_dia_mm: float = 16.0
    grommet_counterbore_depth_mm: float = 1.2
    grommet_mid_x_mm: float = 0.0  # 2 extra grommets on the centreline at y = +-50.8
    keyhole_slot_width_mm: float = 5.5  # corner keyhole slots from the 4 corner grommets
    keyhole_slot_length_mm: float = 17.0

    plate_screw_x_mm: tuple[float, ...] = (4.25 * IN, 0.375 * IN)
    plate_screw_y_mm: tuple[float, ...] = (2.25 * IN,)
    plate_screw_hole_dia_mm: float = 0.086 * IN
    plate_screw_cbore_dia_mm: float = 0.250 * IN
    plate_screw_cbore_depth_mm: float = 1.2
    centre_hole_dia_mm: float = 6.0
    centre_hole_cbore_dia_mm: float = 12.0

    # --- ventilation (common to all variants) --------------------------------------
    side_vent_x_mm: tuple[float, ...] = (38.0, 53.0, 68.0, 83.0, 98.0, 113.0, 128.0)
    side_vent_bottom_z_mm: float = 30.0
    side_vent_top_z_mm: tuple[float, ...] = (46.0, 51.0, 56.0, 60.0, 64.0, 67.0, 70.0)
    side_vent_width_mm: float = 4.6
    side_vent_depth_mm: float = 3.0
    top_vent_x_mm: tuple[float, ...] = (80.0, 87.5, 95.0, 102.5, 110.0, 117.5, 125.0)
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

    # === GS-5 G-Seat panel layout (reconstructed from the GS-5 Quick Start Guide) ==
    # 4 identical panel ports; each cable has a smaller 10-pin connector and a larger
    # latch connector -> each port is a 10-pin header pocket + a larger 2x4 power pocket.
    gseat_group_x_mm: tuple[float, ...] = (-112.0, -72.0, -32.0, 8.0)
    gseat_10pin_z_mm: float = 21.0
    gseat_10pin_size_mm: tuple[float, float] = (26.0, 9.0)
    gseat_big_z_mm: float = 41.0
    gseat_big_size_mm: tuple[float, float] = (34.0, 14.0)
    pair_10pin_pitch_mm: float = 2.54
    pair_10pin_cols: int = 5
    pair_10pin_rows: int = 2
    pair_10pin_dia_mm: float = 1.3
    pair_big_pitch_mm: float = 4.0
    pair_big_cols: int = 4
    pair_big_rows: int = 2
    pair_big_dia_mm: float = 2.2
    pair_depth_mm: float = 10.0
    pair_pin_depth_mm: float = 5.0
    gseat_end_usb_y_mm: float = -38.0

    # === G-Belt / AccuMotion panel layout (reconstructed from the G-Belt QSG) =====
    # 2 motor port pairs (left / right belt), USB to PC, IEC power + rocker switch.
    gbelt_group_x_mm: tuple[float, ...] = (-88.0, -8.0)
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
            "Mounting flange + holes 10.75 x 4.0 in on centre: SimXperience flange drawing "
            "(applies to AccuForce V1/V2, AccuMotion/G-Belt and GS-5 controllers).",
            "AccuForce port layout: SimXperience plug drawing. GS-5 (4 panel ports) and "
            "G-Belt (2 motor pairs + switch) face layouts: reconstructed from the SimXperience "
            "quick start guides and owner reports - estimated, not vendor drawings.",
        )
    )

    # --- derived ------------------------------------------------------------------
    @property
    def flange_z0(self) -> float:
        return -self.flange_thickness_mm

    @property
    def mount_hole_centers(self) -> tuple[tuple[float, float], ...]:
        """The four 10.75 x 4.0 in on-centre grommet holes."""
        hx, hy = self.mount_pitch_x_mm / 2.0, self.mount_pitch_y_mm / 2.0
        return ((-hx, -hy), (hx, -hy), (-hx, hy), (hx, hy))

    @property
    def grommet_centers(self) -> tuple[tuple[float, float], ...]:
        """4 corner mounting grommets + 2 mid grommets on the centreline."""
        hy = self.mount_pitch_y_mm / 2.0
        return self.mount_hole_centers + (
            (self.grommet_mid_x_mm, -hy),
            (self.grommet_mid_x_mm, hy),
        )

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
