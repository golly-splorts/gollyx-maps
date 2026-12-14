import json
import unittest

from gollyx_maps.error import GollyXMapsError
from gollyx_maps.diamond import DIAMOND_PATTERNS
from gollyx_maps.maps import get_all_map_metadata, get_all_map_patterns, get_map_realization
from gollyx_maps.registry import get_cup_maps


class DiamondMapsTest(unittest.TestCase):

    def test_registry(self):
        cm = get_cup_maps("diamond")
        self.assertEqual(cm.type, "diamond")
        self.assertEqual((cm.default_rows, cm.default_columns, cm.default_cell_size), (66, 168, 10))
        self.assertEqual(get_all_map_patterns("diamond"), DIAMOND_PATTERNS)
        self.assertEqual([m["patternName"] for m in get_all_map_metadata("diamond", 0)], DIAMOND_PATTERNS)
        self.assertEqual(len(DIAMOND_PATTERNS), 15)

    def test_realizations(self):
        """
        Every diamond map draws live cells for both teams, on the board, with no cell on both teams, and no dying
        cells, at the cup's board size
        """
        for pattern in DIAMOND_PATTERNS:
            for seed in range(10):
                with self.subTest(pattern=pattern, seed=seed):
                    m = get_map_realization("diamond", pattern, 66, 168, seed=seed)
                    cells = []
                    for key in ("initialConditions1", "initialConditions2"):
                        team = {(x, int(y)) for row in json.loads(m[key]) for y, xs in row.items() for x in xs}
                        self.assertTrue(team)
                        self.assertTrue(all(0 <= x < 168 and 0 <= y < 66 for x, y in team))
                        cells.append(team)
                    self.assertFalse(cells[0] & cells[1])
                    self.assertNotIn("initialConditionsb1", m)
                    self.assertEqual((m["rows"], m["columns"], m["cellSize"]), (66, 168, 10))

    def test_seeded(self):
        for pattern in ("princess", "trillion", "rose"):
            a = get_map_realization("diamond", pattern, 66, 168, seed=10)
            b = get_map_realization("diamond", pattern, 66, 168, seed=10)
            self.assertEqual(a["initialConditions1"], b["initialConditions1"])

    def test_odd_sizes(self):
        for rows, columns in ((65, 168), (66, 167)):
            with self.assertRaises(GollyXMapsError):
                get_map_realization("diamond", "trillion", rows, columns)
