from typing import Dict, Tuple

SUPPLY_ITEM_OFFSET = 46000  # Base Archipelago item ID for supply categories.
SUPPLY_CATEGORIES: Dict[str, Tuple[int, ...]] = {
    # Conveyor Belt Mk.I, Mk.II, Mk.III.
    "Belt Supplies": (2001, 2002, 2003),
    # Sorter Mk.I, Mk.II, Mk.III, Pile Sorter.
    "Sorter Supplies": (2011, 2012, 2013, 2014),
    # Assembling Machine Mk.I, Mk.II, Mk.III, Re-composing Assembler.
    "Assembler Supplies": (2303, 2304, 2305, 2318),
    # Arc Smelter, Plane Smelter, Negentropy Smelter.
    "Smelter Supplies": (2302, 2315, 2319),
    # Chemical Plant, Quantum Chemical Plant.
    "Chemical Plant Supplies": (2309, 2317),
    # Depot Mk.I, Depot Mk.II.
    "Storage Supplies": (2101, 2102),
    # Logistics Distributor, Planetary Logistics Station, Interstellar Logistics Station.
    "Logistics Station Supplies": (2107, 2103, 2104),
    # Logistics Bot, Logistics Drone, Logistics Vessel.
    "Logistics Carrier Supplies": (5003, 5001, 5002),
    # Wind Turbine, Thermal Power Plant, Solar Panel, Mini Fusion Power Plant, Artificial Star.
    "Power Plant Supplies": (2203, 2204, 2205, 2211, 2210),
}
SUPPLY_ITEMS = {name: SUPPLY_ITEM_OFFSET + index for index, name in enumerate(SUPPLY_CATEGORIES, 1)}


def get_slot_data() -> Dict[int, Tuple[int, ...]]:
    return {SUPPLY_ITEMS[name]: items for name, items in SUPPLY_CATEGORIES.items()}
