import unittest

from ..Requirements import get_required_techs_to_craft_item


class TestCriticalPhotonRequirements(unittest.TestCase):
    def test_critical_photons_require_equipment_and_solar_sails(self):
        required_techs = get_required_techs_to_craft_item(1208)

        for item_id, item_name in (
            (2208, "Ray Receiver"),
            (1501, "Solar Sail"),
            (2311, "EM-Rail Ejector"),
        ):
            with self.subTest(item=item_name):
                crafting_techs = get_required_techs_to_craft_item(item_id)
                self.assertTrue(crafting_techs)
                self.assertEqual(crafting_techs - required_techs, set())

    def test_critical_photons_require_dirac_inversion(self):
        self.assertIn(1506, get_required_techs_to_craft_item(1208))
