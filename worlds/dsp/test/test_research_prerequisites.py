import unittest

from BaseClasses import CollectionState
from test.general import setup_multiworld
from .. import DSPWorld, Locations, Rules
from ..Requirements import get_required_techs_for_tech


class TestResearchPrerequisites(unittest.TestCase):
    def test_frame_two_inherits_the_motor_cost_of_frame_one(self) -> None:
        self.assertIn(1701, get_required_techs_for_tech(2201))
        self.assertIn(1701, get_required_techs_for_tech(2202))

    def test_frame_two_access_rule_requires_the_motor_unlock_in_both_item_modes(self) -> None:
        for progressive in (False, True):
            with self.subTest(progressive=progressive):
                Locations.locations.clear()
                multiworld = setup_multiworld(DSPWorld, steps=("create_regions",), seed=1,
                                             options={"progressive": progressive})
                world = multiworld.worlds[1]
                Rules.set_rules(world)
                state = CollectionState(multiworld)
                for name in world.item_name_to_id:
                    state.add_item(name, 1, 20)
                location = multiworld.get_location("Mechanical Frame Research 2", 1)
                self.assertTrue(location.access_rule(state))

                state.remove_item("Electromagnetic Drive", 1, 20)

                self.assertFalse(location.access_rule(state))
                Locations.locations.clear()
