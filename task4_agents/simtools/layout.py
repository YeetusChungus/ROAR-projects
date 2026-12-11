"""Geometry checks on a scene spec. Room is centred on the origin, metres, yaw in radians,
object front = local +x (same conventions as the lab pipeline)."""
import math
from simtools import core

EPS = 1e-9


def footprint_corners(cx, cy, w, d, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    pts = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def _axes(corners):
    axes = []
    for i in range(2):
        (x1, y1), (x2, y2) = corners[i], corners[i + 1]
        axes.append((y1 - y2, x2 - x1))
    return axes


def rects_overlap(a, b):
    """True if two convex rectangles overlap. Touching edges do not count."""
    for ax, ay in _axes(a) + _axes(b):
        pa = [x * ax + y * ay for x, y in a]
        pb = [x * ax + y * ay for x, y in b]
        if max(pa) <= min(pb) + EPS or max(pb) <= min(pa) + EPS:
            return False
    return True


def check_layout(spec: dict) -> list[str]:
    """Return a list of problems (empty list means the layout is fine).
    Raises ValueError for an unknown asset id."""
    hw, hl = spec["room"]["width_m"] / 2, spec["room"]["length_m"] / 2
    placed, problems = [], []
    for i, o in enumerate(spec["objects"]):
        w, d, _ = core.get_asset_info(o["id"])["size_m"]
        corners = footprint_corners(o["x"], o["y"], w, d, o["yaw"])
        label = f"{o['id']} #{i}"
        if any(abs(x) > hw + EPS or abs(y) > hl + EPS for x, y in corners):
            problems.append(f"{label}: outside the {2 * hw:g} x {2 * hl:g} m room")
        placed.append((label, corners))
    for a in range(len(placed)):
        for b in range(a + 1, len(placed)):
            if rects_overlap(placed[a][1], placed[b][1]):
                problems.append(f"{placed[a][0]} overlaps {placed[b][0]}")
    return problems
