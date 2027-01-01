import logging

from memory.main import read_bytes_external, wait_frames, name_from_number
import vars
game_vars = vars.vars_handle()
global process

logger = logging.getLogger(__name__)
# ------------------------------
# Equipment array

# 0x0 - ushort - name/group (?)
# 0x3 - byte - wpn./arm. state
# 0x4 - byte - owner char (basis for field below)
# 0x5 - byte - equip type idx. (
#              0 = cur. chara wpn.,
#              1 = cur. chara arm.,
#              2 = next chara wpn., etc.)
# 0x6 - byte - equip icon shown?
#              (purely visual - a character will still keep it equipped
#              if his stat struct says so)
# 0x8 - byte - atk. type
# 0x9 - byte - dmg. constant
# 0xA - byte - base crit rate (armor has one too!!!)
# 0xB - byte - slot count (cannot be < abi count, game won't let you)
# 0xC - ushort - wpn./arm. model (?)
# 0xE - ushort - auto-ability 1
# 0x10 - ushort - auto-ability 2
# 0x12 - ushort - auto-ability 3
# 0x14 - ushort - auto-ability 4


def get_equip_type(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x05
    ret_val = read_bytes_external(key, 1)
    return ret_val

def get_equip_legit_byte(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x03
    ret_val = read_bytes_external(key, 1)
    return ret_val

def get_equip_legit(equip_num, report:bool=False):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x03
    ret_val = read_bytes_external(key, 1)
    owner = get_equip_owner(equip_num=equip_num)
    if report:
        logger.warning(f"========Legitimacy check {equip_num}=========")
        logger.warning(f"Owner: {owner}")
        if get_equip_type(equip_num) == 1:
            type_val = "Armor"
        else:
            type_val = "Weapon"
        logger.warning(f"Type: {type_val}")
        logger.warning(f"Legitimacy: {ret_val} | {(ret_val & 2)}")
        logger.warning(f"Abilities: {get_equip_abilities(equip_num=equip_num)}")
        logger.warning("====================================")
    if not get_equip_exists(equip_num=equip_num):
        #logger.debug(f"Equip num/pos {equip_num} does not exist.")
        return False
    if ret_val == 2:
        # Equipment is hidden (i.e. char not in party, or Seymour/aeons)
        return False
    if owner in range(7):
        return True
    return False

def analyze_equipment(max_equip_count=200):
    """
    Iterates through all equipment items, checking for items that exist 
    but fail the legitimacy check.
    """
    all_items = []
    print("--- Starting Illegitimate Equipment Analysis ---")
    
    for equip_num in range(max_equip_count):
        # Check existence first
        exists = get_equip_exists(equip_num)

        if exists:
            # If it exists, check for legitimacy
            is_legit = get_equip_legit(equip_num)
            
            # The core condition: Exists AND NOT Legitimate
            # if not is_legit:
            try:
                # Instantiate Equipment class to gather all item attributes
                item = Equipment(equip_num)
                if item.owner() < 8:
                    all_items.append({
                        "num": equip_num,
                        "type": item.equipment_type(),
                        "owner": item.owner(),
                        "abilities": item.abilities(),
                        "slots": item.slot_count(),
                        "is_equipped": item.is_equipped(),
                        "is_legit": get_equip_legit(equip_num),
                        "legit_byte": item.check_legit_byte()
                    })

            except Exception as e:
                # Log an error if object creation fails (shouldn't happen here)
                logger.warning(f"Error creating Equipment object for #{equip_num}: {e}")

    # Print Summary Report
    if all_items:
        print(f"\n[!!!] Found {len(all_items)} item(s):")
        print("-------------------------------------------------------")
        for item in all_items:
            type_label = "Armor" if item['type'] == 1 else "Weapon"
            equipped_status = "Yes" if item['is_equipped'] == 1 else "No"
            # print(f"| ID: {item['num']:<4} | Type: {type_label:<6} | Owner: {item['owner']:<3} | Slots: {item['slots']:<1} | legit_byte: {item['legit']}")
            print(f"| ID: {item['num']:<4} | Owner: {item['owner']:<3} | legit: {item['is_legit']} | legit_byte: {item['legit_byte']} | Abilities: {item['abilities']}")
        print("-------------------------------------------------------")
    else:
        print("\nAnalysis complete. No illegitimate existing equipment found.")
    
    print("--- Analysis Finished ---")
    return all_items

def get_equip_flags(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x03
    return read_bytes_external(key, 1)

def is_equip_brotherhood(equip_num):
    flags = get_equip_flags(equip_num)
    # Check if the 3rd bit (0x08) is set
    return (flags & 0x08) != 0

def is_equip_celestial(equip_num):
    flags = get_equip_flags(equip_num)
    # Check if the 2nd bit (0x04) is set
    return (flags & 0x04) != 0

def is_equip_hidden(equip_num):
    flags = get_equip_flags(equip_num)
    # Check if the 1st bit (0x02) is set
    return (flags & 0x02) != 0

def get_equip_owner(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x04
    ret_val = read_bytes_external(key, 1)
    return ret_val


def get_equip_slot_count(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x0B
    ret_val = read_bytes_external(key, 1)
    return ret_val


def get_equip_equipped_by(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x06
    ret_val = read_bytes_external(key, 1)
    return ret_val


def get_equip_abilities(equip_num):
    ret_val = [255, 255, 255, 255]

    base_pointer = 0x00D30F2C
    key = base_pointer + (0x16 * equip_num) + 0x0E
    ret_val[0] = read_bytes_external(key, 2)
    key = base_pointer + (0x16 * equip_num) + 0x10
    ret_val[1] = read_bytes_external(key, 2)
    key = base_pointer + (0x16 * equip_num) + 0x12
    ret_val[2] = read_bytes_external(key, 2)
    key = base_pointer + (0x16 * equip_num) + 0x14
    ret_val[3] = read_bytes_external(key, 2)
    return ret_val


def get_equip_exists(equip_num):
    key = 0x00D30F2C + (0x16 * equip_num) + 0x02
    ret_val = read_bytes_external(key, 1)

    return ret_val


class Equipment:
    def __init__(self, equip_num):
        self.num = equip_num
        self.equip_type = get_equip_type(equip_num)
        self.equip_owner = get_equip_owner(equip_num)
        self.equip_owner_alt = get_equip_owner(equip_num)
        self.equip_abilities = get_equip_abilities(equip_num)
        self.equip_status = get_equip_equipped_by(equip_num)
        self.slots = get_equip_slot_count(equip_num)
        self.exists = get_equip_exists(equip_num)
        # Store the raw flags byte for bitwise checking
        self.flags = get_equip_flags(equip_num)

        # TAS-specific decision-making flags
        self.best_odap = False
        self.best_capture = False
        self.best_armor = False
        self.block_sell = False
        if self.check_default_block():
            self.block_sell = True

    def create_custom(
        self, e_type: int, e_owner_1: int, e_owner_2: int, e_slots: int, e_abilities
    ):
        self.equip_type = e_type
        self.equip_owner = e_owner_1
        self.equip_owner_alt = e_owner_2
        self.equip_abilities = e_abilities
        self.equip_status = 255
        self.slots = e_slots
        self.exists = 1
        self.flags = 0  # Default no flags
        
        self.block_sell = False
        if self.check_default_block():
            self.block_sell = True

    def check_default_block(self):
        if (
            self.is_brotherhood() or 
            self.is_celestial() or
            self.is_equipped()
        ):
            return True
        return False
    
    def check_best_anything(self):
        if (
            self.best_odap or
            self.best_capture or
            self.best_armor or
            self.block_sell
        ):
            return True
        return False

    def apply_sell_block(self):
        self.block_sell = True
        
    def is_sell_blocked(self):
        return self.block_sell

    def release_sell_block(self):
        if not self.check_default_block():
            self.block_sell = False

    def apply_best_odap(self):
        self.best_odap = True

    def remove_best_odap(self):
        self.best_odap = False

    def is_best_odap(self):
        return self.best_odap

    def apply_best_capture(self):
        self.best_capture = True

    def remove_best_capture(self):
        self.best_capture = False

    def is_best_capture(self):
        return self.best_capture

    def apply_best_armor(self):
        self.best_armor = True

    def remove_best_armor(self):
        self.best_armor = False
        
    def is_best_armor(self):
        return self.best_armor

    def equipment_type(self):
        return self.equip_type

    def owner(self):
        return self.equip_owner

    def owner_alt(self):
        return self.equip_owner_alt

    def abilities(self):
        return self.equip_abilities

    def has_ability(self, ability_num):
        if ability_num in self.equip_abilities:
            return True
        return False

    def is_equipped(self) -> bool:
        return (self.equip_status != 255)

    def check_legit_byte(self):
        return self.legit_byte

    def slot_count(self):
        return self.slots

    def equip_exists(self):
        return self.exists

    def is_brotherhood(self):
        """Returns True if the Brotherhood flag (bit 3) is set."""
        return (self.flags & 0x08) != 0

    def is_celestial(self):
        """Returns True if the Celestial flag (bit 2) is set."""
        return (self.flags & 0x04) != 0

    def is_hidden(self):
        """Returns True if the Hidden flag (bit 1) is set."""
        return (self.flags & 0x02) != 0
        
    def check_legit_byte(self):
        """Returns the raw flags byte for debugging."""
        return self.flags

_EQUIPMENT_REGISTRY = {}

def refresh_equipment():
    """
    Clears out stale data and re-scans the game state, 
    preserving custom flags on existing instances.
    """
    global _EQUIPMENT_REGISTRY
    _EQUIPMENT_REGISTRY.clear()

    for i in range(200):
        if get_equip_legit(i):
            _EQUIPMENT_REGISTRY[i] = Equipment(i)
    
    for i in range(7):
        find_best_odap(char_id=i)
        find_best_capture(char_id=i)
        find_best_armor(char_id=i)
    # wait_frames(900)
        
    # We should always keep at least one NEA equipment on one character.
    block_best_nea(char_id=game_vars.ne_armor())

_REFRESH_DEPTH = 0

def all_equipment():
    """Returns the current persistent list of equipment."""
    global _REFRESH_DEPTH

    if _REFRESH_DEPTH == 0:
        _REFRESH_DEPTH += 1
        try:
            refresh_equipment()
        finally:
            _REFRESH_DEPTH -= 1
    
    return list(_EQUIPMENT_REGISTRY.values())


'''
def all_equipment():  # Old function
    equip_handle_array = []
    for i in range(200):
        if get_equip_legit(i):
            equip_handle_array.append(Equipment(i))
    return equip_handle_array
'''
    
def weapon_array_character(char_num):
    equip_handles = all_equipment()
    first_equipment = True
    char_weaps = []
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        #logger.debug("===========================")
        #logger.debug(f"Owner: {current_handle.owner()}")
        #logger.debug(f"Type (0 for weapon): {current_handle.equipment_type()}")
        #logger.debug(f"Abilities: {current_handle.abilities()}")
        #logger.debug("===========================")
        if current_handle.owner() == char_num and current_handle.equipment_type() == 0:
            char_weaps.append(current_handle)
    return char_weaps

def equipped_weapon_has_ability(char_num: int = 1, ability_num: int = 32769):
    equip_handles = weapon_array_character(char_num)
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if current_handle.is_equipped():
            # logger.debug(f"Owner: {current_handle.owner()}")
            # logger.debug(f"Equipped: {current_handle.is_equipped()}")
            # logger.debug(f"Has Ability: {current_handle.has_ability(ability_num)}")
            if current_handle.has_ability(ability_num):
                return True
            else:
                return False

def equipped_armor_has_ability(char_num: int, ability_num: int = 0x801D):
    try:
        equip_handles = armor_array_character(char_num)
        while len(equip_handles) > 0:
            current_handle = equip_handles.pop(0)
            if current_handle.is_equipped():
                if current_handle.has_ability(ability_num):
                    return True
                else:
                    return False
        return False
    except:
        return False

def any_weapon_has_ability(char_num:int, ability_num: int = 32769):
    equip_handles = weapon_array_character(char_num)
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if current_handle.has_ability(ability_num):
            return True
    return False

def equipped_weapon_slot_count(char_num:int):
    equip_handles = weapon_array_character(char_num)
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if current_handle.is_equipped():
            return current_handle.slot_count()

def equipped_weapon_current_abilities(char_num: int = 1):
    equip_handles = weapon_array_character(char_num)
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if current_handle.is_equipped():
            return current_handle.abilities()

def check_thunder_strike() -> int:
    results = 0
    tidus_weaps = weapon_array_character(0)
    while len(tidus_weaps) > 0:
        current_handle = tidus_weaps.pop(0)
        if current_handle.has_ability(0x8026):
            results += 1
            break

    wakka_weaps = weapon_array_character(4)
    while len(wakka_weaps) > 0:
        current_handle = wakka_weaps.pop(0)
        if current_handle.has_ability(0x8026):
            results += 2
            break
    return results

def check_any_odap(char_id:int, prio_odap:bool=False) -> list:
    char_weaps = weapon_array_character(char_id)
    best_weap = []
    best_value = 0
    
    # Ability value map for cleaner scoring
    ability_values = {
        0x800F: 3, # Triple OD
        0x8013: 3, # Triple AP
        0x800E: 2, # Double OD
        0x8012: 2, # Double AP
        0x8011: 8 if prio_odap else 1 # Overdrive to AP
    }

    for current_handle in char_weaps:
        if current_handle.is_celestial():
            continue
            
        # Only consider the weapon if it has Overdrive to AP (0x8011)
        if not current_handle.has_ability(0x8011):
            continue
            
        current_weap_list = []
        current_value = 0
        
        for ability_id, value in ability_values.items():
            if current_handle.has_ability(ability_id):
                current_weap_list.append(ability_id)
                current_value += value
        
        if current_value > best_value:
            best_weap = current_weap_list
            best_value = current_value
            
    return best_weap

def check_zombie_strike():
    # This is currently unused.
    # We should try to incorporate this again at some point.
    # Vs add a note to Github. :D   PLEEEEEASE
    ability = 0x8032

    this_weap = all_equipment()
    while len(this_weap) > 0:
        current_handle = this_weap.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_zombie(this_weap.owner())
            return True

    return False

def check_ability(ability=0x8032):
    # Check all characters to see if each has a weapon with a specified ability.
    results = [False, False, False, False, False, False, False]

    char_weaps = weapon_array_character(0)  # Tidus
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            results[0] = True

    char_weaps = weapon_array_character(1)  # Yuna
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            results[1] = True

    char_weaps = weapon_array_character(2)  # Auron
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            results[2] = True

    char_weaps = weapon_array_character(3)  # Kimahri
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            results[3] = True

    char_weaps = weapon_array_character(4)  # Wakka
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            results[4] = True

    char_weaps = weapon_array_character(5)  # Lulu
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            results[5] = True
    try:
        char_weaps = weapon_array_character(6)  # Rikku
        while len(char_weaps) > 0:
            current_handle = char_weaps.pop(0)
            if current_handle.has_ability(ability):
                results[6] = True
    except Exception:
        # Rikku not yet in the party.
        results[6] = False

    return results

def check_ability_armor(ability=0x8032, slot_count: int = 99):
    # Check all characters to see if each has an armor with a specified ability.
    results = [False, False, False, False, False, False, False]

    char_weaps = armor_array_character(0)  # Tidus
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[0] = False
                else:
                    results[0] = True
            else:
                results[0] = True

    char_weaps = armor_array_character(1)  # Yuna
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[1] = False
                else:
                    results[1] = True
            else:
                results[1] = True

    char_weaps = armor_array_character(2)  # Auron
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[2] = False
                else:
                    results[2] = True
            else:
                results[2] = True

    char_weaps = armor_array_character(3)  # Kimahri
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[3] = False
                else:
                    results[3] = True
            else:
                results[3] = True

    char_weaps = armor_array_character(4)  # Wakka
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[4] = False
                else:
                    results[4] = True
            else:
                results[4] = True

    char_weaps = armor_array_character(5)  # Lulu
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[5] = False
                else:
                    results[5] = True
            else:
                results[5] = True

    char_weaps = armor_array_character(6)  # Rikku
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        logger.debug(current_handle.abilities())
        if current_handle.has_ability(ability):
            if slot_count != 99:
                if current_handle.slot_count() != slot_count:
                    results[6] = False
                else:
                    results[6] = True
            else:
                results[6] = True
        logger.debug(results[6])

    return results

def weapon_armor_cursor():
    return read_bytes_external(0x0146A5E4, 1)

def customize_menu_array():
    ret_array = []
    for x in range(90):
        offset = 0x1197730 + (x * 4)
        ret_array.append(read_bytes_external(offset, 2))
    return ret_array

def check_nea_armor():
    ability = 0x801D
    # There is a preferred order, so we check each character in that order.

    char_weaps = armor_array_character(2)  # Auron
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(2)
            return True

    char_weaps = armor_array_character(3)  # Kimahri
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(3)
            return True

    char_weaps = armor_array_character(6)  # Rikku
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(6)
            return True

    char_weaps = armor_array_character(4)  # Wakka
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(4)
            return True

    char_weaps = armor_array_character(5)  # Lulu
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(5)
            return True

    char_weaps = armor_array_character(1)  # Yuna
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(1)
            return True

    char_weaps = armor_array_character(0)  # Tidus
    while len(char_weaps) > 0:
        current_handle = char_weaps.pop(0)
        if current_handle.has_ability(ability):
            game_vars.set_ne_armor(0)
            return True

    return False

def armor_array_character(char_num):
    equip_handles = all_equipment()
    first_equipment = True
    char_weaps = []
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if current_handle.owner() == char_num and current_handle.equipment_type() == 1:
            if first_equipment:
                char_weaps = [current_handle]
                first_equipment = False
            else:
                char_weaps.append(current_handle)
    try:
        return char_weaps
    except Exception:
        return []

def hunter_spear_check():
    refresh_equipment()
    kim_weap_handles = weapon_array_character(3)
    if len(kim_weap_handles) == 1:
        return False
    else:
        while len(kim_weap_handles) > 0:
            current_handle = kim_weap_handles.pop(0)
            if current_handle.abilities() == [0x800B, 0x8000, 0x8064, 0x00FF]:
                return True
    return False

# def find_best_odap(char_id, best_conditions=[0x8011,0x8013,0x800F,0x8012,0x800E,0x8001]):
def find_best_odap(char_id, best_conditions=None, allow_two_slot=False):
    if char_id in [4,6]:
        best_conditions = [0x8011,0x8007]
    elif best_conditions == None:
        best_conditions = [0x8011,0x8013]
    min_slots = 3
    if allow_two_slot:
        min_slots = 2

    # Defaults to the best current weapon.
    # If an array is passed without 0x8011, would find the best candidate instead.
    best_found = None
    weap_array = weapon_array_character(char_id)
    while len(weap_array) > 0:
        current_handle = weap_array.pop(0)
        current_handle.remove_best_odap() # Forces no assumptions during analysis.
        if 0x800B in current_handle.abilities():
            # We do NOT want piercing!!!
            pass
        elif best_found is None:
            current_abilities = current_handle.abilities()
            for condition in best_conditions:
                if condition in current_abilities:
                    # Must have at least one desirable ability for us to select.
                    best_found = current_handle
                    break
        elif current_handle.slot_count() < best_found.slot_count():
            pass
        elif current_handle.slot_count() < min_slots:
            pass
        else:
            # Comparison logic based on priority list
            current_abilities = current_handle.abilities()
            best_abilities = best_found.abilities()
            
            better_found = False
            worse_found = False
            
            for condition in best_conditions:
                has_curr = condition in current_abilities
                has_best = condition in best_abilities
                if has_curr and not has_best:
                    best_found = current_handle
                    better_found = True
                    break
                elif has_best and not has_curr:
                    worse_found = True
                    break
            
            # If abilities are strictly tied, check slot counts as a fallback tie-breaker
            if not better_found and not worse_found:
                if current_handle.slot_count() > best_found.slot_count():
                    best_found = current_handle

    if best_found is not None:
        # found_str = f"Found best ODAP for "
        # found_str += name_from_number(best_found.owner())
        # found_str += f" Slots: {best_found.slot_count()}"
        # abilities_formatted = [a if a == 255 else hex(a) for a in best_found.abilities()]
        # found_str += f" Abilities: {abilities_formatted}"
        # logger.manip(found_str)
        best_found.apply_best_odap()
        best_found.apply_sell_block()
    return best_found

def update_odap_weaps():
    for i in range(7):
        game_vars.plat_triple_ap_reset(i)
        best_handle = find_best_odap(char_id=i)
        if best_handle is None:
            continue
        elif not 0x8013 in best_handle.abilities():
            continue
        else:
            game_vars.plat_triple_ap_update(i)

def retest_odap_candidates(allow_two:bool=False):
    candidate_array = [None]*7
    update_odap_weaps()
    for i in range(7):
        better_weap = find_best_odap(char_id=i, best_conditions=[0x8013, 0x8011, 0x8001])
        current_weap = find_best_odap(char_id=i)
        if (
            current_weap is not None and 
            0x8013 in current_weap.abilities() and
            0x8011 in current_weap.abilities()
        ):
            candidate_array[i] = current_weap
            continue
        if better_weap is not None:
            if better_weap.slot_count() == 2 and not allow_two:
                pass
            else:
                candidate_array[i] = better_weap
    return candidate_array


def find_best_capture(char_id, best_conditions=[0x800D,0x8001]):
    # Defaults to One-MP, then Auto-Haste, then any capture weapon.
    best_found = None
    weap_array = weapon_array_character(char_id)
    while len(weap_array) > 0:
        current_handle = weap_array.pop(0)
        current_handle.remove_best_capture() # Forces no assumptions during analysis.
        if current_handle.has_ability(0x807A):
            if best_found is None:
                best_found = current_handle
            else:
                # Comparison logic based on priority list
                current_abilities = current_handle.abilities()
                best_abilities = best_found.abilities()
                for condition in best_conditions:
                    has_curr = condition in current_abilities
                    has_best = condition in best_abilities
                    if has_curr and not has_best:
                        best_found = current_handle
                        break
                    elif has_best and not has_curr:
                        break
    if best_found is not None:
        best_found.apply_best_capture()
        best_found.apply_sell_block()

def find_best_armor(char_id, best_conditions=[0x800A,0x8080,0x8072]):
    # Defaults to Auto-Phoenix, Auto-Haste, Ribbon if no other conditions passed in.
    best_found = None
    armor_array = armor_array_character(char_id)
    if char_id == 0:
        best_conditions = [0x8056] + best_conditions
    while len(armor_array) > 0:
        current_handle = armor_array.pop(0)
        current_handle.remove_best_armor() # Forces no assumptions during analysis.
        if 0x8056 in current_handle.abilities():
            # Never sell Auto-Haste!!!
            current_handle.apply_sell_block()
        if best_found is None:
            current_abilities = current_handle.abilities()
            for condition in best_conditions:
                if condition in current_abilities:
                    best_found = current_handle
                    break
            # best_found = current_handle
        else:
            # Comparison logic based on priority list
            current_abilities = current_handle.abilities()
            best_abilities = best_found.abilities()
            # No hard requirement. Forces us to have a best_conditions array.
            for condition in best_conditions:
                has_curr = condition in current_abilities
                has_best = condition in best_abilities
                if has_curr and not has_best:
                    best_found = current_handle
                    break
                elif has_best and not has_curr:
                    break
    if best_found is not None:
        best_found.apply_best_armor()
        best_found.apply_sell_block()

    return best_found

def block_best_nea(char_id):
    # Generally we should only keep one NEA, only for the character assigned.
    # The call should determine who is assigned and only call this function for that char.
    best_found = None
    armor_array = armor_array_character(char_id)
    best_conditions = [0x801D,0x800A]
    while len(armor_array) > 0:
        # Do not assume we are selling, may overwrite a previous decision.
        # current_handle.remove_best_armor()
        current_handle = armor_array.pop(0)
        if best_found is None and best_conditions[0] in current_handle.abilities():
            best_found = current_handle
        else:
            # Comparison logic based on priority list
            current_abilities = current_handle.abilities()
            try:
                best_abilities = best_found.abilities() or []
            except (AttributeError, TypeError):
                best_abilities = []
            # No hard requirement. Forces us to have a best_conditions array.
            for condition in best_conditions:
                has_curr = condition in current_abilities
                has_best = condition in best_abilities
                if has_curr and not has_best:
                    best_found = current_handle
                    break
                elif has_best and not has_curr:
                    break
    if best_found is not None:
        best_found.apply_best_armor()
        best_found.apply_sell_block()

def protect_special(special_type:str=None):
    equip_handles = all_equipment()
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if (
            special_type == "tstrike"
            and current_handle.has_ability(0x801D)
            and current_handle.get_equip_owner() in [0, 4]
        ):
            current_handle.apply_sell_block()
        if (
            special_type == "fresh" and 
            current_handle.abilities() == [
                0x8072,
                255,
                255,
                255,
            ]
        ):
            current_handle.apply_sell_block()
        if current_handle.has_ability(0x800A):
            # Never sell auto-phoenix armors.
            current_handle.apply_sell_block()


def release_blocks():
    # This function removes all active blocks.
    # Should be used immediately before re-evaluating the best of each type of equipment.
    equip_handles = all_equipment()
    while len(equip_handles) > 0:
        current_handle = equip_handles.pop(0)
        if current_handle.is_equipped():
            current_handle.apply_sell_block()
        elif not current_handle.check_default_block():
            current_handle.release_sell_block()