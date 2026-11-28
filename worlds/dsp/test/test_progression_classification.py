import unittest

from BaseClasses import ItemClassification
from .. import Items


class TestProgressionClassification(unittest.TestCase):
    def tearDown(self) -> None:
        Items.items.clear()

    def test_nanotube_unlock_is_progression_for_mission_completed(self) -> None:
        for progressive in (False, True):
            with self.subTest(progressive=progressive):
                Items.items.clear()
                Items.create_items(1508, "Mission Completed!", progressive)
                item = next(item for item in Items.items if item.name == "High-Strength Material")
                self.assertEqual(item.classification, ItemClassification.progression)

    def test_a_research_dependency_remains_progression_when_the_goal_is_earlier(self) -> None:
        for progressive in (False, True):
            with self.subTest(progressive=progressive):
                Items.items.clear()
                Items.create_items(1111, "Energy Matrix", progressive)
                item = next(item for item in Items.items if item.name == "High-Strength Material")
                self.assertEqual(item.classification, ItemClassification.progression)

    def test_engine_unlock_needed_for_drive_engine_research_is_progression(self) -> None:
        Items.items.clear()
        Items.create_items(1508, "Mission Completed!", False)
        engine = next(item for item in Items.items if item.name == "Engine")

        self.assertEqual(engine.classification, ItemClassification.progression)
