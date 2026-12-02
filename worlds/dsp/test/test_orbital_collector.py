import unittest

from ..Requirements import get_required_techs_to_craft_item


class TestOrbitalCollectorRequirements(unittest.TestCase):
    def test_orbital_collectors_require_accumulator_production(self):
        accumulator_techs = get_required_techs_to_craft_item(2206)
        collector_techs = get_required_techs_to_craft_item(2105)

        self.assertIn(1511, accumulator_techs)  # Energy Storage
        self.assertEqual(accumulator_techs - collector_techs, set())
