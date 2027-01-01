# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the SimXperience controller reference model depends on.

Units are millimetres unless noted. :class:`ControllerSpec` describes the
"classic" SimXperience controller enclosure used across the AccuForce (V1/V2),
GS-5 G-Seat, G-Belt (AccuMotion) and Stage series - the same plastic box with
product-specific face plates.

Model frame (all models): **+X** along the 290 mm length (left -145 .. right
+145), **+Y** across the 156 mm width (front -78 .. back +78), **+Z** up from
the bottom (0 .. 80). The connector/vent face is the **-Y** long side; the
IEC / motor / encoder end is the **-X** end face.
"""
from __future__ import annotations

from dataclasses import dataclass, field

IN = 25.4


@dataclass(frozen=True)
class ControllerSpec:
    """Dimensions and panel layout of the SimXperience controller enclosure."""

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

    # --- bottom: mounting + base plate screws -------------------------------------
    # "Mounting holes are 10.75 in x 4 in on center" - 4 corner mounting holes
    mount_pitch_x_mm: float = 10.75 * IN  # 273.05
    mount_pitch_y_mm: float = 4.0 * IN  # 101.6
    mount_hole_dia_mm: float = 5.0
    mount_counterbore_dia_mm: float = 11.0
    mount_counterbore_depth_mm: float = 1.8
    mount_hole_depth_mm: float = 3.0

    # 8 base-plate screw holes O0.086 ID / O0.250 OD at (+-4.25, +-2.25) and
    # (+-0.375, +-2.25) in, plus a centre hole (flange drawing)
    plate_screw_x_mm: tuple[float, ...] = (4.25 * IN, 0.375 * IN)
    plate_screw_y_mm: tuple[float, ...] = (2.25 * IN,)
    plate_screw_hole_dia_mm: float = 0.086 * IN
    plate_screw_cbore_dia_mm: float = 0.250 * IN
    plate_screw_cbore_depth_mm: float = 1.5
    plate_screw_hole_depth_mm: float = 3.0
    centre_hole_dia_mm: float = 6.0
    centre_hole_cbore_dia_mm: float = 12.0

    # --- ventilation ---------------------------------------------------------------
    # -Y long face: 7 vertical stadium slots, bottoms aligned, tops rising to the right
    side_vent_x_mm: tuple[float, ...] = (38.0, 53.0, 68.0, 83.0, 98.0, 113.0, 128.0)
    side_vent_bottom_z_mm: float = 30.0
    side_vent_top_z_mm: tuple[float, ...] = (46.0, 51.0, 56.0, 60.0, 64.0, 67.0, 70.0)
    side_vent_width_mm: float = 4.6
    side_vent_depth_mm: float = 3.0
    # top lid: 7 slots along Y near the connector end, lengths growing to the right
    top_vent_x_mm: tuple[float, ...] = (80.0, 87.5, 95.0, 102.5, 110.0, 117.5, 125.0)
    top_vent_length_mm: tuple[float, ...] = (18.0, 24.0, 30.0, 36.0, 42.0, 48.0, 54.0)
    top_vent_y_center_mm: float = -15.0
    top_vent_width_mm: float = 4.0
    top_vent_depth_mm: float = 3.0

    # --- -Y long face connectors (AccuForce panel layout), z centre 27.5 ------------
    port_z_mm: float = 27.5
    usb_b_x_mm: tuple[float, ...] = (-106.0, -36.0)  # Hub USB / Primary USB to PC
    usb_b_size_mm: tuple[float, float] = (13.5, 14.5)
    usb_b_depth_mm: float = 9.0
    analog_x_mm: float = -68.0  # Pedals / Analog Inputs, Molex 2x5 1.0 in header
    analog_size_mm: tuple[float, float] = (32.0, 12.5)
    analog_depth_mm: float = 10.0
    analog_pin_pitch_mm: float = 2.54
    analog_pin_cols: int = 5
    analog_pin_rows: int = 2
    analog_pin_dia_mm: float = 1.3
    analog_pin_depth_mm: float = 5.0
    acc_rect_x_mm: tuple[float, ...] = (-6.0, 28.0)  # accessory jacks (unlabelled in drawing)
    acc_rect_size_mm: tuple[float, float] = (10.0, 8.0)
    acc_round_x_mm: float = 11.0
    acc_round_dia_mm: float = 6.2
    acc_depth_mm: float = 9.0

    # --- -X end face connectors ------------------------------------------------------
    iec_center_y_mm: float = 34.0
    iec_center_z_mm: float = 42.0
    iec_flange_mm: tuple[float, float] = (50.0, 30.0)  # recess in the face
    iec_flange_depth_mm: float = 1.6
    iec_flange_screw_pitch_mm: float = 40.0
    iec_flange_screw_dia_mm: float = 3.4
    iec_cavity_mm: tuple[float, float] = (28.0, 20.0)
    iec_cavity_depth_mm: float = 14.0
    iec_pin_slots: tuple[tuple[float, float, float, float], ...] = (
        (-6.5, -3.5, 4.2, 9.0),  # L  (dy, dz, w, h)
        (6.5, -3.5, 4.2, 9.0),  # N
        (0.0, 6.0, 12.0, 4.2),  # PE (horizontal)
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
            "Mounting holes 10.75 x 4.0 in on centre: SimXperience flange drawing "
            "(applies to AccuForce V1/V2, AccuMotion/G-Belt and GS-5 controllers).",
            "Vent slot sizes, lid seams, screw sizes and accessory jack shapes: estimated "
            "from the SimXperience line drawings - a planning reference, not vendor CAD.",
        )
    )

    # --- derived ------------------------------------------------------------------
    @property
    def mount_hole_centers(self) -> tuple[tuple[float, float], ...]:
        hx, hy = self.mount_pitch_x_mm / 2.0, self.mount_pitch_y_mm / 2.0
        return ((-hx, -hy), (hx, -hy), (-hx, hy), (hx, hy))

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
