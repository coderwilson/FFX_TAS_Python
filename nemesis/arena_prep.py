import logging

from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

import battle.boss
import battle.main
import battle.utils
import load_game
import memory.main
from memory.main import get_encounter_id, rng_array_from_index
import memory.equipment
from memory.unlocks import od_mode_unlocks, limit_mode_counters
import menu
from memory.yojimbo_rng import zanmato_gil_needed, first_turn_action_occurs
import nemesis.arena_select
from nemesis.arena_select import (
    arena_npc,
    arena_return,
    rin_equip_dump,
    navigate_to_airship_destination,
    return_to_airship
)
import nemesis.menu
import pathing
import rng_track
import save_sphere
import screen
import vars
import xbox
import pyautogui
from area.platinum import (
    next_blitzball, 
    grid_check, 
    grid_check_early, 
    tonberry_levels_battle,
    cactuar_levels_battle,
)
from json_ai_files.write_seed import write_custom_message
from area.dream_zan import new_game
from paths.nem import (
    BesaidFarm,
    BikanelFarm,
    CalmFarm,
    DjoseFarm,
    GagazetFarm,
    KilikaFarm,
    MacFarm,
    MiihenFarm,
    OmegaFarm,
    SinFarm,
    ThunderPlainsFarm,
    YojimboFarm,
)
from players import Auron, CurrentPlayer, Lulu, Rikku, Tidus, Wakka, Yuna, Kimahri, Yojimbo
from gamestate import game
from json_ai_files.write_seed import write_big_text
from sphere_grid.completion_functions import get_grid, stock_return_sphere
import time
from reset import game_over_recover
from platinum.advanced_farm import (
    comrade_check_battle,
    comrade_wait_battle,
    farm_set_formation,
    decide_comrade_logic
)

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()
FFXC = xbox.controller_handle()
test_mode = False


def unlock_omega(x:int = 72,y:int = -36):
    write_big_text("Unlocking the Omega Dungeon")
    # Move away from save sphere. Prevents soft-lock (infinite saves)
    
    y = abs(y) * -1
    while memory.main.get_coords()[0] < -257:
        pathing.set_movement([-258, 345])
    map = memory.main.get_map()
    pathing.approach_actor_by_id(actor_id=8449)
    memory.main.set_game_speed(0)
    while map == memory.main.get_map():
        xbox.tap_confirm()
    while memory.main.get_map() not in [382, 999]:
        if memory.main.diag_progress_flag() == 4:
            xbox.menu_a()
        else:
            xbox.menu_b()
    while memory.main.diag_progress_flag() != 3:
        xbox.tap_up()
    while memory.main.diag_progress_flag() != 0:
        xbox.tap_b()

    while memory.main.diag_progress_flag() == 0:
        step = "unknown"
        if memory.main.get_coords()[0] < x-10:
            FFXC.set_value("d_pad", 8)
            step = "big right"
        elif memory.main.get_coords()[0] < x-2:
            nemesis.menu.grid_right()
            step = "small right"
        elif memory.main.get_coords()[0] > x+10:
            FFXC.set_value("d_pad", 4)
            step = "big left"
        elif memory.main.get_coords()[0] > x+2:
            nemesis.menu.grid_left()
            step = "small left"
        elif memory.main.get_coords()[1] > y+10:
            FFXC.set_value("d_pad", 2)
            step = "big down"
        elif memory.main.get_coords()[1] > y+2:
            nemesis.menu.grid_down()
            step = "small down"
            memory.main.wait_frames(30)
        elif memory.main.get_coords()[1] < y-10:
            FFXC.set_value("d_pad", 1)
            step = "big up"
        elif memory.main.get_coords()[1] < y-2:
            nemesis.menu.grid_up()
            step = "small up"
            memory.main.wait_frames(30)
        else:
            xbox.menu_b()
            step = "trigger"
        x_val = round(memory.main.get_coords()[0])
        y_val = round(memory.main.get_coords()[1])
        logger.debug(f"[{x_val},{y_val}] | {step}")
    FFXC.set_neutral()
    memory.main.wait_frames(30)
    memory.main.preferred_game_speed()
    xbox.menu_b()
    while memory.main.get_map() not in [194, 374]:
        xbox.menu_a()
    write_custom_message(f"Cho?\nCHO?!?!\nCHOCOBOOO!!!\nAnd mirror\n{game.state} {game.step}")

def check_for_enemy_turn(last_next_turn, last_hp):
    start_time = time.time()
    last_print_time = start_time
    new_hp = memory.main.get_battle_hp()

    logger.debug(f"Last HP: {last_hp}")
    logger.debug(f"-New HP: {new_hp}")
    for i in range(len(last_hp)):
        if last_hp[i] != new_hp[i]:
            return True
    
    while not (
        memory.main.turn_ready() or
        memory.main.battle_wrap_up_active()
        or memory.main.game_over()
    ):
        current_time = time.time()
        # Report once per second
        if current_time - last_print_time >= 1.0:
            # print(
            #     f"[Waiting] turn_ready: {memory.main.turn_ready()}, "
            #     f"battle_wrap_up_active: {memory.main.battle_wrap_up_active()}, "
            #     f"game_over: {memory.main.game_over()}"
            # )
            logger.debug(
                f"Enemy turn check: "
                f"Turn Ready? {memory.main.turn_ready()}, "
                f"Wrap up? {memory.main.battle_wrap_up_active()}, "
                f"Game over? {memory.main.game_over()}"
            )
            last_print_time = current_time
            
        pass
    print(
        f"{memory.main.turn_ready()}, "
        f"{memory.main.battle_wrap_up_active()}, "
        f"{memory.main.game_over()}"
    )
    if memory.main.game_over():
        game_over_recover()
        return False
    new_next_turn = memory.main.get_next_turn()
    if last_next_turn >= 20 and new_next_turn < 20:
        return True
    return False

ENCOUNTER_ATTACK_TARGETS = {
    154: {"target": 22, "direction_hint": "l"},
    156: {"target": 22, "direction_hint": "l"},
    164: {"target": 22, "direction_hint": "l"},
    172: {"target": 21, "direction_hint": "l"},
    177: {"target": 22, "direction_hint": "l"},
    281: {"target": 22, "direction_hint": "r"},
    283: {"target": 21, "direction_hint": "u"},
    284: {"target": 23, "direction_hint": "d"},
    288: {"target": lambda: 21 if memory.main.get_enemy_current_hp()[1] != 0 else 22, "direction_hint": "u"},
    298: {"target": lambda: 21 if memory.main.get_enemy_current_hp()[1] != 0 else 22, "direction_hint": "u"},
    303: {"target": lambda: 21 if memory.main.get_enemy_current_hp()[1] != 0 else 22, "direction_hint": "u"},
    317: {"target": lambda: 21 if memory.main.get_enemy_current_hp()[1] != 0 else 22, "direction_hint": "l"},
    335: {"target": 21, "direction_hint": "l"},
    358: {"target": 21, "direction_hint": "l"},
    359: {"target": 21, "direction_hint": "l"},
}

def smart_attack():
    rule = ENCOUNTER_ATTACK_TARGETS.get(get_encounter_id())
    if not rule:
        CurrentPlayer().attack()
        return

    target = rule["target"]() if callable(rule["target"]) else rule["target"]
    CurrentPlayer().attack(target_id=target, direction_hint=rule["direction_hint"])

def battle_farm_defer(
        fayth_cave=True,
        e_formation=[]) -> bool:

    logger.debug(f"Defer Battle Start: {get_encounter_id()}")
    FFXC.set_neutral()

    anima_unlocked = False
    if game_vars.platinum():
        if game.state == "Nem_Arena":
            anima_unlocked = True
        elif game.state == "Platinum" and game.step >= 4:
            anima_unlocked = True

    # Defer battle means we can manipulate some RNG.
    yojimbo_advance = not zan_ready()
    if yojimbo_advance and game.state == "Nem_Farm" and game.step < 8:
        # Not unlocked yet.
        yojimbo_advance = False
    if yojimbo_advance and game.state == "Platinum" and game.step < 2:
        # Not unlocked yet.
        yojimbo_advance = False

    screen.await_turn()
    comrade = decide_comrade_logic()
    yuna_attack = True
    if comrade:
        yuna_attack = False
    elif game.state == "Nem_Farm" and 3 < game.step < 8:
        yuna_attack = False
    
    if fayth_cave and memory.main.battle_type() == 2:
        battle.main.flee_all(wrap_up_battle=False)
    elif get_encounter_id() in [321, 329]:
        battle.main.flee_all(wrap_up_battle=False)
    else:
        swap = False
        while memory.main.battle_active():
            if memory.main.game_over():
                game_over_recover()
                return False
            if memory.main.turn_ready():
                last_next_turn = memory.main.get_next_turn()
                last_hp = memory.main.get_battle_hp()
                swap = False
                comrade_swap_ready, comrade_swap_target = comrade_check_battle(
                    e_formation,
                    swap_char=CurrentPlayer().raw_id())
                logger.info(f"==> {comrade} > {comrade_swap_ready} > {comrade_swap_target}")
                if fayth_cave and screen.faint_check() in [1, 2]:
                    if not comrade and not Tidus.active():
                        battle.main.buddy_swap(Tidus)
                    else:
                        battle.main.revive()
                elif lancet_check() and not Kimahri.active():
                    battle.main.buddy_swap(Kimahri)
                    swap = True
                elif lancet_check() and Kimahri.is_turn():
                    lancet_learn()
                elif Tidus.is_turn():
                    if comrade and comrade_swap_ready:
                        logger.warning(f"Swapping for character {comrade_swap_target}")
                        if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                            logger.manip(f"Could not swap for character {comrade_swap_target}.")
                            Tidus.attack()
                            comrade = False
                        else:
                            swap = True
                    elif comrade and comrade_wait_battle():
                        CurrentPlayer().defend()
                    else:
                        smart_attack()
                elif Yojimbo.is_turn():
                    Yojimbo.pay(1)
                elif yuna_attack and not Yuna.active():
                    battle.main.buddy_swap(Yuna)
                elif Yuna.is_turn():
                    if yojimbo_advance and not comrade:
                        yojimbo_advance = False
                        Yuna.overdrive(aeon_num=5+anima_unlocked)
                    elif yuna_attack:
                        smart_attack()
                    elif comrade:
                        Yuna.defend()
                    else:
                        CurrentPlayer().defend()
                elif not comrade and not Tidus.active():
                    battle.main.buddy_swap(Tidus)
                elif (
                    game.state == "Nem_Farm" and
                    game.step <= 4 and
                    memory.main.get_lulu_slvl() < 9 and 
                    rng_track.next_action_escape(character=5)
                ):
                    # This makes sure Lulu gets enough levels before Bribe.
                    if not Lulu.active():
                        battle.main.buddy_swap(Lulu)
                        swap = True
                    else:
                        battle.main.escape_one()
                        comrade = False
                elif Rikku.is_turn():
                    if memory.main.battle_type() == 2:
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif not battle.main.check_tidus_ok():
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif get_encounter_id() in [203,208,212,215,226]:
                        battle.main.steal_new(6)
                    elif get_encounter_id() == 219:
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif memory.main.get_map() in [137, 138]:
                        # Bikanel is dangerous
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif memory.main.next_chance_rng_10() % 3 == 1:
                        # More chances for item drops, maybe?
                        battle.main.steal_new(6)
                    elif comrade and od_mode_unlocks(6)[2] == 1:
                        if comrade_swap_ready:
                            logger.warning(f"Swapping for character {comrade_swap_target}")
                            if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                                logger.warning(f"Could not swap for character {comrade_swap_target}.")
                                CurrentPlayer().defend()
                            else:
                                swap = True
                        else:
                            Rikku.defend()
                    elif yuna_attack and not Yuna.active():
                        battle.main.buddy_swap(Yuna)
                        swap = True
                    else:
                        Rikku.defend()
                elif comrade and Wakka.is_turn() and comrade_swap_ready:
                    logger.warning(f"Swapping for character {comrade_swap_target}")
                    if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                        logger.warning(f"Could not swap for character {comrade_swap_target}.")
                        CurrentPlayer().defend()
                    else:
                        swap = True
                elif comrade:
                    CurrentPlayer().defend()
                elif Auron.is_turn() or Wakka.is_turn():
                    if screen.faint_check() == 2:
                        battle.main.escape_one()
                    elif screen.faint_check() == 1:
                        battle.main.revive()
                    elif not Tidus.is_status_ok():
                        battle.main.escape_one()
                    else:
                        CurrentPlayer().defend()
                else:
                    battle.main.escape_one()
                    comrade = False
                    
                if not swap and check_for_enemy_turn(last_next_turn, last_hp):
                    logger.manip("Setting Comrade to False (C)")
                    comrade = False
                    # yuna_attack = True
    logger.info("End Battle: battle_farm_defer")
    memory.main.wait_frames(6)
    decide_comrade_logic()
    if memory.main.game_over():
        game_over_recover()
        return False
    battle.main.wrap_up()
    battles = memory.main.wakka_total_battles()
    steals = memory.main.rikku_total_steals()
    return True

@battle.utils.speedup_decorator
def battle_farm_all(ap_cp_limit: int = 255,
                    fayth_cave:bool=True,
                    lulu_xp:bool=False,
                    e_formation=[]) -> bool:
    # grid_instance = get_grid() # Get the grid instance
    # lulu_levels = not grid_instance.get_node(527).unlocked_by_characters['Lulu']
    battles = memory.main.wakka_total_battles()
    steals = memory.main.rikku_total_steals()
    # write_big_text(f"Basic battle ({get_encounter_id()})\n{battles} | {steals}")
    logger.debug(f"Basic Battle Start: {get_encounter_id()}")
    FFXC.set_neutral()
    fayth_cave_check = fayth_cave
    if not fayth_cave_check:
        if memory.main.get_map() == 56 and Tidus.max_hp() < 1700:
            fayth_cave_check = True

    screen.await_turn()
    comrade = decide_comrade_logic()
    yuna_attack = True
    if comrade:
        yuna_attack = False
    elif game.state == "Nem_Farm" and 3 < game.step < 8:
        yuna_attack = False
    
    if fayth_cave_check and memory.main.battle_type() == 2:
        battle.main.flee_all(wrap_up_battle=False)
    elif get_encounter_id() in [321, 329]:
        battle.main.flee_all(wrap_up_battle=False)
    else:
        swap = False
        while memory.main.battle_active():
            if memory.main.game_over():
                game_over_recover()
                return False
            if memory.main.turn_ready():
                last_next_turn = memory.main.get_next_turn()
                last_hp = memory.main.get_battle_hp()
                swap = False
                comrade_swap_ready, comrade_swap_target = comrade_check_battle(
                    e_formation,
                    swap_char=CurrentPlayer().raw_id())
                logger.info(f"==> {comrade} > {comrade_swap_ready} > {comrade_swap_target}")
                if fayth_cave_check and screen.faint_check() == 2:
                    battle.main.escape_one()
                    comrade = False
                    # if not comrade and not Tidus.active():
                    #     battle.main.buddy_swap(Tidus)
                    # else:
                    #     battle.main.revive()
                elif fayth_cave_check and screen.faint_check() == 1 and not Tidus.is_turn():
                    battle.main.revive()
                elif lancet_check() and not Kimahri.active():
                    battle.main.buddy_swap(Kimahri)
                    swap = True
                elif lancet_check() and Kimahri.is_turn():
                    lancet_learn()
                elif Tidus.is_turn():
                    if comrade and comrade_swap_ready:
                        logger.warning(f"Swapping for character {comrade_swap_target}")
                        if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                            logger.warning(f"Could not swap for character {comrade_swap_target}.")
                            Tidus.attack()
                            # comrade=False
                        else:
                            swap = True
                    elif comrade and comrade_wait_battle():
                        CurrentPlayer().defend()
                    else:
                        smart_attack()
                elif lulu_xp and not Lulu.active():
                    battle.main.buddy_swap(Lulu)
                elif lulu_xp and Lulu.is_turn():
                    Lulu.cast_black_magic_spell_by_name(spell_name="Fire")
                    lulu_xp = False
                elif yuna_attack and not Yuna.active():
                    battle.main.buddy_swap(Yuna)
                elif Yuna.is_turn():
                    if yuna_attack:
                        smart_attack()
                    elif comrade:
                        Yuna.defend()
                    else:
                        CurrentPlayer().defend()
                elif not comrade and not Tidus.active():
                    battle.main.buddy_swap(Tidus)
                elif Rikku.is_turn():
                    if memory.main.battle_type() == 2:
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif not battle.main.check_tidus_ok():
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif get_encounter_id() in [203,208,212,215,226]:
                        battle.main.steal_new(6)
                    elif get_encounter_id() == 219:
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif memory.main.get_map() in [137, 138]:
                        # Bikanel is dangerous
                        if rng_track.next_action_escape(character=4):
                            if memory.main.wakka_total_battles() < 450:
                                battle.main.buddy_swap(Wakka)
                        battle.main.escape_one()
                        comrade = False
                    elif memory.main.next_chance_rng_10() % 3 == 1:
                        # More chances for item drops, maybe?
                        battle.main.steal_new(6)
                        steals = memory.main.rikku_total_steals()
                        # write_big_text(f"Basic battle ({get_encounter_id()})\n{battles} | {steals}")
                    # elif steals < 201 and game_vars.platinum():
                    #     battle.main.steal_new(actor=6)
                    #     steals = memory.main.rikku_total_steals()
                    #     write_big_text(f"Basic battle\n{battles} | {steals}")
                    elif comrade and od_mode_unlocks(6)[2] == 1:
                        if comrade_swap_ready:
                            logger.warning(f"Swapping for character {comrade_swap_target}")
                            if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                                logger.warning(f"Could not swap for character {comrade_swap_target}.")
                                CurrentPlayer().defend()
                            else:
                                swap = True
                        elif yuna_attack and not Yuna.active():
                            battle.main.buddy_swap(Yuna)
                            swap = True
                        else:
                            Rikku.defend()
                    else:
                        Rikku.defend()
                elif comrade and Wakka.is_turn() and comrade_swap_ready:
                    logger.warning(f"Swapping for character {comrade_swap_target}")
                    if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                        logger.warning(f"Could not swap for character {comrade_swap_target}.")
                        CurrentPlayer().defend()
                    else:
                        swap = True
                elif comrade:
                    CurrentPlayer().defend()
                elif not comrade and not Tidus.active():
                    battle.main.buddy_swap(Tidus)
                elif Auron.is_turn() or Wakka.is_turn():
                    if screen.faint_check() == 2:
                        battle.main.escape_one()
                    elif screen.faint_check() == 1:
                        battle.main.revive()
                    elif not Tidus.is_status_ok():
                        battle.main.escape_one()
                    else:
                        CurrentPlayer().defend()
                else:
                    battle.main.escape_one()
                    comrade = False

                if not swap and check_for_enemy_turn(last_next_turn, last_hp):
                    logger.manip("Setting Comrade to False (A)")
                    comrade = False
                    # yuna_attack = True
                
    logger.info("End Battle: battle_farm_all")
    memory.main.wait_frames(6)
    decide_comrade_logic()
    if memory.main.game_over():
        game_over_recover()
        return False
    battle.main.wrap_up()
    battles = memory.main.wakka_total_battles()
    steals = memory.main.rikku_total_steals()
    # write_big_text(f"Basic battle\n{battles} | {steals}")
    return True

def zan_ready():
    needed_amount = zanmato_gil_needed()  # Set value
    if needed_amount > memory.main.get_gil_value() or first_turn_action_occurs():
        return False
    if Yuna.overdrive_percent() < 100:
        return False
    return True


def advanced_complete_check():
    encounter_id = get_encounter_id()
    arena_array = memory.main.arena_array()
    # Common monsters
    if False:
        pass

    # Inside Sin
    elif encounter_id == 374:  # Ahriman
        logger.debug(f"For this battle, count:{arena_array[37]}")
        if arena_array[37] == 10:
            return True
    elif encounter_id in [375, 380]:  # Exoray (with a bonus Ahriman)
        logger.debug(f"For this battle, count:{arena_array[93]}")
        if arena_array[93] == 10 and arena_array[37] == 10:
            return True
    elif encounter_id in [376, 381]:  # Adamantoise
        logger.debug(f"For this battle, count:{arena_array[81]}")
        if arena_array[81] == 10:
            return True
    elif encounter_id in [377, 382]:  # Both kinds of Gemini
        logger.debug(f"For this battle, count:{arena_array[77]}")
        logger.debug(f"For this battle, count:{arena_array[78]}")
        if arena_array[77] == 10 and arena_array[78] == 10:
            return True
    elif encounter_id in [378, 384]:  # Behemoth King
        logger.debug(f"For this battle, count:{arena_array[70]}")
        if arena_array[70] == 10:
            return True
    elif encounter_id == 383:  # Demonolith
        logger.debug(f"For this battle, count:{arena_array[75]}")
        if arena_array[75] == 10:
            return True
    elif encounter_id == 385:  # Great Malboro
        logger.debug(f"For this battle, count:{arena_array[56]}")
        if arena_array[56] == 10:
            return True
    elif encounter_id == 386:  # Barbatos
        logger.debug(f"For this battle, count:{arena_array[90]}")
        if arena_array[90] == 10:
            return True
    elif encounter_id == 387:  # Wraith
        logger.debug(f"For this battle, count:{arena_array[97]}")
        if arena_array[97] == 10:
            return True

    # Omega dungeon
    elif encounter_id == 421:  # Master Coeurl and Floating Death
        logger.debug(f"For this battle, count:{arena_array[74]}")
        logger.debug(f"For this battle, count:{arena_array[102]}")
        if arena_array[74] == 10 and arena_array[102] == 10:
            return True
    elif encounter_id == 422:  # Halma and Spirit
        logger.debug(f"For this battle, count:{arena_array[96]}")
        logger.debug(f"For this battle, count:{arena_array[101]}")
        if arena_array[96] == 10 and arena_array[101] == 10:
            return True
    elif encounter_id == 423:  # Zaurus and Floating Death
        logger.debug(f"For this battle, count:{arena_array[100]}")
        logger.debug(f"For this battle, count:{arena_array[102]}")
        if arena_array[100] == 10 and arena_array[102] == 10:
            return True
    elif encounter_id == 424:  # Black Element and Spirit
        logger.debug(f"For this battle, count:{arena_array[67]}")
        logger.debug(f"For this battle, count:{arena_array[96]}")
        if arena_array[67] == 10 and arena_array[96] == 10:
            return True
    elif encounter_id == 425:  # Varuna
        logger.debug(f"For this battle, count:{arena_array[82]}")
        if arena_array[82] == 10:
            return True
    elif encounter_id == 426:  # Master Tonberry
        logger.debug(f"For this battle, count:{arena_array[99]}")
        if arena_array[99] == 10:
            return True
    elif encounter_id == 428:  # Machea (blade thing)
        logger.debug(f"For this battle, count:{arena_array[103]}")
        if arena_array[103] == 10:
            return True
    elif encounter_id == 430:  # Demonolith x2
        logger.debug(f"For this battle, count:{arena_array[75]}")
        if arena_array[75] == 10:
            return True
    elif encounter_id in [432, 433, 434, 435, 436]:  # Just Zaurus
        logger.debug(f"For this battle, count:{arena_array[100]}")
        if arena_array[100] == 10:
            return True
    elif encounter_id == 437:  # Puroboros
        logger.debug(f"For this battle, count:{arena_array[95]}")
        if arena_array[95] == 10:
            return True
    elif encounter_id == 438:  # Wraith
        logger.debug(f"For this battle, count:{arena_array[97]}")
        if arena_array[97] == 10:
            return True

    # Other
    if encounter_id in [429, 445]:
        # Rock monsters, just leave.
        return True
    if encounter_id == 383:
        # Demonolith inside Sin, not worth.
        return True
    if encounter_id == 427:
        # Adamantoise in Omega, dealt with inside Sin
        return True

    return False


@battle.utils.speedup_decorator
def advanced_battle_logic(e_formation=[]) -> bool:
    # write_big_text("advanced_battle_logic function")
    battles = memory.main.wakka_total_battles()
    steals = memory.main.rikku_total_steals()
    # write_big_text(f"Advanced battle ({get_encounter_id()})\n{battles} | {steals}")
    logger.debug(f"Advanced Battle Start: {get_encounter_id()}")
    logger.debug(f"Ambush flag (2 is bad):{memory.main.battle_type()}")
    while not memory.main.turn_ready():
        pass
    auto_life_used = False
    FFXC.set_neutral()
    rikku_turn = False
    comrade = decide_comrade_logic()


    if memory.main.battle_type() == 2:
        logger.debug("Ambushed! Escaping!")
        while not memory.main.battle_wrap_up_active():
            if memory.main.turn_ready():
                CurrentPlayer().flee()
            elif memory.main.game_over():
                game_over_recover()
                return False
        return True
    elif get_encounter_id() in [432,433,434,435,436]:  # zaurus battle, just attacks.
        while memory.main.battle_active():
            if memory.main.turn_ready():
                if Tidus.is_turn():
                    CurrentPlayer().attack()
                else:
                    CurrentPlayer().defend()
        if memory.main.game_over():
            game_over_recover()
            return False
        else:
            battle.main.wrap_up()

    elif advanced_complete_check():
        logger.debug("Complete collecting this monster.")
        while memory.main.battle_active():
            if memory.main.turn_ready():
                if Tidus.is_turn() or Rikku.is_turn():
                    CurrentPlayer().flee()
                else:
                    CurrentPlayer().defend()
    else:
        logger.debug(f"Regular battle:{get_encounter_id()}")
        sleep_powder = False
        provoke_used = False
        while memory.main.battle_active():
            encounter_id = get_encounter_id()
            if memory.main.turn_ready():
                last_next_turn = memory.main.get_next_turn()
                last_hp = memory.main.get_battle_hp()
                swap = False
                comrade_swap_ready, comrade_swap_target = comrade_check_battle(
                    e_formation,
                    swap_char=CurrentPlayer().raw_id())
                logger.info(f"==> {comrade} > {comrade_swap_ready} > {comrade_swap_target}")
                logger.info(f"** ENC: {encounter_id} | {memory.main.get_enemy_current_hp()}")
                if encounter_id in [442]:
                    # Damned malboros in Omega
                    battle.main.buddy_swap(Yuna)
                    battle.main.aeon_summon(4)
                    CurrentPlayer().attack()
                    swap = True
                elif lancet_check() and not Kimahri.active():
                    battle.main.buddy_swap(Kimahri)
                    swap = True
                elif lancet_check() and Kimahri.is_turn():
                    lancet_learn()
                elif Tidus.is_turn():
                    if comrade and comrade_swap_ready:
                        logger.warning(f"Swapping for character {comrade_swap_target}")
                        if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                            logger.warning(f"Could not swap for character {comrade_swap_target}.")
                            Tidus.attack()
                            comrade=False
                        else:
                            swap = True
                    elif (
                        encounter_id in [386]
                        and not auto_life_used
                    ):
                        if Tidus.mp() >= 97:
                            battle.main.auto_life(target=0)
                            auto_life_used = True
                        else:
                            battle.main.flee_all(wrap_up_battle=False)
                    elif (
                        encounter_id in [383,426,430,440,443]
                        and memory.main.get_enemy_current_hp()[0] > 9999
                    ):
                        # Shadow Gem
                        if memory.main.get_use_items_slot(41) < 100:
                            battle.main.use_item_new(item=41)
                        else:
                            CurrentPlayer().defend()
                    elif encounter_id == 431:
                        CurrentPlayer().flee()
                    else:
                        Tidus.quick_hit()
                elif not comrade and not Tidus.active():
                    battle.main.buddy_swap(Tidus)
                elif Rikku.is_turn():
                    if encounter_id in [377,382,444]:
                        logger.debug(
                            "Shining Gems for Gemini, "
                            + "better to save other items for other enemies."
                        )
                        # Double Gemini, two different locations
                        # Shining Gem
                        if memory.main.get_use_items_slot(42) < 100:
                            battle.main.use_item_new(item=41)
                        else:
                            CurrentPlayer().defend()
                    elif encounter_id == 386:
                        # Armor bomber guys
                        # Shadow Gem
                        if memory.main.get_use_items_slot(41) < 100:
                            battle.main.use_item_new(item=41)
                        else:
                            CurrentPlayer().defend()
                        logger.info(f"** ENC: {encounter_id} | {memory.main.get_enemy_current_hp()}")
                    elif encounter_id in [379,430,440]:
                        # Demonolith
                        # Shadow Gem
                        if memory.main.get_use_items_slot(41) < 100:
                            battle.main.use_item_new(item=41)
                        else:
                            CurrentPlayer().defend()
                    elif encounter_id in [422,424] and not provoke_used and not rikku_turn:
                        # Provoke on Spirit
                        Rikku.provoke(target=21)
                        provoke_used = True
                        rikku_turn = True
                    elif (
                        encounter_id == 425
                        and memory.main.get_enemy_current_hp()[0] > 9999
                        and not provoke_used
                        and not rikku_turn
                    ):
                        # Varuna, use dispel on Kimahri
                        battle.main.buddy_swap(Kimahri)
                        Kimahri.cast_white_magic_spell_by_name("Dispel")
                        provoke_used = True
                        rikku_turn = True

                    elif encounter_id in [426,443]:
                        # Master Tonberry
                        if not sleep_powder:
                            # Sleep Powder
                            battle.main.use_item_new(item=37)
                            sleep_powder = True
                        else:
                            # Shadow Gem
                            if memory.main.get_use_items_slot(41) < 100:
                                battle.main.use_item_new(item=41)
                            else:
                                CurrentPlayer().defend()
                    elif encounter_id in [431,442]:
                        CurrentPlayer().flee()
                    elif (
                        encounter_id == 437
                        and memory.main.get_enemy_current_hp()[0] > 9999
                    ):
                        # Sleep Powder
                        if not sleep_powder:
                            battle.main.use_item_new(item=37)
                            sleep_powder = True
                        else:
                            # Shadow Gem
                            if memory.main.get_use_items_slot(41) < 100:
                                battle.main.use_item_new(item=41)
                            else:
                                CurrentPlayer().defend()
                    elif Tidus.hp() < 1200:
                        if memory.main.get_item_slot(20) != 255:
                            battle.main.use_item(20)
                        else:
                            battle.main.escape_one()
                    elif memory.main.next_chance_rng_10() % 3 == 1:
                        # More chances for item drops, maybe?
                        battle.main.steal_new(6)
                    # elif rikku_turn and game_vars.platinum():
                    #     battle.main.buddy_swap(Lulu)
                    #     CurrentPlayer().defend()
                    elif comrade and od_mode_unlocks(6)[2] == 1 and comrade_swap_ready:
                        logger.warning(f"Swapping for character {comrade_swap_target}")
                        if not battle.main.buddy_swap_char(comrade_swap_target, escape_if_fail=False):
                            logger.warning(f"Could not swap for character {comrade_swap_target}.")
                            CurrentPlayer().attack()
                        else:
                            swap = True
                    else:
                        CurrentPlayer().defend()
                        rikku_turn = True
                elif Wakka.is_turn() or Auron.is_turn():
                    # if encounter_id in [377,382,430,425,426,431,437]:
                    #     Wakka.defend()
                    # else:
                        # Wakka.attack() # Not working yet.
                    if Tidus.hp() < 1200 and memory.main.get_item_slot(20) == 255:
                        battle.main.escape_one()
                    elif not Tidus.is_status_ok():
                        battle.main.escape_one()
                    # elif wakka_turn and game_vars.platinum():
                    #     battle.main.buddy_swap(Yuna)
                    #     CurrentPlayer().defend()
                    else:
                        CurrentPlayer().defend()
                    
                elif comrade:
                    CurrentPlayer().defend()
                elif not Rikku.active() and not rikku_turn:
                    battle.main.buddy_swap(Rikku)
                    swap = True
                else:
                    battle.main.escape_one()

                if not swap and check_for_enemy_turn(last_next_turn, last_hp):
                    logger.manip("Setting Comrade to False (G)")
                    comrade = False
    logger.info("End Battle: advanced_battle_logic")
    if memory.main.game_over():
        write_big_text("")
        game_over_recover()
        return False
    else:
        battles = memory.main.wakka_total_battles()
        steals = memory.main.rikku_total_steals()
        # write_big_text(f"Advanced battle\n{battles} | {steals}")
        battle.main.wrap_up()
        return True

def lancet_check():
    if not game_vars.platinum():
        return False
    enc_id = get_encounter_id()
    if enc_id in [64,65,66,84,87] and not Kimahri.is_overdrive_learned('self-destruct'):
        return True
    if enc_id in [358] and not Kimahri.is_overdrive_learned('fire breath'):
        return True
    if enc_id in [127,128,134,136] and not Kimahri.is_overdrive_learned('stone breath'):
        return True
    if enc_id in [175] and not Kimahri.is_overdrive_learned('aqua breath'):
        return True
    if enc_id in [274,282] and not Kimahri.is_overdrive_learned('doom'):
        return True
    if enc_id in [356] and not Kimahri.is_overdrive_learned('white wind'):
        return True
    if enc_id in [278,286,296] and not Kimahri.is_overdrive_learned('bad breath'):
        return True
    if enc_id in [360] and not Kimahri.is_overdrive_learned('mighty guard'):
        return True
    return False

def lancet_learn():
    memory.main.kim_od_unlocks()
    enc_id = get_encounter_id()
    if enc_id in [65,84,127]:
        battle.main.lancet_target(target=21)
    else:
        battle.main.lancet_target(target=20)
    game_over_recover()
    memory.main.kim_od_unlocks()

def transition():
    memory.main.click_to_control()
    return_to_airship()
    memory.main.await_control()
    menu.add_ability(
        owner=0,
        equipment_type=0,
        ability_array=[0x807A, 255, 255, 255],
        ability_index=0x8001,
        slot_count=2,
        navigate_to_equip_menu=True,
        full_menu_close=True,
    )


def kilika_shop():
    write_big_text("Kilika Shop section")
    arena_npc()
    xbox.tap_a()
    xbox.tap_b()
    memory.main.wait_frames(60)
    arena_npc()
    xbox.tap_a()
    xbox.tap_b()
    arena_npc()
    xbox.menu_a()
    xbox.tap_b()  # Exit
    memory.main.wait_frames(60)
    while not pathing.set_movement([-6, -23]):
        pass
    while not pathing.set_movement([0, -3]):
        pass
    return_to_airship()
    memory.main.await_control()
    rin_equip_dump()
    navigate_to_airship_destination("Kilika")
    while not pathing.set_movement([-25, -246]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-108, -169]):
        pass
    while memory.main.user_control():
        FFXC.set_movement(-1, 0)
        xbox.tap_b()
    FFXC.set_neutral()  # Now talking to vendor
    memory.main.wait_frames(60)
    xbox.tap_b()  # Intro dialog
    memory.main.wait_frames(60)
    while not memory.main.equipment_buy_ready():
        xbox.menu_b()  # Buy equipment
    memory.main.wait_frames(60)
    xbox.tap_down()
    xbox.tap_down()
    # if game_vars.platinum():
    #     get_equipment(equip=True)  # Weapon for Wakka
    xbox.tap_down()
    xbox.tap_down()
    xbox.tap_down()
    xbox.tap_down()
    # if game_vars.nemesis():
    #     get_equipment(equip=True)  # Weapon for Rikku
    xbox.tap_down()
    #get_equipment(equip=True)  # Armor for Tidus
    xbox.tap_down()
    get_equipment(equip=True)  # Armor for Yuna
    xbox.tap_down()
    get_equipment(equip=True)  # Armor for Wakka
    xbox.tap_down()
    xbox.tap_down()
    xbox.tap_down()
    get_equipment(equip=True)  # Armor for Auron
    xbox.tap_down()
    get_equipment(equip=True)  # Armor for Rikku

    memory.main.close_menu()
    # if game_vars.nemesis():
    #     menu.add_ability(
    #         owner=6,
    #         equipment_type=0,
    #         ability_array=[0x800B, 0x8000, 255, 255],
    #         ability_index=0x8001,
    #         slot_count=4,
    #         navigate_to_equip_menu=True,
    #         full_menu_close=True,
    #     )
    menu.add_ability(
        owner=0,
        equipment_type=1,
        ability_array=[255, 255, 255, 255],
        ability_index=0x8056,
        slot_count=4,
        navigate_to_equip_menu=True,
        full_menu_close=True,
    )
    if game_vars.ne_armor() != 0:
        menu.equip_armor(character=0, ability=0x8056)  # Auto-haste

    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    write_custom_message(f"Nemesis stage 2 farm\nOD > AP for Tidus\n{game.state} {game.step}")


def kilika_money():
    write_big_text("Kilika Money")
    rin_equip_dump()
    navigate_to_airship_destination("Kilika")
    while not pathing.set_movement([-25, -246]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-108, -169]):
        pass
    
    # Now to mass farm gil
    gil_needed = 3500000 - memory.main.get_gil_value()
    # Get minimum needed, plus one for safety. Max 99 total.
    armor_buys = min(int(gil_needed / 26150), 98) + 1
    can_afford = int(memory.main.get_gil_value() / 2250)

    while armor_buys >= 1:
        # Talk to vendor
        pathing.approach_actor_by_id(8231)
        FFXC.set_neutral()  # Now talking to vendor
        memory.main.wait_frames(60)
        xbox.tap_b()  # Intro dialog
        memory.main.wait_frames(60)
        while not memory.main.equipment_buy_ready():
            xbox.menu_b()  # Buy equipment
        memory.main.wait_frames(6)

        # Perform purchase, customize, sale of items.
        kilika_gil_farm(min(armor_buys, can_afford))
        armor_buys = int(max(armor_buys - can_afford, 0))
        can_afford = int(memory.main.get_gil_value() / 2250)

    memory.main.close_menu()
    while not pathing.set_movement([-108, -169]):
        pass
    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    while not pathing.set_movement([-25, -246]):
        pass
    return_to_airship()
    
    # check_plat_extras()


def od_to_ap():  # Calm Lands purchases
    write_big_text("OD to AP (start)")
    if memory.main.get_map() in [194, 374]:
        arena_return()
    if game_vars.platinum():
        while memory.main.get_item_slot(62) == 255 or (
            memory.main.get_item_count_slot(memory.main.get_item_slot(62)) < 99
        ):
            arena_npc()
            xbox.tap_back()
            xbox.tap_confirm()
    write_big_text("OD to AP (Door item)")
    while memory.main.get_item_slot(107) == 255 or (
        memory.main.get_item_count_slot(memory.main.get_item_slot(107)) < 99
    ):
        logger.manip(f"Attempting to unlock 'Door to Tomorrow'")
        arena_npc()
        xbox.tap_back()
        xbox.tap_confirm()
    write_big_text("OD to AP (sell)")
    arena_npc()
    nemesis.arena_select.arena_menu_select(2)
    memory.main.wait_seconds(3)
    xbox.tap_b()
    memory.main.wait_frames(6)
    xbox.tap_b()
    memory.main.wait_frames(6)
    xbox.tap_up()
    xbox.tap_b()
    memory.main.wait_frames(6)
    xbox.tap_up()
    xbox.tap_b()
    logger.debug("Now to sell items.")
    memory.main.wait_frames(6)
    xbox.menu_a()
    memory.main.wait_frames(6)
    xbox.menu_right()
    xbox.menu_b()
    logger.debug("Should now be attempting to sell items.")
    menu.sell_all(protect_fresh_equipment=True)
    xbox.menu_a()
    memory.main.wait_frames(30)
    xbox.tap_a()
    memory.main.wait_frames(30)
    xbox.tap_a()
    memory.main.wait_frames(30)
    xbox.tap_a()
    xbox.tap_b()
    write_big_text("OD to AP (sort)")
    menu.auto_sort_equipment(manual="n")
    write_big_text("OD to AP (customize)")
    menu.add_ability(
        owner=0,
        equipment_type=0,
        ability_array=[0x807A, 255, 255, 255],
        ability_index=0x8011,
        slot_count=2,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=False,
    )
    write_big_text("OD to AP (equip)")
    menu.equip_weapon(character=0, ability=0x8011)
    # game_vars.plat_triple_ap_update(0)
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    write_big_text("OD to AP (slayer)")
    menu.tidus_slayer()

    write_big_text("OD to AP (airship)")
    memory.main.await_control()
    FFXC.set_movement(-1, 0)
    memory.main.wait_frames(45)
    return_to_airship()
    
    write_big_text("OD to AP (done)")
    write_custom_message(f"Nemesis stage 3 farm\nAuto-Phoenix multiple chars\n{game.state} {game.step}")
    check_plat_extras()
    write_big_text("")


def farm_feathers():
    count = memory.main.get_item_count(54)
    write_big_text(f"Stealing Chocobo Feathers: {count}")
    nemesis.arena_select.arena_menu_select(1)
    nemesis.arena_select.start_fight(area_index=7, monster_index=5)
    memory.main.wait_frames(1)
    wait_counter = 0
    steal_complete = False
    while memory.main.battle_active():
        if memory.main.turn_ready():
            if Rikku.is_turn():
                battle.main.steal()
                steal_complete = True
            elif Tidus.is_turn() and steal_complete:
                CurrentPlayer().flee()
            else:
                CurrentPlayer().defend()
        wait_counter += 1
        #if wait_counter % 10 == 0:
        #    logger.debug(f"Waiting for next turn: {wait_counter}")
    logger.debug("Battle is complete.")
    count = memory.main.get_item_count(54)
    write_big_text(f"Stealing Chocobo Feathers: {count}")

    battle.main.wrap_up()
    logger.debug("Now back in control.")
    nemesis.arena_select.arena_menu_select(4)


def auto_phoenix():  # Calm Lands items
    write_big_text("Auto Phoenix section")
    arena_return()
    menu.auto_sort_equipment()
    nemesis.menu.lulu_bribe()
    memory.main.update_formation(Tidus, Wakka, Rikku)
    logger.debug(
        "Sleeping powder count: "
        + f"{memory.main.get_item_count_slot(memory.main.get_item_slot(37))}"
    )
    while (
        memory.main.get_item_slot(37) > 200
        or memory.main.get_item_count_slot(memory.main.get_item_slot(37)) < 41
    ):
        arena_npc()
        nemesis.arena_select.arena_menu_select(1)
        nemesis.arena_select.start_fight(area_index=7, monster_index=0)
        battle.main.bribe_battle()
        nemesis.arena_select.arena_menu_select(4)
        memory.main.update_formation(Tidus, Wakka, Rikku)
        logger.debug(
            "Sleeping powder count: "
            + f"{memory.main.get_item_count_slot(memory.main.get_item_slot(37))}"
        )
    # if game_vars.nemesis():
    while memory.main.get_item_count(27) < 16:
        # Bomb cores for Fire Proof
        arena_npc()
        nemesis.arena_select.arena_menu_select(1)
        nemesis.arena_select.start_fight(area_index=2, monster_index=6)
        battle.main.bribe_battle(spare_change_value=22000)
        nemesis.arena_select.arena_menu_select(4)
        memory.main.update_formation(Tidus, Wakka, Rikku)

    while memory.main.get_item_count(21) < 8:
        # Healing Water, for Alchemy
        arena_npc()
        nemesis.arena_select.arena_menu_select(1)
        nemesis.arena_select.start_fight(area_index=8, monster_index=4)
        battle.main.bribe_battle(spare_change_value=120000)
        nemesis.arena_select.arena_menu_select(4)
        memory.main.update_formation(Tidus, Wakka, Rikku)

    arena_npc()
    while memory.main.get_item_count_slot(memory.main.get_item_slot(7)) != 99:
        logger.debug("Trying to obtain mega-phoenix downs")
        nemesis.arena_select.arena_menu_select(4)
        arena_npc()
    nemesis.arena_select.arena_menu_select(2)  # Equipment menu
    memory.main.wait_frames(90)
    xbox.tap_right()
    xbox.menu_b()  # Sell
    menu.sell_all(protect_fresh_equipment=True)
    memory.main.wait_frames(3)
    xbox.tap_a()
    memory.main.wait_frames(90)
    xbox.tap_a()
    memory.main.wait_frames(90)
    xbox.tap_a()
    xbox.tap_b()
    menu.auto_sort_equipment()  # This to make sure equipment is in the right place
    if game_vars.platinum():
        stock_return_sphere()

    while (
        memory.main.get_item_count(54) < 6
    ):
        if memory.main.get_item_count(6) < 40:
            restock_downs()
            nemesis.arena_select.arena_menu_select(4)
        else:
            arena_npc()

        farm_feathers()
        nemesis.arena_select.arena_menu_select(4)

    FFXC.set_movement(-1, 0)
    memory.main.wait_frames(15)
    FFXC.set_movement(0, 1)
    memory.main.wait_frames(9)
    FFXC.set_neutral()
    memory.main.update_formation(Tidus, Wakka, Rikku)
    return_to_airship()

    # Here is where we should buy and customize our final weapons for Wakka & Rikku.
    Macalania_pass(approach="wantz", wantz_purchase=1)

    menu.add_ability(
        owner=2,
        equipment_type=1,
        ability_array=[0x8072, 255, 255, 255],
        ability_index=0x800A,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=False,
    )
    menu.add_ability(
        owner=6,  # Rikku armor with the extra auto-phoenix.
        equipment_type=1,
        ability_array=[32882, 255, 255, 255],
        ability_index=32778,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=False,
    )
    # menu.add_ability(
    #     owner=4,  # Wakka armor auto-phoenix.
    #     equipment_type=1,
    #     ability_array=[32882, 255, 255, 255],
    #     ability_index=32778,
    #     slot_count=4,
    #     navigate_to_equip_menu=True,
    #     exit_out_of_current_weapon=False,
    #     close_menu=True,
    #     full_menu_close=False,
    # )
    menu.add_ability(
        owner=2,
        equipment_type=0,
        ability_array=[255, 255, 255, 255],
        ability_index=0x8002,  # Initiative
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
        full_menu_close=False,
    )
    menu.add_ability(
        owner=2,
        equipment_type=0,
        ability_array=[0x8002, 255, 255, 255],
        ability_index=0x8007,  # Alchemy
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False
    )
    menu.add_ability(
        owner=2,
        equipment_type=0,
        ability_array=[0x8002, 0x8007, 255, 255],
        ability_index=0x8011,  # ODAP
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        full_menu_close=False
    )

    # Rikku weapon
    menu.add_ability(
        owner=6,
        equipment_type=0,
        ability_array=[255, 255, 255, 255],
        ability_index=0x8001,  # First Strike
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
    )
    menu.add_ability(
        owner=6,
        equipment_type=0,
        ability_array=[0x8001, 255, 255, 255],
        ability_index=0x8007,  # Alchemy
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
    )
    menu.add_ability(
        owner=6,
        equipment_type=0,
        ability_array=[0x8001, 0x8007, 255, 255],
        ability_index=0x8011,  # ODAP
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        full_menu_close=True
    )
    menu.add_ability(
        owner=0,
        equipment_type=1,
        ability_array=[255, 255, 255, 255],
        ability_index=32854,  # Add auto-haste!
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False
    )
    menu.add_ability(
        owner=0,
        equipment_type=1,
        ability_array=[0x8056, 255, 255, 255],
        ability_index=0x800A,
        slot_count=4,
        navigate_to_equip_menu=False,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=True,
    )
    if not memory.equipment.equipped_weapon_has_ability(0x8002):
        menu.equip_weapon(character=2, ability=0x8002)  # Initiative
    
    nemesis.arena_select.od_check()

    for i in range(7):
        if i == game_vars.ne_armor():
            menu.equip_armor(character=i, ability=0x801D)
        else:
            menu.equip_best_armor(character=i)
    memory.main.close_menu()
    write_custom_message(f"Nemesis stage 4 farm\nThree Stars for One MP weap\nStam Tonics for gil manip\n{game.state} {game.step}")
    check_plat_extras()


def restock_downs():
    downs_slot = memory.main.get_item_slot(6)
    downs_count = memory.main.get_item_count_slot(downs_slot)
    if downs_count > 90:
        return
    logger.debug("Restocking phoenix downs")
    arena_npc()
    nemesis.arena_select.arena_menu_select(3)
    memory.main.wait_frames(60)
    xbox.tap_b()
    memory.main.wait_frames(6)
    while memory.main.equip_buy_row() != 2:
        if memory.main.equip_buy_row() < 2:
            xbox.tap_down()
        else:
            xbox.tap_up()
    xbox.tap_b()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_up()
    xbox.tap_b()
    memory.main.wait_frames(6)
    xbox.menu_a()
    memory.main.wait_frames(6)
    xbox.menu_a()


def one_mp_ready():
    logger.debug(f"Slot, Gambler:{memory.main.get_item_slot(41)}")
    if memory.main.get_item_slot(41) > 200:
        return False
    logger.debug(
        "Count, Gambler: "
        + f"{memory.main.get_item_count_slot(memory.main.get_item_slot(41))}"
    )
    if memory.main.get_item_count_slot(memory.main.get_item_slot(41)) < 99:
        return False
    logger.debug(f"Slot, Salt:{memory.main.get_item_slot(63)}")
    if memory.main.get_item_slot(63) > 200:
        return False
    logger.debug(
        f"Count, Salt:{memory.main.get_item_count_slot(memory.main.get_item_slot(63))}"
    )
    if memory.main.get_item_count_slot(memory.main.get_item_slot(63)) < 20:
        return False
    return True



def lv1_bribe():
    memory.main.update_formation(Tidus, Rikku, Wakka)
    arena_npc()
    nemesis.arena_select.arena_menu_select(1)
    nemesis.arena_select.start_fight(area_index=9, monster_index=1)
    battle.main.bribe_battle(spare_change_value=20000)
    nemesis.arena_select.arena_menu_select(4)
    memory.main.update_formation(Tidus, Rikku, Wakka)
    menu.tidus_slayer(od_pos=0)


def quick_levels(force_levels: int = 26, mon="cactuar"):
    # 10 for first farm, 27 for full farm
    # cactuar first, tonberry later
    # arena_return()
    # menu.auto_sort_equipment()
    restock_downs()
    nemesis.arena_select.arena_menu_select(4)
    # Set up for levelling if we are low
    #if force_levels > game_vars.nem_checkpoint_ap():
        # Set overdrive mode
    menu.tidus_slayer(od_pos=0)
    menu.equip_best_armor(character=0)
    menu.equip_best_armor(character=4)
    menu.equip_best_armor(character=2)
    # menu.equip_armor(character=0, ability=0x800A)  # Auto-Phoenix Tidus
    # menu.equip_armor(character=4, ability=0x800A)  # Auto-Phoenix Wakka

    # Finish leveling before we make a 1mp weapon
    if force_levels > game_vars.nem_checkpoint_ap():
        while force_levels > game_vars.nem_checkpoint_ap():
            if game_vars.nem_checkpoint_ap() == 26:
                if (
                    memory.main.get_item_slot(84) == 255
                    or memory.main.get_item_count_slot(memory.main.get_item_slot(84))
                    == 1
                ):
                    memory.main.update_formation(Tidus, Rikku, Wakka)
                    lv4_bribe()
            
            if game_vars.platinum():
                memory.main.update_formation(Tidus, Rikku, Auron)
            else:
                memory.main.update_formation(Tidus, Rikku, Wakka)
            arena_npc()
            logger.debug("Generating levels quickly.")
            nemesis.arena_select.arena_menu_select(1)
            if mon == "cactuar":
                nemesis.arena_select.start_fight(area_index=13, monster_index=5)
                cactuar_levels_battle()
            else:
                nemesis.arena_select.start_fight(area_index=13, monster_index=9)
                tonberry_levels_battle()
            nemesis.arena_select.arena_menu_select(4)
            while nemesis.menu.perform_next_grid():
                pass
            if memory.main.get_item_count_slot(memory.main.get_item_slot(6)) < 30:
                restock_downs()
                nemesis.arena_select.arena_menu_select(4)
        menu.tidus_slayer(od_pos=0)


def lv4_bribe():
    # Lv.4 key sphere recovery logic
    memory.main.update_formation(Tidus, Wakka, Rikku)
    arena_npc()
    logger.debug("Need Lv.4 key sphere for sphere grid")
    nemesis.arena_select.arena_menu_select(1)
    nemesis.arena_select.start_fight(area_index=8, monster_index=7)
    battle.main.bribe_battle(spare_change_value=200000)  # 196, but faster to input.
    nemesis.arena_select.arena_menu_select(4)


def one_mp_weapon(force_levels: int = 27):  # One MP cost
    write_big_text("One MP cost weapon")
    arena_npc()
    nemesis.arena_select.arena_menu_select(2)
    # Now ready to make item
    memory.main.wait_frames(60)
    xbox.menu_b()  # Buy
    memory.main.wait_frames(10)
    xbox.menu_b()  # New Tidus capture weapon
    memory.main.wait_frames(10)
    xbox.tap_up()
    xbox.menu_b()  # Confirm purchase
    memory.main.wait_frames(10)
    xbox.tap_up()
    xbox.menu_b()  # Confirm equipping weapon

    memory.main.wait_frames(3)
    xbox.tap_a()
    memory.main.wait_frames(30)
    xbox.tap_a()
    memory.main.wait_frames(30)
    xbox.tap_a()
    xbox.tap_b()
    while not pathing.set_movement([12,-40]):
        pass
    menu.auto_sort_equipment()  # This to make sure equipment is in the right place
    memory.main.close_menu()
    # menu.add_ability(
    #     owner=6,
    #     equipment_type=0,
    #     ability_array=[0x8001, 0x8007, 0x8011, 255],
    #     ability_index=0x800F,  # Triple OD
    #     slot_count=4,
    #     navigate_to_equip_menu=True,
    #     exit_out_of_current_weapon=True,
    #     full_menu_close=True,
    # )
    # menu.add_ability(
    #     owner=4,
    #     equipment_type=0,
    #     ability_array=[0x8002, 0x8007, 0x8011, 255],
    #     ability_index=0x800F,  # Triple OD
    #     slot_count=4,
    #     navigate_to_equip_menu=True,
    #     exit_out_of_current_weapon=True,
    #     full_menu_close=False,
    # )
    menu.add_ability(
        owner=0,
        equipment_type=0,
        ability_array=[0x807A, 255, 255, 255],
        ability_index=0x800D,
        slot_count=2,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=True,
    )
    menu.add_ability(
        owner=1,
        equipment_type=1,
        ability_array=[0x8072, 255, 255, 255],
        ability_index=0x800A,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=True,
    )
    memory.main.close_menu()
    #menu.equip_armor(character=game_vars.ne_armor(), ability=0x800A)
    #FFXC.set_movement(-1, 0)
    #memory.main.wait_frames(15)
    #FFXC.set_movement(0, 1)
    #memory.main.wait_frames(15)
    #FFXC.set_neutral()
    return_to_airship()
    nemesis.menu.kimahri_dispel()
    nemesis.menu.rikku_all()
    write_custom_message(f"Nemesis stage 5 farm\nTen of every monster\n{game.state} {game.step}")
    # check_plat_extras()
    


def kilika_gil_farm(armor_buys: int):
    write_big_text("Kilika Gil farm")
    while memory.main.equip_buy_row() != 7:
        while memory.main.equip_buy_row() != 7:
            if memory.main.equip_buy_row() < 7:
                xbox.tap_down()
            else:
                xbox.tap_up()
        memory.main.wait_frames(3)
        
    logger.info(f"Buying {armor_buys} armors...")
    with logging_redirect_tqdm():
        with tqdm(total=armor_buys) as pbar:
            for _ in range(armor_buys):
                memory.main.wait_frames(6)
                xbox.menu_b()  # Purchase
                memory.main.wait_frames(9)
                xbox.menu_up()
                xbox.menu_b()  # Confirm
                memory.main.wait_frames(9)
                xbox.menu_b()  # Do not equip
                pbar.update(1)
    logger.info("Done buying armors.")

    memory.main.wait_frames(6)
    memory.main.close_menu()

    logger.info(f"Adding ability on {armor_buys} items...")
    with logging_redirect_tqdm():
        with tqdm(total=armor_buys) as pbar:
            for y in range(armor_buys):
                if y == 0:  # First one
                    menu.add_ability(
                        owner=0,
                        equipment_type=1,
                        ability_array=[0x8072, 255, 255, 255],
                        ability_index=0x8075,
                        slot_count=4,
                        navigate_to_equip_menu=True,
                        exit_out_of_current_weapon=True,
                        close_menu=False,
                        full_menu_close=False,
                    )
                else:
                    menu.add_ability(
                        owner=0,
                        equipment_type=1,
                        ability_array=[0x8072, 255, 255, 255],
                        ability_index=0x8075,
                        slot_count=4,
                        navigate_to_equip_menu=False,
                        exit_out_of_current_weapon=True,
                        close_menu=False,
                        full_menu_close=False,
                    )
                pbar.update(1)

    logger.info("Done adding abilities on items.")

    memory.main.close_menu()
    memory.main.wait_frames(9)
    while memory.main.user_control():
        FFXC.set_movement(-1, 0)
        xbox.tap_b()
    FFXC.set_neutral()  # Now talking to vendor
    memory.main.wait_frames(60)
    xbox.tap_b()  # Intro dialog
    memory.main.wait_frames(60)
    xbox.tap_right()
    xbox.tap_b()  # Sell equipment
    menu.sell_all(protect_fresh_equipment=True)
    memory.main.wait_frames(10)
    memory.main.close_menu()
    while not pathing.set_movement([-102, -176]):
        pass


def kilika_final_shop():
    write_big_text("Kilika Final Shop")
    memory.main.await_control()
    rin_equip_dump(stock_downs=True)
    menu.auto_sort_equipment()

    navigate_to_airship_destination("Kilika")
    while not pathing.set_movement([-25, -246]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-108, -169]):
        pass
    while memory.main.user_control():
        FFXC.set_movement(-1, 0)
        xbox.tap_b()
    FFXC.set_neutral()  # Now talking to vendor
    memory.main.wait_frames(60)
    xbox.tap_b()  # Intro dialog
    memory.main.wait_frames(60)
    xbox.tap_b()  # Buy equipment
    memory.main.wait_frames(60)
    get_equipment(equip=True)  # Weapon for Tidus
    memory.main.wait_frames(6)
    memory.main.close_menu()

    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    while not pathing.set_movement([-25, -246]):
        pass
    while not pathing.set_movement([29, -252]):
        pass
    menu.auto_sort_equipment()
    return_to_airship()
    check_plat_extras()
    


def final_armor():
    write_big_text("Crafting Final Armor")
    #rin_equip_dump(sell_nea=True, stock_downs=False)
    memory.main.update_formation(Tidus, Yuna, Wakka)
    #Macalania_pass(approach="wantz", wantz_purchase=1)
    arena_return()
    arena_npc()
    while memory.main.get_item_count_slot(memory.main.get_item_slot(53)) < 99:
        logger.debug("Trying to obtain Dark Matter for BDL weapon")
        nemesis.arena_select.arena_menu_select(4)
        arena_npc()
    nemesis.arena_select.arena_menu_select(4)
    menu.auto_sort_equipment()
    
    armor_handles = memory.equipment.armor_array_character(0)
    logger.debug("====== ARMOR CHECK ======")
    for i in range(len(armor_handles)):
        logger.debug(armor_handles[i].abilities())
    logger.debug("====== ARMOR CHECK ======")

    # MP plus 30
    menu.add_ability(
        owner=0,
        equipment_type=1,
        ability_array=[0x807A, 0x800D, 255, 255],
        ability_index=0x8079,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
        close_menu=False,
        full_menu_close=False,
    )
    # Ribbon
    menu.add_ability(
        owner=0,
        equipment_type=1,
        ability_array=[0x807A, 0x800D, 0x8079, 255],
        ability_index=0x8080,
        slot_count=4,
        navigate_to_equip_menu=False,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=False,
    )
    
    try:
        if game_vars.nemesis():
            menu.add_ability(
                owner=6,  # Rikku nulblaze
                equipment_type=1,
                ability_array=[32882, 32778, 255, 255],
                ability_index=32800,
                slot_count=4,
                navigate_to_equip_menu=True,
                exit_out_of_current_weapon=True,
                close_menu=True,
                full_menu_close=False,
            )
            menu.add_ability(
                owner=1,  # Yuna nulblaze maybe
                equipment_type=1,
                ability_array=[32882, 32778, 255, 255],
                ability_index=32800,
                slot_count=4,
                navigate_to_equip_menu=True,
                exit_out_of_current_weapon=True,
                close_menu=True,
                full_menu_close=True,
            )
    except:
        memory.main.close_menu()

    menu.equip_best_armor(character=game_vars.ne_armor())
    # menu.equip_armor(character=0, ability=32896,full_menu_close=False)  # Auto-Haste
    menu.equip_weapon(character=0, ability=32772,full_menu_close=False)  # Evade & Counter (Caldabolg)
    memory.main.update_formation(Tidus, Yuna, Wakka, full_menu_close=False)
    # nemesis.menu.yuna_use_command()
    # nemesis.menu.wakka_aim_command()
    # nemesis.menu.rikku_nulblaze()
    # Rikku.update_battle_menu([0, 20, 22, 1])
    # Wakka.update_battle_menu([0, 19, 20, 1])
    memory.main.await_control()
    logger.debug("Back in control.")
    FFXC.set_movement(0,-1)
    memory.main.wait_frames(9)
    FFXC.set_neutral()


def final_weapon_no_celestial():
    # This path is no longer used, now that we get the Sun Crest/Sigil for Tidus.
    arena_npc()
    while memory.main.get_item_count_slot(memory.main.get_item_slot(53)) < 99:
        logger.debug("Trying to obtain Dark Matter for BDL weapon")
        nemesis.arena_select.arena_menu_select(4)
        arena_npc()
    nemesis.arena_select.arena_menu_select(4)

    menu.add_ability(
        owner=0,
        equipment_type=0,
        ability_array=[0x800B, 0x8000, 255, 255],
        ability_index=0x800D,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
        close_menu=False,
        full_menu_close=False,
    )
    menu.add_ability(
        owner=0,
        equipment_type=0,
        ability_array=[0x800B, 0x8000, 0x800D, 255],
        ability_index=0x8019,
        slot_count=4,
        navigate_to_equip_menu=False,
        exit_out_of_current_weapon=True,
        close_menu=False,
        full_menu_close=False,
    )
    menu.add_ability(
        owner=1,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 255, 255],
        ability_index=0x801D,
        slot_count=4,
        navigate_to_equip_menu=False,
        exit_out_of_current_weapon=True,
        close_menu=True,
        full_menu_close=False,
    )
    menu.equip_weapon(character=0, ability=0x8019)  # BDL (one MP)
    memory.main.update_formation(Tidus, Yuna, Wakka)


def yojimbo_dialog():
    logger.debug("New Yojimbo Unlock function. (arena_prep)")
    success = False
    while not memory.main.user_control():
        if memory.main.diag_progress_flag() == 0:
            logger.debug("Dialog box online.")
            memory.main.wait_frames(60)
            xbox.tap_up()
            xbox.tap_b()
        elif memory.main.diag_progress_flag() == 5:
            logger.debug("Gil amount is now online.")
            memory.main.wait_frames(12)
            xbox.tap_left()
            xbox.tap_up()
            xbox.tap_up()
            xbox.tap_up()
            xbox.tap_up()
            xbox.tap_up()
            xbox.tap_left()
            xbox.tap_up()
            xbox.tap_up()
            xbox.tap_b() 
            FFXC.set_neutral()  # just in case
        elif memory.main.name_aeon_ready() and not game_vars.yojimbo_unlocked():
            logger.debug("Naming aeon.")
            memory.main.wait_frames(12)
            xbox.name_aeon("Yojimbo")
            memory.main.wait_frames(12)
            game_vars.set_yojimbo_unlocked()
            success = True
        elif memory.main.diag_progress_flag() == 10 and not game_vars.yojimbo_unlocked():
            logger.debug("Wrong dialog. We already unlocked?!")
            game_vars.set_yojimbo_unlocked()
            success = False
        else:
            FFXC.set_neutral()
            xbox.tap_b()
    return success


def yojimbo():
    return stolen_fayth_cave()
    write_big_text("Getting Yojimbo")
    checkpoint = 0
    # get_primer = game_vars.platinum()
    get_primer = False
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if checkpoint == 5:
                memory.main.click_to_event_temple(4)
                checkpoint += 1
            elif checkpoint == 9:
                memory.main.click_to_event_temple(7)
                checkpoint += 1
            elif checkpoint == 29 and memory.main.get_coords()[1] > 1800:
                checkpoint += 1
            elif checkpoint in [32, 35]:
                FFXC.set_neutral()
                memory.main.wait_frames(9)
                if checkpoint == 32:
                    FFXC.set_movement(0, 1)
                else:
                    FFXC.set_movement(0, -1)
                memory.main.wait_frames(8)
                FFXC.set_neutral()
                memory.main.wait_frames(9)
                xbox.tap_b()
                checkpoint += 1
            elif checkpoint == 33:  # Talking to Fayth
                logger.warning("Yojimbo (1)")
                if yojimbo_dialog():
                    checkpoint += 1
                else:
                    checkpoint = 36
                logger.warning(f"Yojimbo update (A): {checkpoint}")
            elif checkpoint == 39:
                memory.main.click_to_event_temple(3)
                checkpoint += 1
            elif checkpoint == 41:
                return_to_airship()
            elif checkpoint == 46 and get_primer:
                if pathing.set_movement([-171,1522]):
                    FFXC.set_neutral()
                    memory.main.wait_frames(3)
                    if memory.main.user_control():
                        FFXC.set_movement(-1,0)
                        memory.main.wait_frames(4)
                        FFXC.set_neutral()
                        memory.main.wait_frames(6)
                        if memory.main.user_control():
                            xbox.tap_confirm()
                            memory.main.wait_frames(2)
                            memory.main.click_to_control()
                            get_primer=False
            elif pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle.main.yojimbo()
                memory.main.click_to_control()
            elif checkpoint == 33:  # Talking to Fayth
                logger.warning("Yojimbo (2)")
                if yojimbo_dialog():
                    checkpoint += 1
                else:
                    checkpoint = 36
                logger.warning(f"Yojimbo update (B): {checkpoint}")
            elif memory.main.diag_skip_possible():
                xbox.tap_b()
    check_plat_extras()


def besaid_farm(cap_num: int = 1):
    write_big_text("Besaid farm")
    if memory.main.arena_farm_check(zone="besaid", end_goal=cap_num, report=True):
        write_big_text("This section already completed somehow. Returning.")
        return
    navigate_to_airship_destination("Besaid")
    menu.remove_all_nea()

    checkpoint = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if (
                memory.main.arena_farm_check(
                    zone="besaid", end_goal=cap_num, report=False
                )
                and checkpoint in [13,14]
            ):
                checkpoint = 15
            elif checkpoint == 15 and not memory.main.arena_farm_check(
                zone="besaid", end_goal=cap_num, report=False
            ):
                checkpoint -= 2
                logger.debug(f"Checkpoint {checkpoint}")
                if is_ne_equipped():
                    menu.remove_all_nea()

            elif checkpoint == 1:
                memory.main.click_to_event_temple(4)
                checkpoint += 1
            elif checkpoint == 11:
                memory.main.click_to_event_temple(7)
                checkpoint += 1
            elif checkpoint == 16 and memory.main.get_map() == 20:
                checkpoint += 1
            elif checkpoint == 25:
                memory.main.click_to_event_temple(4)
                checkpoint += 1
            elif checkpoint == 26:
                return_to_airship()
                check_plat_extras()
            elif pathing.set_movement(BesaidFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    checkpoint = 0
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    memory.main.arena_farm_check(
                        zone="besaid", end_goal=cap_num, report=True
                    )
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                farm_set_formation()
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    check_plat_extras()


def kilika_farm(cap_num: int = 1, checkpoint: int = 0):
    write_big_text("Kilika farm")
    if memory.main.get_map() == 374:
        navigate_to_airship_destination("Kilika")
    if cap_num == 1:
        memory.main.update_formation(Tidus, Yuna, Auron)
    else:
        farm_set_formation()
    memory.equipment.all_equipment()
    menu.remove_all_nea()

    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if (
                memory.main.arena_farm_check(
                    zone="kilika", end_goal=cap_num, report=False
                )
                and checkpoint < 14
            ):
                checkpoint = 14
            elif checkpoint == 14:
                if not memory.main.arena_farm_check(
                    zone="kilika", end_goal=cap_num, report=False
                ):
                    checkpoint -= 2
                    logger.debug(f"Checkpoint {checkpoint}")
                    if is_ne_equipped():
                        menu.remove_all_nea()
                else:
                    return_to_airship()
                    check_plat_extras()
            elif checkpoint == 4:
                memory.main.click_to_event_temple(7)
                checkpoint += 1
            elif checkpoint == 11:
                memory.main.click_to_event_temple(0)
                memory.main.arena_farm_check(zone="kilika", end_goal=10, report=True)
                checkpoint += 1
            elif checkpoint == 14 and memory.main.get_map() == 47:
                checkpoint += 1
            elif checkpoint == 21:
                memory.main.click_to_event_temple(3)
                checkpoint += 1
            elif checkpoint == 25:
                return_to_airship()
                check_plat_extras()
            elif pathing.set_movement(KilikaFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    checkpoint = 0
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    memory.main.arena_farm_check(
                        zone="kilika", end_goal=cap_num, report=True
                    )
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                farm_set_formation()
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    check_plat_extras()


def miihen_next(end_goal: int):
    next1 = rng_track.coming_battles(area="mi'ihen_(newroad)", battle_count=2)[0]
    next2 = rng_track.coming_battles(area="old_road", battle_count=2)[0]
    next3 = rng_track.coming_battles(area="clasko_skip_screen", battle_count=2)[0]
    next4 = rng_track.coming_battles(area="mrr_-_valley", battle_count=2)[0]
    next6 = rng_track.coming_battles(area="mrr_-_precipice", battle_count=2)[0]
    farm_array1 = memory.main.arena_farm_check(
        zone="miihen", end_goal=end_goal, return_array=True
    )
    farm_array2 = memory.main.arena_farm_check(
        zone="mrr", end_goal=end_goal, return_array=True
    )

    if memory.main.get_yuna_mp() < 30:
        return 8
    if memory.main.arena_farm_check(zone="miihen", end_goal=end_goal):
        logger.debug("Next battles:")
        logger.debug(next4)
        logger.debug(next6)
        logger.debug(farm_array2)

        if memory.main.arena_farm_check(zone="mrr", end_goal=end_goal):
            return 9  # Ready to move on
        elif "garuda" in next6:
            return 6
        elif "garuda" in next4:
            return 5
        elif farm_array2[3] < end_goal and "lamashtu" in next4:
            return 5
        elif memory.main.get_map() == 128:
            return 6
        else:
            return 5

    logger.debug("Next battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(next3)
    logger.debug(next4)
    logger.debug(farm_array1)
    logger.debug(farm_array2)

    if farm_array2[2] < end_goal and "garuda" in next4:
        return 4
    if farm_array1[0] < end_goal and "raldo" in next1:
        return 1
    if farm_array1[1] < end_goal and "mi'ihen_fang" in next1:
        return 1
    if farm_array1[7] < end_goal and "white_element" in next1:
        return 1
    if farm_array2[3] < end_goal and "lamashtu" in next4:
        return 4
    if farm_array1[2] < end_goal and "thunder_flan" in next2:
        return 2
    if farm_array1[2] < end_goal and "thunder_flan" in next3:
        return 3
    if farm_array1[3] < end_goal and "ipiria" in next2:
        return 2
    if farm_array1[3] < end_goal and "ipiria" in next3:
        return 3
    if farm_array1[4] < end_goal and "floating_eye" in next2:
        return 2
    if farm_array1[4] < end_goal and "floating_eye" in next3:
        return 3
    if farm_array1[5] < end_goal and "dual_horn" in next2:
        return 2
    if farm_array1[5] < end_goal and "dual_horn" in next3:
        return 3
    if farm_array1[6] < end_goal and "vouivre" in next2:
        return 2
    if farm_array1[6] < end_goal and "vouivre" in next3:
        return 3
    if farm_array1[8] < end_goal and "bomb" in next2:
        return 2
    if farm_array1[8] < end_goal and "bomb" in next3:
        return 3

    logger.debug("Couldn't find a special case")
    if memory.main.get_map() == 128:
        return 6
    if memory.main.get_map() == 92:
        if memory.main.arena_farm_check(zone="miihen", end_goal=end_goal):
            return 5
        else:
            return 4
    if memory.main.get_map() == 79:
        return 3
    if memory.main.get_map() == 116:
        return 2
    return 1

def is_ne_equipped():
    memory.equipment.refresh_equipment()
    for i in range(7):
        if memory.equipment.equipped_armor_has_ability(char_num=i):
            return True
    return False

def miihen_farm(cap_num: int = 1):
    write_big_text("Miihen farm")
    navigate_to_airship_destination("Mi'ihen Highroad")
    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    pref_area = miihen_next(end_goal=cap_num)
    logger.debug(f"Next area: {pref_area}")
    farm_set_formation()

    checkpoint = 0
    last_cp = checkpoint
    while memory.main.get_map() not in [194, 374]:

        # Checkpoint notify
        if last_cp != checkpoint:
            logger.debug(f"miihen_farm Checkpoint {checkpoint}")
            last_cp = checkpoint
        if memory.main.user_control():
            if checkpoint == 92:
                FFXC.set_neutral()
                while memory.main.user_control():
                    xbox.tap_b()
                checkpoint = 144
            # Map changes
            if checkpoint == 2:
                memory.main.click_to_event_temple(4)
                checkpoint += 1
            if checkpoint == 8:
                memory.main.click_to_event_temple(0)
                checkpoint += 1
            if checkpoint in [62,63,64] and pref_area == 4:
                checkpoint = 301
            if checkpoint >= 300 and pref_area == 4 and is_ne_equipped():
                menu.remove_all_nea()
            if checkpoint == 18 and memory.main.get_map() == 116:
                checkpoint += 1
                
            # Map between Miihen and MRR
            elif checkpoint in [31, 42, 72] and memory.main.get_map() == 59:
                checkpoint += 1
            elif checkpoint in [38, 39] and memory.main.get_map() == 116:  # Area 2 map
                checkpoint = 40
            elif checkpoint in [50, 63] and memory.main.get_map() == 79:  # Clasko map
                checkpoint += 1
            elif checkpoint == 60 and memory.main.get_map() == 92:  # MRR lower map
                checkpoint += 1
            elif checkpoint == 79 and memory.main.get_map() == 116:  # Highroad
                checkpoint = 29

            # Save Sphere / Exit logic
            if checkpoint in [47, 61, 62, 63, 164] and pref_area in [8, 9]:
                if pref_area == 8:
                    save_sphere.touch_and_go()
                    pref_area = miihen_next(end_goal=cap_num)
                    logger.debug(f"Next area: {pref_area}")
                else:
                    return_to_airship()
                    check_plat_extras()

            # Farming logic
            elif checkpoint == 28 and pref_area == 1 and is_ne_equipped():
                if is_ne_equipped():
                    menu.remove_all_nea()
                miihen_next(end_goal=cap_num)
                logger.debug(f"Next area: {pref_area}")
            elif checkpoint in [31, 80] and pref_area == 1:  # Farm in area 1
                if is_ne_equipped():
                    menu.remove_all_nea()
                checkpoint = 29
            elif checkpoint == 42 and pref_area == 2:  # Farm in area 2
                if is_ne_equipped():
                    menu.remove_all_nea()
                checkpoint = 40
            elif checkpoint in [53, 60, 66] and pref_area == 3:  # Farm in area 3
                if is_ne_equipped():
                    menu.remove_all_nea()
                checkpoint -= 2
            elif checkpoint >= 300 and pref_area == 4:  # Farm in area 4
                if is_ne_equipped():
                    menu.remove_all_nea()
                checkpoint -= 2
            elif checkpoint == 33 and pref_area >= 3:  # Skip from zone 1 to zone >= 3
                checkpoint = 46
            elif checkpoint in [51, 52, 53] and pref_area <= 2:
                checkpoint = 72
            elif checkpoint == 77 and pref_area == 2:
                checkpoint = 34
            elif checkpoint == 77 and pref_area >= 3:
                checkpoint = 46
            elif checkpoint == 67 and pref_area >= 4:
                checkpoint = 59
            elif checkpoint in [48, 53] and pref_area >= 4 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint == 47 and pref_area == 1:
                checkpoint = 74
            elif checkpoint == 59 and pref_area in [4, 5] and is_ne_equipped():
                menu.remove_all_nea()
                miihen_next(end_goal=cap_num)
                logger.debug(f"Next area: {pref_area}")
            elif checkpoint in [63, 64] and pref_area in [1, 2] and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint in [32, 42, 73] and pref_area in [1, 2, 3] and is_ne_equipped():
                menu.remove_all_nea()
                miihen_next(end_goal=cap_num)
                logger.debug(f"Next area: {pref_area}")
            elif checkpoint == 151 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint == 69 and pref_area != 3 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)

            # Garuda late farming logic
            elif checkpoint in [61, 62, 63] and pref_area >= 5:
                checkpoint = 100
            elif checkpoint == 146 and pref_area == 5:
                checkpoint -= 2
                if is_ne_equipped():
                    menu.remove_all_nea()
                    miihen_next(end_goal=cap_num)
                    logger.debug(f"Next area: {pref_area}")
            elif checkpoint in [104, 146, 158]:
                FFXC.set_neutral()
                memory.main.click_to_event()
                checkpoint += 1
            elif (
                checkpoint > 99
                and checkpoint < 144
                and pref_area in [6, 8, 9]
                and not is_ne_equipped()
            ):
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint > 99 and checkpoint >= 144 and pref_area == 6 and is_ne_equipped():
                menu.remove_all_nea()
                miihen_next(end_goal=cap_num)
                logger.debug(f"Next area: {pref_area}")
            elif checkpoint == 150 and pref_area == 6:
                checkpoint -= 2
                if is_ne_equipped():
                    menu.remove_all_nea()
                    miihen_next(end_goal=cap_num)
                    logger.debug(f"Next area: {pref_area}")

            elif checkpoint in [148, 149, 150] and pref_area == 5:
                checkpoint = 90

            elif pathing.set_movement(MiihenFarm.execute(checkpoint)) is True:
                checkpoint += 1
                if checkpoint == 305:
                    if pref_area == 4:
                        checkpoint = 301
                    else:
                        checkpoint = 63
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                if (
                    get_encounter_id() == 78
                    and memory.main.arena_array()[34] == 10
                ):
                    battle.main.flee_all(wrap_up_battle=False)
                else:
                    battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    checkpoint = 0
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    pref_area = miihen_next(end_goal=cap_num)
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                logger.debug(f"Next area: {pref_area}")
                farm_set_formation()
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    check_plat_extras()


def djose_next(end_goal: int):
    next1 = rng_track.coming_battles(area="djose_highroad_(back_half)", battle_count=2)[
        0
    ]
    next2 = rng_track.coming_battles(area="moonflow_(south)", battle_count=2)[0]
    farm_array = memory.main.arena_farm_check(
        zone="djose", end_goal=end_goal, return_array=True
    )

    logger.debug("Next battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(farm_array)

    if memory.main.get_yuna_mp() < 30:
        return 3
    if farm_array[3] < end_goal and "simurgh" in next1:
        return 1
    if farm_array[6] < end_goal and "ochu" in next2:
        return 2
    if farm_array[4] < end_goal and "bite_bug" in next2:
        return 2
    if farm_array[4] < end_goal and "bite_bug" in next1:
        return 1
    if farm_array[5] < end_goal and "basilisk" in next1:
        return 1
    if farm_array[2] < end_goal and "snow_flan" in next1:
        return 1
    if farm_array[2] < end_goal and "snow_flan" in next2:
        return 2
    if farm_array[1] < end_goal and "garm" in next1:
        return 1
    if farm_array[1] < end_goal and "garm" in next2:
        return 2
    if farm_array[0] < end_goal and "bunyip_2" in next1:
        return 1
    if farm_array[0] < end_goal and "bunyip_2" in next2:
        return 2
    if memory.main.arena_farm_check(zone="djose", end_goal=end_goal):
        return 4
    logger.debug("Couldn't find a special case")
    return 1


def djose_farm(cap_num: int = 10):
    write_big_text("Djose farm")
    # air_ship_destination(dest_num=5)
    navigate_to_airship_destination("Mi'ihen Highroad")
    farm_set_formation()
    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    pref_area = djose_next(end_goal=cap_num)
    logger.debug(f"Next area: {pref_area}")
    farm_set_formation()

    checkpoint = 0
    last_cp = 0
    while memory.main.get_map() not in [194, 374]:
        if last_cp != checkpoint:
            logger.debug(f"Checkpoint {checkpoint}")
            last_cp = checkpoint
        if memory.main.user_control():
            # Map changes
            if checkpoint in [7, 27, 45] and memory.main.get_map() == 93:
                checkpoint += 1
            elif checkpoint == 24 and memory.main.get_map() == 75:
                checkpoint += 1
            elif checkpoint in [30, 39] and memory.main.get_map() == 76:
                checkpoint += 1
            elif checkpoint == 35 and memory.main.get_map() == 82:
                checkpoint += 1
            # Reset/End logic
            elif checkpoint == 37:
                if pref_area == 3:
                    save_sphere.touch_and_go()
                    checkpoint += 1
                else:
                    return_to_airship()
                    check_plat_extras()

            # Farming logic
            if pref_area in [3, 4] and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint in [21, 45] and pref_area == 1 and is_ne_equipped():
                menu.remove_all_nea()
            elif checkpoint == 25 and pref_area == 2 and is_ne_equipped():
                menu.remove_all_nea()
            elif checkpoint in [24, 28] and pref_area == 1:
                checkpoint = 22
            elif checkpoint == 27 and pref_area == 2:
                checkpoint -= 2
            elif checkpoint in [22, 23] and pref_area != 1:
                if pref_area == 2:
                    checkpoint = 24
                else:
                    checkpoint = 28
            elif checkpoint in [25, 26] and pref_area != 2:
                checkpoint = 27
            elif checkpoint == 47:
                checkpoint = 21

            elif pathing.set_movement(DjoseFarm.execute(checkpoint)) is True:
                checkpoint += 1
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                    if memory.main.get_map() == 93 and memory.main.get_coords()[1] < -200:
                        checkpoint = 9
                else:
                    FFXC.set_confirm()
                    pref_area = djose_next(end_goal=cap_num)
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                if memory.main.get_hp()[0] < 1100:
                    battle.main.heal_up(3)
                logger.debug(f"Next area: {pref_area}")
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    check_plat_extras()


def plains_next(end_goal: int):
    next1 = rng_track.coming_battles(
        area="thunder_plains_(north)_(1_stone)", battle_count=2
    )[0]
    next2 = rng_track.coming_battles(
        area="thunder_plains_(south)_(2_stones)", battle_count=2
    )[0]
    next3 = rng_track.coming_battles(
        area="thunder_plains_(south)_(3_stones)", battle_count=2
    )[0]
    farm_array = memory.main.arena_farm_check(
        zone="tplains", end_goal=end_goal, return_array=True
    )

    logger.debug("Next battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(next3)
    logger.debug(farm_array)

    if memory.main.get_yuna_mp() < 30:
        return 4
    if farm_array[5] < end_goal and "iron_giant" in next1:
        return 1
    if farm_array[5] < end_goal and "iron_giant" in next2:
        return 2
    if farm_array[6] < end_goal and "qactuar" in next1:
        return 1
    if farm_array[6] < end_goal and "qactuar" in next2:
        return 2
    if farm_array[1] < end_goal and "melusine" in next1:
        return 1
    if farm_array[1] < end_goal and "melusine" in next2:
        return 2
    if farm_array[7] < end_goal and "larva" in next1:
        return 1
    if farm_array[7] < end_goal and "larva" in next2:
        return 2
    if farm_array[4] < end_goal and "gold_element" in next1:
        return 1
    if farm_array[4] < end_goal and "gold_element" in next2:
        return 2
    if farm_array[2] < end_goal and "buer" in next1:
        return 1
    if farm_array[2] < end_goal and "buer" in next2:
        return 2
    if farm_array[3] < end_goal and "kusariqqu" in next1:
        return 1
    if farm_array[3] < end_goal and "kusariqqu" in next2:
        return 2
    if farm_array[0] < end_goal and "aerouge" in next1:
        return 1
    if farm_array[0] < end_goal and "aerouge" in next2:
        return 2
    if memory.main.get_yuna_mp() < 30:
        return 3
    if memory.main.arena_farm_check(zone="tplains", end_goal=end_goal):
        return 4
    logger.debug("Couldn't find a special case")
    if memory.main.get_map() == 162:
        return 1
    else:
        return 2


def t_plains(cap_num: int = 1, auto_haste: bool = False):
    write_big_text("Thunder Plains farm")
    write_custom_message(f"Nemesis stage 1 farm\nAuto-haste for Tidus\nFirst Strike for Rikku\n{game.state} {game.step}")
    # air_ship_destination(dest_num=8)
    navigate_to_airship_destination("Thunder Plains")
    if cap_num == 1:
        memory.main.update_formation(Tidus, Yuna, Lulu)
    else:
        # memory.main.update_formation(Tidus, Yuna, Auron)
        farm_set_formation()
    menu.remove_all_nea()
    memory.main.close_menu()
    pref_area = plains_next(end_goal=cap_num)
    logger.debug(f"Next area: {pref_area}")

    direction = "f"
    if pref_area == 1:
        target = [9, 10]
    else:
        target = [17, 18]
    last_map = memory.main.get_map()
    checkpoint = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if memory.main.dodge_lightning(game_vars.get_l_strike()):
                logger.debug("Strike!")
                game_vars.set_l_strike(memory.main.l_strike_count())
            if memory.main.get_map() != last_map:
                if direction == "f":
                    checkpoint += 2
                else:
                    checkpoint -= 2
                last_map = memory.main.get_map()
            elif direction == "f" and checkpoint > target[1]:
                direction = "b"
                checkpoint -= 1
            elif direction == "b" and checkpoint < target[0]:
                direction = "f"
                checkpoint += 1
            elif direction == "b" and checkpoint in [0, 1]:
                if pref_area == 3:
                    save_sphere.touch_and_go()
                    direction = "f"
                    pref_area = plains_next(end_goal=cap_num)
                    if pref_area == 1:
                        target = [9, 10]
                    elif pref_area == 2:
                        target = [17, 18]
                    else:
                        target = [0, 0]
                else:
                    return_to_airship()
                    check_plat_extras()
            elif checkpoint > 18:  # Safety, catchall
                direction = "b"
                checkpoint = 18

            elif checkpoint in [5, 6] and pref_area == 2:
                checkpoint = 14
            elif checkpoint == 14 and pref_area in [3, 4]:
                checkpoint = 5
            elif pathing.set_movement(ThunderPlainsFarm.execute(checkpoint)) is True:
                if direction == "f":
                    checkpoint += 1
                else:
                    checkpoint -= 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    checkpoint = 0
                    game_over_recover()
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    pref_area = plains_next(end_goal=cap_num)
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                battle.main.heal_up(3)
                # memory.main.update_formation(Tidus, Yuna, Auron)
                farm_set_formation()
                nemesis.menu.perform_next_grid()
                if pref_area == 1:
                    target = [9, 10]
                elif pref_area == 2:
                    target = [17, 18]
                else:
                    target = [0, 0]
                logger.debug(f"Next area:{pref_area}")
                memory.main.arena_farm_check(
                    zone="tPlains", end_goal=cap_num, report=True
                )
            elif memory.main.menu_open() or memory.main.diag_skip_possible():
                xbox.tap_b()
    logger.debug("End of Thunder Plains section")
    check_plat_extras()
    return memory.main.arena_farm_check(zone="tPlains", end_goal=cap_num, report=False)


def woods_next(end_goal: int):
    next1 = rng_track.coming_battles(area="lake_macalania", battle_count=2)[0]
    next2 = rng_track.coming_battles(area="macalania_woods", battle_count=2)[0]
    farm_array1 = memory.main.arena_farm_check(
        zone="maclake", end_goal=end_goal, return_array=True
    )
    farm_array2 = memory.main.arena_farm_check(
        zone="macwoods", end_goal=end_goal, return_array=True
    )

    logger.debug("Next battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(farm_array1)
    logger.debug(farm_array2)

    if memory.main.get_yuna_mp() < 30:
        return 4
    if farm_array2[4] < end_goal and "chimera" in next2:
        return 2
    if farm_array2[5] < end_goal and "xiphos" in next2:
        return 2
    if farm_array1[3] < end_goal and "evil_eye" in next1:
        return 1
    if farm_array1[0] < end_goal and "mafdet" in next1:
        return 1
    if memory.main.get_yuna_mp() < 30:
        return 3
    if memory.main.arena_farm_check(
        zone="maclake", end_goal=end_goal
    ) and memory.main.arena_farm_check(zone="macwoods", end_goal=end_goal):
        return 4
    logger.debug("Couldn't find a special case")
    return 2


def mac_woods(cap_num: int = 10):
    write_big_text("Woods farm")
    # air_ship_destination(dest_num=9)
    navigate_to_airship_destination("Macalania")
    menu.remove_all_nea()
    # memory.main.update_formation(Tidus, Yuna, Wakka)
    farm_set_formation()
    pref_area = woods_next(end_goal=cap_num)
    logger.debug(f"Next area: {pref_area}")

    direction = "f"
    if pref_area == 1:
        target = [4, 5]
    elif pref_area == 2:
        target = [13, 14]
    else:
        target = [10, 10]
    last_map = memory.main.get_map()
    checkpoint = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if memory.main.get_map() != last_map:
                if direction == "f":
                    checkpoint += 2
                else:
                    checkpoint -= 2
                last_map = memory.main.get_map()
            elif direction == "f" and checkpoint > target[1]:
                direction = "b"
                checkpoint -= 1
            elif direction == "b" and checkpoint < target[0]:
                direction = "f"
                checkpoint += 1
            elif pref_area in [3, 4] and checkpoint in target:
                return_to_airship()
                check_plat_extras()
            elif checkpoint > 18:  # Safety, catchall
                direction = "b"
                checkpoint = 18

            elif pathing.set_movement(MacFarm.execute(checkpoint)) is True:
                if direction == "f":
                    checkpoint += 1
                else:
                    checkpoint -= 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    # checkpoint = 0
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    pref_area = woods_next(end_goal=cap_num)
                while memory.main.battle_wrap_up_active():
                    pass
                FFXC.release_confirm()
                if pref_area == 1:
                    target = [4, 5]
                elif pref_area == 2:
                    target = [13, 14]
                else:
                    target = [10, 10]
                # memory.main.await_control()
                # memory.main.update_formation(Tidus, Yuna, Wakka)
                logger.debug(f"Next area: {pref_area}")
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    check_plat_extras()


def bikanel_next(end_goal: int):
    next1 = rng_track.coming_battles(area="sanubia_desert_(central)", battle_count=1)[0]
    next2 = rng_track.coming_battles(area="sanubia_desert_(ruins)", battle_count=1)[0]
    next3 = rng_track.coming_battles(area="sanubia_desert_(west)", battle_count=1)[0]
    farm_array = memory.main.arena_farm_check(
        zone="bikanel", end_goal=end_goal, return_array=True
    )

    logger.debug("Next three battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(next3)

    if memory.main.get_yuna_mp() < 30:
        return 4
    if farm_array[5] < end_goal and "cactuar" in next1:
        return 1
    if farm_array[5] < end_goal and "cactuar" in next2:
        return 2
    if farm_array[5] < end_goal and "cactuar" in next3:
        return 3
    if farm_array[4] < end_goal and "mushussu" in next1:
        return 1
    if farm_array[4] < end_goal and "mushussu" in next3:
        return 3
    if farm_array[3] < end_goal and "sand_worm" in next1:
        return 1
    if farm_array[3] < end_goal and "sand_worm" in next2:
        return 2
    if farm_array[3] < end_goal and "sand_worm" in next3:
        return 3
    if farm_array[2] < end_goal and "zu" in next1:
        return 1
    if farm_array[2] < end_goal and "zu" in next2:
        return 2
    if farm_array[2] < end_goal and "zu" in next3:
        return 3
    if farm_array[0] < end_goal and "sand_wolf" in next1:
        return 1
    if farm_array[0] < end_goal and "sand_wolf" in next2:
        return 2
    if farm_array[0] < end_goal and "sand_wolf" in next3:
        return 3
    if memory.main.arena_farm_check(zone="bikanel", end_goal=end_goal):
        return 4

    logger.debug("Could not find a desirable encounter.")
    if memory.main.get_map() == 138:
        return 3
    else:
        return 1  # Prefer zone 1 for remaining battles.


def bikanel(cap_num: int = 10):
    write_big_text("Desert farm (Star Wars probably)")
    # air_ship_destination(dest_num=10)
    navigate_to_airship_destination("Bikanel")
    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    pref_area = bikanel_next(end_goal=cap_num)
    logger.debug(f"Next area: {pref_area}")
    # memory.main.update_formation(Tidus, Wakka, Rikku)
    farm_set_formation()

    checkpoint = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            # NEA stuff
            if pref_area == 4 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint in [27, 28] and pref_area != 1:
                checkpoint = 29
            elif checkpoint in [28, 29, 30] and pref_area in [1, 2] and is_ne_equipped():
                menu.remove_all_nea()
                bikanel_next(end_goal=cap_num)
            elif checkpoint < 33 and pref_area == 3 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint in [34, 35] and pref_area == 3 and is_ne_equipped():
                menu.remove_all_nea()
                bikanel_next(end_goal=cap_num)
            elif checkpoint in [34, 35] and pref_area != 3 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                checkpoint = 36
            elif checkpoint == 40 and pref_area != 4:
                if is_ne_equipped():
                    menu.remove_all_nea()
                bikanel_next(end_goal=cap_num)
                if pref_area == 1:
                    checkpoint = 28
                else:
                    checkpoint = 29

            # Checkpoint updates
            if pref_area == 1 and checkpoint in [29, 30]:
                checkpoint -= 2
            elif pref_area == 2 and checkpoint == 31:
                checkpoint -= 2
            elif pref_area == 3 and checkpoint == 36:
                checkpoint -= 2
            # Skip running into the next area. Straight to save sphere.
            elif pref_area == 4 and checkpoint < 31:
                checkpoint = 40

            # Map changes:
            if checkpoint == 5 and memory.main.get_map() == 136:
                checkpoint += 1
            elif checkpoint in [22, 36] and memory.main.get_map() == 137:
                checkpoint += 1
            elif checkpoint == 33 and memory.main.get_map() == 138:
                checkpoint += 1
            elif checkpoint == 44:
                return_to_airship()
                check_plat_extras()

            # General pathing
            elif pathing.set_movement(BikanelFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    checkpoint = 0
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    memory.main.arena_farm_check(
                        zone="bikanel", end_goal=cap_num, report=True
                    )
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                    nemesis.menu.perform_next_grid()
                hp_check = memory.main.get_hp()
                if hp_check[0] < 800:
                    battle.main.heal_up(3)
                pref_area = bikanel_next(end_goal=cap_num)
                logger.debug(f"Next area: {pref_area}")
                # memory.main.update_formation(Tidus, Wakka, Rikku)
                farm_set_formation()
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    init_array = memory.equipment.check_ability(ability=0x8002)
    if init_array[2]:
        menu.equip_weapon(character=2, ability=0x8002)  # Initiative
        # memory.main.update_formation(Tidus, Wakka, Rikku)
    check_plat_extras()


def calm_next(end_goal: int, force_levels: int):
    next1 = rng_track.coming_battles(area="calm_lands_(south)", battle_count=1)[0]
    next2 = rng_track.coming_battles(
        area="calm_lands_(central-north-east)", battle_count=1
    )[0]
    next3 = rng_track.coming_battles(area="calm_lands_(north-west)", battle_count=1)[0]
    farm_array = memory.main.arena_farm_check(
        zone="calm", end_goal=end_goal, return_array=True
    )

    logger.debug("Next three battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(next3)

    if memory.main.get_yuna_mp() < 30:
        return 4
    if farm_array[4] < end_goal and "malboro" in next2:
        return 2
    if farm_array[4] < end_goal and "malboro" in next3:
        return 3
    if farm_array[0] < end_goal and "shred" in next1:
        return 1
    if farm_array[0] < end_goal and "shred" in next2:
        return 2
    if farm_array[0] < end_goal and "shred" in next3:
        return 3
    if farm_array[8] < end_goal and "anacondaur" in next1:
        return 1
    if farm_array[8] < end_goal and "anacondaur" in next2:
        return 2
    if farm_array[8] < end_goal and "anacondaur" in next3:
        return 3
    if farm_array[5] < end_goal and "ogre" in next1:
        return 1
    if farm_array[5] < end_goal and "ogre" in next2:
        return 2
    if farm_array[5] < end_goal and "ogre" in next3:
        return 3
    if farm_array[6] < end_goal and "chimera_brain" in next1:
        return 1
    if farm_array[6] < end_goal and "chimera_brain" in next2:
        return 2
    if farm_array[6] < end_goal and "chimera_brain" in next3:
        return 3
    if farm_array[7] < end_goal and "coeurl" in next1:
        return 1
    if farm_array[7] < end_goal and "coeurl" in next2:
        return 2
    if farm_array[7] < end_goal and "coeurl" in next3:
        return 3
    if memory.main.arena_farm_check(zone="calm", end_goal=end_goal):
        if memory.main.get_yuna_mp() < 30:
            return 9
        if force_levels > game_vars.nem_checkpoint_ap():
            logger.debug("Area complete, but need more levels")
            # Need extra AP to reach Quick Attack
            # Overdrive > AP gives us the most per kill.
            if len(next3) > len(next2) and len(next3) > len(next1):
                return 3
            if len(next1) > len(next2) and len(next1) > len(next3):
                return 1
            return 2
        return 9
    return 2


def calm(cap_num: int = 1, auto_haste=False, airship_return=True, force_levels=0):
    write_big_text("Calm Lands farm")
    # air_ship_destination(dest_num=12)
    navigate_to_airship_destination("Calm Lands")
    menu.remove_all_nea()
    # memory.main.update_formation(Tidus, Yuna, Auron)
    farm_set_formation()
    pref_area = calm_next(end_goal=cap_num, force_levels=force_levels)
    logger.debug(f"Next area: {pref_area}")

    checkpoint = 0
    last_rng = rng_array_from_index(index=0)[0]
    counter = 0
    while not memory.main.get_map() == 307:
        if memory.main.user_control():
            if last_rng != rng_array_from_index(index=0)[0]:
                last_rng = rng_array_from_index(index=0)[0]
                coords = memory.main.get_coords()
                logger.debug(f"RNG change: {last_rng} - [{coords[0]},{coords[1]}]")
            if pref_area == 9 and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)

            # logger.debug(round(pathing.distance_coords(CalmFarm.execute(checkpoint)), 2))
            counter += 1
            logger.debug(f"Counter: {counter}")

            if pref_area == 1 and checkpoint in [4, 5, 10]:
                checkpoint = 2
                if is_ne_equipped():
                    menu.remove_all_nea()
            elif pref_area in [2, 3, 4, 5, 6] and pref_area == 9:
                checkpoint = 10
            elif pref_area == 2 and checkpoint == 9:
                checkpoint = 4
                if is_ne_equipped():
                    menu.remove_all_nea()
            elif pref_area == 3 and checkpoint == 8:
                checkpoint = 6
                if is_ne_equipped():
                    menu.remove_all_nea()
            elif checkpoint in [6, 7] and pref_area != 3:
                checkpoint = 8
            elif checkpoint == 10:  # Ride the bird back to arena
                arena_return(checkpoint=1)

            elif pathing.set_movement(CalmFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Regular Calm Lands Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            allCounts = memory.main.arena_array()
            if memory.main.battle_active():
                if (
                    get_encounter_id() == 281
                    and game_vars.nem_checkpoint_ap() < 8
                ):
                    if min(allCounts[13], allCounts[19]) >= cap_num:
                        battle.main.flee_all(wrap_up_battle=False)
                    else:
                        results = battle_farm_all()
                elif (
                    get_encounter_id() == 283
                    and game_vars.nem_checkpoint_ap() < 8
                ):
                    if min(allCounts[4], allCounts[19], allCounts[33]) >= cap_num:
                        battle.main.flee_all(wrap_up_battle=False)
                    else:
                        results = battle_farm_all()
                elif (
                    get_encounter_id() == 284
                    and allCounts[33] >= cap_num
                    and game_vars.nem_checkpoint_ap() < 8
                ):
                    battle.main.flee_all(wrap_up_battle=False)
                else:
                    results = battle_farm_all()
                if not results:
                    logger.warning("Game Over occurred. Resetting checkpoint.")
                    checkpoint = 0
                    # game_over_recover()
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    pref_area = calm_next(end_goal=cap_num, force_levels=force_levels)
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                    nemesis.menu.perform_next_grid()
                # memory.main.update_formation(Tidus, Yuna, Auron)
                farm_set_formation()
                battle.main.heal_up(3)
                logger.debug(f"Next area: {pref_area}")
                memory.main.arena_farm_check(zone="calm", end_goal=cap_num, report=True)

            elif memory.main.menu_open() or memory.main.diag_skip_possible():
                xbox.tap_b()
    if airship_return:
        return_to_airship()
        check_plat_extras()
    if force_levels > game_vars.nem_checkpoint_ap():
        return False
    return memory.main.arena_farm_check(zone="calm", end_goal=cap_num, report=False)


def gagazet_next(end_goal: int,short:bool=True):
    next1 = rng_track.coming_battles(area="gagazet_(mountain)", battle_count=2)[0]
    next2 = rng_track.coming_battles(area="gagazet_(cave)", battle_count=2)[0]
    next3 = rng_track.coming_battles(area="zanarkand_(overpass)", battle_count=2)[0]
    next4 = rng_track.coming_battles(area="gagazet_(underwater)", battle_count=2)[0]
    farm_array = memory.main.arena_farm_check(
        zone="gagazet", end_goal=end_goal, return_array=True
    )
    write_custom_message(f"Side quest - catch swimmers\n{game.state} {game.step}")

    logger.debug("Next battles:")
    logger.debug(next1)
    logger.debug(next2)
    logger.debug(next3)
    logger.debug(next4)
    logger.debug(farm_array)

    if memory.main.get_yuna_mp() < 30:
        return 8
    if not short:
        if farm_array[0] < end_goal and "bandersnatch" in next2:
            return 2
        if farm_array[0] < end_goal and "bandersnatch" in next1:
            return 1
        if farm_array[9] < end_goal and "behemoth" in next2:
            return 2
        if farm_array[9] < end_goal and "behemoth" in next3:
            return 3
        if farm_array[1] < end_goal and "dark_flan" in next2:
            return 2
        if farm_array[1] < end_goal and "dark_flan" in next3:
            return 3
        if farm_array[10] < end_goal and "mandragora" in next2:
            return 2
        if farm_array[10] < end_goal and "mandragora" in next3:
            return 3
        if farm_array[6] < end_goal and "grendel" in next2:
            return 2
        if farm_array[6] < end_goal and "grendel" in next3:
            return 3
        if farm_array[2] < end_goal and "ahriman" in next2:
            return 2
        if farm_array[2] < end_goal and "ahriman" in next3:
            return 3
        if farm_array[7] < end_goal and "bashura" in next2:
            return 2
        if farm_array[7] < end_goal and "bashura" in next3:
            return 3
        if farm_array[11] < end_goal and "grenade" in next1:
            return 1
        if farm_array[3] < end_goal and "grat" in next1:
            return 1
    if farm_array[4] < end_goal and "achelous" in next4:
        return 4
    if farm_array[5] < end_goal and "maelspike" in next4:
        return 4
    if farm_array[8] < end_goal and "maelspike" in next4:
        return 4
    if farm_array[4] < end_goal and "splasher_3" in next4:
        return 4
    if short:
        if memory.main.arena_farm_check(zone="gagazet_short", end_goal=end_goal):
            return 9
    else:
        if memory.main.arena_farm_check(zone="gagazet", end_goal=end_goal):
            return 9
    logger.debug("Couldn't find a special case")
    if memory.main.get_map() == 225:
        return 3
    elif memory.main.get_map() == 244:
        return 1
    elif memory.main.get_map() == 310:
        return 4
    else:
        return 2


def gagazet(cap_num: int = 10,short:bool=True):
    if game_vars.platinum():
        grid_check_early()
    write_big_text("Gagazet farm")
    # air_ship_destination(dest_num=14)
    navigate_to_airship_destination("Gagazet")
    pref_area = gagazet_next(end_goal=cap_num,short=short)

    # Check if we need the extra Lv.4 key sphere. False == needed.
    if (
        memory.main.get_item_slot(84) == 255
        or memory.main.get_item_count_slot(memory.main.get_item_slot(84)) == 1
    ) and not game_vars.platinum():
        retrieved_sphere = False
    else:
        retrieved_sphere = True

    if pref_area == 4:
        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    else:
        menu.remove_all_nea()
    logger.debug(f"Next area: {pref_area}")

    last_cp = 0
    checkpoint = 0
    cp_forward = True
    while memory.main.get_map() not in [194, 374]:
        if last_cp != checkpoint:
            logger.debug(f"Checkpoint {checkpoint}")
            last_cp = checkpoint
        if memory.main.user_control():
            # Map changes
            if checkpoint == 9 and memory.main.get_map() == 310:
                checkpoint += 1
            elif checkpoint == 12 and memory.main.get_map() == 272:
                checkpoint += 1
            elif checkpoint in [23, 27] and memory.main.get_map() == 225:
                checkpoint = 24
            elif checkpoint == 26 and memory.main.get_map() == 313:
                checkpoint += 1
            elif checkpoint == 34 and memory.main.get_map() == 244:
                checkpoint += 1
            elif not retrieved_sphere and checkpoint in [35, 36, 37] and pref_area != 1:
                checkpoint = 44
            elif checkpoint == 37 and memory.main.get_map() == 259:
                checkpoint += 1
            if checkpoint in [20, 21, 22, 29, 30] and memory.main.get_map() == 259:
                if pref_area in [8, 9]:
                    checkpoint = 41
                else:
                    checkpoint = 1

            # Portal Combat
            if checkpoint == 2:
                logger.warning("Portal transportation (A)")
                while memory.main.get_map() == 259:
                    if memory.main.user_control():
                        logger.info("Stepping on portal.")
                        pathing.set_movement([70,120])
                    else:
                        FFXC.set_neutral()
                        memory.main.clear_portal_cursor()
                        if memory.main.diag_progress_flag() == 229:
                            if pref_area in [2, 4]:
                                while memory.main.portal_cursor() != 1:
                                    while memory.main.portal_cursor() != 1:
                                        logger.info(f"Cursor: {memory.main.portal_cursor()}, tar: 1")
                                        xbox.tap_down()
                                    memory.main.wait_frames(1)
                                while memory.main.get_map() == 259:
                                    logger.info("Cursor Confirm (A)")
                                    xbox.menu_b()
                                checkpoint = 3
                            else:
                                while memory.main.portal_cursor() != 3:
                                    while memory.main.portal_cursor() != 3:
                                        logger.info(f"Cursor: {memory.main.portal_cursor()}, tar: 3")
                                        xbox.tap_up()
                                while memory.main.get_map() == 259:
                                    logger.info("Cursor Confirm (B)")
                                    xbox.menu_b()
                                checkpoint = 22
                        
                logger.debug(f"Updated Checkpoint {checkpoint}")
            if checkpoint == 21:
                logger.warning("Portal transportation (B)")
                while memory.main.get_map() == 272:
                    if memory.main.user_control():
                        pathing.set_movement([100,-1040])
                    else:
                        FFXC.set_neutral()
                        if memory.main.diag_progress_flag() == 31:
                            while memory.main.portal_cursor() != 0:
                                while memory.main.portal_cursor() != 0:
                                    xbox.tap_down()
                                memory.main.wait_frames(1)
                            while memory.main.get_map() == 272:
                                xbox.menu_b()
                            if pref_area in [8, 9]:
                                checkpoint = 41
                            else:
                                checkpoint = 1
                logger.debug(f"Updated Checkpoint {checkpoint}")

            elif checkpoint == 29:
                logger.warning("Portal transportation (C)")
                speed = memory.main.get_game_speed()
                memory.main.set_game_speed(0)
                while memory.main.get_map() == 313:
                    if memory.main.user_control():
                        if pathing.distance_coords([115,40],use_raw_coords=True) < 15:
                            FFXC.set_neutral()
                            memory.main.wait_frames(9)
                            while pathing.distance_coords([115,40],use_raw_coords=True) > 15:
                                pathing.set_movement([115,40])
                                memory.main.wait_frames(4)
                                FFXC.set_neutral()
                                memory.main.wait_frames(4)
                            FFXC.set_movement(0,-1)
                            memory.main.wait_frames(4)
                            FFXC.set_neutral()
                            memory.main.wait_frames(4)
                            while memory.main.get_map() == 313:
                                xbox.menu_b()
                    else:
                        FFXC.set_neutral()
                if pref_area in [8, 9]:
                    checkpoint = 41
                else:
                    checkpoint = 1
                logger.debug(f"Updated Checkpoint {checkpoint}")
                memory.main.set_game_speed(speed)

            # Branches, decisions
            if checkpoint in [0, 1] and pref_area == 1:  # Straight to mountain path
                checkpoint = 30
            elif checkpoint == 40 and pref_area not in [8, 9]:
                checkpoint = 1
            elif pref_area == 1 and checkpoint == 37:
                checkpoint -= 2
            elif pref_area == 2 and checkpoint in [4, 20]:
                checkpoint = 18
            elif pref_area == 3 and checkpoint == 26:
                checkpoint -= 2
            elif pref_area == 4 and checkpoint == 12:
                checkpoint -= 2

            # Escapes for moving onward
            if checkpoint in [35, 36] and pref_area != 1:
                checkpoint = 37
            elif checkpoint in [18, 19] and pref_area != 2:
                if pref_area == 4:
                    checkpoint = 3
                else:
                    checkpoint = 20
            elif checkpoint in [24, 25] and pref_area != 3:
                checkpoint = 26
            elif checkpoint in [10, 11] and pref_area != 4:
                checkpoint = 12

            # NEA decisions
            if checkpoint in [7, 19, 23, 33] and is_ne_equipped():
                menu.remove_all_nea()
            elif checkpoint == 15 and pref_area != 2 and not is_ne_equipped():
                # No need to re-equip while coming back from swimming
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint in [4, 55] and not is_ne_equipped():
                menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
            elif checkpoint == 44:
                if cp_forward and not is_ne_equipped():
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                elif not cp_forward and is_ne_equipped():
                    menu.remove_all_nea()
                    checkpoint = 35  # back on track
                    cp_forward = True  # back on track

            # Opening chest
            if checkpoint == 78:
                memory.main.click_to_event_temple(1)
                cp_forward = False
                retrieved_sphere = True
                checkpoint -= 1

            # End decisions
            if checkpoint == 43:
                if pref_area == 8:
                    save_sphere.touch_and_go()
                    checkpoint = 0
                else:
                    return_to_airship()
                    check_plat_extras()
            elif pathing.set_movement(GagazetFarm.execute(checkpoint)) is True:
                if cp_forward:
                    checkpoint += 1
                else:
                    checkpoint -= 1
        else:
            FFXC.set_neutral()
            if checkpoint in [20,21,28,29]:
                xbox.tap_b()
            if memory.main.battle_active():
                battle_farm_all()
                if memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    game_over_recover()
                    checkpoint = 0
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                else:
                    FFXC.set_confirm()
                    pref_area = gagazet_next(end_goal=cap_num,short=short)
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                    nemesis.menu.perform_next_grid()
                logger.debug(f"Next area: {pref_area}")
            #elif memory.main.menu_open() or memory.main.diag_skip_possible():
            #    xbox.tap_b()
    logger.debug("Done with Swimmers, now ready for Path")


def fayth_next(endGoal: int):
    next1 = rng_track.coming_battles(area="cave_(white_zone)", battle_count=1)[0]
    next2 = rng_track.coming_battles(area="cave_(green_zone)", battle_count=1)[0]
    farm_array = memory.main.arena_farm_check(
        zone="stolenfayth", end_goal=endGoal, return_array=True
    )

    logger.debug("Next battles:")
    logger.debug(f"green: {next2}")
    logger.debug(f"white: {next1}")
    logger.debug(f"zone: {farm_array}")

    if farm_array[8] < endGoal and "tonberry" in next2:
        return 2
    if farm_array[4] < endGoal and "nidhogg" in next1:
        return 1
    if farm_array[4] < endGoal and "nidhogg" in next2:
        return 2
    if farm_array[7] < endGoal and "thorn" in next1:
        return 1
    if farm_array[2] < endGoal and "ghost" in next1:
        return 1
    if farm_array[2] < endGoal and "ghost" in next2:
        return 2
    if farm_array[3] < endGoal and "valaha" in next1:
        return 1
    if farm_array[3] < endGoal and "valaha" in next2:
        return 2
    if farm_array[0] < endGoal and "imp" in next1:
        return 1
    if farm_array[0] < endGoal and "imp" in next2:
        return 2
    if farm_array[1] < endGoal and "yowie" in next1:
        return 1
    if farm_array[1] < endGoal and "yowie" in next2:
        return 2
    if "coeurl" in next1:
        return 1
    if "coeurl" in next2:
        return 2
    if "malboro" in next1:
        return 1
    if "malboro" in next2:
        return 2
    if "magic_urn" in next1:  # Try to avoid urn
        return 2
    if "magic_urn" in next2:  # Try to avoid urn
        return 1
    if memory.main.arena_farm_check(zone="stolenfayth", end_goal=endGoal):
        return 4

    logger.debug("Could not find a desirable encounter.")
    return 1

def stolen_fayth_cave(cap_num: int = 10, just_yojimbo: bool = False):
    if game_vars.yojimbo_unlocked() and just_yojimbo:
        logger.warning("Yojimbo already unlocked. Returning.")
        return

    if just_yojimbo:
        write_big_text("Unlocking Yojimbo")
    else:
        write_big_text("Sunken Cave farm")
    # rin_equip_dump(stock_downs=True)
    # if just_yojimbo and not (
    #     game_vars.yojimbo_unlocked() or memory.main.get_gil_value() < 550000
    # ):
    #     check_plat_extras()
    #     return

    navigate_to_airship_destination("Gagazet")
    farm_set_formation()

    if not is_ne_equipped():
        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)

    pref_area = fayth_next(endGoal=cap_num)
    logger.debug(f"Next area: {pref_area}")

    checkpoint = 0
    restore_mp = False
    direction = 'f'
    save_sphere_cp = 48
    get_primer = bool(just_yojimbo)

    while memory.main.get_map() not in [194, 374]:

        if memory.main.user_control():
            # --- 1. Map Entry & Transition Edge Cases ---
            if checkpoint == 0 and memory.main.get_map() == 56:
                checkpoint = 21
                direction = 'f'
                pref_area = fayth_next(endGoal=cap_num)
                logger.debug(f"Entered cave directly. Next area: {pref_area}")
                continue
            elif checkpoint == 19 and memory.main.get_map() == 56:
                checkpoint = 21
                continue
            elif checkpoint in [5, 14, 60]:
                memory.main.click_to_event_temple(4)
                checkpoint += 1
                continue

            # --- 2. Edge Case: Restore MP at Save Sphere (Checkpoint 48) ---
            if restore_mp or pref_area == 4:
                if not is_ne_equipped():
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                    continue

                if checkpoint == save_sphere_cp:
                    if pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                        if pref_area == 4:
                            return_to_airship()
                            return
                        save_sphere.touch_and_go()
                        restore_mp = False
                        pref_area = fayth_next(endGoal=cap_num)
                        target_zone = YojimboFarm.get_nearest_zone(checkpoint, pref_area)
                        z_start, z_end = target_zone["range"]
                        if checkpoint < z_start:
                            direction = 'f'
                        elif checkpoint > z_end:
                            direction = 'b'
                        else:
                            direction = 'b' if checkpoint >= z_end else 'f'
                        logger.debug(
                            f"MP restored. Next area: {pref_area} -> "
                            f"{target_zone['name']} ({z_start}-{z_end}), dir: {direction}"
                        )
                else:
                    direction = 'f' if checkpoint < save_sphere_cp else 'b'
                    if pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                        checkpoint += 1 if direction == 'f' else -1
                        logger.debug(
                            f"Restore MP -> CP {checkpoint} (dir: {direction})"
                        )
                continue

            # --- 3. Edge Case: Yojimbo / Farming Complete ---
            if just_yojimbo:
                if checkpoint < 53 and not is_ne_equipped():
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                    continue

                if get_primer and checkpoint == 46:
                    pathing.primer()
                    checkpoint += 1
                    continue
                elif checkpoint in [53, 54]:  # Glyph and Yojimbo
                    while memory.main.get_map() != 283:
                        if memory.main.user_control():
                            logger.warning(f"Glyph to Fayth room: {checkpoint}")
                            while not pathing.set_movement([93, 1958]):
                                pass
                            FFXC.set_neutral()
                            memory.main.wait_frames(5)
                            FFXC.set_movement(0, 1)
                            memory.main.wait_frames(2)
                            FFXC.set_neutral()
                            memory.main.wait_frames(5)
                            xbox.tap_b()
                            memory.main.wait_frames(5)
                    logger.debug("Now in Yojimbo Fayth room.")
                    yojimbo_dialog()
                    checkpoint = 55
                    logger.warning(f"Yojimbo update (C): {checkpoint}")
                    continue
                elif checkpoint == 58:
                    memory.main.preferred_game_speed()
                    return_to_airship()
                    # check_plat_extras()
                    return

                if pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                    checkpoint += 1
                continue

            # --- 4. Nearest Zone Routing & Buffered Oscillation ---
            target_zone = YojimboFarm.get_nearest_zone(checkpoint, pref_area)
            zone_start, zone_end = target_zone["range"]

            if pref_area == 4:
                # Returning to airship! We're done here!
                if checkpoint in [17,48,49,58]:
                    return_to_airship()
                    # check_plat_extras()
                    return
                elif checkpoint > 49 and direction == 'f':
                    direction = 'b'
                elif checkpoint > 35 and direction == 'b':
                    direction = 'f'
                elif checkpoint > 17 and direction == 'f':
                    direction = 'b'
                elif direction == 'b':
                    direction = 'f'

                
            elif checkpoint < zone_start - 2:
                # Far ahead of zone: travel forward with NEA equipped
                direction = 'f'
                if not is_ne_equipped():
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                    continue
            elif checkpoint > zone_end + 2:
                # Far past zone: travel backward with NEA equipped
                direction = 'b'
                if not is_ne_equipped():
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                    continue
            elif checkpoint == zone_start - 1:
                # 1 checkpoint before zone: reverse direction without forcing NEA
                direction = 'f'
            elif checkpoint == zone_end + 1:
                # 1 checkpoint past zone: reverse direction without forcing NEA
                direction = 'b'
            else:
                # Inside [zone_start, zone_end]: unequip NEA and bounce within bounds
                if is_ne_equipped():
                    menu.remove_all_nea()
                    continue
                if checkpoint <= zone_start:
                    direction = 'f'
                elif checkpoint >= zone_end:
                    direction = 'b'

            if pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                checkpoint += 1 if direction == 'f' else -1
                logger.debug(
                    f"Zone: {target_zone['name']} | CP: {checkpoint} | Dir: {direction}"
                )

        # --- 5. Battle & Menu Handling (No User Control) ---
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                if checkpoint in range(49, 51) and (just_yojimbo or pref_area == 4):
                    checkpoint = 52
                    memory.main.set_game_speed(0)

                if get_encounter_id() in [321, 329]:
                    battle.main.flee_all(wrap_up_battle=False)
                elif (
                    get_encounter_id() == 327
                    and memory.main.arena_farm_check(
                        zone="justtonberry", end_goal=cap_num, report=False
                    )
                ):
                    battle.main.flee_all(wrap_up_battle=False)
                elif get_encounter_id() == 322:
                    while not memory.main.battle_wrap_up_active():
                        if memory.main.turn_ready():
                            if Tidus.is_turn() or Yuna.is_turn():
                                CurrentPlayer().attack()
                            elif screen.faint_check() >= 1:
                                battle.main.revive()
                            elif not Yuna.active():
                                battle.main.buddy_swap(Yuna)
                            else:
                                CurrentPlayer().defend()
                        elif memory.main.game_over():
                            game_over_recover()
                            checkpoint = 1
                            break
                else:
                    if not battle_farm_all(fayth_cave=True, lulu_xp=False):
                        logger.warning("Game Over occurred. Resetting this area.")
                        game_over_recover()
                        checkpoint = 0
                        fayth_grid_start = game_vars.nem_checkpoint_ap()
                        game_vars.set_nem_checkpoint_ap(fayth_grid_start)

                if memory.main.battle_wrap_up_active():
                    FFXC.set_confirm()
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                    nemesis.menu.perform_next_grid()
                elif memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    checkpoint = 0
                    game_over_recover()
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)

                hp_check = memory.main.get_hp()
                if not just_yojimbo:
                    for i in range(7):
                        if hp_check[i] == 1:
                            restore_mp = True
                    if hp_check[0] < 795 and not restore_mp:
                        if Yuna.mp() < 20:
                            restore_mp = True
                        else:
                            battle.main.heal_up(3)

                    farm_set_formation()
                    if restore_mp:
                        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)

                    pref_area = fayth_next(endGoal=cap_num)
                    logger.debug(f"Next area: {pref_area}")


def stolen_fayth_cave_old(cap_num: int = 10, just_yojimbo:bool=False):
    if game_vars.yojimbo_unlocked() and just_yojimbo:
        logger.warning("Yojimbo already unlocked. Returning.")
        return
    write_big_text("Sunken Cave farm")
    rin_equip_dump(stock_downs=True)
    # air_ship_destination(dest_num=14)
    navigate_to_airship_destination("Gagazet")
    # memory.main.update_formation(Tidus, Yuna, Wakka)
    farm_set_formation()
    
    if not is_ne_equipped():
        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    pref_area = fayth_next(endGoal=cap_num)
    logger.debug(f"Next area: {pref_area}")

    checkpoint = 0
    restore_mp = False
    direction = 'f'
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if restore_mp:
                if not is_ne_equipped():
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                elif pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                    checkpoint += 1
                    logger.debug(f"Restore MP Checkpoint {checkpoint}")
                    if checkpoint >= 48:
                        save_sphere.touch_and_go()
                        direction = 'b'
                        restore_mp = False
                        checkpoint = 47
            else:
                if checkpoint == 0 and memory.main.get_map() == 56:
                    checkpoint = 21
                    menu.remove_all_nea()
                    direction = 'f'
                    pref_area = fayth_next(endGoal=cap_num)
                    logger.debug(f"Next area: {pref_area}")
                if pref_area == 4 and checkpoint in [25, 26, 27, 28] and is_ne_equipped() and not just_yojimbo:
                    checkpoint = 29
                    # memory.main.update_formation(Tidus, Yuna, Wakka)
                    farm_set_formation()
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                elif pref_area in [1, 2, 3] and checkpoint in [25, 27] and is_ne_equipped() and not just_yojimbo:
                    menu.remove_all_nea()
                    direction = 'f'
                elif checkpoint in [5, 14, 59]:
                    memory.main.click_to_event_temple(4)
                    checkpoint += 1
                elif checkpoint == 19 and memory.main.get_map() == 56:
                    checkpoint = 21
                elif pref_area == 1 and checkpoint in [27, 28, 29] and not just_yojimbo:
                    checkpoint = 25
                    if not restore_mp and not is_ne_equipped():
                        menu.remove_all_nea()
                        direction = 'f'
                elif pref_area == 2 and checkpoint == 25 and not just_yojimbo:
                    checkpoint = 26
                elif pref_area == 2 and checkpoint == 30 and not just_yojimbo:
                    checkpoint = 28
                    if not restore_mp and not is_ne_equipped():
                        menu.remove_all_nea()
                        direction = 'f'
                elif checkpoint == 48 and not just_yojimbo and (
                    game_vars.yojimbo_unlocked() or
                    memory.main.get_gil_value() < 550000
                ):
                    return_to_airship()
                    check_plat_extras()
                elif checkpoint in [52, 53]:  # Glyph and Yojimbo
                    logger.warning(f"Glyph to Fayth room: {checkpoint}")
                    FFXC.set_neutral()
                    memory.main.wait_frames(5)
                    FFXC.set_movement(0, 1)
                    memory.main.wait_frames(2)
                    FFXC.set_neutral()
                    memory.main.wait_frames(5)
                    xbox.tap_b()
                    memory.main.wait_frames(5)
                    logger.warning("Yojimbo (3)")
                    yojimbo_dialog()
                    checkpoint = 54
                    logger.warning(f"Yojimbo update (C): {checkpoint}")
                elif checkpoint == 55:  # Back to entrance
                    logger.warning(f"Glyph to entrance: {checkpoint}")
                    FFXC.set_neutral()
                    memory.main.wait_frames(5)
                    FFXC.set_movement(0, -1)
                    memory.main.wait_frames(2)
                    FFXC.set_neutral()
                    memory.main.wait_frames(5)
                    xbox.tap_b()
                    memory.main.wait_frames(5)
                    checkpoint += 1
                elif checkpoint == 62:
                    memory.main.preferred_game_speed()
                    return_to_airship()
                    check_plat_extras()
                elif pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                    if direction == 'f':
                        checkpoint += 1
                    else:
                        checkpoint -= 1
                    if direction == 'f' and checkpoint >= 30 and not restore_mp and not just_yojimbo:
                        direction = 'b'
                    logger.debug(f"Checkpoint {checkpoint} | {direction} | {is_ne_equipped()} | {restore_mp} | {just_yojimbo}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                if checkpoint in range(48,51):
                    checkpoint = 51
                    memory.main.set_game_speed(0)
                if get_encounter_id() in [321, 329]:
                    # Do not engage the jar boys.
                    battle.main.flee_all(wrap_up_battle=False)
                elif (
                    get_encounter_id() == 327
                    and memory.main.arena_farm_check(
                        zone="justtonberry", end_goal=cap_num, report=False
                    )
                ):
                    # No need to die extra times on tonberries.
                    battle.main.flee_all(wrap_up_battle=False)
                elif get_encounter_id() == 322:
                    while not memory.main.battle_wrap_up_active():
                        if memory.main.turn_ready():
                            CurrentPlayer().attack()
                        elif memory.main.game_over():
                            game_over_recover()
                            # while memory.main.get_map() != 23:
                            #     xbox.tap_b()
                            # new_game(gamestate="Nem_Farm")
                            # load_game.load_save_num(0)
                            checkpoint = 1
                            break
                else:
                    if not battle_farm_all(fayth_cave=True, lulu_xp=False):
                        logger.warning("Game Over occurred. Resetting this area.")
                        game_over_recover()
                        checkpoint = 0
                        fayth_grid_start = game_vars.nem_checkpoint_ap()
                        game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                if memory.main.battle_wrap_up_active():
                    FFXC.set_confirm()
                    pref_area = fayth_next(endGoal=cap_num)
                    while memory.main.battle_wrap_up_active():
                        pass
                    FFXC.release_confirm()
                    nemesis.menu.perform_next_grid()
                elif memory.main.game_over():
                    logger.warning("Game Over occurred. Resetting this area.")
                    checkpoint = 0
                    game_over_recover()
                    fayth_grid_start = game_vars.nem_checkpoint_ap()
                    game_vars.set_nem_checkpoint_ap(fayth_grid_start)
                hp_check = memory.main.get_hp()
                if hp_check[0] < 795:
                    if Yuna.mp() < 20:
                        restore_mp = True
                    else:
                        battle.main.heal_up(3)
                farm_set_formation()
                if restore_mp:
                    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                pref_area = fayth_next(endGoal=cap_num)
                logger.debug(f"Next area: {pref_area}")

    # memory.main.update_formation(Tidus, Wakka, Rikku)
    farm_set_formation()
    check_plat_extras()


def inside_sin(cap_num: int = 10):
    write_big_text("Sin farm")
    rin_equip_dump(stock_downs=True)
    # air_ship_destination(dest_num=0)
    navigate_to_airship_destination("Sin")
    menu.remove_all_nea()

    while memory.main.get_map() != 203:
        FFXC.set_movement(0, -1)
    FFXC.set_neutral()

    checkpoint = 0
    last_reported_second = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            # Checkpoint report
            current_second = int(time.time())
            if current_second != last_reported_second:
                logger.debug(f"DEBUG: Checkpoint: {checkpoint} | Map: {memory.main.get_map()}")
                last_reported_second = current_second

            # Events
            if memory.main.get_map() == 296:  # Seymour battle
                logger.debug("We've reached the Seymour screen.")
                # memory.main.update_formation(Tidus, Yuna, Lulu)
                farm_set_formation()
                FFXC.set_movement(0, 1)
                memory.main.await_event()
                FFXC.set_neutral()
                battle.boss.omnis()
                memory.main.click_to_control()
                # memory.main.update_formation(Tidus, Wakka, Rikku)
                farm_set_formation()

            # End of first area logic
            elif memory.main.arena_farm_check(
                zone="sin1", end_goal=cap_num, report=False
            ) and checkpoint in [40, 41]:
                checkpoint = 42
            elif checkpoint == 42 and not memory.main.arena_farm_check(
                zone="sin1", end_goal=cap_num, report=False
            ):
                checkpoint -= 2
                logger.debug(f"Checkpoint {checkpoint}")
            elif checkpoint < 41 and memory.main.get_map() == 204:
                checkpoint = 41

            # End of second area logic
            elif (
                memory.main.arena_farm_check(
                    zone="sin2", end_goal=cap_num, report=False
                )
                and checkpoint < 67
            ):
                checkpoint = 67
            elif checkpoint == 67 and not memory.main.arena_farm_check(
                zone="sin2", end_goal=cap_num, report=False
            ):
                checkpoint -= 2
                logger.debug(f"Checkpoint {checkpoint}")
            elif checkpoint < 68 and memory.main.get_map() == 327:
                checkpoint = 68
            elif checkpoint == 69:
                return_to_airship()
                check_plat_extras()
            elif (
                checkpoint >= 65 and memory.main.get_tidus_mp() < 20
            ):  # Tidus low on MP
                pathing.set_movement([550, 485])
                memory.main.await_event()
                FFXC.set_neutral()
                memory.main.wait_frames(3)
                memory.main.await_control()
                save_sphere.touch_and_go()
                pathing.set_movement([-200, -525])
                memory.main.await_event()
                FFXC.set_neutral()
                checkpoint = 66

            # General Pathing
            elif pathing.set_movement(SinFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                screen.await_turn()
                advanced_battle_logic()
                FFXC.set_confirm()
                if checkpoint < 40:
                    memory.main.arena_farm_check(
                        zone="sin1", end_goal=cap_num, report=True
                    )
                else:
                    memory.main.arena_farm_check(
                        zone="sin2", end_goal=cap_num, report=True
                    )
                while memory.main.battle_wrap_up_active():
                    pass
                FFXC.release_confirm()
            elif memory.main.menu_open():
                xbox.tap_b()
    check_plat_extras()


def omega_ruins(cap_num: int = 10):
    write_big_text("Omega farm")
    rin_equip_dump(stock_downs=True)
    menu.remove_all_nea()

    # air_ship_destination(dest_num=13, force_omega=True)
    navigate_to_airship_destination("Omega")

    checkpoint = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if (
                memory.main.arena_farm_check(
                    zone="omega", end_goal=cap_num, report=False
                )
                and checkpoint < 2
            ):
                checkpoint = 2
            elif checkpoint == 2 and not memory.main.arena_farm_check(
                zone="omega", end_goal=cap_num, report=False
            ):
                checkpoint -= 2
                logger.debug(f"Checkpoint {checkpoint}")
            elif memory.main.get_tidus_mp() < 20:
                save_sphere.touch_and_go()
            elif checkpoint == 3:
                return_to_airship()
                check_plat_extras()
            elif pathing.set_movement(OmegaFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                advanced_battle_logic()
                FFXC.set_confirm()
                memory.main.arena_farm_check(
                    zone="omega", end_goal=cap_num, report=True
                )
                memory.main.click_to_control()
            elif memory.main.diag_skip_possible() or memory.main.menu_open():
                xbox.tap_b()
    check_plat_extras()


def get_equipment(equip=True):
    memory.main.wait_frames(20)
    xbox.tap_b()
    memory.main.wait_frames(5)
    xbox.tap_up()
    xbox.tap_b()
    memory.main.wait_frames(5)
    if equip is True:
        xbox.tap_up()
    xbox.tap_b()  # Equip weapon for Rikku
    memory.main.wait_frames(5)


def other_stuff():
    arena_npc()
    xbox.tap_b()
    return_to_airship()
    check_plat_extras()


def wantz_shop(wantz_purchase:int=1):
    write_big_text("Wantz shop")
    logger.debug("Mark 1")
    while memory.main.diag_progress_flag() != 79:
        xbox.tap_confirm()
    logger.debug("Mark 2")
    while memory.main.shop_menu_dialogue_row() != 1:
        logger.debug(f"Mark 3 | {memory.main.shop_menu_dialogue_row()}")
        while memory.main.shop_menu_dialogue_row() != 1:
            logger.debug(f"Mark 4 | {memory.main.shop_menu_dialogue_row()}")
            xbox.tap_down()
        memory.main.wait_frames(2)
    xbox.tap_confirm()
    memory.main.wait_frames(3)
    logger.debug(f"Mark 5 | {memory.main.shop_menu_dialogue_row()}")
    menu.buy_weapon(location=5, equip=True)
    menu.buy_weapon(location=6, equip=True)
    menu.buy_weapon(location=7, equip=True)
    
    memory.main.close_menu()

    return


def Macalania_pass(approach:str="wantz", wantz_purchase:int = 1):
    # air_ship_destination(dest_num=9)
    navigate_to_airship_destination("Macalania")
    memory.main.click_to_control()
    memory.equipment.check_nea_armor()
    if game_vars.ne_armor() != 255:
        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    else:
        memory.main.set_encounter_rate(0)
    
    # Inside Rin travel agency
    while not pathing.set_movement([-3,-54]):
        pass
    while memory.main.user_control():
        pathing.set_movement([-3,-154])
    memory.main.click_to_control()
    
    # Lake Macalania
    path = [
        [79,-27],
        [129,0],
        [168,60]
    ]
    for i in range(len(path)):
        while not pathing.set_movement(path[i]):
            pass
    while memory.main.user_control():
        pathing.set_movement([210,120])
    
    # Spherimorph junction
    path = [
        [19,-32],
        [94,-59],
        [168,-6]
    ]
    for i in range(len(path)):
        while not pathing.set_movement(path[i]):
            pass
    while memory.main.user_control():
        pathing.set_movement([300,60])
    
    
    # Shining path north
    path = [
        [-900,185],
        [-872,178],
        [-633,-59]
    ]
    for i in range(len(path)):
        while not pathing.set_movement(path[i]):
            pass
    while memory.main.user_control():
        FFXC.set_movement(-1,1)
        
    # Shining path south
    path = [
        [-105,18],
        [-3,-30]
    ]
    for i in range(len(path)):
        while not pathing.set_movement(path[i]):
            pass
    while memory.main.user_control():
        FFXC.set_movement(-1,0)

    # Macalania entrance area.
    if approach.lower() == "family":
        path = [
            [53,-9],
            [109,-1],
            [181,35],  # Base of shining path
            [277,27],
            [261,61]
        ]
        actor = 8234
    elif approach.lower() == "wantz":
        path = [
            [53,-9],
            [109,-1],
            [181,35],  # Base of shining path
            [239,-4],
            [448,-7],
            [594,39],
            [613,32]
        ]
        actor = 8413
    else:
        path = [
            [53,-9],
            [109,-1],
            [181,35],  # Base of shining path
            [239,-4]
        ]
        actor = 9999
    for i in range(len(path)):
        while not pathing.set_movement(path[i]):
            pass
    
    if approach.lower() == "family":
        index = memory.main.actor_index(actor_num=actor)
        logger.debug(index)
        if index == 255:
            logger.warning("Celestial mirror already unlocked.")
            return_to_airship()
        else:
            #memory.main.check_near_actors(wait_results=True)
            pathing.approach_actor_by_id(actor)
            from area.chocobos import upgrade_mirror
            upgrade_mirror(to_airship=True, skip_approach=True)
    elif approach.lower() == "wantz":
        pathing.approach_actor_by_id(actor)
        FFXC.set_neutral()
        wantz_shop(wantz_purchase=wantz_purchase)
        for i in range(len(path)-1, 3, -1):
            while not pathing.set_movement(path[i]):
                pass
        return_to_airship()
    else:
        # Unexpected path, return to airship.
        return_to_airship()

def final_push_updates(stage=0):
    if stage == 0:
        write_custom_message(f"Final Preparations\nFirst to get the cloudy mirror\n{game.state} {game.step}")
    if stage == 1:
        write_custom_message(f"Final Preparations\nSecond, unlock celestial mirror\n{game.state} {game.step}")
    if stage == 2:
        write_custom_message(f"Final Preparations\nThird, chocobo race.\nMust get a time of 0:00\n{game.state} {game.step}")
    if stage == 3:
        write_custom_message(f"Final Preparations\nNow upgrade Tidus's celestial weapon.\n{game.state} {game.step}")
    if stage == 4:
        write_custom_message(f"Preparations\nFinish equipment prep.\n{game.state} {game.step}")
    if stage == 5:
        write_custom_message(f"Now ready for\nMonster Arena battles!")

def check_plat_extras():
    perform = False
    early = True
    if game_vars.platinum():
        memory.main.await_control()
        if game.state == "Nem_Farm":
            perform = True
        elif game.state == "platinum":
            if game.step >= 4:
                perform = True
                early = False
            elif game.step >= 2:
                perform = True
    logger.warning(f"Perform next grid: {perform} | {early}")
    if perform:
        if early:
            grid_check_early()
        else:
            grid_check()
        next_blitzball()

def beef_up():
    nemesis.menu.auron_beef_up()