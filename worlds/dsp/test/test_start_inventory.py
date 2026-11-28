import unittest

from test.general import setup_multiworld
from worlds.AutoWorld import InvalidItemError
from .. import DSPWorld, Items


class TestStartingInventory(unittest.TestCase):
    def test_starting_upgrades_can_be_created_before_item_pool_generation(self) -> None:
        multiworld = setup_multiworld(DSPWorld, steps=(), seed=1)
        original_definitions = list(Items.items)
        for name, count in (("Progressive Inventory Capacity", 2), ("Progressive Cosmic Exploration", 3)):
            for _ in range(count):
                item = multiworld.create_item(name, 1)
                self.assertEqual(item.code, DSPWorld.item_name_to_id[name])
                self.assertEqual(item.player, 1)
                multiworld.push_precollected(item)

        self.assertEqual(len(multiworld.precollected_items[1]), 5)
        self.assertEqual(Items.items, original_definitions)
        self.assertEqual(multiworld.itempool, [])

    def test_unknown_starting_item_has_an_actionable_error(self) -> None:
        multiworld = setup_multiworld(DSPWorld, steps=(), seed=1)

        with self.assertRaisesRegex(InvalidItemError, "Unknown Dyson Sphere Program item"):
            multiworld.create_item("Unknown technology", 1)
