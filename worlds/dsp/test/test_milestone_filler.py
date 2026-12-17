import unittest

from BaseClasses import LocationProgressType
from Fill import distribute_items_restrictive
from test.general import setup_multiworld
from .. import DSPWorld, Milestones, Supplies


class TestMilestoneFiller(unittest.TestCase):
    def test_milestones_add_one_filler_item_per_location(self):
        multiworld = setup_multiworld(DSPWorld, seed=1, options={"milestone_locations": True})
        world = multiworld.worlds[1]
        self.assertEqual([milestone.id for milestone in Milestones.MILESTONES], list(range(1, 43)))
        supplies = [item for item in multiworld.itempool if item.name in Supplies.SUPPLY_ITEMS]
        self.assertEqual(len(supplies), len(Milestones.MILESTONES))
        self.assertTrue(all(not item.advancement for item in supplies))
        self.assertEqual(len(multiworld.itempool), len(multiworld.get_unfilled_locations(1)))
        self.assertEqual(len(world.fill_slot_data()["milestones"]), len(supplies))

    def test_matrix_milestone_respects_matrix_limit_and_requires_its_unlock(self):
        multiworld = setup_multiworld(DSPWorld, seed=1, options={
            "milestone_locations": True, "max_matrix_needed": "blue",
        })
        state = multiworld.get_all_state()
        location = multiworld.get_location("Milestone: Energy Matrix", 1)
        self.assertEqual(location.progress_type, LocationProgressType.EXCLUDED)
        self.assertTrue(location.access_rule(state))
        state.remove_item("Energy Matrix", 1)
        self.assertFalse(location.access_rule(state))

    def test_rare_vein_milestone_requires_warp_and_logistics(self):
        for progressive in (False, True):
            with self.subTest(progressive=progressive):
                multiworld = setup_multiworld(DSPWorld, seed=1, options={
                    "milestone_locations": True, "progressive": progressive,
                })
                state = multiworld.get_all_state()
                location = multiworld.get_location("Milestone: Fire Ice", 1)
                self.assertTrue(location.access_rule(state))
                item_counts = (
                    (("Progressive Drive Engine", 4), ("Progressive Mecha Core", 2))
                    if progressive else (("Drive Engine 4", 1), ("Mecha Core 2", 1))
                )
                for name, required in item_counts + (
                    ("Gravitational Wave Refraction", 1), ("Planetary Logistics System", 1),
                ):
                    with self.subTest(item=name):
                        missing = state.copy()
                        missing.remove_item(name, 1, missing.count(name, 1) - required + 1)
                        self.assertFalse(location.access_rule(missing))

    def test_default_preserves_original_checks_and_pool(self):
        multiworld = setup_multiworld(DSPWorld, seed=1)
        self.assertEqual(multiworld.worlds[1].fill_slot_data(), {})
        self.assertEqual(len(multiworld.get_locations()), 307)
        self.assertEqual(len(multiworld.itempool), 306)

    def test_milestones_can_fill_with_both_research_item_modes(self):
        for seed, progressive in ((1, True), (2, False), (3, True), (4, False)):
            with self.subTest(seed=seed, progressive=progressive):
                multiworld = setup_multiworld(DSPWorld, seed=seed, options={
                    "milestone_locations": True, "progressive": progressive,
                })
                distribute_items_restrictive(multiworld)
                self.assertTrue(multiworld.fulfills_accessibility())
