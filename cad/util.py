"""CadQuery helpers for OVIS-1.  Dimensions are millimetres."""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import cadquery as cq


def box(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box; coordinates may be given in any order."""
    x0, x1 = sorted((float(x0), float(x1)))
    y0, y1 = sorted((float(y0), float(y1)))
    z0, z1 = sorted((float(z0), float(z1)))
    return (
        cq.Workplane("XY")
        .box(x1 - x0, y1 - y0, z1 - z0)
        .translate(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
    )


def cyl(x, y, r, z0, z1):
    """Vertical cylinder along +Z."""
    z0, z1 = sorted((float(z0), float(z1)))
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(
            float(r), z1 - z0, cq.Vector(float(x), float(y), z0), cq.Vector(0, 0, 1)
        )
    )


def cyl_x(y, z, r, x0, x1):
    """Cylinder along +X."""
    x0, x1 = sorted((float(x0), float(x1)))
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(
            float(r), x1 - x0, cq.Vector(x0, float(y), float(z)), cq.Vector(1, 0, 0)
        )
    )


def cyl_y(x, z, r, y0, y1):
    """Cylinder along +Y."""
    y0, y1 = sorted((float(y0), float(y1)))
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(
            float(r), y1 - y0, cq.Vector(float(x), y0, float(z)), cq.Vector(0, 1, 0)
        )
    )


def prism_xz(points: Sequence[tuple[float, float]], y0: float, y1: float):
    """Extrude an (x,z) polygon along Y from y0 to y1."""
    y0, y1 = sorted((float(y0), float(y1)))
    raw = [(float(x), float(z)) for x, z in points]
    pts = []
    for pt in raw:
        if not pts or math.hypot(pt[0] - pts[-1][0], pt[1] - pts[-1][1]) > 1e-7:
            pts.append(pt)
    if len(pts) > 1 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= 1e-7:
        pts.pop()
    # Workplane XZ: local x = world X, local y = world Z; positive extrude is -Y.
    return (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(-(y1 - y0))
        .translate((0, y0, 0))
    )


def prism_yz(points: Sequence[tuple[float, float]], x0: float, x1: float):
    """Extrude a (y,z) polygon along X from x0 to x1."""
    x0, x1 = sorted((float(x0), float(x1)))
    raw = [(float(y), float(z)) for y, z in points]
    pts = []
    for pt in raw:
        if not pts or math.hypot(pt[0] - pts[-1][0], pt[1] - pts[-1][1]) > 1e-7:
            pts.append(pt)
    if len(pts) > 1 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= 1e-7:
        pts.pop()
    # Workplane YZ: local x = world Y, local y = world Z; positive extrude is +X.
    return (
        cq.Workplane("YZ")
        .polyline(pts)
        .close()
        .extrude(x1 - x0)
        .translate((x0, 0, 0))
    )


def rounded_rect_points(w: float, h: float, r: float, n: int = 6):
    """2D rounded rectangle centred at origin as ordered (u,v) points."""
    w, h, r = float(w), float(h), float(r)
    r = min(r, w / 2.0, h / 2.0)
    hw, hh = w / 2.0, h / 2.0
    if r <= 0:
        return [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    pts = []
    corners = [
        (hw - r, -hh + r, -90, 0),
        (hw - r, hh - r, 0, 90),
        (-hw + r, hh - r, 90, 180),
        (-hw + r, -hh + r, 180, 270),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rounded_prism_xz(w, h, r, cx, cz, y0, y1):
    pts = [(cx + u, cz + v) for u, v in rounded_rect_points(w, h, r)]
    return prism_xz(pts, y0, y1)


def rounded_prism_yz(w, h, r, cy, cz, x0, x1):
    pts = [(cy + u, cz + v) for u, v in rounded_rect_points(w, h, r)]
    return prism_yz(pts, x0, x1)


def rounded_slab(w, d, z0, z1, r):
    """Rounded-rectangle slab centred at X=Y=0, from z0 to z1."""
    z0, z1 = sorted((float(z0), float(z1)))
    return (
        cq.Workplane("XY")
        .box(w, d, z1 - z0)
        .edges("|Z")
        .fillet(r)
        .translate((0, 0, (z0 + z1) / 2.0))
    )


def loft_ellipses(levels: Iterable[tuple[float, float, float]]):
    """Loft through horizontal ellipses (z, rx, ry)."""
    wires = []
    for z, rx, ry in levels:
        wires.append(
            cq.Workplane("XY").workplane(offset=float(z)).ellipse(float(rx), float(ry)).val()
        )
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, ruled=False))


def beam_between(p0, p1, width, height):
    """Rectangular beam between two points in the XZ plane (width along Y)."""
    x0, z0 = float(p0[0]), float(p0[1])
    x1, z1 = float(p1[0]), float(p1[1])
    dx, dz = x1 - x0, z1 - z0
    length = math.hypot(dx, dz)
    angle = math.degrees(math.atan2(-dz, dx))
    # Box long along X, width along Y, height along Z.
    b = cq.Workplane("XY").box(length, float(width), float(height))
    # Positive rotation about +Y moves +X toward -Z.
    b = b.rotate((0, 0, 0), (0, 1, 0), angle)
    return b.translate(((x0 + x1) / 2.0, 0, (z0 + z1) / 2.0))


def union_all(parts):
    parts = list(parts)
    if not parts:
        raise ValueError("no parts to union")
    out = parts[0]
    for p in parts[1:]:
        out = out.union(p)
    return out


def cut_many(part, tools):
    for t in tools:
        part = part.cut(t)
    return part


def bbox(shape):
    bb = shape.val().BoundingBox() if isinstance(shape, cq.Workplane) else shape.BoundingBox()
    return [bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax]


def bb_size(shape):
    b = bbox(shape)
    return [b[1] - b[0], b[3] - b[2], b[5] - b[4]]


def normalize_print(shape: cq.Workplane) -> cq.Workplane:
    """Centre XY at origin and put min Z on the build plate."""
    b = bbox(shape)
    return shape.translate(
        (-(b[0] + b[1]) / 2.0, -(b[2] + b[3]) / 2.0, -b[4])
    )
