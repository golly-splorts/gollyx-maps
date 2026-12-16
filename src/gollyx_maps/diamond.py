"""
Diamond Cup maps: three teams, live starting cells only, drawn on the triangle lattice with three-fold symmetry.

Each map draws one region for team 1 and copies it for teams 2 and 3, either turned 120 and 240 degrees about a
lattice vertex near the middle of the board, or moved one and two thirds of the way across it. Every team fills
its own region at random, so no two teams start with the same cells.

Cells are triangles: cell (x, y) is column x of row y and points up when x + y is even. A big up triangle of
side n with its apex cell at (cx, y0) covers columns cx - k to cx + k of row y0 + k, for k = 0 to n - 1.
"""
import math
import random

from .utils import points_to_url

SQRT3 = math.sqrt(3)
TEAMS = 3


def _up_triangle(cx, y0, n):
    """Cells of a big up triangle of side n with apex cell (cx, y0); cx + y0 must be even."""
    return [(cx + i, y0 + k) for k in range(n) for i in range(-k, k + 1)]


def _down_triangle(cx, y1, n):
    """Cells of a big down triangle of side n with its bottom apex cell (cx, y1); cx + y1 must be odd."""
    return [(cx + i, y1 - k) for k in range(n) for i in range(-k, k + 1)]


def _centroid(x, y):
    """Centroid of cell (x, y) in half-side units across and down (a row is sqrt(3) half-sides tall)."""
    return x + 0.5, (y + (2 / 3 if (x + y) % 2 == 0 else 1 / 3)) * SQRT3


def _cell_of_centroid(u, v):
    """The cell whose centroid is (u, v), for a point that is a centroid up to rounding."""
    return round(u - 0.5), math.floor(v / SQRT3 + 1e-9)


def _center_vertex(rows, columns, jitter=0):
    """
    A lattice vertex near the middle of the board, in half-side units: the vertices on row line y sit at
    u = x + 0.5 with x + y even.
    """
    y = rows // 2 + (random.randint(-jitter, jitter) if jitter else 0)
    x = columns // 2 + (random.randint(-jitter, jitter) if jitter else 0)
    x += (x + y) % 2
    return x + 0.5, y * SQRT3


def _turned(cells, center, turns):
    """Cells turned by 120 degrees times turns about the lattice vertex center (exact on the lattice)."""
    a = 2 * math.pi * turns / 3
    ca, sa = math.cos(a), math.sin(a)
    u0, v0 = center
    out = []
    for x, y in cells:
        u, v = _centroid(x, y)
        du, dv = u - u0, v - v0
        out.append(_cell_of_centroid(u0 + du * ca - dv * sa, v0 + du * sa + dv * ca))
    return out


def _third(columns):
    """The column shift between teams on a moved map: a third of the board, kept even so cells keep pointing the same way."""
    return (columns // 6) * 2


def _urls(regions, fraction, rows, columns):
    """
    Fill each team's region at random, drop a later team's cell where regions overlap, and return the three
    teams' URL strings.
    """
    taken = set()
    teams = []
    for region in regions:
        cells = sorted({(x % columns, y % rows) for x, y in region if random.random() < fraction})
        cells = [c for c in cells if c not in taken]
        taken.update(cells)
        teams.append(points_to_url(cells, rows, columns))
    return tuple(teams)


def _turned_regions(region, center):
    return [list(region), _turned(region, center, 1), _turned(region, center, 2)]


def _moved_regions(region, columns):
    shift = _third(columns)
    return [[(x + k * shift, y) for x, y in region] for k in range(TEAMS)]


def _angle(du, dv):
    """Degrees clockwise from straight up of the offset (du, dv), v pointing down."""
    return math.degrees(math.atan2(du, -dv)) % 360


def _region_near(center, reach, keep):
    """Cells within reach half-sides of center (unwrapped coordinates) for which keep(x, y) holds."""
    u0, v0 = center
    y_lo, y_hi = math.floor((v0 - reach) / SQRT3) - 1, math.ceil((v0 + reach) / SQRT3) + 1
    x_lo, x_hi = math.floor(u0 - reach) - 1, math.ceil(u0 + reach) + 1
    return [(x, y) for y in range(y_lo, y_hi + 1) for x in range(x_lo, x_hi + 1) if keep(x, y)]


def _in_hexagon(x, y, center, radius):
    """True if cell (x, y)'s centroid lies in the regular hexagon of circumradius radius about center, corners up."""
    u, v = _centroid(x, y)
    du, dv = u - center[0], v - center[1]
    r = math.hypot(du, dv)
    local = math.radians(_angle(du, dv) % 60 - 30)
    return r * math.cos(local) <= radius * SQRT3 / 2


# ---------- maps turned about the middle of the board ----------

def trillion_threecolor(rows, columns, seed=None):
    """
    Trillion cut: three big triangles around the middle of the board, each pointing at the center, at random fill.
    """
    if seed is not None:
        random.seed(seed)
    center = _center_vertex(rows, columns, jitter=2)
    n = random.randint(max(6, rows // 4), max(7, rows // 3))
    gap = random.randint(2, 5)
    fraction = random.uniform(0.40, 0.55)
    # Team 1's triangle sits above the center and points down at it
    xc = round(center[0] - 0.5)
    y1 = math.floor(center[1] / SQRT3) - gap
    cx = xc + (1 - (xc + y1) % 2)
    region = _down_triangle(cx, y1, n)
    return _urls(_turned_regions(region, center), fraction, rows, columns)


def rose_threecolor(rows, columns, seed=None):
    """
    Rose cut: a hexagon of six big triangles around the middle of the board, each team taking two opposite petals,
    at random fill.
    """
    if seed is not None:
        random.seed(seed)
    center = _center_vertex(rows, columns, jitter=2)
    radius = random.uniform(0.25, 0.38) * rows * SQRT3
    fraction = random.uniform(0.40, 0.55)

    def keep(x, y):
        u, v = _centroid(x, y)
        sector = int(_angle(u - center[0], v - center[1]) // 60)
        return sector in (0, 3) and _in_hexagon(x, y, center, radius)

    region = _region_near(center, radius + 2, keep)
    return _urls(_turned_regions(region, center), fraction, rows, columns)


def brilliant_threecolor(rows, columns, seed=None):
    """
    Brilliant cut: a ring around the middle of the board in three arcs with gaps between them, one arc per team,
    at random fill.
    """
    if seed is not None:
        random.seed(seed)
    center = _center_vertex(rows, columns, jitter=2)
    r_out = random.uniform(0.30, 0.42) * rows * SQRT3
    r_in = r_out - random.uniform(6, 12)
    half_arc = random.uniform(40, 52)
    fraction = random.uniform(0.40, 0.55)

    def keep(x, y):
        u, v = _centroid(x, y)
        du, dv = u - center[0], v - center[1]
        a = _angle(du, dv)
        return r_in <= math.hypot(du, dv) <= r_out and (a <= half_arc or a >= 360 - half_arc)

    region = _region_near(center, r_out + 2, keep)
    return _urls(_turned_regions(region, center), fraction, rows, columns)


def marquise_threecolor(rows, columns, seed=None):
    """
    Marquise cut: three pointed ovals spinning out from the middle of the board like a propeller, at random fill.
    """
    if seed is not None:
        random.seed(seed)
    center = _center_vertex(rows, columns, jitter=2)
    inner = random.uniform(4, 8)
    length = random.uniform(0.28, 0.40) * rows * SQRT3
    width = random.uniform(5, 9)
    fraction = random.uniform(0.40, 0.55)

    def keep(x, y):
        u, v = _centroid(x, y)
        along = center[1] - v - inner
        if not 0 <= along <= length:
            return False
        return abs(u - center[0]) <= width * math.sin(math.pi * along / length)

    region = _region_near(center, inner + length + 2, keep)
    return _urls(_turned_regions(region, center), fraction, rows, columns)


# ---------- maps moved a third of the way across the board ----------

def baguette_threecolor(rows, columns, seed=None):
    """
    Baguette cut: two long upright bars per team in its third of the board, at random fill.
    """
    if seed is not None:
        random.seed(seed)
    third = _third(columns)
    width = random.randint(max(4, third // 7), max(5, third // 4))
    height = random.randint(rows // 2, max(rows // 2, rows - 8))
    gap = random.randint(width, max(width, third // 2 - width))
    x0 = random.randint(0, max(0, third - 2 * width - gap))
    y0 = random.randint(2, max(2, rows - height - 2))
    fraction = random.uniform(0.40, 0.55)
    region = [(x0 + dx + i, y0 + j) for dx in (0, width + gap) for i in range(width) for j in range(height)]
    return _urls(_moved_regions(region, columns), fraction, rows, columns)


def oldmine_threecolor(rows, columns, seed=None):
    """
    Old mine cut: a scatter of small triangles per team in its third of the board, each pointing up or down,
    the same scatter for every team, nearly solid.
    """
    if seed is not None:
        random.seed(seed)
    third = _third(columns)
    region = set()
    for _ in range(random.randint(6, 10)):
        n = random.randint(3, 6)
        x = random.randint(4, max(4, third - 4))
        y = random.randint(n, max(n, rows - n - 1))
        if random.random() < 0.5:
            x += (x + y) % 2
            region.update(_up_triangle(x, y, n))
        else:
            x += 1 - (x + y) % 2
            region.update(_down_triangle(x, y, n))
    fraction = random.uniform(0.70, 0.90)
    return _urls(_moved_regions(sorted(region), columns), fraction, rows, columns)


def princess_threecolor(rows, columns, seed=None):
    """
    Princess cut: one square block per team in the middle of its third of the board, at random fill.
    """
    if seed is not None:
        random.seed(seed)
    third = _third(columns)
    side = random.randint(max(8, third // 2), max(9, (2 * third) // 3))
    height = min(rows - 4, round(side / SQRT3 * random.uniform(0.85, 1.15)))
    x0 = (third - side) // 2 + random.randint(-3, 3)
    y0 = (rows - height) // 2 + random.randint(-3, 3)
    fraction = random.uniform(0.40, 0.55)
    region = [(x0 + i, y0 + j) for i in range(side) for j in range(height)]
    return _urls(_moved_regions(region, columns), fraction, rows, columns)


def emerald_threecolor(rows, columns, seed=None):
    """
    Emerald cut: two nested rectangular rings per team in its third of the board, at random fill.
    """
    if seed is not None:
        random.seed(seed)
    third = _third(columns)
    thick = random.randint(2, 3)
    outer_w = random.randint(max(12, third // 2), max(13, third - 10))
    outer_h = random.randint(max(10, rows // 3), max(11, rows - 12))
    x0 = (third - outer_w) // 2
    y0 = (rows - outer_h) // 2
    fraction = random.uniform(0.45, 0.60)
    region = set()
    for inset in (0, 2 * thick + 2):
        # A row is about 1.7 columns tall, so the sides take twice as many columns as the top and bottom take rows
        w, h = outer_w - 4 * inset, outer_h - 2 * inset
        if w < 4 * thick or h < 2 * thick:
            continue
        xa, ya = x0 + 2 * inset, y0 + inset
        for i in range(w):
            for j in range(h):
                if i < 2 * thick or i >= w - 2 * thick or j < thick or j >= h - thick:
                    region.add((xa + i, ya + j))
    return _urls(_moved_regions(sorted(region), columns), fraction, rows, columns)


def cushion_threecolor(rows, columns, seed=None):
    """
    Cushion cut: one hexagon per team in the middle of its third of the board, at random fill.
    """
    if seed is not None:
        random.seed(seed)
    third = _third(columns)
    radius = random.uniform(0.25, 0.40) * min(third, rows * SQRT3)
    fraction = random.uniform(0.40, 0.55)
    y = rows // 2 + random.randint(-3, 3)
    x = third // 2
    x += (x + y) % 2
    center = (x + 0.5, y * SQRT3)
    region = _region_near(center, radius + 2, lambda cx, cy: _in_hexagon(cx, cy, center, radius))
    return _urls(_moved_regions(region, columns), fraction, rows, columns)


# Diamond Cup map name -> the function that draws it.
DIAMOND_PATTERN_SOURCES = {
    "trillion": trillion_threecolor,
    "rose": rose_threecolor,
    "brilliant": brilliant_threecolor,
    "marquise": marquise_threecolor,
    "baguette": baguette_threecolor,
    "oldmine": oldmine_threecolor,
    "princess": princess_threecolor,
    "emerald": emerald_threecolor,
    "cushion": cushion_threecolor,
}

DIAMOND_PATTERNS = list(DIAMOND_PATTERN_SOURCES)


def get_diamond_pattern_function_map():
    return dict(DIAMOND_PATTERN_SOURCES)
