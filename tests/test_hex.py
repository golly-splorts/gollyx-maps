import unittest

from gollyx_maps.error import GollyXMapsError
from gollyx_maps.hex import HEX_PATTERNS
from gollyx_maps.maps import get_all_map_metadata, get_all_map_patterns, get_map_realization
from gollyx_maps.registry import get_cup_maps


class HexMapsTest(unittest.TestCase):

    def test_registry(self):
        cm = get_cup_maps("hex")
        self.assertEqual(cm.type, "hex")
        self.assertEqual((cm.default_rows, cm.default_columns, cm.default_cell_size), (100, 120, 6))
        self.assertEqual(get_all_map_patterns("hex"), HEX_PATTERNS)
        self.assertEqual([m["patternName"] for m in get_all_map_metadata("hex", 0)], HEX_PATTERNS)

    def test_realizations(self):
        """
        Every hex map draws live cells for both teams and no dying cells, at the cup's board size
        """
        for pattern in HEX_PATTERNS:
            for seed in range(10):
                with self.subTest(pattern=pattern, seed=seed):
                    m = get_map_realization("hex", pattern, 100, 120, seed=seed)
                    self.assertNotEqual(m["initialConditions1"], "[]")
                    self.assertNotEqual(m["initialConditions2"], "[]")
                    self.assertNotIn("initialConditionsb1", m)
                    self.assertEqual((m["rows"], m["columns"], m["cellSize"]), (100, 120, 6))

    def test_seeded(self):
        a = get_map_realization("hex", "baadf00d", 100, 120, seed=10)
        b = get_map_realization("hex", "baadf00d", 100, 120, seed=10)
        self.assertEqual(a["initialConditions1"], b["initialConditions1"])

    def test_odd_rows(self):
        with self.assertRaises(GollyXMapsError):
            get_map_realization("hex", "cafed00d", 99, 120)
