"""
Hex Cup maps, with live starting cells only: Star VIII maps that give long Hex Cup games, plus maps
drawn on the hex lattice.

The Hex Cup rule data run (hex-data/report.md in gollyx-pelican) kept these maps under B23/S23/C14
at 120 x 100: at least six of ten versions ran 1,000 generations or more, with lead changes.
"""
import random

from .star import get_star_pattern_function_map
from .star_vii import STAR_STAMP_WIDTH, _faraday_fill_region, get_star_vii_new_pattern_function_map
from .utils import points_to_url


# Two-block pairings (block width, block height, columns past half a board, rows apart) that gave
# games of 1,000+ generations with a winner and lead changes at 100 x 120. Offset blocks with an even
# number of rows are symmetric under a half turn, so a pair of them always ties.
BLOCK_PAIRINGS = [
    (2, 3, 3, 0), (2, 3, 3, 4), (2, 3, 3, 10), (2, 3, 4, 10), (2, 3, 6, 4), (2, 3, 6, 10),
    (2, 3, 9, 4), (2, 3, 9, 10), (2, 5, 3, 10), (2, 5, 4, 4), (2, 5, 6, 4), (2, 5, 9, 4),
    (2, 5, 9, 10), (3, 3, 3, 4), (3, 3, 3, 10), (3, 3, 6, 4), (3, 3, 9, 0), (3, 3, 9, 10),
    (3, 5, 3, 4), (3, 5, 6, 0), (3, 5, 6, 4), (3, 5, 9, 4), (3, 5, 9, 10), (4, 3, 3, 10),
    (4, 3, 4, 0), (4, 3, 4, 4), (4, 3, 6, 4), (4, 3, 6, 10), (4, 3, 9, 0), (4, 3, 9, 4),
    (4, 3, 9, 10), (4, 5, 3, 0), (4, 5, 4, 4), (4, 5, 4, 10), (4, 5, 6, 4), (4, 5, 6, 10),
    (4, 5, 9, 0), (4, 5, 9, 4), (5, 3, 3, 4), (5, 3, 3, 10), (5, 3, 4, 4), (5, 3, 6, 4),
    (5, 3, 6, 10), (5, 3, 9, 0), (5, 3, 9, 4), (5, 3, 9, 10), (5, 5, 3, 0), (5, 5, 3, 4),
    (5, 5, 3, 10), (5, 5, 4, 10), (5, 5, 6, 4), (5, 5, 6, 10), (5, 5, 9, 4), (5, 5, 9, 10),
]


def decaf_twocolor(rows, columns, seed=None):
    """
    Two offset blocks of the same size, one per team on opposite halves of the board, placed by a
    pairing from BLOCK_PAIRINGS: the second block sits half a board plus a few columns, and some rows,
    away from the first. Random signs on the two offsets swap the teams or mirror the map.
    """
    if seed is not None:
        random.seed(seed)
    w, h, dx, dy = random.choice(BLOCK_PAIRINGS)
    half = columns // 2
    x1 = random.randint(3, half - 15)
    y1 = random.randint(12, rows - 17)
    x2 = x1 + half + dx * random.choice([-1, 1])
    y2 = y1 + dy * random.choice([-1, 1])

    def block(x0, y0):
        return [((x0 + i) % columns, (y0 + j) % rows) for i in range(w) for j in range(h)]

    return points_to_url(block(x1, y1), rows, columns), points_to_url(block(x2, y2), rows, columns)


def _is_prime(n):
    if n in (2, 3):
        return True
    if n < 2 or n % 2 == 0 or n % 3 == 0:
        return False
    f = 5
    while f * f <= n:
        if n % f == 0 or n % (f + 2) == 0:
            return False
        f += 6
    return True


# Bitfield expressions of a <= b <= c, a cell's sorted absolute cube coordinates from a center cell.
def _and(a, b, c):
    return a & b


def _xor(a, b, c):
    return a ^ b


def _squares_and(a, b, c):
    return (a * a) & (b * b)


def _xor3(a, b, c):
    return a ^ b ^ c


def _hex_norm(a, b, c):
    return a * a + a * b + b * b


def _ring_and(a, b, c):
    return c & (a * b)


# Hellmath expressions, each with the moduli p that gave long games with lead changes at 100 x 120.
HELLMATH_EXPRESSIONS = [
    (_and, [11, 13, 27, 32, 37]),
    (_squares_and, [7, 13, 23, 25, 27, 37, 47, 99]),
    (_xor3, [27, 37, 57]),
    (_hex_norm, [27, 37]),
    (_ring_and, [7, 13, 47]),
]
# Cells switched off on each team of a Hellmath map, chosen at random to break the pattern's symmetry.
HELLMATH_HOLES = (5, 10)

# Flying V arm fills, each with the moduli p that gave long games with lead changes at 100 x 120
# for arm widths 12, 16, and 20.
FLYINGV_EXPRESSIONS = [
    (_and, [13]),
    (_xor, [13, 27]),
    (_xor3, [19]),
    (_hex_norm, [27, 37]),
    (_ring_and, [7, 13]),
]
FLYINGV_WIDTHS = [12, 16, 20]

# Parallel band fills, each with the moduli p that gave long games with lead changes at 100 x 120
# for band widths 16 and 20.
PARALLEL_EXPRESSIONS = [
    (_and, [13]),
    (_xor, [13, 27]),
    (_xor3, [19]),
    (_hex_norm, [27]),
    (_ring_and, [7, 13]),
]
PARALLEL_WIDTHS = [16, 20]

# Diagonal comb sizes (spine length, tooth length) that gave long games with lead changes at
# 100 x 120 with a 16-cell gap between facing tooth tips.
COMB_SIZES = [(30, 6), (30, 10), (45, 6), (45, 10), (60, 6)]
COMB_GAP = 16


def _axial(x, y):
    """Axial coordinates (q, r) of odd-r offset cell (x, y)."""
    return x - (y - (y & 1)) // 2, y


def _axial_to_offset(q, r, rows, columns):
    """Odd-r offset cell (x, y) of axial (q, r), wrapped onto the torus."""
    y = r % rows
    q += (r - y) // 2
    return (q + (y - (y & 1)) // 2) % columns, y


def _cube_from_center(x, y, rows, columns):
    """
    Cube coordinates (q, r, s) of odd-r offset cell (x, y), measured from the board center to the
    nearest torus copy of the cell (hex distance), so patterns meet the wraparound at hexagonal seams.
    """
    qc, rc = _axial(columns // 2, rows // 2)
    q0, r0 = _axial(x, y)
    best = None
    for k1 in (-1, 0, 1):
        for k2 in (-1, 0, 1):
            q = q0 - qc + k1 * columns - k2 * (rows // 2)
            r = r0 - rc + k2 * rows
            d = max(abs(q), abs(r), abs(q + r))
            if best is None or d < best[0]:
                best = (d, q, r)
    _, q, r = best
    return q, r, -q - r


def hellmath_twocolor(rows, columns, seed=None):
    """
    Hellmath on hex coordinates: a cell is live when a bitfield expression of its absolute cube
    coordinates from the board center, mod p, is prime. The expressions are symmetric in the three
    coordinates, so the pattern has the hex grid's six-fold symmetry. Live cells go to the teams in a
    shuffled 1, 2, 2, 1 order, then each team loses the same random number of random cells
    (HELLMATH_HOLES), which breaks the symmetry and keeps the team counts.
    """
    if seed is not None:
        random.seed(seed)
    expression, moduli = random.choice(HELLMATH_EXPRESSIONS)
    p = random.choice(moduli)
    live = []
    for y in range(rows):
        for x in range(columns):
            a, b, c = sorted(abs(v) for v in _cube_from_center(x, y, rows, columns))
            if _is_prime(expression(a, b, c) % p):
                live.append((x, y))
    random.shuffle(live)
    team_order = [1, 2, 2, 1]
    s1 = [pt for i, pt in enumerate(live) if team_order[i % 4] == 1]
    s2 = [pt for i, pt in enumerate(live) if team_order[i % 4] == 2]
    holes = random.randint(*HELLMATH_HOLES)
    s1, s2 = s1[holes:], s2[holes:]
    return points_to_url(s1, rows, columns), points_to_url(s2, rows, columns)


def _flyingv_arm(tip_x, tip_y, side, width, height, expression, p, rows, columns):
    """
    Live cells of one Flying V arm: a band `width` lattice steps across that runs `height` rows up
    from the tip cell along a 60-degree lattice line, up-left for side -1 and up-right for side 1.
    A cell is live when the expression of its absolute cube coordinates from the tip, mod p, is prime.
    """
    qt, rt = _axial(tip_x, tip_y)
    lo = -(width // 2)
    cells = []
    for y in range(max(0, tip_y - height), min(rows, tip_y + 1)):
        for x in range(columns):
            q0, r0 = _axial(x, y)
            q, r = q0 - qt, r0 - rt
            s = -q - r
            across = q if side < 0 else s
            if not lo <= across < lo + width or side * (q - s) <= 0:
                continue
            a, b, c = sorted((abs(q), abs(r), abs(s)))
            if _is_prime(expression(a, b, c) % p):
                cells.append((x, y))
    return cells


def abadcafe_twocolor(rows, columns, seed=None):
    """
    The Flying V on the hex lattice: team 1's arm runs up-left and team 2's arm runs up-right from
    tips 6 columns apart, each filled with a Hellmath expression measured from its own tip. Exact
    mirror-image arms always tie, so team 2's tip sits 2 rows above or below team 1's tip and each
    arm loses 6 random cells.
    """
    if seed is not None:
        random.seed(seed)
    expression, moduli = random.choice(FLYINGV_EXPRESSIONS)
    p = random.choice(moduli)
    width = random.choice(FLYINGV_WIDTHS)
    tip_y = int(0.9 * rows) - random.randint(0, 4)
    height = tip_y - int(0.1 * rows) - random.randint(0, 4)
    cx = columns // 2
    arm1 = _flyingv_arm(cx - 3, tip_y, -1, width, height, expression, p, rows, columns)
    arm2 = _flyingv_arm(cx + 3, tip_y + 2 * random.choice([-1, 1]), 1, width, height, expression, p, rows, columns)
    for arm in (arm1, arm2):
        for _ in range(min(6, len(arm) // 4)):
            arm.pop(random.randrange(len(arm)))
    return points_to_url(arm1, rows, columns), points_to_url(arm2, rows, columns)


def cafebabe_twocolor(rows, columns, seed=None):
    """
    A pair of fine combs on the hex lattice: each spine runs along the "\\" lattice line, and
    single-width teeth on every other spine cell run along the "/" line toward the other comb, tip
    to tip across a 16-cell gap. Each spine gets random bumps on its back, as in the Star combs map;
    without the bumps the two combs are 180-degree rotations of each other and always tie.
    """
    if seed is not None:
        random.seed(seed)
    spine, teeth = random.choice(COMB_SIZES)
    reach = 2 * teeth + COMB_GAP + 1
    r1 = rows // 2 - spine // 2 + reach // 2
    q1 = columns // 2 - reach // 2 - rows // 4
    comb1, comb2 = [], []
    for k in range(spine):
        comb1.append((q1, r1 + k))
        comb2.append((q1 + reach, r1 + k - reach))
        if k % 2 == 0:
            for j in range(1, teeth + 1):
                comb1.append((q1 + j, r1 + k - j))
                comb2.append((q1 + reach - j, r1 + k - reach + j))
    for comb, spine_q, back_q, back_r in ((comb1, q1, -1, 1), (comb2, q1 + reach, 1, -1)):
        bump_prob = random.randint(10, 50) / 100
        for q, r in [cell for cell in comb if cell[0] == spine_q]:
            if random.random() < bump_prob:
                comb.append((q + back_q, r + back_r))
    if random.random() < 0.5:
        comb1, comb2 = comb2, comb1
    s1 = points_to_url([_axial_to_offset(q, r, rows, columns) for q, r in comb1], rows, columns)
    s2 = points_to_url([_axial_to_offset(q, r, rows, columns) for q, r in comb2], rows, columns)
    return s1, s2


# Polyhexes (axial offsets) that stay active alone under B23/S23/C14: the 3-cell line and triangle,
# two 4-cell shapes that burst and die out, and the 4-cell line, hook, and rhombus, which run on.
ACTIVE_POLYHEXES = [
    ((0, 0), (0, 1), (0, 2)),
    ((0, 0), (0, 1), (1, 0)),
    ((0, 0), (0, 1), (0, 2), (1, 0)),
    ((0, 0), (0, 1), (1, 1), (2, 0)),
    ((0, 0), (0, 1), (0, 2), (0, 3)),
    ((0, 0), (0, 1), (0, 2), (1, 2)),
    ((0, 0), (0, 1), (1, 0), (1, 1)),
]
HEX_DIRECTIONS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]


def _random_orientation(shape):
    """The shape turned a random multiple of 60 degrees and mirrored half the time (axial coordinates)."""
    cells = [(r, q) for q, r in shape] if random.random() < 0.5 else list(shape)
    for _ in range(random.randrange(6)):
        cells = [(-r, q + r) for q, r in cells]
    return cells


def badc0ffee_twocolor(rows, columns, seed=None):
    """
    The Star VII Faraday cage map on the hex grid: the board is cut into an N x N grid of squares
    (N from 7 to 10), each team fills one square with plus-shaped stamps, and both teams get the same
    2 to 4 active 3- and 4-cell polyhexes, turned at random and scattered over the other squares with
    at least one empty cell around each.
    """
    if seed is not None:
        random.seed(seed)
    n = random.choice(range(7, 11))
    xs = [i * (columns // n) for i in range(n)] + [columns]
    ys = [j * (rows // n) for j in range(n)] + [rows]
    squares = [
        (xs[i], ys[j], xs[i + 1], ys[j + 1])
        for j in range(n) for i in range(n)
        if xs[i + 1] - xs[i] >= STAR_STAMP_WIDTH and ys[j + 1] - ys[j] >= STAR_STAMP_WIDTH
    ]
    cage1, cage2 = random.sample(squares, 2)
    team1, team2 = set(), set()
    _faraday_fill_region(team1, cage1, rows, columns)
    _faraday_fill_region(team2, cage2, rows, columns)
    others = [sq for sq in squares if sq not in (cage1, cage2)]
    strays = [random.choice(ACTIVE_POLYHEXES) for _ in range(random.randint(2, 4))]
    for team in (team1, team2):
        for shape in strays:
            for _ in range(200):
                x0, y0, x1, y1 = random.choice(others)
                qa, ra = _axial(random.randrange(x0, x1), random.randrange(y0, y1))
                shape_cells = [(qa + q, ra + r) for q, r in _random_orientation(shape)]
                if not all(0 <= r < rows and 0 <= q + (r - (r & 1)) // 2 < columns for q, r in shape_cells):
                    continue
                halo = {
                    _axial_to_offset(q + dq, r + dr, rows, columns)
                    for q, r in shape_cells for dq, dr in [(0, 0)] + HEX_DIRECTIONS
                }
                if not halo & (team1 | team2):
                    team.update(_axial_to_offset(q, r, rows, columns) for q, r in shape_cells)
                    break
    return points_to_url(sorted(team1), rows, columns), points_to_url(sorted(team2), rows, columns)


def deadbee5_twocolor(rows, columns, seed=None):
    """
    Two parallel bands on the hex lattice, both running up-right like Flying V arms: team 1's band
    on the left, team 2's band 40 to 50 columns to its right, the pair centered on the board, each
    filled with a Hellmath expression measured from its own bottom tip. Bands half a board apart
    always tie, so the spacing stays under half a board, team 2's tip sits 2 rows above or below
    team 1's tip, and each band loses 6 random cells.
    """
    if seed is not None:
        random.seed(seed)
    expression, moduli = random.choice(PARALLEL_EXPRESSIONS)
    p = random.choice(moduli)
    width = random.choice(PARALLEL_WIDTHS)
    spacing = random.randint(40, 50)
    tip_y = int(0.9 * rows) - random.randint(0, 4)
    height = tip_y - int(0.1 * rows) - random.randint(0, 4)
    x1 = columns // 2 - spacing // 2 - height // 4
    band1 = _flyingv_arm(x1, tip_y, 1, width, height, expression, p, rows, columns)
    tip2_y = tip_y + 2 * random.choice([-1, 1])
    band2 = _flyingv_arm(x1 + spacing, tip2_y, 1, width, height, expression, p, rows, columns)
    for band in (band1, band2):
        for _ in range(min(6, len(band) // 4)):
            band.pop(random.randrange(len(band)))
    return points_to_url(band1, rows, columns), points_to_url(band2, rows, columns)


# Hex Cup name -> the Star map whose cells it reuses, or the function that draws it on the hex lattice.
# c0ffee draws the II and VI cups' Hellmath bitfield-expression map on hex cube coordinates.
HEX_PATTERN_SOURCES = {
    "deadbeef": "newyork",
    "cafebabe": cafebabe_twocolor,
    "baadf00d": "chicago",
    "badc0ffee": badc0ffee_twocolor,
    "deadf00d": "stlouis",
    "cafed00d": "combs",
    "abadcafe": abadcafe_twocolor,
    "c0ffee": hellmath_twocolor,
    "deadc0de": "squarestar",
    "c0c0acafe": "evaporation",
    "deadbee5": deadbee5_twocolor,
    "cafefacade": "candychoochoo",
    "deadbea7": "random",
    "c0deface": "gastank",
    "decaf": decaf_twocolor,
}

HEX_PATTERNS = list(HEX_PATTERN_SOURCES)


def _live_cells_only(func):
    """
    Wrap a Star map function to return only the two teams' live cells (s1, s2).
    """
    def g(rows, columns, seed=None):
        s1, _b1, _c1, s2, _b2, _c2 = func(rows, columns, seed=seed)
        return s1, s2
    return g


def get_hex_pattern_function_map():
    # Star VIII's functions: Star VII's, then the original Star Cup's, which win a name clash
    star_maps = {}
    star_maps.update(get_star_vii_new_pattern_function_map())
    star_maps.update(get_star_pattern_function_map())
    return {
        name: source if callable(source) else _live_cells_only(star_maps[source])
        for name, source in HEX_PATTERN_SOURCES.items()
    }
