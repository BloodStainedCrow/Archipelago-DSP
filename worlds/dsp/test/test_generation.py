import unittest

from BaseClasses import LocationProgressType
from test.general import setup_multiworld
from .. import DSPWorld


class TestGenerationIsolation(unittest.TestCase):
    def test_repeated_generation_has_the_same_item_and_location_counts(self):
        first = setup_multiworld(DSPWorld, seed=1)
        second = setup_multiworld(DSPWorld, seed=2)

        self.assertEqual(len(first.get_locations()), 307)
        self.assertEqual(len(second.get_locations()), 307)
        self.assertEqual(len(first.itempool), 306)
        self.assertEqual(len(second.itempool), 306)

    def test_two_dsp_slots_have_separate_items_and_locations(self):
        multiworld = setup_multiworld([DSPWorld, DSPWorld], seed=1)

        for player in multiworld.player_ids:
            with self.subTest(player=player):
                self.assertEqual(len(multiworld.get_locations(player)), 307)
                self.assertEqual(sum(item.player == player for item in multiworld.itempool), 306)

    def test_upgrade_exclusion_does_not_leak_between_slots(self):
        multiworld = setup_multiworld(
            [DSPWorld, DSPWorld], seed=1,
            options=[{"exclude_upgrade_locs": True}, {"exclude_upgrade_locs": False}],
        )

        first = multiworld.get_location("Mecha Core Research 1", 1)
        second = multiworld.get_location("Mecha Core Research 1", 2)
        self.assertEqual(first.progress_type, LocationProgressType.EXCLUDED)
        self.assertEqual(second.progress_type, LocationProgressType.DEFAULT)
