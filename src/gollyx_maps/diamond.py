"""
Diamond Cup maps, with live starting cells only: Star VIII maps that give long Diamond Cup games, plus maps
drawn on the triangle lattice.

The Diamond Cup rule data run (diamond-data/report.md in gollyx-pelican) kept these Star VIII maps under
B34/S234/C4 at 168 x 66: 80% or more of ten versions stopped by themselves at generation 2,000 or later
without a tie, and none was a shutout before generation 300.

Cells are triangles: cell (x, y) is column x of row y and points up when x + y is even. A big up triangle of
side n with its apex cell at (cx, y0) covers columns cx - k to cx + k of row y0 + k, for k = 0 to n - 1.
"""
import json
import math
import random

from .star import get_star_pattern_function_map
from .star_vii import get_star_vii_new_pattern_function_map
from .utils import points_to_url


def _up_triangle(cx, y0, n):
    """Cells of a big up triangle of side n with apex cell (cx, y0); cx + y0 must be even."""
    return [(cx + i, y0 + k) for k in range(n) for i in range(-k, k + 1)]


def _down_triangle(cx, y1, n):
    """Cells of a big down triangle of side n with its bottom apex cell (cx, y1); cx + y1 must be odd."""
    return [(cx + i, y1 - k) for k in range(n) for i in range(-k, k + 1)]


def _fill(cells, fraction, rows, columns):
    return [(x % columns, y % rows) for x, y in cells if random.random() < fraction]


def _centroid(x, y):
    """Centroid of cell (x, y) in half-side units across and down (a row is sqrt(3) half-sides tall)."""
    h = math.sqrt(3)
    return x + 0.5, (y + (2 / 3 if (x + y) % 2 == 0 else 1 / 3)) * h


def trillion_twocolor(rows, columns, seed=None):
    """
    Two big triangles at random fill, team 1 pointing up on the left half and team 2 pointing down on the
    right half, the triangular cut facing itself across the board.
    """
    if seed is not None:
        random.seed(seed)
    n = random.randint(min(20, rows // 3), max(min(20, rows // 3), min(30, rows - 8)))
    fraction = random.uniform(0.40, 0.55)
    half = columns // 2
    y0 = random.randint(2, max(2, rows - n - 2))
    cx1 = random.randint(n, max(n, half - n))
    cx1 += (cx1 + y0) % 2
    y1 = y0 + n - 1 + random.choice([-2, 0, 2])
    cx2 = cx1 + half + random.choice([-3, -1, 1, 3])
    cx2 += 1 - (cx2 + y1) % 2
    team1 = _fill(_up_triangle(cx1, y0, n), fraction, rows, columns)
    team2 = _fill(_down_triangle(cx2, y1, n), fraction, rows, columns)
    return points_to_url(team1, rows, columns), points_to_url(team2, rows, columns)


def rose_twocolor(rows, columns, seed=None):
    """
    A hexagonal rose cut: six big triangles around a lattice vertex near the middle of the board, the teams
    taking alternate petals, each cell filled at random.
    """
    if seed is not None:
        random.seed(seed)
    radius = random.uniform(0.28, 0.40) * rows * math.sqrt(3)
    fraction = random.uniform(0.40, 0.55)
    turn = random.randrange(2)
    cx = columns // 2 + random.randint(-10, 10)
    cy = rows // 2 + random.randint(-3, 3)
    ux, uy = cx, cy * math.sqrt(3)
    teams = ([], [])
    for y in range(rows):
        for x in range(columns):
            u, v = _centroid(x, y)
            du, dv = u - ux, v - uy
            r = math.hypot(du, dv)
            angle = math.atan2(dv, du) % (2 * math.pi)
            sector = int(angle // (math.pi / 3)) % 6
            # Distance to the hexagon's edge along this direction
            local = angle - (sector + 0.5) * math.pi / 3
            if r * math.cos(local) <= radius * math.sqrt(3) / 2 and random.random() < fraction:
                teams[(sector + turn) % 2].append((x, y))
    return points_to_url(teams[0], rows, columns), points_to_url(teams[1], rows, columns)


def baguette_twocolor(rows, columns, seed=None):
    """
    Step cuts: two long bars per team at random fill, the teams' bars stacked in alternate rows of bars
    across the middle of the board, with a random gap between them.
    """
    if seed is not None:
        random.seed(seed)
    fraction = random.uniform(0.40, 0.55)
    width = random.randint(columns // 3, columns // 2)
    height = random.choice([4, 6])
    gap = random.choice([2, 4, 6])
    x0 = random.randint(0, columns - 1)
    top = rows // 2 - 2 * height - (3 * gap) // 2
    teams = ([], [])
    for b in range(4):
        y0 = top + b * (height + gap)
        shift = random.randint(-8, 8)
        cells = [(x0 + shift + i, y0 + j) for i in range(width) for j in range(height)]
        teams[b % 2].extend(_fill(cells, fraction, rows, columns))
    return points_to_url(teams[0], rows, columns), points_to_url(teams[1], rows, columns)


def oldmine_twocolor(rows, columns, seed=None):
    """
    Old mine cut: a scatter of small solid big triangles, each team's in its own half of the board, pointing
    up or down at random.
    """
    if seed is not None:
        random.seed(seed)
    count = random.randint(10, 16)
    half = columns // 2
    teams = ([], [])
    for team in range(2):
        for _ in range(count):
            n = random.randint(3, 6)
            x = random.randint(team * half + 4, team * half + half - 4)
            y = random.randint(n, rows - n - 1)
            if random.random() < 0.5:
                x += (x + y) % 2
                cells = _up_triangle(x, y, n)
            else:
                x += 1 - (x + y) % 2
                cells = _down_triangle(x, y, n)
            teams[team].extend((cx % columns, cy % rows) for cx, cy in cells)
    return points_to_url(sorted(set(teams[0])), rows, columns), points_to_url(sorted(set(teams[1]) - set(teams[0])), rows, columns)


# Diamond Cup name -> the Star map whose cells it reuses, or the function that draws it on the triangle lattice.
DIAMOND_PATTERN_SOURCES = {
    "brilliant": "dinnerplate",
    "princess": "newyork",
    "marquise": "flyingv1",
    "pear": "flyingv2",
    "oval": "gastank",
    "emerald": "deadendterminal",
    "cushion": "dessertplate",
    "asscher": "squarestar",
    "radiant": "rustytank",
    "briolette": "twochoochoo",
    "heart": "horsewithears",
    "trillion": trillion_twocolor,
    "rose": rose_twocolor,
    "baguette": baguette_twocolor,
    "oldmine": oldmine_twocolor,
}

DIAMOND_PATTERNS = list(DIAMOND_PATTERN_SOURCES)


def _cells(url):
    return {(x, int(y)) for row in json.loads(url) for y, xs in row.items() for x in xs}


def _live_cells_only(func):
    """
    Wrap a Star map function to return only the two teams' live cells (s1, s2). A cell listed for both
    teams stays with team 1, as both game engines load it.
    """
    def g(rows, columns, seed=None):
        s1, _b1, _c1, s2, _b2, _c2 = func(rows, columns, seed=seed)
        both = _cells(s1) & _cells(s2)
        if both:
            s2 = points_to_url(sorted(_cells(s2) - both), rows, columns)
        return s1, s2
    return g


def get_diamond_pattern_function_map():
    # Star VIII's functions: Star VII's, then the original Star Cup's, which win a name clash
    star_maps = {}
    star_maps.update(get_star_vii_new_pattern_function_map())
    star_maps.update(get_star_pattern_function_map())
    return {
        name: source if callable(source) else _live_cells_only(star_maps[source])
        for name, source in DIAMOND_PATTERN_SOURCES.items()
    }
