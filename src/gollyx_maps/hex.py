"""
Hex Cup maps, with live starting cells only: Star VIII maps that give long Hex Cup games, plus maps
drawn on the hex lattice.

The Hex Cup rule data run (hex-data/report.md in gollyx-pelican) kept these maps under B23/S23/C14
at 120 x 100: at least six of ten versions ran 1,000 generations or more, with lead changes.
"""
import random

from .star import get_star_pattern_function_map
from .star_vii import get_star_vii_new_pattern_function_map
from .utils import points_to_url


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
    (_xor3, [19, 23, 27, 37, 57]),
    (_hex_norm, [27, 37]),
    (_ring_and, [7, 13, 47]),
]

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


def _axial(x, y):
    """Axial coordinates (q, r) of odd-r offset cell (x, y)."""
    return x - (y - (y & 1)) // 2, y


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
    coordinates, so each map has the hex grid's six-fold symmetry. Live cells go to the teams in a
    shuffled 1, 2, 2, 1 order.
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
    "cafebabe": "random",
    "baadf00d": "combs",
    "badc0ffee": "faradaycage",
    "deadf00d": "stlouis",
    "cafed00d": "chicago",
    "abadcafe": abadcafe_twocolor,
    "c0ffee": hellmath_twocolor,
    "deadc0de": "squarestar",
    "c0c0acafe": "evaporation",
    "deadbee5": deadbee5_twocolor,
    "cafefacade": "candychoochoo",
    "deadbea7": "denaturation",
    "c0deface": "gastank",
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
