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
lid, vents, mounting flange and cooling are common; the connector face plates
differ per product. This repository models the enclosure, the mounting flange
and **three connector variants**: `accuforce`, `gseat`, `gbelt`.

## Published dimensions (SimXperience drawings)

**Controller Plug Descriptions and Dimensions** (AccuForce V2 documentation):

| Item | Value |
|---|---|
| **Enclosure (L x W x H)** | **11.4 x 6.2 x 3.1 in = 290 x 156 x 80 mm** |
| End face (-X) | IEC C14 power inlet; "Motor Power To AccuForce Base Unit" 2-row header; "Encoder To AccuForce Base Unit" jack |
| Connector face (-Y) | "Hub USB To PC" (USB-B), "Pedals / Analog Inputs" (Molex 0.1 in header), "Primary USB To PC" (USB-B), three small accessory jacks, 7 vertical vent slots |
| Top | lid recess with 6 lid screws in the rim; 7 graduated vent slots |

**Controller Mounting Flange Dimensions** - *"This drawing applies to the
AccuForce V1, AccuForce V2, AccuMotion (G-Belt) and GS-5 controllers"*:

| Item | Value |
|---|---|
| **Mounting holes** | **10.75 x 4.0 in on centre** (273.05 x 101.6 mm), 4 corner grommets |
| Grommets | 4 corners + 2 mid grommets on the centreline (6 places) |
| Base-plate screws | O0.086 in I.D. / O0.250 in O.D., 8 places at (+-4.25, +-2.25) in and (+-0.375, +-2.25) in |
| Centre hole | on centreline |
| Corner keyhole slots | slot from each corner grommet toward the plate corner |

Sources (linked, not redistributed):

- Controller Plug Descriptions and Dimensions:
  <https://www.simxperience.com/slides/slide/controller-plug-descriptions-and-dimensions-20>
- Controller Mounting Flange Dimensions:
  <https://www.simxperience.com/slides/slide/controller-mounting-flange-dimensions-102>
- AccuForce V2 documentation hub:
  <https://www.simxperience.com/slides/accuforce-v2-documentation-2>
- G-Belt owner review: "This is the classic SimXperience controller box. The same as the GS-5, Stage X and Accuforce."

## Mounting flange (bottom)

The enclosure sits on a separate round-cornered base plate ("mounting flange")
that projects slightly beyond the 290 x 156 mm shell. Scaled from the flange
drawing it is modelled as **300 x 162 x 5 mm** (protrudes 5 mm past each end,
3 mm past each side, corner radius 16 mm) with:

- 4 corner **mounting holes/grommets** at 10.75 x 4.0 in on centre (+-136.525,
  +-50.8 mm) + 2 mid grommets at (0, +-50.8), modelled as O10 through holes
  with O16 x 1.2 mm counterbores on the underside;
- corner **keyhole slots** (5.5 mm wide) from the four corner grommets toward
  the plate corners;
- 8 **base-plate screw holes** O2.2 mm at (+-107.95, +-57.15) and (+-9.525,
  +-57.15) mm with O6.35 mm counterbores;
- the **centre hole** (O6 mm, O12 mm counterbore).

Estimated (not dimensioned in the drawing): flange thickness (5 mm), exact
outline (300 x 162 mm) and the keyhole slot width/length.

## Connector variants

| Variant | Where the cables plug in | Source |
|---|---|---|
| `accuforce` (AccuForce V1/V2) | End: IEC + motor power 2x4 + encoder. Face: hub USB, analog 2x5, primary USB, 3 accessory jacks | SimXperience plug drawing (documented) |
| `gseat` (GS-5 G-Seat) | Face: **4 identical panel ports**, each a 10-pin connector + a larger latch connector. End: IEC + USB-B | Reconstructed - see below |
| `gbelt` (G-Belt / AccuMotion) | Face: **2 belt-motor port pairs**, each a 10-pin connector + a larger latch connector. End: IEC + rocker power switch + USB-B | Reconstructed - see below |

**GS-5 G-Seat** - the GS-5 Quick Start Guide says to "Connect the 4 cables
from the GS-5 to the GS-5 Controller with two connectors... take note of the
10 gold pins on the smaller port" and "plug in the larger connector and make
sure the clasp at the top locks". SimXperience staff confirm on the forum that
any GS-5 cable can go to any port (a memory chip in each cable identifies the
panel). Modelled as 4 identical port groups on the -Y face (a 26 x 9 mm
10-pin pocket, 2x5 pins at 2.54 mm, under a 34 x 14 mm 2x4 latch-connector
pocket), plus IEC and USB-B on the -X end face. Port positions, sizes and the
end-face USB position are estimated.

**G-Belt / AccuMotion** - the G-Belt Quick Start Guide says to "Connect the
USB cable to the PC", "Connect the cables from the G-Belt unit to the
controller", "Connect the IEC power cord and switch to the controller" and
"Turn the power switch to the on position". The G-Belt has two motors (left /
right belt axes) and its cable set has a larger white latch plug and a smaller
black nub-latch plug (owner forum). Modelled as 2 port groups on the -Y face
(10-pin pocket + 2x4 latch-connector pocket), plus IEC inlet, rocker power
switch and USB-B on the -X end face. Port positions and sizes are estimated.

## Reconstructed detail common to all variants

- Corner radius (13 mm), top/bottom edge treatment, perimeter seam positions.
- Lid recess (8 mm rim, 0.8 mm deep) and the 6 lid screw recesses.
- Vent slot widths, lengths and positions on the top and connector face.
- Connector cut-out sizes for the AccuForce variant (USB-B bezels 13.5 x
  14.5 mm, analog 2x5 pocket 32 x 12.5 mm, IEC C14 flange/cavity/pin slots,
  motor 2x4 header 32 x 15 mm, encoder 14 x 11 mm).
- The three small accessory jacks to the right of the primary USB-B are drawn
  but **not labelled** in the SimXperience drawing; they are modelled as two
  small rectangular jacks with a round jack between them.

## What is deliberately not modelled

- Connectors, pins, screws and rubber grommets (the model has the cut-outs).
- Internal electronics, the fan and the G-Seat / G-Belt / Stage face plates in
  vendor detail (the GS-5 and G-Belt layouts are reconstructions).
- Text/label legends and certification markings.

## Verification

`simxperience_controller.fit.check_simxperience_controller(variant=...)` runs
drawing-spec checks against the built geometry: enclosure envelope, mounting
flange envelope, 10.75 x 4.0 in mounting holes, flange grommets / keyhole
slots / plate screws, lid recess, connector-face openings, vent slots and the
IEC end face (per variant). The report for all three variants is written to
`exports/fit/fit-report.json`. Use this model as a planning reference, not a
certified drawing.
