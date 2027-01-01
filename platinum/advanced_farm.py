import logging

import memory.main
from memory.main import get_encounter_id, name_from_number
from memory.unlocks import od_mode_unlocks, limit_mode_counters
import rng_track
import vars
import xbox

from players import Lulu, Rikku, Tidus, Wakka, Yuna, Auron, Kimahri
from json_ai_files.write_seed import write_big_text, current_big_text
from gamestate import game

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()
FFXC = xbox.controller_handle()
test_mode = False

def comrade_check():
    ret_array = [0] * 7
    for i in range(7):
        ret_array[i] = od_mode_unlocks(i)[2]
    return ret_array

def comrade_check_battle(e_formation, swap_char=0):
    if not game_vars.platinum():
        return False, 0
    enemy_hp = memory.main.get_enemy_current_hp(ignore_dead=False)
    if sum(1 for x in enemy_hp if x != 0) > 1:
        logger.info("Too many monsters still alive.")
        return False, 0
    for i in range(len(enemy_hp)):
        if enemy_hp[i] > 9999:
            logger.info("Last monster has to much HP remaining.")
            return False, 0

    current_formation = list(memory.main.get_battle_formation())[:3]
    unlocked_comrade = {i: od_mode_unlocks(i)[2] for i in range(7)}

    primary_members = {0, 1, 2, 6}
    if sum(1 for c in current_formation if c in primary_members) <= 1:
        for c in current_formation:
            if c in {2, 3, 4, 5, 6} and not unlocked_comrade.get(c, True):
                char_name = name_from_number(c)
                logger.info(
                    f"Too many primary members swapped out, "
                    f"but front-line {char_name} ({c}) still needs Comrade."
                )
                return True, c

        logger.info(
            "Too many primary formation members have already swapped out, "
            "and no front-line member needs Comrade."
        )
        return False, 0

    if swap_char not in current_formation:
        logger.info("Desired swap character is not in the party.")
        return False, 0
    
    full_formation = list(memory.main.get_battle_formation())
    formation_check = [c for c in current_formation if c != 255]
    if not formation_check:
        return False, 0

    incoming_target = (
        memory.main.rng_array_from_index(index=4, array_len=len(formation_check))[1] & 0x7FFFFFFF
    ) % len(formation_check)
    unlocked_comrade = {i: od_mode_unlocks(i)[2] for i in range(7)}

    reserve_candidates = []
    total_candidates = 0
    for i in [2, 5, 3, 6, 4]:
        if not unlocked_comrade.get(i, True):
            total_candidates += 1
        if (
            i in full_formation and
            i not in current_formation and
            not unlocked_comrade.get(i, True)
        ):
            reserve_candidates.append(i)
    if total_candidates == 0:
        logger.info("All candidates have learned Comrade.")
        return False, 0
    logger.debug(f"Candidates in reserve: {reserve_candidates}")
    if not reserve_candidates:
        logger.info("No swap candidates available.")
        return False, 0

    swap_slot = current_formation.index(swap_char)

    logger.info("Searching for candidate")
    for candidate in reserve_candidates:
        simulated_formation = [c for c in current_formation if c != 255]
        swap_idx = simulated_formation.index(swap_char)
        simulated_formation[swap_idx] = candidate
        simulated_formation.sort()
        logger.info(f"Candidate {candidate} > {simulated_formation}")

        target_char_id = simulated_formation[incoming_target]
        logger.info(f"Target pos {incoming_target} :> {target_char_id}")

        # all_need = all(not unlocked_comrade.get(c, True) for c in simulated_formation if c != 0)
        # not_swapped_in = (target_char_id != candidate)

        if target_char_id == candidate:
            logger.info("No need to swap, this candidate will be targetted.")
        elif target_char_id in primary_members or unlocked_comrade.get(target_char_id, False):
            logger.info(f"Swap candidate identified: {candidate}")
            tar_name = name_from_number(target_char_id)
            existing_text = current_big_text()

            if "Next Target:" in existing_text:
                existing_text = existing_text.split("\nNext Target:")[0]

            tar_text = f"{existing_text}\nNext Target: {tar_name}"
            write_big_text(tar_text)
            return True, candidate
        else:
            logger.info(f"No swap, a swapper will be targetted anyway.")

    logger.info("No GOOD candidates identified.")
    return False, 0

def comrade_wait_battle(swap_char=0):
    # This should return True if we want Tidus to wait
    # in order to trigger learning comrade.
    if not game_vars.platinum():
        logger.info("It is not plat route.")
        return False
    enemy_hp = memory.main.get_enemy_current_hp(ignore_dead=False)
    if sum(1 for x in enemy_hp if x != 0) > 1:
        logger.info("Too many monsters still alive.")
        return False
    for i in range(len(enemy_hp)):
        if enemy_hp[i] > 9999:
            logger.info("Last monster has to much HP remaining.")
            return False

    # Now we must be smart. :D
    full_formation = list(memory.main.get_battle_formation())
    current_formation = full_formation[:3]
    unlocked_comrade = {i: od_mode_unlocks(i)[2] for i in range(7)}

    primary_members = {0, 1, 2, 6}
    too_many_swapped = sum(1 for c in current_formation if c in primary_members) <= 1
    if too_many_swapped:
        for c in current_formation:
            if c in {2, 3, 4, 5, 6} and not unlocked_comrade.get(c, True):
                char_name = name_from_number(c)
                logger.info(
                    f"Too many primary members swapped out, "
                    f"but front-line {char_name} ({c}) still needs Comrade."
                )
                return True
        logger.info(
            "Too many primary formation members have already swapped out, "
            "and no front-line member needs Comrade."
        )
        return False

    if swap_char not in current_formation:
        logger.info("Desired swap character is not in the party.")
        return False

    formation_check = [c for c in current_formation if c != 255]
    if not formation_check:
        return False

    incoming_target = rng_track.enemy_target_predictions(chars=len(formation_check))[1]
    sorted_formation = sorted(formation_check)

    potential_learn = False
    for i, char_id in enumerate(sorted_formation):
        if incoming_target == i:
            logger.info(f"Expected target ({i}): {char_id}")
        elif char_id in {2, 3, 4, 5, 6} and not unlocked_comrade.get(char_id, True):
            logger.info(f"{char_id} has not yet learned Comrade.")
            potential_learn = True
        else:
            logger.info(f"{char_id} has finished learning Comrade.")

    # Only check reserve characters if a swap is still allowed.
    if not potential_learn:
        reserve_chars = [
            c for c in dict.fromkeys(full_formation[3:])
            if c in {2, 3, 4, 5, 6} and c not in current_formation
        ]
        for char_id in reserve_chars:
            if not unlocked_comrade.get(char_id, True):
                logger.info(f"Reserve {char_id} has not yet learned Comrade.")
                potential_learn = True
                break

    logger.info(f"Comrade_wait_battle returns: {potential_learn}")
    return potential_learn


def aoe_battle_next(next_area=None):
    if next_area is None:
        return False
    
    check_formation = rng_track.singles_battles(area=next_area)

    if 'grendel' in check_formation:
        return True
    if 'valaha' in check_formation:
        return True
    if 'adamantoise' in check_formation:
        return True
    if 'great_malboro' in check_formation:
        return True
    return False

def farm_set_formation(phase:int=None, next_area:str=None):
    if game_vars.nemesis():
        # Do not want special formations during Nemesis route.
        memory.main.update_formation(Tidus, Auron, Rikku)
        return False

    ambush = memory.main.next_battle_is_ambush()
    if phase is None:
        if game.state == "Nem_Farm" and game.step < 6:
            memory.main.update_formation(Tidus, Auron, Rikku)
            return False
        phase_check = 99
    else:
        phase_check = phase
        
    if phase_check < 4:
        memory.main.update_formation(Tidus, Yuna, Auron)
        return False
    if aoe_battle_next(next_area=next_area) and ambush:
        memory.main.update_formation(Tidus, Rikku, Auron)
        return False
    if phase_check < 12:
        memory.main.update_formation(Tidus, Rikku, Auron)
        return False

    # The rest of this logic only occurs for Plat route.


    # if aoe_battle_next(next_area=next_area) and ambush:
    #     for i in [4,5,3,2]:
    #         if not bool(comrade_check()[i]):
    #             # Comrade mode is NOT unlocked. This person needs comrade mode.
    #             memory.main.update_formation(Tidus, Rikku, i)
    #             return True
    #         memory.main.update_formation(Tidus, Rikku, i)
    #         return True
    
    # If not part of a special AoE battle, return the default formation.
    if memory.main.wakka_total_battles() < 451:
        memory.main.update_formation(Tidus, Wakka, Rikku)
    else:
        memory.main.update_formation(Tidus, Auron, Rikku)
    return True

def report_comrade_state():
    battles = memory.main.wakka_total_battles()
    steals = memory.main.rikku_total_steals()
    big_text_str = f"Wakka Battle #{battles} | Rikku steals {steals}\n"
    big_text_str += f"Encounter: {get_encounter_id()}\n"
    big_text_str += "Comrade Array checks:\n"
    for i in range(0, 7):
        big_text_str += name_from_number(i) + ": "
        big_text_str += str(limit_mode_counters(i)["comrade"]) + "\n"
    write_big_text(big_text_str)

def decide_comrade_logic():
    # First, report!
    report_comrade_state()

    encounter = get_encounter_id()
    if encounter > 370:
        hp_pool = memory.main.get_battle_hp()
        formation = memory.main.get_active_battle_formation()
        for i in range(3):
            if formation[i] in [2,6]:
                if hp_pool[i] < 3000:
                    return False
    
    # Then decisions based on bad encounters.
    if get_encounter_id() in [351,352,353,354]:
        # No swimming battles!!!
        return False
    if get_encounter_id() in [242,250,297,298,319,323,325,327,328,356,358,359]:
        # Dangerous/undesirable regular encounters (like Malboros or ghosts)
        return False
    if get_encounter_id() in [374,383,384,385,386,387]:
        # Dangerous/undesirable encounters inside Sin.
        return False
    if get_encounter_id() in [426,430,438]:
        # Dangerous/undesirable encounters inside 'Omega Lower'.
        return False
    if get_encounter_id() in [440,441,442,443,445,446,460]:
        # Dangerous/undesirable encounters inside 'Omega Upper'.
        return False
    if game_vars.platinum():
        if game.state == "Nem_Farm" and game.step < 12:
            logger.info(f"Too early to farm Comrade. {game.state}:{game.step}")
            return False
        else:
            comrade = any(not od_mode_unlocks(i)[2] for i in [2,4,3,6,5])
            logger.info(f"Farming Comrade: {comrade}")
            return comrade
    else:
        return False
