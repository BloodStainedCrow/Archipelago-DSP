import json
import pkgutil
from dataclasses import dataclass
from functools import cache

from .DSPDataLoader import load_tech_data
from .Locations import MATRIX_ITEM_IDS
from .Naming import get_item_name_with_progressive, get_repeat_id, item_name_from_tech_name
from .Requirements import (
    get_required_techs_for_tech, get_required_techs_to_craft_item, item_to_recipes, recipe_to_tech,
)

MILESTONE_LOCATION_OFFSET = 40000  # Base Archipelago location ID for DSP milestones.

TECHS = {tech["ID"]: tech for tech in load_tech_data()}
# Action milestones specify required crafting items and direct technology unlocks.
ACTION_REQUIREMENTS = {
    1: ((), (2901,)),  # First Flight: Drive Engine 1.
    2: ((), (2902,)),  # Cosmic Exploration: Drive Engine 2.
    3: ((1210,), (2102, 2904)),  # Warp Travel: Space Warper, Mecha Core 2, and Drive Engine 4.
    23: ((2001,), ()),  # Automation: Conveyor Belt Mk.I.
    24: ((2103, 5001), ()),  # Planetary Logistics: Planetary Logistics Station and Logistics Drone.
    25: ((2104, 5002), ()),  # Interstellar Logistics: Interstellar Logistics Station and Logistics Vessel.
    26: ((2105,), (2901, 2902)),  # Orbital Collector: Orbital Collector and Drive Engine 1 and 2.
    27: ((2203,), ()),  # Wind Power: Wind Turbine.
    28: ((2204, 1006), ()),  # Thermal Power: Thermal Power Plant and Coal.
    29: ((2211, 1802), ()),  # Fusion Power: Mini Fusion Power Plant and Deuteron Fuel Rod.
    30: ((2206,), ()),  # Power Storage: Accumulator.
    31: ((2209, 2207), ()),  # Energy Exchanger: Energy Exchanger and charged Accumulator.
    32: ((2210, 1803), ()),  # Artificial Star: Artificial Star and Antimatter Fuel Rod.
    33: ((2309,), ()),  # Chemical Plant: Chemical Plant.
    34: ((), (2701,)),  # Blueprint: Mass Construction 1.
    35: ((2106, 1000), ()),  # Fluid Encapsulation: Storage Tank and Water.
    36: ((1131,), ()),  # Reclamation: Foundation.
    38: ((2205,), ()),  # Solar Panel: Solar Panel.
    39: ((1501, 2311), ()),  # Solar Sail: Solar Sail and EM-Rail Ejector.
    40: ((2208, 1501, 2311), ()),  # Ray Receiver: Ray Receiver, Solar Sail, and EM-Rail Ejector.
    41: ((1503, 2312), ()),  # Rocket Launch: Small Carrier Rocket and Vertical Launching Silo.
    42: ((1503, 2312, 1501, 2311), (1523,)),  # Dyson Sphere Cell: rocket and sail launches, Dyson Sphere Stress System.
}
# Space Warper, Planetary Logistics Station, Logistics Drone, Mecha Core 2, Drive Engine 4.
RARE_VEIN_REQUIREMENTS = ((1210, 2103, 5001), (2102, 2904))


@dataclass(frozen=True)
class Milestone:
    id: int
    name: str
    items: tuple[int, ...]
    technologies: tuple[int, ...]
    research_costs: tuple[int, ...]

    @property
    def location_id(self):
        return MILESTONE_LOCATION_OFFSET + self.id

    @cache
    def required_technologies(self):
        required = set(self.technologies)
        for item_id in self.items:
            required.update(get_required_techs_to_craft_item(item_id))
        for tech_id in self.research_costs:
            required.update(get_required_techs_for_tech(tech_id))
        return frozenset(required)

    def matrix_tier(self):
        items = set(self.items)
        for tech_id in self.required_technologies():
            items.update(TECHS[tech_id]["Items"])
        return max(items & MATRIX_ITEM_IDS, default=0)

    def item_counts(self, progressive):
        counts = {}
        for tech_id in self.required_technologies():
            name = TECHS[tech_id]["Name"]
            if progressive:
                item = get_item_name_with_progressive(tech_id, name)
                level = (get_repeat_id(tech_id, name) or 0) + 1 if item.startswith("Progressive ") else 1
            else:
                item = item_name_from_tech_name(tech_id, name)
                level = 1
            counts[item] = max(counts.get(item, 0), level)
        return counts


def get_milestones():
    milestones = []
    for record in json.loads(pkgutil.get_data(__name__, "data/Milestones.json")):
        milestone_id = record["id"]
        determinator = record["determinator"]
        if determinator == "MST_ItemFirstProduction":
            items, technologies = (record["parameters"][0],), ()
        elif determinator == "MST_MiningVein":
            items, technologies = RARE_VEIN_REQUIREMENTS
        else:
            items, technologies = ACTION_REQUIREMENTS[milestone_id]

        research_costs = ()
        if determinator == "MST_PowerComponentWork":
            recipe_id = min(item_to_recipes[items[0]])
            research_costs = (recipe_to_tech[recipe_id],)
        milestones.append(Milestone(milestone_id, record["name"], items, technologies, research_costs))
    return tuple(milestones)


MILESTONES = get_milestones()
