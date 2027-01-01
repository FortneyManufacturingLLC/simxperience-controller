<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# SimXperience controller box - open reference CAD

<p align="center">
  <img src="docs/images/sx-controller-iso.png" alt="SimXperience controller enclosure reference model built in build123d: 258 x 156 x 80 mm body on an integrated bottom mounting flange reaching 290 x 156 mm, AccuForce connector face" width="920">
</p>

<p align="center">
  <a href="https://github.com/gumyr/build123d"><img alt="CAD: build123d" src="https://img.shields.io/badge/CAD-build123d-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="https://github.com/FortneyManufacturingLLC/fortney-cad"><img alt="Toolkit: fortney-cad v0.1.4" src="https://img.shields.io/badge/toolkit-fortney--cad%20v0.1.4-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <img alt="Envelope: 290 x 156 x 80 mm" src="https://img.shields.io/badge/envelope-290%20%C3%97%20156%20%C3%97%2080%20mm-19457D?style=flat-square&labelColor=BCC4CC">
  <img alt="Bodies: 1 solid per variant, 3 parts" src="https://img.shields.io/badge/bodies-1%20solid%20%C2%B7%203%20parts-19457D?style=flat-square&labelColor=BCC4CC">
  <a href="https://fortneymanufacturingllc.github.io/simxperience-controller/"><img alt="Interactive 3D viewer" src="https://img.shields.io/badge/LIVE%203D%20VIEWER-Open%20in%20browser-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="LICENSE"><img alt="License: CERN-OHL-S-2.0" src="https://img.shields.io/badge/license-CERN--OHL--S--2.0-2F855A?style=flat-square&labelColor=BCC4CC"></a>
</p>

An open, parametric build123d model of the **SimXperience controller box** -
the "classic" controller enclosure SimXperience uses across the **AccuForce
(V1/V2)**, **GS-5 G-Seat**, **G-Belt (AccuMotion)** and Stage series - written
in Python on the shared
[`fortney-cad`](https://github.com/FortneyManufacturingLLC/fortney-cad)
toolkit. It is a **reference model** for mounting and designing around the
controller: the overall 290 x 156 x 80 mm envelope, the integrated bottom
mounting flange with its 10.75 x 4.0 in on-centre mounting holes, and the
AccuForce connector layout are SimXperience's published numbers; the lid,
vents, seams, grommet / notch detail and the GS-5 / G-Belt connector layouts
are reconstructed from SimXperience's drawings, quick start guides, product
photos and owner reports.

Three connector **variants** share the same shell and integrated mounting
flange:

| Variant | Where the cables plug in | Source |
|---|---|---|
| `accuforce` (AccuForce V1/V2) | End (-X): IEC C14, motor power 2x4 header, encoder jack. Face (-Y): hub USB-B, pedals/analog header, primary USB-B, 3 accessory jacks | SimXperience plug drawing |
| `gseat` (GS-5 G-Seat) | Face (-Y): 4 identical drive ports (a narrow latch-slot pocket + a 10-pin 2x5 header pocket each). End (-X): IEC, USB-B | Reconstructed from GS-5 Quick Start Guide |
| `gbelt` (G-Belt / AccuMotion) | Face (-Y): 4 identical drive ports (same as GS-5). End (-X): IEC, rocker power switch, USB-B | Reconstructed from G-Belt Quick Start Guide + AccuMotion product photos |

> **Unofficial, not affiliated with SimXperience.** This is an independent
> reconstruction of a commercially available controller enclosure.
> "SimXperience", "AccuForce", "GS-5", "G-Belt", "AccuMotion" and related
> marks belong to SimXperience or their respective owner and are used only to
> identify the hardware this project documents. See
> [`TRADEMARKS.md`](TRADEMARKS.md).

## Interactive 3D viewer

**Live:** <https://fortneymanufacturingllc.github.io/simxperience-controller/>

Open [`docs/index.html`](docs/index.html) in a browser (works offline from
disk; the same file is written to
`exports/simxperience-controller-viewer.html`). It is the self-contained
FortneyMFG
[`hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer)
page with one toggle per variant (AccuForce on by default; GS-5 and G-Belt
off) and presets for each variant and face: **AccuForce complete / end /
face**, **GS-5 complete / panel-port face / end**, **G-Belt complete /
drive-port face / end**, and **Bottom - integrated mounting flange**.

<p align="center">
  <img src="docs/images/sx-gseat-face.png" alt="GS-5 G-Seat variant: four identical drive ports (latch slot + 10-pin header) on the connector face" width="460">
  <img src="docs/images/sx-gbelt-iso.png" alt="G-Belt (AccuMotion) variant: four drive ports, IEC + rocker switch + USB on the end face" width="460">
</p>
<p align="center">
  <img src="docs/images/sx-controller-bottom.png" alt="Underside: integrated mounting flange with trapezoidal ears and 10.75 x 4.0 in mounting holes, 6 grommets, 8 plate screws and centre hole" width="460">
  <img src="docs/images/sx-controller-end.png" alt="AccuForce end face: IEC inlet, motor power header, encoder jack, on the integrated flange" width="460">
</p>

Regenerate the viewer after geometry changes:

```powershell
uv run python tools/generate_viewer.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11+.

```powershell
uv sync
uv run pytest -q
uv run python -m simxperience_controller.export
```

```python
from simxperience_controller import (
    SPEC, VARIANTS, build_assembly, build_unique_parts,
    check_simxperience_controller, envelopes,
)

box = build_assembly(variant="gseat")              # one solid, with the flange
report = check_simxperience_controller(variant="gseat")   # 8 drawing-spec checks
env = envelopes()                                   # overall, body, flange, holes
print(SPEC.mount_hole_centers)                      # ((+-136.525, +-50.8))
print(SPEC.drive_port_x_mm)                         # (-82.5, -27.5, 27.5, 82.5)
```

Model frame: **+X** along the length (-145..145), **+Y** across the width
(-78..78), **+Z** up from the bottom face. The **integrated mounting flange**
is the bottom band, z 0..10: flush with the 258 x 156 mm body along the long
sides and forming a trapezoidal ear at each end out to x = +-145. The body
(connectors, lid, vents) occupies z 10..80 within x -129..129. Connector/vent
face: **-Y** long side; IEC / motor / encoder end: **-X** end face (x = -129).
All dimensions are millimetres.

## What is modelled

| Spec (SimXperience drawing) | Value | In the model |
|---|---|---|
| Overall envelope (L x W x H) | **11.4 x 6.2 x 3.1 in = 290 x 156 x 80 mm** | bounding box, exact |
| Enclosure body | **258 x 156 mm**, R12.5 corners (measured from the flange drawing) | body above the flange, z 10..80 |
| Integrated mounting flange | bottom band of the enclosure with trapezoidal end ears to 290 x 156 mm overall | flange band z 0..10, 45 deg shoulders tangent to the body corner arcs, tip half-width 54.7 mm |
| Mounting holes | **10.75 x 4.0 in on centre** (273.05 x 101.6 mm) | 4 x O4.76 (3/16 in, scaled) holes through the flange ears at (+-136.525, +-50.8) |
| Grommets / feet | 4 corner at (+-4.585, +-2.585) in + 2 mid at 0, +-2.585 in | O10 holes with O17 x 1.2 counterbores from below; 45 deg notches on the corner ones |
| Base-plate screws | **O0.086 in I.D. / O0.250 in O.D.**, 8 places | 8 x O2.184 mm holes with O6.35 counterbores at (+-4.25, +-2.25) and (+-0.375, +-2.25) in |
| Centre hole | on centreline | O4.4 hole with O7.0 counterbore at (0, 0) |
| Connector face (-Y) | per variant | AccuForce (USB-B / analog / jacks) or 4 drive ports (GS-5, G-Belt) + 7 common vent slots |
| End face (-X) | per variant | IEC C14 (all) + motor/encoder (AccuForce), USB-B (GS-5), rocker switch + USB-B (G-Belt) |
| Top | lid + 6 screws + vents | 0.8 mm recessed 236 x 134 mm lid, 6 screw recesses, 7 graduated vent slots |

Reconstructed from SimXperience's drawings, guides and product photos
(estimated, not vendor CAD): flange band thickness / chamfers / tip fillets,
grommet and notch sizes, counterbore depths, lid details, vent dimensions,
connector cut-out sizes, the three unlabelled AccuForce accessory jacks, and
the GS-5 / G-Belt port layout, sizes and rocker switch. See
[`docs/PRODUCT_RESEARCH.md`](docs/PRODUCT_RESEARCH.md) for the measurements
and sources.

| Viewer / export node | Solids | Part key | What it is |
|---|---:|---|---|
| `shell` (`accuforce` / `gseat` / `gbelt`) | 1 | `shell-accuforce`, `shell-gseat`, `shell-gbelt` | Enclosure + integrated bottom mounting flange, lid, vents and the variant's connector cut-outs |

**One solid per variant; 3 unique part designs in total.** Every part is
exported to `exports/parts/<part-key>.step`; each variant to
`exports/simxperience-controller-<variant>.step`.

## Datums and checks

`simxperience_controller.envelopes()` returns the boxes a rig or mount design
needs, in the model frame (mm); the JSON versions are committed to
`exports/fit/fit-report.json`:

| Envelope | Min (X, Y, Z) | Max (X, Y, Z) |
|---|---|---|
| `overall` | (-145.0, -78.0, 0.0) | (145.0, 78.0, 80.0) |
| `enclosure_body` | (-129.0, -78.0, 10.0) | (129.0, 78.0, 80.0) |
| `mounting_flange` (band, with ears) | (-145.0, -78.0, 0.0) | (145.0, 78.0, 10.0) |
| `top_lid_recess` | (-118.0, -67.0, 79.2) | (118.0, 67.0, 80.0) |
| `mount_holes` (pitch) | 273.05 x 101.6 mm | at (+-136.525, +-50.8) |
| `flange_ear` | tip x = 145.0 mm | tip half-width 54.68 mm |

`check_simxperience_controller(variant=...)` runs 8 checks per variant against
the drawings: overall envelope, body + integrated flange (ears, shoulder
chamfers, flush sides), 10.75 x 4.0 in mounting holes, underside grommets /
notches / plate screws / centre hole, lid recess, connector-face openings,
vent slots and the IEC end face. The report for all three variants is written
to `exports/fit/fit-report.json`.

## Bill of materials

`exports/bom.json` (AccuForce variant) aggregates the placed instances by part
key:

| Part key | Qty | Name |
|---|---:|---|
| `shell-accuforce` | 1 | Enclosure + integrated bottom mounting flange, AccuForce connector face (swap for `shell-gseat` or `shell-gbelt`) |

## Repository layout

| Path | What it is |
|---|---|
| `src/simxperience_controller/params.py` | Every dimension as data: `ControllerSpec` / `SPEC`, variants |
| `src/simxperience_controller/body.py` | Geometry: integrated flange, body, lid, vents, variant connector cut-outs |
| `src/simxperience_controller/geom.py` | First-party build123d placement/sketch/slab helpers |
| `src/simxperience_controller/fit.py` | Envelopes, datums and drawing-spec checks |
| `src/simxperience_controller/model.py` | Instances, unique parts, BOM |
| `src/simxperience_controller/export.py` | Regenerates `exports/` (STEP, fit report, BOM, metrics) |
| `tools/generate_viewer.py` | Writes `models/sx-controller-<variant>.glb` (3) and `viewer.json` |
| `exports/` | Committed deliverables: 3 variant STEPs, `parts/*.step` (3), `fit/fit-report.json`, `bom.json`, `metrics.json`, `simxperience-controller-viewer.html` |
| `docs/` | `index.html` viewer, `PRODUCT_RESEARCH.md`, images |
| `tests/` | Geometry, fit/export and viewer regression tests |

Exports are committed: the `CAD` workflow reruns
`python -m simxperience_controller.export` and fails if the committed files
drift. The `Pages` workflow deploys `docs/` with the shared hardware-viewer
workflow.

## Licensing

Mixed-license repository following Fortney Manufacturing LLC policy:

- CAD reconstruction and CAD outputs (`exports/`, `models/`, geometry source
  `params.py`, `geom.py`, `body.py`, `fit.py`, `model.py`):
  **CERN-OHL-S-2.0** (`LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt`)
- Python software (`export.py`, `tools/`, `tests/`, workflows):
  **GPL-3.0-only** (`LICENSES/GPL-3.0-only.txt`)
- Documentation (`README.md`, `docs/PRODUCT_RESEARCH.md`, policy documents,
  rendered images): **CC-BY-SA-4.0** (`LICENSES/CC-BY-SA-4.0.txt`)

See [`NOTICE`](NOTICE), [`TRADEMARKS.md`](TRADEMARKS.md),
[`GOVERNANCE.md`](GOVERNANCE.md), [`CONTRIBUTING.md`](CONTRIBUTING.md),
[`SECURITY.md`](SECURITY.md), [`COMMERCIAL_LICENSING.md`](COMMERCIAL_LICENSING.md)
and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
