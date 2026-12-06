"""
Hex Cup maps: Star VIII maps that give long Hex Cup games, with live starting cells only.

The Hex Cup rule data run (hex-data/report.md in gollyx-pelican) kept these maps under B23/S23/C14
at 120 x 100: at least six of ten versions ran 1,000 generations or more, with lead changes.
"""
from .star import get_star_pattern_function_map
from .star_vii import get_star_vii_new_pattern_function_map


# Hex Cup name -> the Star map whose cells it reuses.
HEX_PATTERN_SOURCES = {
    "deadbeef": "newyork",
    "cafebabe": "random",
    "baadf00d": "combs",
    "badc0ffee": "faradaycage",
    "deadf00d": "stlouis",
    "cafed00d": "chicago",
    "abadcafe": "flyingv2",
    "c0ffee": "kitchensink",
    "fee1dead": "ricepudding",
    "deadc0de": "squarestar",
    "c0c0acafe": "evaporation",
    "deadbee5": "flyingv1",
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
    return {name: _live_cells_only(star_maps[source]) for name, source in HEX_PATTERN_SOURCES.items()}
