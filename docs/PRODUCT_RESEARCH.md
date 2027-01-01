<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Product research - SimXperience controller box

Notes on where every number in `simxperience_controller` comes from and which
parts are reconstructed rather than published.

## What the product is

SimXperience uses one controller enclosure across its product line. Owners
call it the "classic SimXperience controller box"; SimXperience's own
documentation says the same enclosure is used for the **AccuForce V1 / V2**
force-feedback controller, the **GS-5 G-Seat** controller, the **AccuMotion /
G-Belt** controller and the Stage series controllers. The plastic enclosure,
lid and cooling are common; the connector face plates differ per product. This
repository models the **AccuForce V2 panel layout** because it is the one
SimXperience documents in detail (IEC inlet, motor power, encoder, hub and
primary USB-B, analog input, accessory jacks).

## Published dimensions (SimXperience drawings)

SimXperience "Controller Plug Descriptions and Dimensions" (AccuForce V2
documentation, learning center):

| Item | Value |
|---|---|
| **Envelope (L x W x H)** | **11.4 x 6.2 x 3.1 in = 290 x 156 x 80 mm** |
| End face (-X) connectors | Standard PC-style IEC C14 power inlet; "Motor Power To AccuForce Base Unit" rectangular 2-row header; "Encoder To AccuForce Base Unit" small jack |
| Connector face (-Y) | "Hub USB To PC" (USB-B), "Pedals / Analog Inputs" (Molex 0.1 in header), "Primary USB To PC" (USB-B), three small accessory jacks, 7 vertical vent slots |
| Top | lid recess with 6 lid screws in the rim; 7 graduated vent slots near the connector end |

SimXperience "Controller Mounting Flange Dimensions" - note: *"This drawing
applies to the AccuForce V1, AccuForce V2, AccuMotion (G-Belt) and GS-5
controllers"*:

| Item | Value |
|---|---|
| **Mounting holes** | **10.75 x 4.0 in on centre** (273.05 x 101.6 mm), 4 holes |
| Base-plate screws | O0.086 in I.D. / O0.250 in O.D., 8 places at (+-4.25, +-2.25) in and (+-0.375, +-2.25) in |
| Centre hole | on centreline |
| Flange plate outline | 10.75 x 5.17 in, rounded corners |

Sources (linked, not redistributed):

- Controller Plug Descriptions and Dimensions:
  <https://www.simxperience.com/slides/slide/controller-plug-descriptions-and-dimensions-20>
- Controller Mounting Flange Dimensions:
  <https://www.simxperience.com/slides/slide/controller-mounting-flange-dimensions-102>
- AccuForce V2 documentation hub:
  <https://www.simxperience.com/slides/accuforce-v2-documentation-2>
- G-Belt owner review confirming the shared box: "This is the classic
  SimXperience controller box. The same as the GS-5, Stage X and Accuforce."

## Reconstructed from the drawings (estimated, not vendor CAD)

- Corner radius (13 mm), top/bottom edge treatment, perimeter seam positions.
- Lid recess (8 mm rim, 0.8 mm deep) and the 6 lid screw recesses.
- Vent slot widths, lengths and positions on the top and connector face.
- Connector cut-out sizes: USB-B square bezels (13.5 x 14.5 mm), analog 2x5
  header pocket (32 x 12.5 mm, 2.54 mm pitch), IEC C14 flange/cavity/pin
  slots, motor power 2x4 header pocket (4.2 mm pitch), encoder jack pocket.
- The three small accessory jacks to the right of the primary USB-B are drawn
  but **not labelled** in the SimXperience drawing; they are modelled as two
  small rectangular jacks with a round jack between them.

## What is deliberately not modelled

- Connectors, pins, screws and rubber feet (the model has the enclosure cut-outs).
- Internal electronics, the fan and the base plate (only its 8 screw holes and
  the centre hole are shown on the bottom face).
- G-Seat / G-Belt specific face plates (same enclosure, different connectors).
- Text/label legends and certification markings.

## Verification

`simxperience_controller.fit.check_simxperience_controller()` runs drawing-spec
checks against the built geometry (overall envelope, the 10.75 x 4.0 in
mounting pattern with counterbores, the 8 base-plate screws, the lid recess,
the connector-face openings, the vent slots and the IEC / motor / encoder
face) and writes `exports/fit/fit-report.json`. Use this model as a planning
reference, not a certified drawing.
