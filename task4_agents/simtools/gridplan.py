"""2D reachability for a round robot on a grid. Pure numpy, no MuJoCo.

boxes: list of (cx, cy, half_x, half_y, yaw) obstacles. Metres, yaw in radians.
"""
import heapq, math
import numpy as np

CELL = 0.05
TOL = 0.02  # a robot may be this much wider than a gap and still count as fitting (grid rounding)
SQ2 = math.sqrt(2.0)
STEPS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
         (1, 1, SQ2), (1, -1, SQ2), (-1, 1, SQ2), (-1, -1, SQ2)]


def blocked_grid(boxes, bounds, radius):
    """True where a robot of this radius centred on the cell would touch a box."""
    xmin, xmax, ymin, ymax = bounds
    xs = np.arange(xmin + CELL / 2, xmax, CELL)
    ys = np.arange(ymin + CELL / 2, ymax, CELL)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    blocked = np.zeros(X.shape, dtype=bool)
    for cx, cy, hx, hy, yaw in boxes:
        c, s = math.cos(yaw), math.sin(yaw)
        dx, dy = X - cx, Y - cy
        lx, ly = dx * c + dy * s, -dx * s + dy * c
        ox = np.maximum(np.abs(lx) - hx, 0.0)
        oy = np.maximum(np.abs(ly) - hy, 0.0)
        blocked |= np.hypot(ox, oy) < radius
    return blocked


def distances(blocked, start):
    """Shortest path length in metres from start to every free cell (inf if unreachable)."""
    nx, ny = len(blocked), len(blocked[0])
    dist = [[math.inf] * ny for _ in range(nx)]
    dist[start[0]][start[1]] = 0.0
    heap = [(0.0, start)]
    while heap:
        d, (i, j) = heapq.heappop(heap)
        if d > dist[i][j]:
            continue
        for di, dj, w in STEPS:
            a, b = i + di, j + dj
            if not (0 <= a < nx and 0 <= b < ny) or blocked[a][b]:
                continue
            if di and dj and (blocked[i + di][j] or blocked[i][j + dj]):
                continue  # no cutting corners
            nd = d + w * CELL
            if nd < dist[a][b]:
                dist[a][b] = nd
                heapq.heappush(heap, (nd, (a, b)))
    return dist


def check_reach(boxes, start, stations, bounds, radius):
    """Return (results, problems). results: one dict per station with reached and path_m."""
    xmin, xmax, ymin, ymax = bounds
    blocked = blocked_grid(boxes, bounds, radius - TOL).tolist()
    nx, ny = len(blocked), len(blocked[0])

    def cell(p):
        i, j = int((p[0] - xmin) / CELL), int((p[1] - ymin) / CELL)
        return (i, j) if 0 <= i < nx and 0 <= j < ny else None

    problems, results = [], []
    s = cell(start)
    if s is None or blocked[s[0]][s[1]]:
        problems.append("robot_start is blocked or outside the map (too close to a wall or object)")
        dist = None
    else:
        dist = distances(blocked, s)
    for name, p in stations:
        c = cell(p)
        if c is None or blocked[c[0]][c[1]]:
            results.append({"name": name, "reached": False, "path_m": None, "why": "station is blocked"})
        elif dist is None or math.isinf(dist[c[0]][c[1]]):
            results.append({"name": name, "reached": False, "path_m": None, "why": "no free path"})
        else:
            results.append({"name": name, "reached": True,
                            "path_m": round(dist[c[0]][c[1]], 2), "why": ""})
    return results, problems
