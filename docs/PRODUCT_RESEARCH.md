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
differ per product. This repository models the enclosure with its integrated
bottom mounting flange and **three connector variants**: `accuforce`, `gseat`,
`gbelt`.

## Published dimensions (SimXperience drawings)

**Controller Plug Descriptions and Dimensions** (AccuForce V2 documentation):

| Item | Value |
|---|---|
| **Enclosure (L x W x H)** | **11.4 x 6.2 x 3.1 in = 290 x 156 x 80 mm** |
| End face (-X) | IEC C14 power inlet; "Motor Power To AccuForce Base Unit" 2-row header; "Encoder To AccuForce Base Unit" jack |
| Connector face (-Y) | "Hub USB To PC" (USB-B), "Pedals / Analog Inputs" (Molex 0.1 in header), "Primary USB To PC" (USB-B), three small accessory jacks, 7 vertical vent slots |
| Top | lid recess with 6 lid screws in the rim; 7 graduated vent slots |

**Controller Mounting Flange Dimensions** - *"This drawing applies to the
AccuForce V1, AccuForce V2, AccuMotion (G-Belt) and GS-5 controllers"*,
"Mounting holes are 10.75" x 4" on center". The drawing is a **bottom view of
the enclosure** (mm from the inch callouts):

| Item | Value |
|---|---|
| **Enclosure body** | **258 x 156 mm** (x +-129, y +-78), corner radius **12.5 mm** (the 5.375 in callout is half the 10.75 in mounting-hole pitch, to the ear tips) |
| **Integrated mounting flange** | the bottom band of the enclosure; flush with the body on the long sides, with a **trapezoidal ear at each end** out to x = +-145 (290 mm overall). Tip half-width 54.7 mm; shoulders at 45 deg tangent to the body corner arcs |
| **Mounting holes** | **10.75 x 4.0 in on centre** (+-5.375, +-2.0 in = +-136.525, +-50.8 mm), 4 places in the flange ears, O ~5 mm |
| **Grommets / feet** | 6 places: 4 corner at (+-4.585, +-2.585) in = (+-116.46, +-65.66) mm (concentric with the body corner arcs) + 2 mid at (0, +-2.585) in; the 4 corner ones have a 45 deg notch toward the corner |
| **Base-plate screws** | O0.086 in I.D. / O0.250 in O.D., 8 places at (+-4.25, +-2.25) in and (+-0.375, +-2.25) in = (+-107.95, +-57.15) and (+-9.525, +-57.15) mm |
| **Centre hole** | on the centreline |

How the drawing was read (pixel measurement of the drawing at 6.90 px/mm):
the solid rounded rectangle (x +-129.0, y +-78.1, corner radius 12.3 mm) is
the bottom face of the body; the dashed outline is the flange ear at each end
(tip at x = +-144.9, half-width 55.7 mm, 45 deg shoulders tangent to the R12.3
corner arcs - the measured tangency gives a 12.5 mm corner radius). The 4
corner grommets sit at the corner-arc centres; the 4 mounting holes sit in the
ears at exactly half the 10.75 x 4.0 in pitch. The "2.585 (3X)" callout is
three grommets per row; "2.000 (2X)" is the two mounting holes per row;
"4.585 (2 PLCS)" the two corner-grommet columns.

Sources (linked, not redistributed):

- Controller Plug Descriptions and Dimensions:
  <https://www.simxperience.com/slides/slide/controller-plug-descriptions-and-dimensions-20>
- Controller Mounting Flange Dimensions:
  <https://www.simxperience.com/slides/slide/controller-mounting-flange-dimensions-102>
- AccuForce V2 documentation hub:
  <https://www.simxperience.com/slides/accuforce-v2-documentation-2>
- G-Belt owner review: "This is the classic SimXperience controller box. The same as the GS-5, Stage X and Accuforce."
- AccuMotion controller photos (150 mm motion starter kit product page):
  <https://simxperience.com/shop/!/p/simxperience-150mm-motion-starter-kit>

## Mounting flange (integrated bottom)

The flange is part of the enclosure, not a separate plate: the enclosure is a
258 x 156 mm rounded box (R12.5 corners) whose bottom 10 mm forms the flange,
flush along the long sides and flaring into a trapezoidal ear at each end to
the 290 mm overall length. Modelled as:

- body: 258 x 156 mm, z 10..80, R12.5 corners;
- flange band: z 0..10, plan = body rounded rect + 45 deg ears to x = +-145
  (tip half-width 54.7 mm, R2 tip corners), 1 mm chamfer on the bottom edge;
- 4 mounting holes O4.76 (3/16 in, scaled from the drawn circle) through the
  ears at (+-136.525, +-50.8);
- 6 grommets O10 through with O17 x 1.2 counterbore from below at
  (+-116.46, +-65.66) and (0, +-65.66); the 4 corner ones get a 3 x 12 mm
  notch at 45 deg toward the corner;
- 8 plate screws, **dimensioned O0.086 in I.D. / O0.250 in O.D.**, 8 places:
  O2.184 mm holes with O6.35 x 1.2 counterbores at (+-107.95, +-57.15) and
  (+-9.525, +-57.15);
- centre hole O4.4 with O7.0 x 1.2 counterbore (scaled from the drawn O4.37 /
  O7.01 circles).

Estimated / reconstructed (not dimensioned in the drawing): the flange band
height (10 mm), the bottom chamfer and tip fillets, the grommet and notch
depths, and the counterbore depths. Body/ear outline, all hole pattern pitches,
the corner radius and the plate-screw diameters (O0.086 / O0.250 in, which
also calibrate the drawing scale) are from the drawing; the undimensioned
diameters - mounting holes 3/16 in, grommets O10 / O17, centre O4.4 / O7.0 -
are scaled from the drawn circles to within ~0.05 mm.

## Connector variants

| Variant | Where the cables plug in | Source |
|---|---|---|
| `accuforce` (AccuForce V1/V2) | End: IEC + motor power 2x4 + encoder. Face: hub USB, analog 2x5, primary USB, 3 accessory jacks | SimXperience plug drawing (documented) |
| `gseat` (GS-5 G-Seat) | Face: **4 identical drive ports**, each a 10-pin 2x5 header pocket + a narrow latch-slot pocket beside it. End: IEC + USB-B | Reconstructed - see below |
| `gbelt` (G-Belt / AccuMotion) | Face: **4 identical drive ports** (same as GS-5). End: IEC + rocker power switch + USB-B | Reconstructed - see below |

**GS-5 G-Seat** - the GS-5 Quick Start Guide says to "Connect the 4 cables
from the GS-5 to the GS-5 Controller with two connectors... take note of the
10 gold pins on the smaller port" and "plug in the larger connector and make
sure the clasp at the top locks". SimXperience staff confirm on the forum that
any GS-5 cable can go to any port (a memory chip in each cable identifies the
panel). Modelled as 4 identical port groups across the -Y face (groups at
x = -82.5, -27.5, +27.5, +82.5; z = 20 mm): a 16 x 8 mm latch-slot pocket at
gx - 12 and a 24 x 10 mm 2x5 10-pin header pocket at gx + 8, plus IEC C14 and
USB-B on the -X end face.

**G-Belt / AccuMotion** - the G-Belt Quick Start Guide says to "Connect the
USB cable to the PC", "Connect the cables from the G-Belt unit to the
controller", "Connect the IEC power cord and switch to the controller" and
"Turn the power switch to the on position". SimXperience's product photos of
the AccuMotion controller (150 mm motion starter kit) clearly show the same
4-port face: four groups of [dark latch slot | white 2x5 10-pin header] low
on the -Y face, with the lid vents at the left. Modelled as the same 4 drive
ports, plus IEC C14, rocker power switch and USB-B on the -X end face.

Port sizes, positions, the rocker switch size and the end-face USB position
are estimated from those photos and are labelled as such.

## Reconstructed detail common to all variants

- Corner radius (12.5 mm) from the flange drawing; top/bottom edge treatment,
  tip fillets, lid seam position.
- Lid recess (236 x 134 mm, 0.8 mm deep) and the 6 lid screw recesses.
- Vent slot widths, lengths and positions on the top and connector face (the
  7 side vents are drawn on the AccuForce face; carried over to all variants).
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
drawing-spec checks against the built geometry: overall envelope, body +
integrated flange (ears, shoulder chamfers, flush sides), 10.75 x 4.0 in
mounting holes, underside grommets / notches / plate screws / centre hole, lid
recess, connector-face openings, vent slots and the IEC end face (per
variant). The report for all three variants is written to
`exports/fit/fit-report.json`. Use this model as a planning reference, not a
certified drawing.
