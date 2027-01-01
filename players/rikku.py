import logging

import memory.main
from memory.main import get_item_count
import vars
import xbox
from players.base import Player

game_vars = vars.vars_handle()

logger = logging.getLogger(__name__)


def omnis_items():
    item1 = 99
    if memory.main.get_item_slot(32) < 200:
        item1 = 32
    elif memory.main.get_item_slot(30) < 200:
        item1 = 30
    elif memory.main.get_item_slot(27) < 200:
        item1 = 27
    else:
        item1 = 24

    if memory.main.get_item_slot(1) < 200:
        item2 = 1
    elif memory.main.get_item_slot(3) < 200:
        item2 = 3
    elif memory.main.get_item_slot(2) < 200:
        item2 = 2
    else:
        item2 = 7
    return [item1, item2]


def plat_end_items():
    if get_item_count(110) >= 2:
        # Double Underdog Secret
        return 110,110

    if get_item_count(44) >= 1:
        # Supreme Gem
        if get_item_count(42) >= 1:
            # Shining Gem
            return 44,42
        if get_item_count(68) >= 1:
            # Mana Tonic
            return 44,68
        if get_item_count(65) >= 1:
            # Mana Tablet
            return 44,65

    if get_item_count(43) >= 1:
        # Blessed Gem
        if get_item_count(68) >= 1:
            # Mana Tonic
            return 43,68
        if get_item_count(65) >= 1:
            # Mana Tablet
            return 43,65
        
    if get_item_count(53) >= 1:
        pair_array = [
            25, 28, 31, 34, 42, 43, 44, 52, 74, 111,
            75, 76, 77, 78, 79, 80, 81, 82, 83, 84,
            85, 86, 87, 88, 89, 90, 91, 92, 93, 94,
            95, 96, 97, 98, 99, 106, 107, 108, 109, 110
        ]
        for i in range(len(pair_array)):
            if get_item_count(pair_array[i]) >= 1:
                return 53,pair_array[i]

    backup = 999
    for i in range(23,54):
        if get_item_count(i) >= 1:
            if backup == 999:
                backup = i
            else:
                return backup,i

    # This can only occur if we run out of useable/offensive items.
    return None, None



class RikkuImp(Player):
    def __init__(self):
        super().__init__("Rikku", 6, [0, 20, 1])

    def rikku_od_items(self, slot):
        self._navigate_to_position(slot, battle_cursor=memory.main.rikku_od_cursor_1)

    def overdrive(self, battle):
        # First, determine which items we are using
        if battle == "tutorial":
            item1 = memory.main.get_item_slot(73)
            logger.debug(f"Ability sphere in slot: {item1}")
            item2 = item1
        elif battle == "Evrae":
            if game_vars.skip_kilika_luck():
                item1 = memory.main.get_item_slot(81)
                logger.debug(f"Lv1 sphere in slot: {item1}")
                item2 = memory.main.get_item_slot(84)
                logger.debug(f"Lv4 sphere in slot: {item2}")
            else:
                item1 = memory.main.get_item_slot(94)
                logger.debug(f"Luck sphere in slot: {item1}")
                item2 = memory.main.get_item_slot(100)
                logger.debug(f"Map in slot: {item2}")
        elif battle == "Flux":
            item1 = memory.main.get_item_slot(35)
            logger.debug(f"Grenade in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "trio":
            item1 = 108
            item2 = 108
            logger.debug(f"Wings are in slot: {item1}")
        elif battle == "crawler":
            item1 = memory.main.get_item_slot(30)
            logger.debug(f"Lightning Marble in slot: {item1}")
            item2 = memory.main.get_item_slot(82)
            logger.debug(f"Lv2 Sphere in slot: {item2}")
        elif battle == "spherimorph1":
            item1 = memory.main.get_item_slot(24)
            logger.debug(f"Arctic Wind in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "spherimorph2":
            item1 = memory.main.get_item_slot(32)
            logger.debug(f"Fish Scale in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "spherimorph3":
            item1 = memory.main.get_item_slot(30)
            logger.debug(f"Lightning Marble in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "spherimorph4":
            item1 = memory.main.get_item_slot(27)
            logger.debug(f"Bomb Core in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "bfa":  # Unused
            item1 = memory.main.get_item_slot(35)
            logger.debug(f"Grenade in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "plat_end":  # Unused
            item1 = memory.main.get_item_slot(35)
            logger.debug(f"Grenade in slot: {item1}")
            item2 = memory.main.get_item_slot(85)
            logger.debug(f"HP Sphere in slot: {item2}")
        elif battle == "shinryu":
            item1 = memory.main.get_item_slot(109)
            logger.debug(f"Gambler's Spirit in slot: {item1}")
            item2 = memory.main.get_item_slot(58)
            logger.debug(f"Star Curtain in slot: {item2}")
        elif battle == "omnis":
            both_items = omnis_items()
            logger.debug("Omnis items, many possible combinations.")
            item1 = memory.main.get_item_slot(both_items[0])
            item2 = memory.main.get_item_slot(both_items[1])

        if item1 > item2:
            item3 = item1
            item1 = item2
            item2 = item3

        # Now to enter commands

        while not memory.main.other_battle_menu():
            xbox.tap_left()

        while not memory.main.interior_battle_menu():
            xbox.tap_b()

        self.rikku_od_items(item1)

        while not memory.main.rikku_overdrive_item_selected_number():
            xbox.tap_b()

        self.rikku_od_items(item2)

        while memory.main.interior_battle_menu():
            xbox.tap_b()

        self._tap_targeting()


Rikku = RikkuImp()
