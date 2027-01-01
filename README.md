<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# SimXperience controller box - open reference CAD

<p align="center">
  <img src="docs/images/sx-controller-iso.png" alt="SimXperience controller enclosure reference model built in build123d: 290 x 156 x 80 mm box with lid vents, USB-B and analog connectors, IEC inlet and mounting holes" width="920">
</p>

<p align="center">
  <a href="https://github.com/gumyr/build123d"><img alt="CAD: build123d" src="https://img.shields.io/badge/CAD-build123d-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="https://github.com/FortneyManufacturingLLC/fortney-cad"><img alt="Toolkit: fortney-cad v0.1.4" src="https://img.shields.io/badge/toolkit-fortney--cad%20v0.1.4-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <img alt="Envelope: 290 x 156 x 80 mm" src="https://img.shields.io/badge/envelope-290%20%C3%97%20156%20%C3%97%2080%20mm-19457D?style=flat-square&labelColor=BCC4CC">
  <img alt="Bodies: 1 solid" src="https://img.shields.io/badge/bodies-1%20solid-19457D?style=flat-square&labelColor=BCC4CC">
  <a href="https://fortneymanufacturingllc.github.io/simxperience-controller/"><img alt="Interactive 3D viewer" src="https://img.shields.io/badge/LIVE%203D%20VIEWER-Open%20in%20browser-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="LICENSE"><img alt="License: CERN-OHL-S-2.0" src="https://img.shields.io/badge/license-CERN--OHL--S--2.0-2F855A?style=flat-square&labelColor=BCC4CC"></a>
</p>

An open, parametric build123d model of the **SimXperience controller box** -
the "classic" controller enclosure SimXperience uses across the **AccuForce
(V1/V2)**, **GS-5 G-Seat**, **G-Belt (AccuMotion)** and Stage series - written
in Python on the shared
[`fortney-cad`](https://github.com/FortneyManufacturingLLC/fortney-cad)
toolkit. It is a **reference model** for mounting and designing around the
controller: the 290 x 156 x 80 mm envelope and the 10.75 x 4.0 in on-centre
mounting holes are SimXperience's published numbers; the lid, vents, seams and
connector layouts are reconstructed from SimXperience's line drawings.

The enclosure is the same for every product; the face plates differ. This
model carries the **AccuForce V2** panel layout (the one SimXperience documents
in detail) - IEC C14 inlet, motor power header and encoder jack on the -X end
face; hub USB, pedals/analog header, primary USB and three accessory jacks on
the -Y long face.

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
page with presets for every face: **complete (3/4)**, **Connector face**,
**End face (IEC)**, **Top**, **Bottom (mounting holes)** and **Back**.

<p align="center">
  <img src="docs/images/sx-controller-back34.png" alt="SimXperience controller from the rear three-quarter: seamless back face, top lid recess and vents" width="460">
  <img src="docs/images/sx-controller-bottom.png" alt="SimXperience controller from below: four counterbored mounting holes at 10.75 x 4.0 in on centre, 8 base-plate screws and centre hole" width="460">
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
    SPEC, build_assembly, build_unique_parts,
    check_simxperience_controller, envelopes,
)

box = build_assembly()                    # 1 solid, bbox 290 x 156 x 80 mm
env = envelopes()                         # overall, lid recess, mounting holes, faces
report = check_simxperience_controller()  # 7 drawing-spec checks, all pass
print(SPEC.mount_hole_centers)            # ((+-136.525, +-50.8))
```

Model frame: **+X** along the length (-145..145), **+Y** across the width
(-78..78), **+Z** up from the bottom (0..80). Connector/vent face: **-Y** long
side; IEC / motor / encoder end: **-X** end face. All dimensions are
millimetres.

## What is modelled

| Spec (SimXperience drawing) | Value | In the model |
|---|---|---|
| Envelope (L x W x H) | **11.4 x 6.2 x 3.1 in = 290 x 156 x 80 mm** | `build_assembly()` bounding box, exact |
| Mounting holes | **10.75 x 4.0 in on centre** (273.05 x 101.6 mm) | 4 counterbored holes at (+-136.525, +-50.8) mm in the bottom |
| Base-plate screws | O0.086 in I.D. / O0.250 in O.D., 8 places | 8 counterbored holes at (+-4.25, +-2.25) and (+-0.375, +-2.25) in + centre hole |
| Connector face (-Y) | hub USB, analog header, primary USB, 3 jacks, vents | cut-outs + 7 graduated vent slots |
| End face (-X) | IEC, motor power, encoder | IEC C14 flange/cavity/pin slots + 2x4 motor header + encoder jack |
| Top | lid + 6 screws + vents | 0.8 mm recessed lid, 6 screw recesses, 7 graduated vent slots |

Reconstructed from SimXperience's drawings (estimated, not vendor CAD): the
corner radius, seams, lid details, vent dimensions, connector cut-out sizes
and the three unlabelled accessory jacks. See
[`docs/PRODUCT_RESEARCH.md`](docs/PRODUCT_RESEARCH.md) for the measurements
and sources.

| Viewer / export node | Solids | Part key | What it is |
|---|---:|---|---|
| `shell` | 1 | `shell` | The complete enclosure: 290 x 156 x 80 mm body with lid recess + screw recesses, top and side vent slots, connector-face cut-outs, IEC / motor / encoder end, bottom mounting and base-plate holes |

**Total: 1 solid, 1 unique part.** Exported to `exports/parts/shell.step` and
the full assembly to `exports/simxperience-controller.step`.

## Datums and checks

`simxperience_controller.envelopes()` returns the boxes a rig or mount design
needs, in the model frame (mm); the JSON versions are committed to
`exports/fit/fit-report.json`:

| Envelope | Min (X, Y, Z) | Max (X, Y, Z) |
|---|---|---|
| `overall` | (-145.0, -78.0, 0.0) | (145.0, 78.0, 80.0) |
| `top_lid_recess` | (-136.0, -69.0, 79.2) | (136.0, 69.0, 80.0) |
| `mount_holes` (pitch) | 273.05 x 101.6 mm | at (+-136.525, +-50.8) |

`check_simxperience_controller()` runs 7 checks against the drawings: overall
envelope, 10.75 x 4.0 in mounting holes (with counterbores), base-plate
screws, lid recess, connector-face openings, vent slots and the IEC / motor /
encoder face. The report is written to `exports/fit/fit-report.json`.

## Bill of materials

`exports/bom.json` aggregates the placed instances by part key:

| Part key | Qty | Name |
|---|---:|---|
| `shell` | 1 | SimXperience controller enclosure: 290 x 156 x 80 mm, lid, vents, IEC / motor / encoder end, USB / analog face, 10.75 x 4.0 in mounting holes |

## Repository layout

| Path | What it is |
|---|---|
| `src/simxperience_controller/params.py` | Every dimension as data: `ControllerSpec` / `SPEC` |
| `src/simxperience_controller/body.py` | Enclosure geometry: shell, lid, vents, ports, mounting holes |
| `src/simxperience_controller/geom.py` | First-party build123d placement/sketch/slab helpers |
| `src/simxperience_controller/fit.py` | Envelopes, datums and drawing-spec checks |
| `src/simxperience_controller/model.py` | Instances, unique parts, BOM |
| `src/simxperience_controller/export.py` | Regenerates `exports/` (STEP, fit report, BOM, metrics) |
| `tools/generate_viewer.py` | Writes `models/simxperience-controller.glb` and `viewer.json` |
| `exports/` | Committed deliverables: `simxperience-controller.step`, `parts/shell.step`, `fit/fit-report.json`, `bom.json`, `metrics.json`, `simxperience-controller-viewer.html` |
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
