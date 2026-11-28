from worlds.AutoWorld import InvalidItemError, WebWorld, World
from BaseClasses import Location, Item, Tutorial, MultiWorld, LocationProgressType, ItemClassification
from . import Items, Locations, Options, Regions, Rules
from .DSPDataLoader import load_tech_data
from .Requirements import get_required_techs_for_tech
tech_data = load_tech_data()

class DSPItem(Item):
    game: str = "Dyson Sphere Program"

class DSPLocation(Location):
    game: str = "Dyson Sphere Program"
    
class DSPWeb(WebWorld):
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Dyson Sphere Program randomizer connected to an Archipelago Multiworld",
        "English",
        "setup_en.md",
        "setup/en",
        ["Prototy"]
    )]
    theme = "dirt"

class DSPWorld(World):
    """
    Dyson Sphere Program is a sci-fi strategy game where you build and manage a factory in space.
    """
    game = 'Dyson Sphere Program'
    web = DSPWeb()

    options_dataclass = Options.DSPOptions
    options: Options.DSPOptions  # Common mistake: This has to be a colon (:), not an equals sign (=).
    
    item_name_to_id = {item[0]: item[1] for item in Items.get_potential_item_set()}
    location_name_to_id = {loc[0]: loc[1] for loc in Locations.possible_location_set()}
    
    def __init__(self, world: MultiWorld, player: int):
        super().__init__(world, player)
        
    def create_regions(self):
        Regions.create_regions(self)
        locations = Locations.create_locs(self.options.exclude_upgrade_locs, self.options.max_matrix_needed)
        
        # Add locations into regions
        for region in self.multiworld.get_regions(self.player):
            for loc in [location for location in locations if location.region == region.name]:
                location = DSPLocation(player=self.player, name=loc.name, address=loc.id, parent=region)
                location.progress_type = loc.progress_type
                region.locations.append(location)
    
    def create_item(self, name: str) -> DSPItem:
        if name not in self.item_name_to_id:
            raise InvalidItemError(f"Unknown Dyson Sphere Program item: {name}")

        # Determine what tech IDs are required to see if this item should be marked as progression
        goal = next(tech for tech in tech_data if tech["Name"] == self.options.goal_tech.value)
        required_techs = get_required_techs_for_tech(goal["ID"])
        required_item_ids = set(required_techs)
        for tech in tech_data:
            if tech["ID"] in required_techs:
                progressive_id = Items.get_progressive_tech_id(tech["ID"], tech["Name"])
                if progressive_id is not None:
                    required_item_ids.add(progressive_id)

        item_id = self.item_name_to_id[name]
        classification = ItemClassification.filler
        if item_id in required_item_ids or item_id >= Options.GOAL_ITEM_OFFSET:
            classification = ItemClassification.progression
        return DSPItem(name, classification, item_id, self.player)
    
    def set_rules(self):
        Rules.set_rules(self)
        goal_tech = next((t["Name"] for t in tech_data if t.get("Name") == self.options.goal_tech), None)
        self.multiworld.completion_condition[self.player] = lambda state: state.has("[GOAL] " + goal_tech, self.player)
    
    def create_items(self) -> None:
        goal_tech_id = next((t["ID"] for t in tech_data if t.get("Name") == self.options.goal_tech), None)
        goal_tech = next((t["Name"] for t in tech_data if t.get("ID") == goal_tech_id), None)
        items = Items.create_items(goal_tech_id, goal_tech, self.options.progressive)
        for item in items:
            prefill_loc = None
            if item.prefill_location:
                prefill_loc = self.get_location(item.prefill_location)
                prefill_loc.place_locked_item(DSPItem(item.name, item.classification, item.id, self.player))
            else:
                for _ in range(item.count):
                    self.multiworld.itempool.append(DSPItem(item.name, item.classification, item.id, self.player))
