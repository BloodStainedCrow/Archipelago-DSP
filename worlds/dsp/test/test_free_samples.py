import unittest

from test.general import setup_multiworld
from .. import DSPWorld


class TestFreeSampleSettings(unittest.TestCase):
    def test_default_disables_samples(self):
        multiworld = setup_multiworld(DSPWorld, steps=(), seed=1)
        self.assertEqual(multiworld.worlds[1].fill_slot_data(), {
            "free_samples": 0, "free_sample_buildings_only": True,
        })

    def test_options_are_sent_to_the_client(self):
        multiworld = setup_multiworld(DSPWorld, steps=(), seed=1, options={
            "free_samples": "half_stack", "free_sample_buildings_only": False,
        })
        self.assertEqual(multiworld.worlds[1].fill_slot_data(), {
            "free_samples": 2, "free_sample_buildings_only": False,
        })
