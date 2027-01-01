# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Small first-party build123d helpers shared by the monitor builders.

Everything here is specific to this repository's geometry conventions; generic
CAD helpers (deterministic STEP export, metrics) come from ``fortney_cad``.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import (
    Face,
    Location,
    Part,
    Polyline,
    Pos,
    Rectangle,
    RectangleRounded,
    Sketch,
    extrude,
    make_face,
)
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location


@dataclass(frozen=True)
class AssemblyInstance:
    """One placed body of an assembly, grouped for export and the viewer."""

    name: str
    part_key: str
    group: str
    body: object


def place(shape, origin, ex, ey, ez):
    """Return ``shape`` moved by the rigid frame (origin, ex, ey, ez)."""
    trsf = gp_Trsf()
    trsf.SetValues(
        ex[0], ey[0], ez[0], origin[0],
        ex[1], ey[1], ez[1], origin[1],
        ex[2], ey[2], ez[2], origin[2],
    )
    return shape.moved(Location(TopLoc_Location(trsf)))


def rrect(x0: float, x1: float, y0: float, y1: float, radius: float = 0.0) -> Sketch:
    """Rounded rectangle given by its corner extents in the sketch plane."""
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    r = max(0.0, min(radius, w / 2.0 - 1e-6, h / 2.0 - 1e-6))
    shape = RectangleRounded(w, h, r) if r > 0 else Rectangle(w, h)
    return Pos(cx, cy) * shape


def circle(cx: float, cy: float, diameter: float) -> Sketch:
    """Circle sketch by centre and diameter."""
    from build123d import Circle

    return Pos(cx, cy) * Circle(diameter / 2.0)


def polygon(pts: list[tuple[float, float]]) -> Face:
    """Fill a closed 2-D polygon in the sketch plane."""
    return make_face(Polyline(*pts, close=True))


def slab(face, origin: tuple[float, float, float], thickness: float) -> Part:
    """Extrude a 2-D face sketch (XY plane) along +Z starting at ``origin``."""
    return Pos(*origin) * extrude(face, amount=thickness)


def cyl(cx: float, cy: float, diameter: float, z0: float, z1: float) -> Part:
    """Vertical cylinder from z0 to z1 at (cx, cy)."""
    from build123d import Circle

    return Pos(cx, cy, z0) * extrude(Circle(diameter / 2.0), amount=z1 - z0)


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> Part:
    """Axis-aligned box from corner extents."""
    from build123d import Box

    return Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )
