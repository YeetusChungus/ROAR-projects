"""Numeric scene checks. Pure Python: no physics, no model.
Room is centred on (0, 0): walls at x=+-width/2 and y=+-length/2. Units: metres, radians.
`sizes` maps asset_id -> (width_along_x, length_along_y) at yaw 0.
"""
import math


def _corners(x, y, w, l, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(x + dx * c - dy * s, y + dx * s + dy * c)
            for dx, dy in [(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)]]


def _axes(poly):
    out = []
    for i in range(len(poly)):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % len(poly)]
        ex, ey = bx - ax, by - ay
        n = math.hypot(ex, ey)
        out.append((-ey / n, ex / n))
    return out


def _proj(poly, axis):
    d = [px * axis[0] + py * axis[1] for px, py in poly]
    return min(d), max(d)


def _seg_dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def polygon_gap(A, B):
    """Distance between two convex polygons; negative (penetration depth) if they overlap."""
    pen = float("inf")
    separated = False
    for axis in _axes(A) + _axes(B):
        a0, a1 = _proj(A, axis)
        b0, b1 = _proj(B, axis)
        o = min(a1, b1) - max(a0, b0)
        if o <= 0:
            separated = True
        else:
            pen = min(pen, o)
    if not separated:
        return -pen
    best = float("inf")
    for P, Q in ((A, B), (B, A)):
        for p in P:
            for i in range(len(Q)):
                best = min(best, _seg_dist(p, Q[i], Q[(i + 1) % len(Q)]))
    return best


def footprints(spec, sizes):
    out = {}
    for i, o in enumerate(spec["objects"]):
        w, l = sizes[o["asset_id"]]
        out[f'{o["asset_id"]}_{i}'] = _corners(o["x"], o["y"], w, l, o["yaw"])
    return out


def wall_clearance_cm(spec, sizes):
    """Smallest distance (cm) from each object to any wall. Negative = pokes through."""
    W, L = spec["room"]["width"], spec["room"]["length"]
    res = {}
    for name, poly in footprints(spec, sizes).items():
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        c = min(W / 2 - max(xs), W / 2 + min(xs), L / 2 - max(ys), L / 2 + min(ys))
        res[name] = round(c * 100, 1)
    return res


def pair_gaps_cm(spec, sizes):
    """Gap (cm) between every pair of objects. Negative = overlapping."""
    fp = footprints(spec, sizes)
    names = list(fp)
    res = {}
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            res[f"{names[i]}|{names[j]}"] = round(polygon_gap(fp[names[i]], fp[names[j]]) * 100, 1)
    return res


def robot_door_check(spec, robot_radius=0.35, max_depth=0.8):
    """Is the robot start inside the doorway? Reports numbers, not opinions."""
    W, L = spec["room"]["width"], spec["room"]["length"]
    d = spec["door"]
    r = spec["robot_start"]
    wall = d["wall"]
    if wall == "south":
        depth, along = r["y"] + L / 2, r["x"]
    elif wall == "north":
        depth, along = L / 2 - r["y"], r["x"]
    elif wall == "west":
        depth, along = r["x"] + W / 2, r["y"]
    else:
        depth, along = W / 2 - r["x"], r["y"]
    lateral = along - d["offset"]
    ok = (depth >= robot_radius - 1e-9 and depth <= max_depth
          and abs(lateral) <= d["width"] / 2 - robot_radius + 1e-9)
    return {"depth_from_door_m": round(depth, 3), "lateral_offset_m": round(lateral, 3),
            "max_depth_m": max_depth, "in_doorway": ok}


def station_check(spec, sizes, robot_radius=0.35):
    """Every station must be inside the room and at least one robot radius from every object."""
    W, L = spec["room"]["width"], spec["room"]["length"]
    fp = footprints(spec, sizes)
    problems = []
    for s in spec.get("stations", []):
        if abs(s["x"]) > W / 2 - robot_radius or abs(s["y"]) > L / 2 - robot_radius:
            problems.append(f'station {s["name"]} is too close to a wall')
        for name, poly in fp.items():
            d = min(_seg_dist((s["x"], s["y"]), poly[i], poly[(i + 1) % 4]) for i in range(4))
            if d < robot_radius:
                problems.append(f'station {s["name"]} is within {round(d * 100)} cm of {name}')
    return problems


def check_spec(spec, sizes, robot_radius=0.35, min_gap_m=0.05, require_stations=False,
               ignore_pairs=()):
    """One short report. `ignore_pairs`: pairs allowed to touch, e.g. ("chair_2|desk_1",)."""
    problems = []
    walls = wall_clearance_cm(spec, sizes)
    for n, c in walls.items():
        if c < 0:
            problems.append(f"{n} pokes {-c} cm through a wall")
    gaps = pair_gaps_cm(spec, sizes)
    for pair, g in gaps.items():
        if pair in ignore_pairs:
            continue
        if g < min_gap_m * 100:
            problems.append(f"{pair} gap is {g} cm (minimum {min_gap_m * 100:.0f} cm)")
    door = robot_door_check(spec, robot_radius)
    if not door["in_doorway"]:
        problems.append("robot start is not inside the doorway")
    stations = spec.get("stations", [])
    if require_stations and not stations:
        problems.append("no stations given, so the robot check tests nothing")
    problems += station_check(spec, sizes, robot_radius)
    return {"pass": not problems, "problems": problems, "wall_clearance_cm": walls,
            "gaps_cm": gaps, "robot_door": door}
