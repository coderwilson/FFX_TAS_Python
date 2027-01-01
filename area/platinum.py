import logging

import battle.main
import screen
import logs
import memory.get
import memory.main
from memory.equipment import equipped_weapon_has_ability
from memory.unlocks import (
    has_ability_unlocked, 
    od_mode_unlocks, 
    od_mode_current
)
import memory.equipment
from menu import open_grid, equip_armor
import memory.sphere_grid
import menu
import pathing
import save_sphere
import vars
import xbox
import blitzball.blitz_main
from players import (
    Auron, 
    CurrentPlayer, 
    Rikku, 
    Tidus, 
    Yuna, 
    Wakka,
    Kimahri,
    Lulu
)
import area.boats
import reset
import area.dream_zan
import load_game
import area.chocobos
from json_ai_files.write_seed import write_big_text, current_big_text
from nemesis.arena_battles import (
    yojimbo_battle,
    recharge_overdrives_overworld,
    juggernaut_farm,
    mdef_farm,
    restock_downs,
    basic_quick_attacks,
    zan_ready,
    recharge_overdrives,
    report_odap_weaps,
    get_weapon_value,
    one_eye_battle,
    mdef_follow_up,
    battles_5
)
from nemesis.arena_select import (
    arena_return,
    arena_npc,
    navigate_to_airship_destination,
    add_airship_unlocked_location,
    remove_airship_unlocked_location,
    return_to_airship,
    od_change,
    arena_menu_select,
    start_fight,
    rin_equip_dump,
    distill_spheres,
    bribe_return_spheres,
    item_dump
)
from menu_grid import use_and_quit
import random
from save_sphere import touch_and_go
from sphere_grid.completion_functions import (
    max_level_ups,
    stock_all_locks,
    get_grid,
    restock_mp,
    count_still_locked,
    update_completion_report
)
from gamestate import game
from paths.nem import YojimboFarm, OmegaFarm
from paths.gagazet import GagazetCave
import rng_track
import platinum.menu
from platinum.advanced_farm import report_comrade_state

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()

FFXC = xbox.controller_handle()


def lv1_locks():
    arena_return()
    stock_all_locks(limit=1)
    # bribe_lv_4_keys(gil_limit = 1200000)
    return_to_airship()

def jecht_shot():
    return_to_airship()
    navigate_to_airship_destination("Besaid")
    memory.main.await_control()
    
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()

    # First to Besaid for a Jecht sphere
    while not pathing.set_movement([-246,-360]):
        pass
    while not pathing.set_movement([95,-63]):
        pass
    while not pathing.set_movement([340,-56]):
        pass
    while not pathing.set_movement([353,19]):
        pass
    FFXC.set_movement(1,1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.click_to_control()

    # Now on the SS Liki (first boat)
    memory.main.await_control()
    while not pathing.set_movement([-19,-46]):
        pass
    FFXC.set_movement(0,1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.await_control()
    while not pathing.set_movement([8,-17]):
        pass
    pathing.approach_coords([10,-10])  # Touch the Jecht Sphere
    FFXC.set_neutral()
    memory.main.click_to_control()
    FFXC.set_movement(0,-1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.await_control()
    while not pathing.set_movement([1,-50]):
        pass
    FFXC.set_movement(0,1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.wait_seconds(2)
    xbox.tap_confirm()
    memory.main.wait_seconds(1)
    xbox.tap_down()
    xbox.tap_confirm()
    memory.main.await_control()

    # Arrived at Kilika
    while not pathing.set_movement([-348,-251]):
        pass

    # Boarding boat to Luca
    FFXC.set_movement(-1,0)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.wait_seconds(3)
    xbox.tap_down()
    xbox.tap_confirm()
    memory.main.await_control()

    # Learn shot
    while not pathing.set_movement([-41,-1]):
        pass
    while not pathing.set_movement([-28,92]):
        pass
    pathing.approach_coords([0, 115], click_through=False)
    area.boats.jecht_shot(learn_shot=True)
    memory.main.await_control()
    
    # Sleep on boat
    while not pathing.set_movement([-28,92]):
        pass
    while not pathing.set_movement([-41,-1]):
        pass
    while not pathing.set_movement([-32,-47]):
        pass
    while not pathing.set_movement([6,-48]):
        pass
    FFXC.set_movement(1,1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(1)
    xbox.tap_down()
    xbox.tap_confirm()

    # Luca, to stadium front
    memory.main.await_control()
    while not pathing.set_movement([94,374]):
        pass
    while not pathing.set_movement([29,331]):
        pass
    FFXC.set_movement(0,-1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.await_control()
    while not pathing.set_movement([-275,112]):
        pass
    FFXC.set_movement(0,-1)
    memory.main.await_event()
    FFXC.set_neutral()
    memory.main.await_control()
    while not pathing.set_movement([-301,-38]):
        pass
    logger.debug("End of Platinum section, jecht_shot.")
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()
    # return_to_airship()


def blitzball_recruit_tour(extras:bool = True):
    if memory.main.get_map() == 374:
        # air_ship_destination(3)
        navigate_to_airship_destination("Luca")
    while not pathing.set_movement([-439,-1]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)

    write_big_text("Recruiting Zalitz, Weak-side Defender")
    while not pathing.set_movement([-20,19]):
        pass
    logger.debug("Mark 1")
    while not pathing.set_movement([-7,70]):
        pass
    logger.debug("Mark 2")
    while not pathing.set_movement([-6,133]):
        pass
    logger.debug("Mark 3")
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(-1,1)
    logger.debug("Mark 4")
    FFXC.set_neutral()
    memory.main.await_event()
    while not pathing.set_movement([-371,-396]):
        pass
    logger.debug("Mark 5")
    
    pathing.blitz_recruit(8538) # Zalitz, Defender 2
    
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
        
    while not pathing.set_movement([-7,70]):
        pass
    while not pathing.set_movement([-13,19]):
        pass
    while not pathing.set_movement([-248,9]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(-1,0)
    while not pathing.set_movement([-288,-45]):
        pass
    return_to_airship()

    write_big_text("Recruiting Ropp, Defensive Midfielder")
    # air_ship_destination(4)
    navigate_to_airship_destination("Mi'ihen Highroad")
    
    while not pathing.set_movement([30,-26]):
        pass
    while not pathing.set_movement([21,-18]):
        pass

    pathing.blitz_recruit(8277) # Ropp, #1 defender!
    
    while not pathing.set_movement([30,-26]):
        pass
    return_to_airship()
    
    write_big_text("Recruiting Miyu, Goalkeeper")
    # air_ship_destination(6)
    navigate_to_airship_destination("Moonflow")
    # First, another Jecht sphere
    if extras:
        while not pathing.set_movement([262,47]):
            pass
        pathing.approach_coords([185,12])


    while not pathing.set_movement([145,110]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(1,0)
    while not pathing.set_movement([-112,109]):
        pass
    while not pathing.set_movement([-107,93]):
        pass
    pathing.approach_coords([-65,40], click_through=False)
    FFXC.set_neutral()  # Ride ze shoopuff?
    memory.main.wait_seconds(4)
    xbox.tap_down()
    xbox.tap_confirm()
    memory.main.await_control()
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(-1,0)
    while not pathing.set_movement([27,-184]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(-1,0)
    while not pathing.set_movement([-270,191]):
        pass
    pathing.blitz_recruit(8329) # Miyu, scaling goalie.
    while not pathing.set_movement([-270,191]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(1,0)
    FFXC.set_neutral()
    memory.main.await_control()
    while not pathing.set_movement([76,-137]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(1,0)
    while not pathing.set_movement([166,83]):
        pass
    return_to_airship()

    write_big_text("Recruiting Brother, Set-up guy (defender)")
    memory.main.await_control()
    while not pathing.set_movement([-263,343]):
        pass
    while not pathing.set_movement([-255,374]):
        pass
    while not pathing.set_movement([-242,387]):
        pass
    pathing.blitz_recruit(8526) # Brother, set-up speedster
    
    while not pathing.set_movement([-242,387]):
        pass
    while not pathing.set_movement([-255,374]):
        pass

def blitzball_save_sphere() -> bool:
    target_row = 1


    if memory.main.get_map() == 374:
        target_row = 1
        if memory.main.user_control():
            while not pathing.set_movement([-266,360]):
                pass
    if memory.main.user_control():
        save_sphere.approach_save_sphere()
        memory.main.wait_frames(3)

    while memory.main.get_map() != 347:
        if memory.main.user_control():
            return blitzball_save_sphere()
        elif memory.main.diag_skip_possible():
            if memory.main.save_menu_cursor() != target_row:
                xbox.menu_down()
            else:
                xbox.menu_b()
    return True
    

def blitz_game(
    first_game:bool=False, 
    tourney:bool=False, 
    jecht_shot:bool=False
):
    season_success = False
    if memory.main.game_over():
        return False

    if memory.main.get_map() != 347:
        blitzball_save_sphere()

    while memory.main.diag_progress_flag() != 135:
        # Waiting for the screen to come up
        pass
    
    if memory.main.diag_progress_flag() == 40:
        logger.info("Attempting to proceed.")
        if memory.main.blitz_proceed_cursor() != 0:
            xbox.menu_up()
        else:
            xbox.menu_b()
    season_success = blitzball.blitz_main.blitz_engage(
        False, 
        first_match=first_game, 
        tourney=tourney, 
        jecht_shot=jecht_shot
    )
    logger.warning(memory.main.wakka_od_learned())
    return season_success

def blitz_force_reward(reward_num:int = 99):
    if memory.main.game_over():
        return False
    # save_sphere.touch_and_save(save_num=199)

    complete = False
    while not complete:
        write_big_text("Manipulating Blitz rewards (force)")
        if memory.main.get_map() == 374:
            while not pathing.set_movement([-266,360]):
                pass
        save_sphere.approach_save_sphere()
        if memory.main.get_map() == 374:
            while memory.main.save_menu_cursor() != 1 and memory.main.save_menu_cursor_2() != 1:
                xbox.menu_down()
        else:
            while memory.main.save_menu_cursor() != 2 and memory.main.save_menu_cursor_2() != 2:
                xbox.menu_down()
        xbox.menu_b()
        memory.main.wait_seconds(5)
        xbox.tap_down()
        memory.main.wait_seconds(5)
        xbox.tap_up()

        if reward_num in [0x011F, 0x0121]:
            if memory.main.blitz_tournament_prizes()[0] == reward_num:
                if memory.main.blitz_tournament_active():
                    complete = True
        elif reward_num in [0x0120, 0x0018]:
            if memory.main.blitz_league_prizes()[0] == reward_num:
                complete = True
        
        if not complete:
            if memory.main.blitz_tournament_prizes()[0] != reward_num:
                write_big_text("Resetting")
                logger.debug("Mark 1")
                xbox.tap_back()
                xbox.tap_back()
                xbox.tap_confirm()
                logger.debug("Mark 2")
                memory.main.await_control()
                logger.debug("Mark 3")
                memory.main.wait_frames(9)
                reset.reset_to_main_menu()
                logger.debug("Mark 4")
                area.dream_zan.new_game(gamestate="reload_autosave")
                logger.debug("Mark 5")
                load_game.load_save_num(0)
            logger.debug("Ready")
            memory.main.await_control()
        else:
            write_big_text("Manipulation done")

    if not complete:
        xbox.tap_back()
        memory.main.wait_frames(2)
        xbox.tap_confirm()

def blitz_remake_tourney(reward_num):
    if memory.main.game_over():
        return False
    write_big_text("Manipulating Blitz rewards (remake)")
    while True:
        # if memory.main.get_map() == 374:
        #     while not pathing.set_movement([-266,360]):
        #         pass
        # save_sphere.touch_and_save(save_num=199)
        save_sphere.approach_save_sphere()
        if memory.main.get_map() == 374:
            while memory.main.save_menu_cursor() != 1 and memory.main.save_menu_cursor_2() != 1:
                xbox.menu_down()
        else:
            while memory.main.save_menu_cursor() != 2 and memory.main.save_menu_cursor_2() != 2:
                xbox.menu_down()
        xbox.menu_b()
        memory.main.wait_seconds(5)

        if memory.main.blitz_tournament_active():
            logger.info(f"Tourney reward check: {memory.main.blitz_tournament_prizes()[0]} | {reward_num}")
            if memory.main.blitz_tournament_prizes()[0] == reward_num:
                logger.info("Tournament is now set up.")
                write_big_text("Tournament Ready")
                # xbox.tap_back()
                # xbox.tap_confirm()
                # memory.main.await_control()
                return True
            else:
                logger.info("Tournament is incorrect. Resetting.")
                write_big_text("Tournament incorrect")
                reset.reset_to_main_menu()
                area.dream_zan.new_game(gamestate="reload_autosave")
                load_game.load_save_num(199)
                memory.main.await_control()
        else:
            logger.info("Tournament is not active.")
            write_big_text("Tournament offline")
            xbox.tap_back()
            xbox.tap_confirm()
            memory.main.await_control()


def blitz_remove_tourney(reward_num):
    write_big_text("Manipulating Blitz rewards (remove)")
    while memory.main.blitz_tournament_active():
        if memory.main.get_map() == 374:
            while not pathing.set_movement([-266,360]):
                pass
        save_sphere.approach_save_sphere()
        if memory.main.get_map() == 374:
            while memory.main.save_menu_cursor() != 1 and memory.main.save_menu_cursor_2() != 1:
                xbox.menu_down()
        else:
            while memory.main.save_menu_cursor() != 2 and memory.main.save_menu_cursor_2() != 2:
                xbox.menu_down()
        xbox.menu_b()
        memory.main.wait_seconds(5)
        if memory.main.blitz_tournament_prizes()[0] == reward_num:
            return True
        xbox.tap_back()
        xbox.tap_confirm()
        memory.main.await_control()
    
    for i in range(4):
        # This should end just before a new tournament is created.
        if memory.main.get_map() == 374:
            while not pathing.set_movement([-266,360]):
                pass
        save_sphere.approach_save_sphere()
        if memory.main.get_map() == 374:
            while memory.main.save_menu_cursor() != 1 and memory.main.save_menu_cursor_2() != 1:
                xbox.menu_down()
        else:
            while memory.main.save_menu_cursor() != 2 and memory.main.save_menu_cursor_2() != 2:
                xbox.menu_down()
        xbox.menu_b()
        memory.main.wait_seconds(5)

        if memory.main.blitz_tournament_prizes()[0] == reward_num:
            return True
        xbox.tap_back()
        xbox.tap_confirm()
        memory.main.await_control()
        logger.warning(f"Map: {memory.main.get_map()}")
        # if memory.main.get_map() == 374:
        while not pathing.set_movement([-266,360]):
            pass
        save_sphere.touch_and_save(save_num=199)

def blitz_force_season_reward(reward_num:int = 99):
    write_big_text("Manipulating Blitz Season rewards")

    if memory.main.get_map() == 374:
        while not pathing.set_movement([-266,360]):
            pass
    save_sphere.approach_save_sphere()
    if memory.main.get_map() == 374:
        while memory.main.save_menu_cursor() != 1 and memory.main.save_menu_cursor_2() != 1:
            xbox.menu_down()
    else:
        while memory.main.save_menu_cursor() != 2 and memory.main.save_menu_cursor_2() != 2:
            xbox.menu_down()
    xbox.menu_b()
    memory.main.wait_seconds(5)
    
    complete = False
    while not complete:
        
        xbox.tap_up()
        xbox.tap_b()
        memory.main.wait_seconds(2)
        xbox.tap_b()
        memory.main.wait_seconds(2)
        xbox.tap_up()
        xbox.tap_b()
        memory.main.wait_seconds(4)

        if memory.main.blitz_league_prizes()[0] == reward_num:
            complete = True

    xbox.tap_back()
    memory.main.wait_frames(2)
    xbox.tap_confirm()
    memory.main.wait_seconds(4)

    blitzball_recruit_tour(extras=False)


def status_reels_start():
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()

    write_big_text("Manipulating Blitz rewards (Status Reels)")
    blitz_force_season_reward(0x0120)

    write_big_text(f"Learning Status Reels")
    # write_big_text(f"Learning Status Reels\nGame {1} of 10")
    blitz_game(first_game=True)

    # write_big_text(f"Learning Status Reels\nGame {2} of 10")
    blitz_game(jecht_shot=True)
    

    for i in range(8):
        # write_big_text(f"Learning Status Reels\nGame {i+3} of 10")
        blitz_game()
        
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()
    return

def aurochs_reels_start():
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()

    blitz_remove_tourney(0x0121)
    blitz_force_reward(0x0121)

    write_big_text(f"Learning Auroch Reels\nGame {1} of 3")
    blitz_game(tourney=True)
    for i in range(2):
        write_big_text(f"Learning Auroch Reels\nGame {i+2} of 3")
        blitz_game(tourney=True)
    #for i in range(10):
    #    write_big_text(f"Advancing for Jupiter Sigil\nGame {i+1} of 10")
    #    # This is to reset for the Jupiter Sigil without losing XP.
    #    # We could reset game data in a later iteration.
    #    blitz_game()
    
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()

def jupiter_sigil_start():
    write_big_text("Manipulating Blitz rewards (Jupiter)")
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()
    blitz_force_season_reward(0x0018)

    write_big_text(f"Jupiter Sigil League, game 1 / 10")
    blitz_game(first_game=True, jecht_shot=False)

    write_big_text(f"Jupiter Sigil League, game 2 / 10")
    blitz_game(jecht_shot=True)

    while not blitz_game():
        game_num = memory.main.blitz_completed_games() + 1
        if game_num == 11:
            game_num = 1
        report = f"Jupiter Sigil League, game {game_num} / 10\n"
        report += current_big_text()
        write_big_text(report)
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()
    save_sphere.touch_and_save(save_num=199)

def next_blitzball():
    if not game_vars.plat_check_skip_blitz():
        battles = memory.main.wakka_total_battles()
        drives = memory.main.wakka_od_learned()
        if (
            battles > 250 and 
            drives[1] and not 
            drives[2]
        ):
            status_reels_start()
        elif battles > 450:
            if not drives[3]:
                aurochs_reels_start()

def blitz_rewards_in_luca():
    write_big_text("Collecting Wakka's Celestial")
    # air_ship_destination(3)
    navigate_to_airship_destination("Luca")
    
    while not pathing.set_movement([-296,-52]):
        pass
    while not pathing.set_movement([-174,-66]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)
    FFXC.set_neutral()
    memory.main.await_control()
    
    while not pathing.set_movement([12,9]):
        pass
    pathing.approach_coords([12,25])
    FFXC.set_neutral()
    memory.main.click_to_control()
    while not pathing.set_movement([-11,-2]):
        pass
    while memory.main.get_coords()[0] > -30:
        pathing.set_movement([-25,-1])
    
    # Inside the locker room
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()
    while not pathing.set_movement([-70,22]):
        pass
    while not pathing.set_movement([-118,24]):
        pass
    while memory.main.user_control():
        variance = random.choice(range(-6,6))
        x = -118 + variance
        pathing.set_movement([x,27])  # Get Jupiter Crest
        xbox.tap_confirm()
        memory.main.wait_frames(6)
    FFXC.set_neutral()
    memory.main.click_to_control()
    while not pathing.set_movement([-70,22]):
        pass
    while memory.main.get_coords()[0] < -30:
        pathing.set_movement([-30,-1])
    while not pathing.set_movement([1,-48]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()

    # Front of stadium
    while not pathing.set_movement([-296,-52]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Reverse T section
    while not pathing.set_movement([5,-35]):
        pass
    while not pathing.set_movement([173,-15]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(1,1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Fountain
    while not pathing.set_movement([29,-87]):
        pass
    while not pathing.set_movement([61,-32]):
        pass
    while not pathing.set_movement([59,38]):
        pass
    while not pathing.set_movement([1,117]):
        pass
    while not pathing.set_movement([1,156]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Cantina
    while not pathing.set_movement([8,-45]):
        pass
    pathing.approach_coords([4,-45])
    FFXC.set_neutral()
    xbox.tap_confirm()
    xbox.tap_confirm()
    xbox.tap_confirm()
    memory.main.click_to_control()
    while not pathing.set_movement([-1,-74]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Fountain again
    while not pathing.set_movement([23,90]):
        pass
    while not pathing.set_movement([58,68]):
        pass
    while not pathing.set_movement([63,-35]):
        pass
    while not pathing.set_movement([23,-84]):
        pass
    while not pathing.set_movement([2,-182]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Towards theater
    while not pathing.set_movement([43,25]):
        pass
    while not pathing.set_movement([6,63]):
        pass
    while not pathing.set_movement([1,130]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(-1,1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Past Zalitz
    while not pathing.set_movement([-362,-328]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Theater Entrance
    while not pathing.set_movement([-15,-20]):
        pass
    while not pathing.set_movement([22,-5]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Theater purchase, movie spheres
    while not pathing.set_movement([8,-134]):
        pass
    pathing.approach_actor_by_id(actor_id=8403)
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(5)
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    xbox.tap_down()
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    while not memory.main.user_control():
        xbox.tap_back()
        xbox.tap_confirm()
        memory.main.wait_seconds(3)
    
    # Theater purchase, music spheres
    while not pathing.set_movement([-6,-121]):
        pass
    pathing.approach_actor_by_id(actor_id=8252)
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    xbox.tap_down()
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    while not memory.main.user_control():
        xbox.tap_back()
        xbox.tap_confirm()
        memory.main.wait_seconds(3)
    
    # Now special music spheres.
    pathing.approach_actor_by_id(actor_id=8252)
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    memory.main.wait_seconds(5)
    xbox.tap_confirm()
    memory.main.wait_seconds(3)
    xbox.tap_confirm()
    while not memory.main.user_control():
        xbox.tap_back()
        xbox.tap_confirm()
        memory.main.wait_seconds(3)

    # Leaving the movie theater
    while not pathing.set_movement([-7,-151]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Leaving the movie theater entrance (with musicians)
    while not pathing.set_movement([-17,15]):
        pass
    while not pathing.set_movement([-83,18]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Past Zalitz
    while not pathing.set_movement([-382,-402]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    FFXC.set_neutral()
    memory.main.await_control()

    # Reverse T
    while not pathing.set_movement([-10,56]):
        pass
    while not pathing.set_movement([-54,22]):
        pass
    while not pathing.set_movement([-231,2]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(-1,0)
    FFXC.set_neutral()
    memory.main.await_control()
    logger.debug("Blitzball Front Desk map")
    
    while not pathing.set_movement([-308,-35]):
        pass
    return_to_airship()

def perform_cactuars():
    area.chocobos.cactuars(godhand=0, baaj=0)
    area.chocobos.cactuars_finish(godhand=0, baaj=0)
    platinum.menu.post_cactuar_move()

def all_chocobos():
    area.chocobos.all_races()
    area.chocobos.to_remiem(get_primer=True)
    area.chocobos.remiem_races()
    area.chocobos.leave_temple()

def butterflies():
    area.chocobos.butterflies()
    area.chocobos.upgrade_mirror()
    area.chocobos.spirit_lance(skip_dodges=True)
    
def caldabolg():
    area.chocobos.sun_sigil(godhand=0, baaj=0)
    area.chocobos.upgrade_celestials(godhand=0, baaj=0, Tidus_only=True)


def farming_power_spheres():
    # This must come after showcase_1 or we will soft lock fighting Juggernaut.
    rin_equip_dump()
    write_big_text(f"Stock all locks up to level 3!")
    arena_return()
    stock_all_locks()
    menu.equip_weapon(character=0, ability=32772,full_menu_close=True)  # Evade & Counter (Caldabolg)
    menu.remove_all_nea()
    unlock_check = bool(memory.main.get_item_count_slot(memory.main.get_item_slot(57)) > 80)
    while not unlock_check:
        write_big_text("Unlocking Juggernaut")
        arena_npc()
        arena_menu_select(4)
        memory.main.await_control()
        unlock_check = bool(memory.main.get_item_count_slot(memory.main.get_item_slot(57)) > 80)

    write_big_text(f"Power farm STR and MP spheres.")
    juggernaut_farm(include_yojimbo=False)
    mdef_farm()
    menu.equip_weapon(character=0, ability=32781,full_menu_close=True)  # One-MP
    menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    return_to_airship()

def sphere_preload():
    # arena_return(godhand=1, baaj=1)
    arena_return()
    unlock_stamina()
    restock_mp()
    bribe_lv_4_keys(gil_limit = 1200000)
    return_to_airship()
    
    # if not zan_ready():
    #     recharge_overdrives(align_zan=True)
    while memory.main.get_item_count(53) < 99:
        arena_npc()
        arena_menu_select(4)
    # battles_5(completion_version=1)  # Ultima Buster
    
    write_big_text("Clear spheres")
    buy_clear_sheres()
    write_big_text("Lv.4 Key Spheres")
    bribe_lv_4_keys(gil_limit = 1200000)
    return_to_airship()

def sun_crest(jump_in_from_save:bool=False):
    godhand = 0
    baaj=0
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()
    if not jump_in_from_save:
        blitz_rewards_in_luca()
        primer_cleanup_1()  # Now performed prior to level grind.
        if not zan_ready():
            recharge_overdrives(align_zan=True)
        area.chocobos.sun_crest(godhand=godhand, baaj=baaj, face_bahamut=True, get_crest=False)
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()

def finish_celestials():
    godhand = 0
    baaj=0
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()
    if not zan_ready():
        recharge_overdrives(align_zan=True)
    area.chocobos.besaid_destro(godhand=godhand, baaj=baaj, jecht_sphere=True, checkpoint=12)
    # area.chocobos.kilika_destro(godhand=godhand, baaj=baaj)
    # area.chocobos.djose_destro(godhand=godhand, baaj=baaj)
    if not zan_ready():
        recharge_overdrives(align_zan=True)
    area.chocobos.ice_destro(godhand=godhand, baaj=baaj)

    area.chocobos.rusty_sword(godhand=godhand, baaj=baaj)
    # area.chocobos.saturn_crest(godhand=godhand, baaj=baaj)
    area.chocobos.masamune(godhand=godhand, baaj=baaj)

    baaj = area.chocobos.onion_knight(godhand=godhand, baaj=baaj)
    area.chocobos.belgemine(godhand=godhand, baaj=baaj)
    area.chocobos.venus_crest(godhand=godhand, baaj=baaj)
    godhand = area.chocobos.godhand(baaj=baaj)
    add_airship_unlocked_location("Mushroom Rock")
    write_big_text("")

    area.chocobos.upgrade_celestials(godhand=godhand, baaj=baaj, Yuna=True, Wakka=True)
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()
    
    # menu.equip_weapon(character=4, ability=32772,full_menu_close=False)  # Evade & Counter
    # menu.equip_weapon(character=6, ability=32794,full_menu_close=True)  # Gillionaire


def buy_clear_sheres():
    grid_instance = get_grid() # Get the grid instance
    luck_count = 0
    for i in range(4):
        node_type = f"Luck ({i+1} pt)"
        luck_count_local = grid_instance.count_nodes_of_type(node_type)
        logger.debug(f"There are {luck_count_local} nodes for {node_type}")
        luck_count += luck_count_local
    # memory.main.wait_frames(300)
    clears = memory.main.get_item_count_slot(memory.main.get_item_slot(95))
    luck_count -= clears
    if luck_count >= 1:
        arena_npc()
        arena_menu_select(3)
        memory.main.wait_seconds(3)
        xbox.menu_b()
        memory.main.wait_seconds(3)
        for i in range(30):
            xbox.menu_down()
        xbox.menu_b()
        memory.main.wait_seconds(3)
        for i in range(luck_count-1):
            xbox.menu_right()
        xbox.menu_b()
        memory.main.wait_seconds(1)
        xbox.menu_a()
        memory.main.wait_seconds(1)
        xbox.menu_a()
        memory.main.wait_seconds(1)
        xbox.menu_a()
        xbox.menu_b()
        memory.main.wait_seconds(3)

def unlock_stamina():
    while memory.main.get_item_count(64) < 40:
        arena_npc()
        arena_menu_select(4)

def bribe_lv_4_keys(gil_limit:int = 300000):
    grid_instance = get_grid() # Get the grid instance
    # Initial Report
    need4 = grid_instance.get_node_count("Lv. 4 Lock")
    slot = memory.main.get_item_slot(84)
    current4 = memory.main.get_item_count_slot(slot)
    gil = memory.main.get_gil_value()
    write_big_text(f"Lv.4 Key Spheres - {current4}/{need4}\nGil: {gil}\nStop at {gil_limit}")
    logger.manip(f"Stock 4: {need4} - {current4} = {need4-current4}")

    # Bribe loop
    while current4 < need4 and memory.main.get_gil_value() > gil_limit:
        memory.main.update_formation(Tidus, Wakka, Rikku)
        arena_npc()
        arena_menu_select(1)
        start_fight(area_index=8, monster_index=7)

        battle.main.bribe_battle(spare_change_value=220000)
        arena_menu_select(4)

        # Report update
        need4 = grid_instance.get_node_count("Lv. 4 Lock")
        slot = memory.main.get_item_slot(84)
        current4 = memory.main.get_item_count_slot(slot)
        write_big_text(f"Lv.4 Key Spheres - {current4}/{need4}")
        logger.manip(f"Stock 4: {need4} - {current4} = {need4-current4}")

def steal_lv_4_keys():
    stock_all_locks(limit=4)

def cactuar_levels_battle():
    # report_comrade_state()
    report_odap_weaps()
    update_completion_report()
    haste = False
    while memory.main.battle_active():
        if memory.main.turn_ready():
            if not haste:
                char_str = memory.main.name_from_number(CurrentPlayer().raw_id())
                haste_unlocked = has_ability_unlocked(
                    character_index=CurrentPlayer().raw_id(),
                    ability_name="Haste"
                )
                if haste_unlocked:
                    logger.debug(f"{char_str} does indeed know Haste")
                    memory.main.wait_frames(2)
                    CurrentPlayer().cast_white_magic_spell_by_name("Haste", target_id=20)
                    haste = True
                else:
                    logger.debug(f"{char_str} has not yet learned Haste")
                    memory.main.wait_frames(2)
                    CurrentPlayer().defend()
            elif memory.main.get_item_count_slot(memory.main.get_item_slot(6)) < 2:
                battle.main.flee_all()
            else:
                CurrentPlayer().defend()

    logger.debug("Battle is complete.")
    battle.main.wrap_up()
    logger.debug("Now back in control.")


def tonberry_levels_battle(include_yuna:bool=False):
    # report_comrade_state()
    report_odap_weaps()
    # write_custom_message(f"Nemesis stage 4.5\nOD > AP on Stoic\nfor massive AP\n{game.state} {game.step}")
    screen.await_turn()
    tidus_turns = 0
    while memory.main.battle_active():
        if memory.main.turn_ready():
            if include_yuna and Yuna.is_turn():
                tidus_turns += 1
                if tidus_turns >= 8:
                    if not Tidus.active():
                        battle.main.buddy_swap(Tidus)
                    elif not Rikku.active():
                        battle.main.buddy_swap(Rikku)
                    else:
                        battle.main.escape_one()
                else:
                    Yuna.attack()
            elif Tidus.is_turn():
                tidus_turns += 1
                if tidus_turns >= 8:
                    Tidus.flee()
                elif memory.main.get_overdrive_battle(character=0) == 100:
                    Tidus.overdrive()
                else:
                    battle.main.attack()
            elif Rikku.is_turn() and tidus_turns >= 8:
                Rikku.flee()
            elif include_yuna and not Yuna.active():
                battle.main.buddy_swap(Yuna)
            elif not include_yuna and not Tidus.active():
                battle.main.buddy_swap(Tidus)
            elif not Rikku.active() and tidus_turns >= 8:
                battle.main.buddy_swap(Rikku)
            else:
                CurrentPlayer().defend()

    logger.debug("Battle is complete.")
    battle.main.wrap_up()
    logger.debug("Now back in control.")


def mandy_bribe():
    logger.manip(f"Bribing return spheres")
    memory.main.wait_frames(90)
    arena_npc()
    arena_menu_select(1)
    start_fight(area_index=10, monster_index=7)

    battle.main.bribe_battle(spare_change_value=650000)
    arena_menu_select(4)

def get_remaining_sgrid_nodes():
    remaining_stats = [0]*7
    for i in range(7):
        remaining_stats[i] = count_still_locked(actor_id=i)
    return remaining_stats

def get_power_formation():
    remaining_stats = get_remaining_sgrid_nodes()
    
    # Calculate weights for general backfill selection
    weights = [
        remaining_stats[i] * get_weapon_value(i)
        for i in range(7)
    ]

    # Simple stoic candidates: anyone from index 1 to 6 who still needs nodes and hasn't unlocked Comrade
    if od_mode_unlocks(2)[2] == 0:
        stoic_candidates = [
            i for i in range(1, 7)
            if remaining_stats[i] > 0 and od_mode_unlocks(i)[2] == 0
        ]
        use_tonberry = len(stoic_candidates) == 0
    else:
        stoic_candidates = []
        use_tonberry = True

    power_formation = []

    if not use_tonberry:
        # --- Cactuar / Stoic Mode ---
        while len(power_formation) < 3:
            if len(stoic_candidates) >= 1:
                power_formation.append(stoic_candidates.pop(0))
            elif not 3 in power_formation:
                power_formation.append(3)
            else:
                power_formation.append(5)
    else:
        # --- Tonberry / Comrade Mode ---
        # Leader is always Tidus (index 0)
        if weights[1] != 0:
            leader = 1
        else:
            leader = 0
        power_formation.append(leader)

        # Pick 2 backfill members with positive lottery weight
        backfill_pool = [i for i in range(2,7) if i != leader and weights[i] > 0]

        if len(backfill_pool) < 2:
            fallback_sequence = [4, 6, 5, 3, 2]
            for candidate in fallback_sequence:
                if candidate not in backfill_pool and candidate != leader:
                    backfill_pool.append(candidate)

        bf_weights = [weights[i] if weights[i] > 0 else 1 for i in backfill_pool]

        while len(power_formation) < 3:
            drawn = random.choices(backfill_pool, weights=bf_weights, k=1)[0]
            if drawn not in power_formation:
                power_formation.append(drawn)
            idx = backfill_pool.index(drawn)
            backfill_pool.pop(idx)
            bf_weights.pop(idx)

    return power_formation, use_tonberry

def get_power_formation_legacy():
    # New version of power formation
    # Select the three characters with the most remaining levels to be gained.
    
    # First, check how many nodes still need to be activated for each character.
    remaining_stats = get_remaining_sgrid_nodes()

    # Then, initialize the other arrays
    remaining_array = []
    comrade_array = []
    stoic_array = []
    power_formation = []
    force_stoic = False

    # Assign characters with remaining nodes depending on having learned Comrade mode.
    for i in range(1, 7):
        if remaining_stats[i] > 0:
            comrade_unlocked = bool(od_mode_unlocks(i)[2])
            if comrade_unlocked:
                comrade_array.append((i, remaining_stats[i], get_weapon_value(i)))
            else:
                stoic_array.append((i, remaining_stats[i], get_weapon_value(i)))

    # Re-combine the first three, selecting stoic first.
    # Once everyone has learned Comrade (except Tidus), we can switch to using Tonberry strat.
    while len(remaining_array) != 3:
        try:
            if len(stoic_array) != 0:
                # Any stoic mode characters get priority, until they learn Comrade.
                remaining_array.append(stoic_array.pop())
                force_stoic = True
            elif not force_stoic and not 0 in comrade_array:
                remaining_array.append(0)
            elif len(comrade_array) != 0:
                remaining_array.append(comrade_array.pop())
            elif not 1 in comrade_array:
                remaining_array.append(1)
            elif not 2 in comrade_array:
                remaining_array.append(2)
        except Exception as e:
            logger.error(f"Error selecting formation: {e}")
            logger.warning(f"Remaining array: {remaining_array}")
            logger.warning(f"Stoic array: {stoic_array}")
            logger.warning(f"Comrade array: {comrade_array}")
            memory.main.wait_frames(180)
            break

    # From the resulting characters, perform the lottery to select the final three.
    remaining_array.sort(
        key=lambda x: (x[2], x[1]),    # weapon score first, then remaining levels
        reverse=True
    )
    if not force_stoic:
        # We must have Tidus in party to do Tonberry method.
        power_formation.append(0)
    while len(power_formation) < 3 and len(remaining_array) != 0:
        char = remaining_array.pop(0)
        char_id = char[0]
        if char_id not in power_formation:
            power_formation.append(char_id)
    
    fallback_sequence = [0, 1, 4, 2, 3, 5, 6]
    for candidate in fallback_sequence:
        if len(power_formation) >= 3:
            break
        if candidate not in power_formation:
            power_formation.append(candidate)
    
    # Finally, we want to return if we're doing Cactuar vs Tonberry farming method.
    tonberry_bool = not force_stoic
    
    return power_formation, tonberry_bool

def restore_all_spheres():
    grid_instance = get_grid()

    power_count = memory.main.get_item_count_slot(memory.main.get_item_slot(70))
    mana_count = memory.main.get_item_count_slot(memory.main.get_item_slot(71))
    speed_count = memory.main.get_item_count_slot(memory.main.get_item_slot(72))
    ability_count = memory.main.get_item_count_slot(memory.main.get_item_slot(73))
    mdef_count = memory.main.get_item_count(90)

    if mdef_count < min(96, grid_instance.count_remaining_fillers()):
        mdef_farm()
    if power_count < 4 or mana_count < 4 or speed_count < 4:
        distill_spheres()
    if ability_count < 4:
        distill_spheres()


def power_farm(stop_at:int=100):
    stop_percentage = stop_at / 100.0 # calculates in float values
    if memory.main.get_map() == 374:
        arena_return(godhand=1, baaj=1)
        
    if memory.equipment.equipped_armor_has_ability(
        char_num=game_vars.ne_armor(), ability_num=0x801D
    ):
        # Auron does not get auto-phoenix.
        # Everyone else should be sure to equip auto-phoenix again.
        try:
            menu.equip_best_armor(character=game_vars.ne_armor())
        except Exception:
            # This char has no Auto-Phoenix. Only occurs for Auron.
            pass

    # Save tracking for testing/restart purposes
    remaining_nodes = get_remaining_sgrid_nodes()
    milestones = [0.18, 0.38, 0.58, 0.78, 0.98]
    total_nodes_max = 7 * 860
    initial_completed = total_nodes_max - sum(remaining_nodes)

    completion_percentage = initial_completed / total_nodes_max
    passed = [m for m in milestones if completion_percentage >= m]
    last_save_threshold = max(passed) if passed else 0.0

    grid_instance = get_grid()

    while any(remaining_nodes) and completion_percentage < stop_percentage:
        if memory.main.menu_open():
            xbox.menu_a()

        # In case we ran out of money earlier, check for Lv4 key needs.
        lv4_count = memory.main.get_item_count(84)
        lv4_need = grid_instance.get_node_count("Lv. 4 Lock")
        if lv4_count == 0 and lv4_need != 0:
            arena_npc()
            arena_menu_select(2)
            item_dump()
            arena_menu_select(4)
            menu.auto_sort_equipment()
            bribe_lv_4_keys()

        # Save milestone check
        current_completed = total_nodes_max - sum(remaining_nodes)
        completion_percentage = current_completed / total_nodes_max
        passed_milestones = [m for m in milestones if completion_percentage >= m]

        if passed_milestones:
            highest_passed = max(passed_milestones)
            if highest_passed > last_save_threshold:
                logger.warning(f"Milestone reached ({highest_passed * 100:.0f}%). Saving...")
                while not pathing.set_movement([-6, -6]):
                    pass
                save_sphere.touch_and_save(save_num=198)
                last_save_threshold = highest_passed

        # Inventory / Gil checks
        if memory.main.get_gil_value() < 50000 or len(memory.equipment.all_equipment()) > 150:
            menu.auto_sort_equipment()
            arena_npc()
            arena_menu_select(2)
            item_dump()
            arena_menu_select(4)
            menu.auto_sort_equipment()

        if (
            memory.main.get_item_slot(96) == 255 and
            memory.main.get_gil_value() > 650000
        ):
            logger.warning("Mandragora for return spheres")
            memory.main.wait_frames(90)
            mandy_bribe()

        # Get formation and mode selection using helper function
        power_formation, tonberry_bool = get_power_formation()

        # Equip weapons/armor and set overdrive modes
        for i in range(3):
            char_idx = power_formation[i]
            logger.warning(f"Selected formation: {power_formation}")
            
            best_weap = memory.equipment.find_best_odap(char_idx)
            if best_weap and not best_weap.is_equipped():
                menu.equip_weapon(
                    character=char_idx,
                    ability_list=best_weap.abilities(),
                    full_menu_close=False
                )
            
            best_armor = memory.equipment.find_best_armor(char_idx, best_conditions=[0x800A])
            if best_armor and not best_armor.is_equipped():
                menu.equip_best_armor(
                    character=char_idx,
                    full_menu_close=False
                )

            # Set overdrive mode: Stoic (0) for leader, Comrade (2) for backfills
            is_leader = (i == 0)
            if not is_leader and od_mode_unlocks(char_idx)[2] == 1:
                if od_mode_current(char_idx) != 2:
                    od_change(character=char_idx, set_od_mode=2, full_menu_close=False)
            else:
                if od_mode_current(char_idx) != 0:
                    od_change(character=char_idx, set_od_mode=0, full_menu_close=False)

        memory.main.update_formation(
            power_formation[0],
            power_formation[1],
            power_formation[2]
        )
        menu.remove_all_nea()
        memory.main.close_menu()

        # Check MP
        if any(memory.main.get_actor_mp(char) < 8 for char in power_formation):
            touch_and_go()

        # Start battle
        arena_npc()
        arena_menu_select(1)
        
        if tonberry_bool:
            start_fight(area_index=13, monster_index=9)
            include_yuna = (power_formation[0] == 1)
            tonberry_levels_battle(include_yuna=include_yuna)
        else:
            start_fight(area_index=13, monster_index=5)
            cactuar_levels_battle()

        # Restock and maintenance after battle
        arena_menu_select(4)
        restock_downs()

        if len(memory.equipment.all_equipment()) > 150 or memory.main.get_gil_value() < 25000:
            item_dump()
            
        if memory.main.get_item_count(90) < min(grid_instance.count_remaining_fillers(), 4):
            restock_mp()
            
        response = grid_check()
        logger.info(response)
        while response != "normal_return":
            # memory.main.wait_frames(90)
            if response == "out_of_teleports":
                logger.warning("No Teleports (1)")
                write_big_text("No Teleports (1)")
                bribe_return_spheres()

            if response == "low_spheres":
                memory.main.close_menu()
                restore_all_spheres()
            response = grid_check()
            logger.info(response)

        remaining_nodes = get_remaining_sgrid_nodes()
        update_completion_report()

        if any(remaining_nodes) and completion_percentage < stop_percentage:
            result, char = power_farm_one_eye()
            if result is not None:
                if result == "aeon":
                    one_eye_battle(killer="any", drops_for=char, cap_weap=False)
                elif result == "any":
                    one_eye_battle()
                best_odap_weapons()

def power_farm_one_eye() -> str:
    upgrades_left = int(memory.main.get_item_count(item_num=107) / 10)
    still_need = memory.equipment.retest_odap_candidates()
    if True in still_need:
        if upgrades_left < 1:
            return None, None
        next_item_aeon,_ = rng_track.item_to_be_dropped(enemy="one-eye",kill_pref="aeon")
        next_item_char,_ = rng_track.item_to_be_dropped(enemy="one-eye")
        if (
            32787 in next_item_aeon.equip_abilities and
            next_item_aeon.slots == 3 and
            still_need[next_item_aeon.equip_owner_alt]
        ):
            return "aeon", next_item_aeon.equip_owner_alt
        elif (
            32787 in next_item_char.equip_abilities and
            next_item_char.slots == 3 and
            next_item_char.equip_owner != 9 and
            still_need[next_item_aeon.equip_owner]
        ):
            return "any", next_item_char.equip_owner
    return None, None

# def item_dump():
#     if not memory.main.diag_skip_possible():
#         arena_npc()
#     arena_menu_select(2)
#     memory.main.wait_frames(90)
#     xbox.menu_right()
#     xbox.menu_b()
#     menu.sell_all()
#     while memory.main.menu_open():
#         xbox.tap_back()


def overdrive_buff(drops_for:int):
    if memory.main.get_item_count_slot(memory.main.get_item_slot(111)) >= 30:
        menu.add_ability(
            owner=drops_for,
            equipment_type=0,
            ability_array=[32787, 0x8011, 255, 255],
            ability_index=0x800F,
            slot_count=3,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            close_menu=True,
            full_menu_close=True,
        )
    elif memory.main.get_item_count_slot(memory.main.get_item_slot(110)) >= 30:
        menu.add_ability(
            owner=drops_for,
            equipment_type=0,
            ability_array=[32787, 0x8011, 255, 255],
            ability_index=0x800E,
            slot_count=3,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            close_menu=True,
            full_menu_close=True,
        )

def buff_equipped_weapon(char_id:int):
    ability_array = memory.equipment.equipped_weapon_current_abilities(char_id)
    logger.info(f"Customizing weapon for {char_id}")
    logger.info(f"Current abilities: {ability_array}")
    used_slots = 0
    for i in range(4):
        if ability_array[i] != 255:
            used_slots += 1
    total_slots = memory.equipment.equipped_weapon_slot_count(char_id)

    # memory.main.wait_frames(90)
    while total_slots > used_slots:
        action_taken = False
        if not 0x8011 in ability_array:
            menu.add_ability(
                owner=char_id,
                equipment_type=0,
                ability_array=ability_array,
                ability_index=0x8011,
                slot_count=total_slots,
                navigate_to_equip_menu=True,
                exit_out_of_current_weapon=False,
                close_menu=False,
                full_menu_close=False,
            )
            used_slots += 1
            action_taken = True
        
        elif not (equipped_weapon_has_ability(char_num=char_id, ability_num=0x800E) or equipped_weapon_has_ability(char_num=char_id, ability_num=0x800F)):
            if memory.main.get_item_count_slot(memory.main.get_item_slot(111)) >= 30:
                menu.add_ability(
                    owner=char_id,
                    equipment_type=0,
                    ability_array=ability_array,
                    ability_index=0x800F,
                    slot_count=total_slots,
                    navigate_to_equip_menu=True,
                    exit_out_of_current_weapon=True,
                    close_menu=True,
                    full_menu_close=True,
                )
                used_slots += 1
                action_taken = True
        
            elif memory.main.get_item_count_slot(memory.main.get_item_slot(110)) >= 30:
                menu.add_ability(
                    owner=char_id,
                    equipment_type=0,
                    ability_array=ability_array,
                    ability_index=0x800E,
                    slot_count=total_slots,
                    navigate_to_equip_menu=True,
                    exit_out_of_current_weapon=True,
                    close_menu=True,
                    full_menu_close=True,
                )
                used_slots += 1
                action_taken = True
        
        elif not (equipped_weapon_has_ability(char_num=char_id, ability_num=0x8013) or equipped_weapon_has_ability(char_num=char_id, ability_num=0x8012)):
            if memory.main.get_item_count_slot(memory.main.get_item_slot(108)) >= 50:
                menu.add_ability(
                    owner=char_id,
                    equipment_type=0,
                    ability_array=ability_array,
                    ability_index=0x8013,
                    slot_count=total_slots,
                    navigate_to_equip_menu=True,
                    exit_out_of_current_weapon=True,
                    close_menu=True,
                    full_menu_close=True,
                )
                used_slots += 1
                action_taken = True
        
            elif memory.main.get_item_count_slot(memory.main.get_item_slot(9)) >= 20:
                menu.add_ability(
                    owner=char_id,
                    equipment_type=0,
                    ability_array=ability_array,
                    ability_index=0x8012,
                    slot_count=total_slots,
                    navigate_to_equip_menu=True,
                    exit_out_of_current_weapon=True,
                    close_menu=True,
                    full_menu_close=True,
                )
                used_slots += 1
                action_taken = True
        # memory.main.wait_frames(90)
        if not action_taken:
            return
        ability_array = memory.equipment.equipped_weapon_current_abilities(char_id)
        logger.info(f"Customizing weapon for {char_id}")
        logger.info(f"Current abilities: {ability_array}")

def best_odap_weapons():
    for i in [5,2,1,3,4,6,0]:
        handle = memory.equipment.find_best_odap(i)
        try:
            if 0x8011 in handle.abilities():
                if not handle.is_equipped():
                    menu.equip_weapon(
                        character=i,
                        ability_array=handle.abilities()
                    )
                game_vars.plat_triple_ap_update(i, 1)
                if (
                    memory.main.get_item_count(111) >= 30 and
                    not 0x800F in handle.abilities()
                ):
                    menu.add_ability(
                        owner=i,
                        equipment_type=0,
                        ability_array=handle.abilities(),
                        ability_index=0x800F,
                        slot_count=handle.slot_count(),
                        navigate_to_equip_menu=True,
                        exit_out_of_current_weapon=True,
                        close_menu=True,
                        full_menu_close=True,
                    )
            else:
                game_vars.plat_triple_ap_update(i, 0)
        except:
            pass

def prep_back_line():
    write_big_text(f"Now, bribe extra Mega-Phoenix's.")
    arena_npc()
    arena_menu_select(1)
    start_fight(area_index=9, monster_index=7)
    battle.main.bribe_battle(spare_change_value=250000)
    arena_menu_select(4)
    write_big_text(f"Let's prep some B-squad Armor.")
    
    return_to_airship()
    rin_equip_dump(cap=True, b_squad=True)

    write_big_text(f"Now to Kilika")
    # air_ship_destination(3)
    navigate_to_airship_destination("Kilika")
    while not pathing.set_movement([-25, -246]):
        pass
    while not pathing.set_movement([-47, -209]):
        pass
    while not pathing.set_movement([-91, -199]):
        pass
    while not pathing.set_movement([-108, -169]):
        pass

    ap_str = f"\nLulu: {game_vars.plat_triple_ap_check()[5]}"
    ap_str += f"\nYuna: {game_vars.plat_triple_ap_check()[1]}"
    ap_str += f"\nAuron: {game_vars.plat_triple_ap_check()[2]}"
    ap_str += f"\nKimahri: {game_vars.plat_triple_ap_check()[3]}"
    logger.warning(ap_str)
    memory.main.wait_frames(600)

    if (
        game_vars.plat_triple_ap_check()[5] and
        game_vars.plat_triple_ap_check()[1] and
        game_vars.plat_triple_ap_check()[2] and
        game_vars.plat_triple_ap_check()[3]
    ):
        logger.info("Everyone has a triple AP weap already.")
        logger.info("There is no need to buy new weapons, only armor.")
        FFXC.set_neutral()
        memory.main.wait_frames(6)
        pathing.approach_actor_by_id(8231)
        FFXC.set_neutral()
        memory.main.wait_frames(60)
        xbox.tap_b()  # Talking to the old lady
        memory.main.wait_frames(60)
        while not memory.main.equipment_buy_ready():
            xbox.menu_b()  # Buy equipment
        memory.main.wait_frames(6)
    else:
        first=255
        if not game_vars.plat_triple_ap_check()[5]:
            logger.info(f"Lulu weapon (1)")
            if memory.main.get_item_count_slot(memory.main.get_item_slot(107)) >= 10:
                menu.add_ability(
                    owner=5,
                    equipment_type=0,
                    ability_array=[0x8068, 255, 255, 255],
                    ability_index=0x8011,
                    slot_count=4,
                    navigate_to_equip_menu=True,
                    full_menu_close=False,
                )
            # memory.main.wait_frames(90)
            logger.info(f"Lulu weapon (2)")
            if memory.main.get_item_count_slot(memory.main.get_item_slot(108)) >= 50:
                menu.add_ability(
                    owner=5,
                    equipment_type=0,
                    ability_array=[0x8068, 0x8011, 255, 255],
                    ability_index=8013,
                    slot_count=4,
                    navigate_to_equip_menu=True,
                    full_menu_close=False,
                )
                first=0x8013
            elif memory.main.get_item_count_slot(memory.main.get_item_slot(9)) >= 20:
                menu.add_ability(
                    owner=5,
                    equipment_type=0,
                    ability_array=[0x8068, 0x8011, 255, 255],
                    ability_index=0x8012,
                    slot_count=4,
                    navigate_to_equip_menu=True,
                    full_menu_close=False,
                )
                first=0x8012
            # memory.main.wait_frames(90)
            logger.info(f"Lulu weapon (3)")
            if memory.main.get_item_count_slot(memory.main.get_item_slot(111)) >= 30:
                menu.add_ability(
                    owner=5,
                    equipment_type=0,
                    ability_array=[0x8068, 0x8011, first, 255],
                    ability_index=0x800F,
                    slot_count=4,
                    navigate_to_equip_menu=True,
                    full_menu_close=True,
                )
            elif memory.main.get_item_count_slot(memory.main.get_item_slot(110)) >= 30:
                menu.add_ability(
                    owner=5,
                    equipment_type=0,
                    ability_array=[0x8068, 0x8011, first, 255],
                    ability_index=0x800E,
                    slot_count=4,
                    navigate_to_equip_menu=True,
                    full_menu_close=True,
                )
            else:
                memory.main.close_menu()
        # memory.main.wait_frames(180)
        pathing.approach_actor_by_id(8231)
        FFXC.set_neutral()
        memory.main.wait_frames(60)
        xbox.tap_b()  # Talking to the old lady
        memory.main.wait_frames(60)
        while not memory.main.equipment_buy_ready():
            xbox.menu_b()  # Buy equipment
        memory.main.wait_frames(6)

        # Yuna weapon
        if not game_vars.plat_triple_ap_check()[1]:
            while memory.main.equip_buy_row() != 1:
                while memory.main.equip_buy_row() != 1:
                    if memory.main.equip_buy_row() > 1:
                        xbox.tap_up()
                    else:
                        xbox.tap_down()
                memory.main.wait_frames(1)
            xbox.menu_b()
            memory.main.wait_frames(60)
            xbox.menu_up()
            memory.main.wait_frames(60)
            xbox.menu_b()
            memory.main.wait_frames(60)
            xbox.menu_up()
            memory.main.wait_frames(60)
            xbox.menu_b()
            memory.main.wait_frames(60)
        
        # Kimahri weapon
        if not game_vars.plat_triple_ap_check()[3]:
            while memory.main.equip_buy_row() != 4:
                while memory.main.equip_buy_row() != 4:
                    if memory.main.equip_buy_row() > 4:
                        xbox.tap_up()
                    else:
                        xbox.tap_down()
                memory.main.wait_frames(1)
            xbox.menu_b()
            memory.main.wait_frames(60)
            xbox.menu_up()
            memory.main.wait_frames(60)
            xbox.menu_b()
            memory.main.wait_frames(60)
            xbox.menu_up()
            memory.main.wait_frames(60)
            xbox.menu_b()
            memory.main.wait_frames(60)
        
        # Auron weapon
        if not game_vars.plat_triple_ap_check()[2]:
            while memory.main.equip_buy_row() != 5:
                while memory.main.equip_buy_row() != 5:
                    if memory.main.equip_buy_row() > 5:
                        xbox.tap_up()
                    else:
                        xbox.tap_down()
                memory.main.wait_frames(1)
            xbox.menu_b()
            memory.main.wait_frames(60)
            xbox.menu_up()
            memory.main.wait_frames(60)
            xbox.menu_b()
            memory.main.wait_frames(60)
            xbox.menu_up()
            memory.main.wait_frames(60)
            xbox.menu_b()

    # Lulu armor
    while memory.main.equip_buy_row() != 10:
        while memory.main.equip_buy_row() != 10:
            if memory.main.equip_buy_row() > 10:
                xbox.tap_up()
            else:
                xbox.tap_down()
        memory.main.wait_frames(6)
    memory.main.wait_frames(60)
    xbox.menu_b()
    memory.main.wait_frames(60)
    xbox.menu_up()
    memory.main.wait_frames(60)
    xbox.menu_b()
    memory.main.wait_frames(60)
    xbox.menu_up()
    memory.main.wait_frames(60)
    xbox.menu_b()

    # Kimahri armor
    while memory.main.equip_buy_row() != 11:
        while memory.main.equip_buy_row() != 11:
            if memory.main.equip_buy_row() > 11:
                xbox.tap_up()
            else:
                xbox.tap_down()
        memory.main.wait_frames(6)
    memory.main.wait_frames(60)
    xbox.menu_b()
    memory.main.wait_frames(60)
    xbox.menu_up()
    memory.main.wait_frames(60)
    xbox.menu_b()
    memory.main.wait_frames(60)
    xbox.menu_up()
    memory.main.wait_frames(60)
    xbox.menu_b()


    memory.main.close_menu()
    memory.main.click_to_control()
    if not game_vars.plat_triple_ap_check()[1]:
        logger.info(f"Yuna weapon (1)")
        menu.add_ability(
            owner=1,
            equipment_type=0,
            ability_array=[0x800B, 0x8000, 255, 255],
            ability_index=0x8011,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=False,
            full_menu_close=False,
        )
        logger.info(f"Yuna weapon (2)")
        menu.add_ability(
            owner=1,
            equipment_type=0,
            ability_array=[0x800B, 0x8000, 0x8011, 255],
            ability_index=0x801A,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            full_menu_close=False,
        )
    if not game_vars.plat_triple_ap_check()[2]:
        logger.info(f"Auron weapon (1)")
        menu.add_ability(
            owner=2,
            equipment_type=0,
            ability_array=[0x800B, 0x8000, 255, 255],
            ability_index=0x8011,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=False,
            full_menu_close=False,
        )
        logger.info(f"Auron weapon (2)")
        menu.add_ability(
            owner=2,
            equipment_type=0,
            ability_array=[0x800B, 0x8000, 0x8011, 255],
            ability_index=0x800F,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            full_menu_close=False,
        )
    if not game_vars.plat_triple_ap_check()[3]:
        logger.info(f"Kimahri weapon (1)")
        menu.add_ability(
            owner=3,
            equipment_type=0,
            ability_array=[0x800B, 0x8000, 255, 255],
            ability_index=0x8011,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=False,
            full_menu_close=False,
        )
        logger.info(f"Kimahri weapon (2)")
        menu.add_ability(
            owner=3,
            equipment_type=0,
            ability_array=[0x800B, 0x8000, 0x8011, 255],
            ability_index=0x800F,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            full_menu_close=False,
        )
    if memory.main.get_item_count_slot(memory.main.get_item_slot(7)) >= 20:
        logger.info(f"Kimahri armor (1)")
        menu.add_ability(
            owner=3,
            equipment_type=1,
            ability_array=[0x8072, 255, 255, 255],
            ability_index=0x800A,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            full_menu_close=True,
        )
    logger.warning("Test - Lulu armor check")
    logger.warning(memory.main.get_item_count_slot(memory.main.get_item_slot(7)))
    # memory.main.wait_frames(900)
    if memory.main.get_item_count_slot(memory.main.get_item_slot(7)) >= 20:
        logger.info(f"Lulu armor (1)")
        menu.add_ability(
            owner=5,
            equipment_type=1,
            ability_array=[0x8072, 255, 255, 255],
            ability_index=0x800A,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            full_menu_close=True,
        )
    else:
        logger.info(f"Not enough Mega.P.downs")
    if memory.main.get_item_count_slot(memory.main.get_item_slot(7)) >= 20:
        logger.info(f"Wakka armor (1)")
        menu.add_ability(
            owner=4,
            equipment_type=1,
            ability_array=[0x8072, 255, 255, 255],
            ability_index=0x800A,
            slot_count=4,
            navigate_to_equip_menu=True,
            exit_out_of_current_weapon=True,
            full_menu_close=True,
        )
    memory.main.close_menu()
    memory.main.await_control()
    
    while not pathing.set_movement([-90, -203]):
        pass
    while not pathing.set_movement([-45, -212]):
        pass
    while not pathing.set_movement([20, -253]):
        pass
    return_to_airship()
    arena_return(godhand=1, baaj=1)

def stolen_primer():
    if memory.main.get_map() != 374:
        return_to_airship()
    navigate_to_airship_destination("Gagazet")

    if not memory.equipment.equipped_armor_has_ability(
        char_num=game_vars.ne_armor(), ability_num=0x801D
    ):
        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)

    # Fist, have to get to the cave.
    last_map = memory.main.get_map()
    checkpoint = 0
    while checkpoint < 47:
        if memory.main.get_map() != last_map:
            checkpoint += 2
            FFXC.set_neutral()
            logger.debug(f"Checkpoint update: {checkpoint}")
            last_map = memory.main.get_map()
        elif pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
            checkpoint += 1
            logger.debug(f"Checkpoint update: {checkpoint}")

    pathing.primer()

    return_to_airship()
    rin_equip_dump()

def plat_odap_weapons():
    write_big_text("Best weapons")
    mdef_follow_up(allow_two_slot=True,equip_all=True)
    best_odap_weapons()
    write_big_text("Prep the B-squad")
    prep_back_line()

def plat_power_farm(stop_at:int=100):
    write_big_text("Power farm all characters")
    power_farm(stop_at=stop_at)

def plat_equip_celestials():
    menu.auto_sort_equipment()
    for i in range(7):
        menu.equip_celestial(i)
    restock_downs()

def plat_dark_aeons():
    write_big_text("Dark Yojimbo")
    dark_yojimbo()
    write_big_text("Dark Sisters")
    if not zan_ready():
        recharge_overdrives(align_zan=True)
    memory.main.update_formation(Tidus, Auron, Rikku)
    primer_cleanup_1(sisters_return=True)
    dark_sisters()
    write_big_text("Dark Ixion")
    if not zan_ready():
        recharge_overdrives(align_zan=True)
    dark_ixion(baaj=1, godhand=1)
    write_big_text("Dark Ifrit")
    dark_ifrit()
    write_big_text("Dark Anima")
    if not zan_ready():
        recharge_overdrives(align_zan=True)
    dark_anima()
    add_airship_unlocked_location("Penance")

def penance():
    write_big_text("Last Boss: Penance!!!")
    if not zan_ready():  # here
        recharge_overdrives(align_zan=True)
    penance()
    # write_big_text("Now to get Nova, the last Blue Magic we should need.")
    # nova()
    # write_big_text("What else are we missing?\nWe should put more here.")
    FFXC.set_neutral()
    memory.main.wait_frames(30)
    # navigate_to_airship_destination("Sin")

def dark_ixion(baaj:int=1, godhand:int=1):
    if memory.main.get_map() == 307:
        return_to_airship()
    navigate_to_airship_destination(destination_name="Thunder Plains")
    write_big_text("Final Jecht Sphere")
    od_change(character=4, set_od_mode=0)
    extra_turns = [False]*5
    while not pathing.set_movement([-3,-46]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    while not pathing.set_movement([-61,-4]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
        
    while not pathing.set_movement([67,995]):
        pass
    while not pathing.set_movement([110,704]):
        pass
    while not pathing.set_movement([77,493]):
        pass
    while not pathing.set_movement([73,419]):
        pass
    pathing.approach_coords([60,400])  # Last Jecht Sphere
    FFXC.set_neutral()
    memory.main.click_to_control()
    write_big_text("Dark Ixion (1)")
    while not pathing.set_movement([77,493]):
        pass
    while not pathing.set_movement([110,704]):
        pass
    while not pathing.set_movement([115,1072]):
        pass
    FFXC.set_neutral()
    memory.main.update_formation(Tidus, Wakka, Rikku)
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)

    # Now for Dark Ixion:
    while not pathing.set_movement([27,-951]):
        pass
    while not pathing.set_movement([11,-873]):
        pass
    while not pathing.set_movement([-15,-632]):
        pass
    while not memory.main.battle_active():
        if memory.main.user_control():
            pathing.approach_coords([-21,-531], quick_return=True)
    FFXC.set_neutral()
    while not Yuna.has_overdrive():
        if memory.main.turn_ready():
            if not Yuna.active():
                battle.main.buddy_swap(Yuna)
            elif Yuna.is_turn():
                Yuna.attack()
                extra_turns[0] = True
            elif not Tidus.active():
                battle.main.buddy_swap(Tidus)
            elif not Wakka.active():
                battle.main.buddy_swap(Wakka)
            elif Tidus.is_turn():
                if memory.main.get_overdrive_battle(character=0) == 100:
                    Tidus.overdrive()
                else:
                    Tidus.attack()
            elif Wakka.is_turn():
                if memory.main.get_overdrive_battle(character=4) == 100:
                    Wakka.overdrive(reels="attack")
                else:
                    CurrentPlayer().attack()
            else:
                CurrentPlayer().defend()
    while not memory.main.battle_wrap_up_active():
        while memory.main.battle_active():
            if memory.main.turn_ready():
                if Tidus.is_turn():
                    if memory.main.get_overdrive_battle(character=0) == 100:
                        Tidus.overdrive(version=0)
                    else:
                        Tidus.attack()
                elif Wakka.is_turn():
                    if memory.main.get_overdrive_battle(character=4) == 100:
                        Wakka.overdrive(reels="attack")
                    else:
                        CurrentPlayer().attack()
                elif not Tidus.active():
                    battle.main.buddy_swap(Tidus)
                elif not Wakka.active():
                    battle.main.buddy_swap(Wakka)
                elif not Rikku.active():
                    battle.main.buddy_swap(Rikku)
                # elif not extra_turns[0] and not Yuna.active():
                #     battle.main.buddy_swap(Yuna)
                #     Yuna.defend()
                #     extra_turns[0] = True
                #     extra_turns[3] = True
                # elif not extra_turns[4] and not Rikku.active():
                #     battle.main.buddy_swap(Rikku)
                #     Rikku.defend()
                #     extra_turns[4] = True
                # elif not extra_turns[2] and not Kimahri.active():
                #     battle.main.buddy_swap(Kimahri)
                #     Kimahri.defend()
                #     extra_turns[2] = True
                # elif not extra_turns[1] and not Auron.active():
                #     battle.main.buddy_swap(Auron)
                #     Auron.defend()
                #     extra_turns[1] = True
                # elif not extra_turns[3] and not Lulu.active():
                #     battle.main.buddy_swap(Lulu)
                #     Lulu.defend()
                else:
                    CurrentPlayer().defend()
        memory.main.wait_frames(9)
        if memory.main.game_over():
            reset.game_over_recover()
    battle.main.wrap_up()
    write_big_text("Dark Ixion (2)")
    memory.main.click_to_control()
    # if od_ready:
    #     logger.info("Yuna has overdrive.")
    #     success = yojimbo_battle(flee_available=True,arena=False)
    # else:
    #     logger.info("Yuna does not have overdrive.")
    #     recharge_overdrives_overworld()
    #     battle.main.wrap_up()
    memory.main.update_formation(Tidus, Wakka, Rikku)
            
        # if not success:
        #     while not memory.main.battle_active():
        #         if memory.main.user_control():
        #             pathing.approach_coords([45,-90], quick_return=True)

        # if not success:
        #     logger.debug("Starting reset process.")
        #     reset.reset_to_main_menu()
        #     logger.debug("Intro screen - load game")
        #     new_game(gamestate="reload_autosave")
        #     logger.debug("Selecting save number.")
        #     load_game.load_save_num(0)
    memory.main.click_to_control()
    while not pathing.set_movement([79,-135]):
        pass
    logger.info("In position to start waiting.")
    
    FFXC.set_neutral()
    # 8300, 8364, 4432 are the three??? actors.
    success=False
    while not success:
        od_ready = Yuna.has_overdrive()
        while not memory.main.battle_active():
            actor_id = 8300
            index = memory.main.actor_index(actor_id)
            if memory.main.user_control():
                if pathing.distance(index) > 80:
                    FFXC.set_neutral()
                else:
                    logger.warning("Moving!!!")
                    memory.main.wait_seconds(2)
                    horse_coords = memory.main.get_actor_coords(index)
                    while memory.main.user_control():
                        pathing.set_movement([horse_coords[0],horse_coords[1]])
            else:
                FFXC.set_neutral()
        FFXC.set_neutral()
        if od_ready:
            success = yojimbo_battle(flee_available=True,arena=False, anima=1)
        else:
            recharge_overdrives_overworld()

        if not success:
            battle.main.wrap_up()
            memory.main.update_formation(Tidus, Wakka, Rikku)
            while pathing.distance(index) < 80:
                if od_ready:
                    pathing.set_movement([131,-168])
                else:
                    pathing.set_movement([79,-135])
            if od_ready:
                touch_and_go()
                while not pathing.set_movement([79,-135]):
                    pass
            FFXC.set_neutral()
            memory.main.wait_seconds(2)
            actor_id = 8300
            index = memory.main.actor_index(actor_id)
            logger.debug("Waiting for horse to move/despawn")
            while pathing.distance(index) < 80:
                pass
            logger.debug("Wait complete")
            success=False

    while not pathing.set_movement([131,-168]):
        pass
    return_to_airship()

def dark_ifrit():
    if memory.main.get_map() == 307:
        return_to_airship()
    navigate_to_airship_destination(destination_name="Bikanel")
    area.chocobos.desert_path()
    FFXC.set_neutral()
    memory.main.update_formation(Lulu, Wakka, Yuna)
    while not pathing.set_movement([-228,726]):
        pass
    pathing.approach_coords([-240,765])
    FFXC.set_neutral()
    memory.main.click_to_control()
    while not pathing.set_movement([-341,998]):
        pass
    while memory.main.user_control():
        FFXC.set_movement(0,1)
    FFXC.set_neutral()
    while not memory.main.battle_active():
        pass
    battle.main.dark_aeon()
    memory.main.await_control()
    area.chocobos.desert_path(start=55,end=1)

    return_to_airship()

def dark_sisters(baaj:int=1, godhand:int=1):
    # air_ship_destination(8+baaj+godhand)
    # navigate_to_airship_destination("Djose")
    logger.info("Ready to approach.")
    
    while not pathing.set_movement([-18,-670]):
        pass
    logger.info("Near")
    while memory.main.user_control():
        FFXC.set_movement(0,-1)
    logger.info("Engaged")
    FFXC.set_neutral()
    while not memory.main.turn_ready():
        if memory.main.battle_results() == 1:
            logger.info("Fail (1) - resetting")
            logger.debug("Starting reset process.")
            reset.reset_to_main_menu()
            logger.debug("Intro screen - load game")
            area.dream_zan.new_game(gamestate="reload_autosave")
            logger.debug("Selecting save number.")
            load_game.load_save_num(0)
            return dark_sisters()
        
    success=False
    while not success:
        success = yojimbo_battle(flee_available=True, arena=False, anima=1)
        if not success:
            logger.info("Fail (2) - resetting")
            logger.debug("Starting reset process.")
            reset.reset_to_main_menu()
            logger.debug("Intro screen - load game")
            area.dream_zan.new_game(gamestate="reload_autosave")
            logger.debug("Selecting save number.")
            load_game.load_save_num(0)
            return dark_sisters()  # Loops back to movement section

    while not pathing.set_movement([-91,-485]):
        pass
    while not pathing.set_movement([-195,-430]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(1,1)
    FFXC.set_neutral()
    memory.main.await_control()
    return_to_airship()

def dark_yojimbo_armor():
    menu.equip_best_armor(character=5)
    menu.equip_best_armor(character=4)
    menu.equip_best_armor(character=1)
    '''
    best_lulu = memory.equipment.find_best_armor(char_id=5, best_conditions=[0x8072,0x800A,0x8038,0x805B])
    if not best_lulu.is_equipped():
        equip_armor(character=5, ability=0x8038)
    best_yuna = memory.equipment.find_best_armor(char_id=1, best_conditions=[0x8072,0x800A,0x8038,0x805B])
    if not best_yuna.is_equipped():
        equip_armor(character=1, ability=0x8038)

    best_wakka = memory.equipment.find_best_armor(char_id=4, best_conditions=[0x8038,0x800A])
    logger.info(f"Best armor found: {best_wakka.is_equipped()} | {best_wakka.abilities()}")
    if not best_wakka.is_equipped():
        equip_armor(character=4, ability=0x8038)
        logger.info("Wakka armor now equipped")
    else:
        logger.info("Wakka armor already equipped")
    logger.info("Best armor equipped for Dark Yojimbo fights.")
    '''

def dark_yojimbo():
    if memory.main.get_map() == 307:
        return_to_airship()
    menu.auto_sort_equipment()
    menu.add_ability(
        owner=1,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 255, 255],
        ability_index=0x8038,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
        close_menu=False,
        full_menu_close=False
    )
    menu.add_ability(
        owner=1,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 0x8038, 255],
        ability_index=0x805B,
        slot_count=4,
        navigate_to_equip_menu=True,
        close_menu=False,
        full_menu_close=False
    )
    menu.add_ability(
        owner=4,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 255, 255],
        ability_index=0x8038,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
        close_menu=False,
        full_menu_close=False
    )
    menu.add_ability(
        owner=4,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 0x8038, 255],
        ability_index=0x805B,
        slot_count=4,
        navigate_to_equip_menu=True,
        close_menu=False,
        full_menu_close=False
    )
    menu.add_ability(
        owner=5,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 255, 255],
        ability_index=0x8038,
        slot_count=4,
        navigate_to_equip_menu=True,
        exit_out_of_current_weapon=False,
        close_menu=False,
        full_menu_close=False
    )
    menu.add_ability(
        owner=5,
        equipment_type=1,
        ability_array=[0x8072, 0x800A, 0x8038, 255],
        ability_index=0x805B,
        slot_count=4,
        navigate_to_equip_menu=True,
        full_menu_close=False
    )
    memory.main.update_formation(Lulu, Wakka, Yuna)
    navigate_to_airship_destination("Gagazet")

    # Fist, have to get to the cave.
    last_map = memory.main.get_map()
    checkpoint = 0
    while checkpoint < 23:
        if memory.main.get_map() != last_map:
            checkpoint += 2
            FFXC.set_neutral()
            logger.debug(f"Checkpoint update: {checkpoint}")
            last_map = memory.main.get_map()
        elif pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
            checkpoint += 1
            logger.debug(f"Checkpoint update: {checkpoint}")
    while not pathing.set_movement([-17,266]):
        pass
    FFXC.set_neutral()
    xbox.menu_b()
    
    # For the detour, we need the following:
    third_battle_complete = False
    detour = [
        [455,927],
        [627,928],
        [711,928]
    ]
    detour_cp = 0
    detour_dir = "forward"

    # Now tele to the back and start walking through Yojimbo battles.
    checkpoint = 49
    direction = 'exit'
    backup_aeon = 0
    dark_yojimbo_armor()
    armor = True
    while memory.main.get_map() != 266:
        if memory.main.user_control():
            if checkpoint == 48 and direction == 'save':
                # save_sphere.touch_and_go()
                direction = 'exit'
                checkpoint -= 1
            elif checkpoint == 38 and not third_battle_complete:
                logger.debug(f"{checkpoint} - Moving to {detour[detour_cp]}")
                if pathing.set_movement(detour[detour_cp]):
                    if detour_dir == "forward":
                        detour_cp += 1
                    else:
                        detour_cp -= 1
                if detour_cp == 3:  # Out of bounds
                    detour_cp = 2
                if detour_cp == -1:  # Out of bounds
                    third_battle_complete = True
                    # direction = 'save'
            elif pathing.set_movement(YojimboFarm.execute(checkpoint)):
                if direction == 'exit':
                    checkpoint -= 1
                else:
                    checkpoint += 1
                logger.debug(f"Checkpoint update: {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                memory.main.wait_frames(2)
                logger.warning(f"Encounter ID: {memory.main.get_encounter_id()}")
                if memory.main.get_encounter_id() < 330:
                    battle.main.flee_all()
                else:
                    backup_aeon=battle.main.dark_aeon(backup_aeon=backup_aeon)
                    if memory.main.game_over():
                        reset.reset_to_main_menu()
                        area.dream_zan.new_game(gamestate="reload_autosave")
                        logger.debug("Selecting save number.")
                        load_game.load_save_num(0)
                        while not pathing.set_movement([-17,266]):
                            pass
                        FFXC.set_neutral()
                        xbox.menu_b()
                        dark_yojimbo_armor()
                        checkpoint = 49
                        armor = False
                    elif checkpoint == 38 and not third_battle_complete:
                        detour_dir = "back"
                        # direction = 'save'
                    elif checkpoint < 47:
                        # direction = 'save'
                        pass
    
    logger.warning(f"Escaped the cave.")
    # while not pathing.set_movement([-330,-159]):
    #     pass
    return_to_airship()

def dark_anima():
    if memory.main.get_map() == 307:
        return_to_airship()
    navigate_to_airship_destination("Gagazet")

    #Teleporter pad.
    while not pathing.set_movement([54,107]):
        pass
    FFXC.set_neutral()
    pathing.approach_coords([70,120], click_through=False)
    FFXC.set_neutral()
    memory.main.wait_frames(90)
    xbox.menu_down()
    xbox.tap_confirm()
    memory.main.click_to_control()
    equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    
    # Now tele to the back and start walking through Yojimbo battles.
    checkpoint = 2
    direction = 'f'
    while memory.main.get_map() != 259:
        if memory.main.user_control():
            if checkpoint == 12:
                # Trial
                while memory.main.user_control():
                    FFXC.set_movement(0,1)
                FFXC.set_neutral()
                logger.debug("Trial start")
                
                while not memory.main.user_control():
                    if memory.main.battle_active():
                        basic_quick_attacks()
                    else:
                        logger.debug(f"{round(memory.main.gt_outer_ring(),2)} | {round(memory.main.gt_inner_ring(),2)}")
                        if (
                            memory.main.gt_outer_ring() > 3.1
                            # or memory.main.gt_outer_ring() < -3.0
                        ):
                            if (
                                memory.main.gt_inner_ring() < 2.9
                                and memory.main.gt_inner_ring() > 1.3
                            ):
                                logger.debug(f"Mark 1")
                                xbox.tap_confirm()
                            elif (
                                memory.main.gt_inner_ring() < 0.1
                                and memory.main.gt_inner_ring() > -1.6
                            ):
                                logger.debug(f"Mark 2")
                                xbox.tap_confirm()
                        # elif (
                        #     memory.main.gt_outer_ring() < -0.7
                        #     and memory.main.gt_outer_ring() > -1.1
                        # ):
                        #     if (
                        #         memory.main.gt_inner_ring() < 2.9
                        #         and memory.main.gt_inner_ring() > 1.3
                        #     ):
                        #         logger.debug(f"Mark 3")
                        #         xbox.tap_confirm()
                        #     elif (
                        #         memory.main.gt_inner_ring() < 0.1
                        #         and memory.main.gt_inner_ring() > -1.6
                        #     ):
                        #         logger.debug(f"Mark 4")
                        #         xbox.tap_confirm()

                checkpoint = 10
                direction = 'b'
                logger.debug(f"Checkpoint update: {checkpoint}")
            elif checkpoint == 7:
                if direction == 'f':
                    if memory.main.get_map() == 272:
                        FFXC.set_movement(0,1)
                    else:
                        checkpoint += 1
                else:
                    if memory.main.get_map() == 310:
                        FFXC.set_movement(0,-1)
                    else:
                        checkpoint -= 1
            elif checkpoint == 1:
                pathing.set_movement([111,-1040])
            elif pathing.set_movement(GagazetCave.execute(checkpoint)) is True:
                if direction == 'f':
                    checkpoint += 1
                else:
                    checkpoint -= 1
                logger.debug(f"Checkpoint update: {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                basic_quick_attacks(quick_return=True)
                battle.main.wrap_up()
            elif checkpoint == 1 and memory.main.diag_progress_flag() == 31:
                xbox.tap_confirm()
    
    logger.warning(f"Back to Gagazet Front")
    success = False
    while not success:
        memory.main.update_formation(Lulu, Wakka, Yuna)
        while not pathing.set_movement([60,40]):
            pass
        while memory.main.user_control():
            FFXC.set_movement(1,0)
        FFXC.set_neutral()
        memory.main.wait_frames(60)
        success = yojimbo_battle(flee_available=True, arena=False, anima=1)
        if not success:
            reset.reset_to_main_menu()
            area.dream_zan.new_game(gamestate="reload_autosave")
            logger.debug("Selecting save number.")
            load_game.load_save_num(0)
    return_to_airship()

def penance():
    if memory.main.get_map() == 307:
        return_to_airship()
    memory.main.update_formation(Tidus, Wakka, Rikku)
    navigate_to_airship_destination("Penance")
    success = False
    while not success:
        success = yojimbo_battle(flee_available=True, arena=False, anima=1)
        if not success:
            reset.reset_to_main_menu()
            area.dream_zan.new_game(gamestate="reload_autosave")
            logger.debug("Selecting save number.")
            load_game.load_save_num(0)
    remove_airship_unlocked_location("Penance")

def primer_cleanup_1(sisters_return:bool=False, baaj:int=1):
    memory.equipment.check_nea_armor()
    if game_vars.ne_armor() != 255:
        equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    else:
        memory.main.set_encounter_rate(0)
    
    if memory.main.get_map() == 307:
        return_to_airship()
    if sisters_return:
        write_big_text("Pathing to Dark Sisters")
    else:
        write_big_text("Primer & Jecht Sphere clean-up")
        
    pref_speed = memory.main.get_game_speed()
    game_vars.set_booster_speed(0)
    memory.main.preferred_game_speed()

    if memory.main.get_map() == 374:
        # air_ship_destination(5+baaj)
        navigate_to_airship_destination("Djose")

        # Aftermath
        while not pathing.set_movement([301,-423]):
            pass
        while not pathing.set_movement([265,-416]):
            pass
        while not pathing.set_movement([253,-449]):
            pass
        last_map = memory.main.get_map()
        while last_map == memory.main.get_map():
            FFXC.set_movement(0,-1)

        # Behind Clasko
        while not pathing.set_movement([297,521]):
            pass
        while not pathing.set_movement([252,326]):
            pass
        while not pathing.set_movement([133,140]):
            pass
        while not pathing.set_movement([60,-11]):
            pass
        while not pathing.set_movement([-20,-355]):
            pass

    if sisters_return:
        return

    # Past dark sisters
    while not pathing.set_movement([-9,-603]):
        pass
    while not pathing.set_movement([-62,-675]):
        pass
    while not pathing.set_movement([-44,-704]):
        pass
    while not pathing.set_movement([-42,-828]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    
    # End of Highroad
    while not pathing.set_movement([-53,254]):
        pass
    while not pathing.set_movement([-66,-74]):
        pass
    while not pathing.set_movement([-142,-267]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)
    
    # Highroad section
    while not pathing.set_movement([608,382]):
        pass
    while not pathing.set_movement([582,320]):
        pass
    while not pathing.set_movement([322,216]):
        pass
    #while not pathing.set_movement([274,227]):
    #    pass
    pathing.approach_coords([255,225], use_raw_coords=True)
    FFXC.set_neutral()
    memory.main.click_to_control()
    while not pathing.set_movement([322,216]):
        pass
    while not pathing.set_movement([582,320]):
        pass
    while not pathing.set_movement([608,382]):
        pass
    while not pathing.set_movement([593,552]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)
    
    # Upper to lower
    while not pathing.set_movement([-68,-53]):
        pass
    while not pathing.set_movement([12,-61]):
        pass
    while not pathing.set_movement([140,-189]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,-1)

    # Lowroad 1
    path = [
        [699,330],
        [626,241],
        [532,178],
        [355,116],
        [217,134],
        [0,0],
        [4,-48],
        [8,-203],
        [114,-310],
        [199,-385],
        [181,-547],
        [25,-863],
        [23,-1075],
        [131,-1286],
        [104,-1527]
    ]
    for i in range(len(path)):
        if path[i] == [0,0]:
            last_map = memory.main.get_map()
            while last_map == memory.main.get_map():
                FFXC.set_movement(0,-1)
        else:
            while not pathing.set_movement(path[i]):
                pass
    
    pathing.approach_coords([115,-1565], use_raw_coords=True)
    FFXC.set_neutral()
    memory.main.click_to_control()
    
    pathing.approach_coords([90,-1570], use_raw_coords=True)
    FFXC.set_neutral()
    memory.main.click_to_control()
    
    for i in range(len(path)-1, -1, -1):
        if path[i] == [0,0]:
            last_map = memory.main.get_map()
            while last_map == memory.main.get_map():
                FFXC.set_movement(1,1)
        else:
            while not pathing.set_movement(path[i]):
                pass
            
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)

        
    # End of Highroad
    while not pathing.set_movement([167,-220]):
        pass
    while not pathing.set_movement([-5,-60]):
        pass
    while not pathing.set_movement([-52,213]):
        pass
    while not pathing.set_movement([-46,316]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(0,1)

    # Past dark sisters
    while not pathing.set_movement([-42,-828]):
        pass
    while not pathing.set_movement([-44,-704]):
        pass
    while not pathing.set_movement([-62,-675]):
        pass
    while not pathing.set_movement([-9,-603]):
        pass
    while not pathing.set_movement([-33,-504]):
        pass
    while not pathing.set_movement([-115,-477]):
        pass
    while not pathing.set_movement([-214,-410]):
        pass
    last_map = memory.main.get_map()
    while last_map == memory.main.get_map():
        FFXC.set_movement(1,1)
    
    # MRR path
    while not pathing.set_movement([-32,-700]):
        pass
    while not pathing.set_movement([-37,-602]):
        pass
    FFXC.set_neutral()
    while memory.main.user_control():
        xbox.tap_confirm()
    memory.main.await_control()
    while not pathing.set_movement([-48,-551]):
        pass
    while not pathing.set_movement([-116,-439]):
        pass
    while not pathing.set_movement([-85,-396]):
        pass
    while not pathing.set_movement([-89,-354]):
        pass
    while not pathing.set_movement([-9,-356]):
        pass
    while not pathing.set_movement([39,-426]):
        pass
    while not pathing.set_movement([116,-337]):
        pass
    while not pathing.set_movement([125,-165]):
        pass
    while not pathing.set_movement([85,-171]):
        pass
    while not pathing.set_movement([12,-221]):
        pass
    while not pathing.set_movement([-67,-191]):
        pass
    while not pathing.set_movement([-90,-143]):
        pass
    while not pathing.set_movement([-116,99]):
        pass
    while not pathing.set_movement([56,131]):
        pass
    while not pathing.set_movement([27,230]):
        pass
    while not pathing.set_movement([-98,330]):
        pass
    while not pathing.set_movement([-49,429]):
        pass
    while not pathing.set_movement([33,435]):
        pass
    while not pathing.set_movement([101,528]):
        pass
    while not pathing.set_movement([44,541]):
        pass
    while not pathing.set_movement([-66,573]):
        pass
    while not pathing.set_movement([-135,676]):
        pass
    while not pathing.set_movement([-69,746]):
        pass
    while not pathing.set_movement([-49,840]):
        pass
    while not pathing.set_movement([42,807]):
        pass
    while not pathing.set_movement([62,843]):
        pass
    while not pathing.set_movement([59,901]):
        pass
    FFXC.set_neutral()
    while memory.main.user_control():
        xbox.tap_confirm()

    # Upper area
    while not pathing.set_movement([-4,-201]):
        pass
    while not pathing.set_movement([96,-81]):
        pass
    while not pathing.set_movement([130,28]):
        pass
    while not pathing.set_movement([109,122]):
        pass

    # First, to get the primer.
    while not pathing.set_movement([26,132]):
        pass
    while not pathing.set_movement([-34,54]):
        pass
    while not pathing.set_movement([-67,58]):
        pass
    while not pathing.set_movement([-121,114]):
        pass
    while not pathing.set_movement([-102,157]):
        pass
    pathing.primer()
    while not pathing.set_movement([-102,157]):
        pass
    while not pathing.set_movement([-121,114]):
        pass
    while not pathing.set_movement([-67,58]):
        pass
    while not pathing.set_movement([-34,54]):
        pass
    while not pathing.set_movement([26,132]):
        pass

    #Lift
    while not pathing.set_movement([29,229]):
        pass
    FFXC.set_neutral()
    while memory.main.user_control():
        xbox.tap_confirm()
    while not pathing.set_movement([62,249]):
        pass
    while not pathing.set_movement([186,260]):
        pass
    while not pathing.set_movement([222,210]):
        pass
    while not pathing.set_movement([210,94]):
        pass
    while not pathing.set_movement([161,47]):
        pass
    pathing.approach_coords([142,44], use_raw_coords=True)
    FFXC.set_neutral()
    memory.main.click_to_control()
    while not pathing.set_movement([161,47]):
        pass
    while not pathing.set_movement([210,94]):
        pass
    
    return_to_airship()
    game_vars.set_booster_speed(pref_speed)
    memory.main.preferred_game_speed()


def primer_cleanup_2():
    # air_ship_destination(13)  # Omega ruins
    navigate_to_airship_destination("Omega")

    memory.equipment.check_nea_armor()
    if game_vars.ne_armor() != 255:
        equip_armor(character=game_vars.ne_armor(), ability=0x801D)
    else:
        memory.main.set_encounter_rate(0)

    path = [
        [-82,-985],
        [-85,-810],
        [-169,-754],
        [-345,-680],
        [-430,-566],
        [-433,-538],
        [-385,-468],
        [-313,-344],
        [-299,-236],
        [-276,-115],
        [-286,-8],
        [-176,69],
        [-74,109],
        [-25,118],
        [9,185],
        [42,285],
        [32,376],
        [31,517]
    ]
    for i in range(len(path)):
        while not pathing.set_movement(path[i]):
            pass
    pathing.approach_coords([8,576])
    FFXC.set_neutral()
    memory.main.click_to_control()

    
    for i in range(len(path)-1,-1,-1):
        while not pathing.set_movement(path[i]):
            pass
    
    return_to_airship()

def force_yojimbo_unlock():
    
    navigate_to_airship_destination("Gagazet")
    memory.main.update_formation(Tidus, Yuna, Wakka)
    checkpoint = 0
    while memory.main.get_map() not in [194, 374]:
        if memory.main.user_control():
            if checkpoint in [5, 14, 59]:
                memory.main.click_to_event_temple(4)
                checkpoint += 1
            elif checkpoint == 19 and memory.main.get_map() == 56:
                checkpoint = 21
            elif checkpoint in [52, 53]:  # Glyph and Yojimbo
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
                return_to_airship()
            elif pathing.set_movement(YojimboFarm.execute(checkpoint)) is True:
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
    

def yojimbo_dialog():
    logger.debug("New Yojimbo Unlock function. (plat)")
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


def nova(checkpoint:int=0):
    if checkpoint == 0:
        rin_equip_dump()
        if not zan_ready():
            recharge_overdrives(align_zan=True)
        # air_ship_destination(13)  # Omega ruins
        navigate_to_airship_destination("Omega")

        memory.equipment.check_nea_armor()
        if not memory.equipment.equipped_armor_has_ability(
            char_num=game_vars.ne_armor(), ability_num=0x801D
        ):
            menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
        menu.equip_weapon(character=0, ability=32772,full_menu_close=True)  # Evade & Counter (Caldabolg)
        
        if not game_vars.yojimbo_unlocked():
            game_vars.set_yojimbo_unlocked()
        memory.main.update_formation(Tidus, Wakka, Rikku)
    
    armor_swap_tidus = memory.equipment.equipped_armor_has_ability(char_num=0)
    armor_swap_wakka = memory.equipment.equipped_armor_has_ability(char_num=4)
    next_aeon = 4
    get_primer = game_vars.platinum()

    last_map = memory.main.get_map()
    while memory.main.get_encounter_id() != 449:
        if memory.main.user_control():
            if checkpoint >= 28 and armor_swap_tidus:
                FFXC.set_neutral()
                menu.equip_armor(character=0, ability=0x8056)
                armor_swap_tidus = False
            if checkpoint >= 28 and armor_swap_wakka:
                FFXC.set_neutral()
                menu.equip_armor(character=4, ability=0x800A)
                armor_swap_wakka = False
            if last_map != memory.main.get_map():
                logger.debug(f"Map change: {memory.main.get_map()}")
                checkpoint += 2
                last_map = memory.main.get_map()
            elif checkpoint == 17 and get_primer:
                pathing.primer()
                get_primer = False
                checkpoint += 1
            else:
                # logger.debug(f"Moving towards: {path[checkpoint]}")
                if pathing.set_movement(OmegaFarm.execute(checkpoint)):
                    logger.debug(f"Checkpoint reached: {checkpoint}")
                    checkpoint += 1
        else:
            FFXC.set_neutral()
            if memory.main.battle_active() and memory.main.turn_ready():
                logger.warning(memory.main.get_encounter_id())
                if memory.main.get_encounter_id() in [440,442,445]:
                    battle.main.flee_all(wrap_up_battle=False)
                else:
                    while memory.main.battle_active():
                        if memory.main.turn_ready():
                            if screen.turn_aeon():
                                CurrentPlayer().attack()
                            elif (
                                memory.main.get_encounter_id() == 439 and
                                memory.main.get_next_turn() == 20 and
                                not Yuna.active()
                            ):
                                battle.main.buddy_swap(Yuna)
                                battle.main.aeon_summon(next_aeon)
                                next_aeon -= 1
                            elif not Tidus.active():
                                battle.main.buddy_swap(Tidus)
                            elif Tidus.is_turn():
                                Tidus.quick_hit()
                            elif not Wakka.active():
                                battle.main.buddy_swap(Wakka)
                            elif Wakka.is_turn():
                                Wakka.defend()
                            elif not Rikku.active():
                                battle.main.buddy_swap(Rikku)
                            else:
                                CurrentPlayer().defend()
                logger.info(f"Battle Complete: {memory.main.get_encounter_id()}")
                if memory.main.game_over():
                    reset.game_over_recover()
                    if checkpoint > 27:
                        checkpoint = 27
                    else:
                        checkpoint = 0
                else:
                    battle.main.wrap_up()
                memory.main.update_formation(Tidus, Wakka, Rikku)
        
    # Now in battle with Omega.
    battle.main.lancet_omega()
    reset.game_over_recover()
    return_to_airship()
    return True

def sphere_grid_lottery(actor_list):
    """
    Returns the actor_list re-ordered based on a weighted lottery.
    """
    grid_instance = get_grid()
    weighted_actors = []
    weights = []

    # Calculate remaining nodes for all involved and find the max
    remaining_nodes_map = {
        actor: grid_instance.count_all_unlockables(actor) 
        for actor in actor_list
    }
    
    max_remaining = max(remaining_nodes_map.values()) if remaining_nodes_map else 1
    if max_remaining == 0: max_remaining = 1

    for actor_id in actor_list:
        levels = memory.sphere_grid.char_sphere_levels(actor_id)
        if levels <= 0:
            continue
            
        remaining = remaining_nodes_map[actor_id]
        
        # Calculate Weight
        weight = max(1, int(levels * (remaining / max_remaining) * 100))
        
        weighted_actors.append(actor_id)
        weights.append(weight)
        
    if not weighted_actors:
        return []

    # Calculate total weight to display percentage odds
    total_weight = sum(weights)
    
    # Log the odds for each participant
    for i in range(len(weighted_actors)):
        actor_id = weighted_actors[i]
        weight = weights[i]
        odds = (weight / total_weight) * 100
        logger.debug(f"Lottery: Actor {actor_id} has {odds:.1f}% chance of winning (Weight: {weight})")

    # Re-order the list based on weights
    shuffled_actors = []
    pool = weighted_actors[:]
    pool_weights = weights[:]

    while pool:
        # random.choices returns a list, so we take the [0] element
        # It handles the weighted selection for us
        winner = random.choices(pool, weights=pool_weights, k=1)[0]
        shuffled_actors.append(winner)
        
        # Remove the winner from the pool so they aren't picked again
        idx = pool.index(winner)
        pool.pop(idx)
        pool_weights.pop(idx)

    logger.debug(f"Lottery: Final execution order: {shuffled_actors}")
    return shuffled_actors

def grid_check():
    # After restocking, perform grid on any ready characters.
    ret_val = None
    remaining_array = [0] * 7
    for i in range(7):
        remaining_array[i] = count_still_locked(actor_id=i)

    test_str = f"Menu: {memory.main.menu_open()} | "
    test_str += f"Dialog: {memory.main.diag_skip_possible()} | "
    test_str += f"Flag: {memory.main.diag_progress_flag()}"
    logger.warning(test_str)
    # memory.main.wait_frames(180)
        
    lottery_array = range(0,7)
    actor_array = sphere_grid_lottery(lottery_array)
    
    for x in actor_array:
        if remaining_array[x] != 0:
            levels = memory.sphere_grid.char_sphere_levels(x)
            if levels > 10:
                ret_val = max_level_ups(
                    x, 
                    include_empty=True,
                    locks=4,
                    clear_luck=True
                )
                update_completion_report()
                logger.info(f"Level ups returned value: {ret_val}")
                if ret_val == "dest_reached" or ret_val == "all_complete":
                    use_and_quit()
                    return grid_check()
                elif ret_val in ["low_spheres", "low_filler_spheres"]:
                    use_and_quit()
                    return "low_spheres"
                elif ret_val == "out_of_teleports":
                    use_and_quit()
                    return ret_val
        
        remaining_array[x] = count_still_locked(actor_id=x)
                
    if memory.main.s_grid_active():
        use_and_quit()
    if ret_val is None:
        ret_val = "normal_return"
    return ret_val
            

def grid_check_early(force=False):
    # logger.warning(memory.main.get_item_slot(86))
    # memory.main.wait_seconds(5)
    count = memory.main.get_item_count(90)
    count2 = memory.main.get_item_count(86)
    if count < 4 and count2 < 4:
        logger.debug("No spheres, we haven't reached that point yet. (D)")
        memory.main.wait_frames(2)
        return

    grid_instance = get_grid() # Get the grid instance
    logger.debug(f"State: {game.state} | Step {game.step}")
    if game.state == 'Nem_Farm' and game.step >= 6:
        fill_empty = True
    elif game.state == 'Platinum' and game.step > 3:
        fill_empty = True
    else:
        fill_empty = False
    
    base_locks = 0
    if force:
        actor_array = [6]
    elif game.state == "Nem_Farm" and game.step >= 6:
        lottery_array = [0,6,4,2]
        if game_vars.platinum():
            lottery_array.append(1)
        actor_array = sphere_grid_lottery(lottery_array)
        base_locks = 3
    else:
        lottery_array = [2,1,6,4,5]
        actor_array = sphere_grid_lottery(lottery_array)
        base_locks = 0
    
    # Perform grid on any ready characters.
    for x in actor_array:  # We only really need these ones.
    # for x in range(6,0,-1):
        perform=True
        levels = memory.sphere_grid.char_sphere_levels(x)
        logger.warning(f"Checking grid for character {x}, Slvls: {levels}")
        for i in range(3):
            sphere_index = memory.main.get_item_slot(70+i)
            if sphere_index == 255:
                sphere_count = 0
            else:
                sphere_count = memory.main.get_item_count_slot(sphere_index)
            # logger.debug(f"Sphere {70+i}, slot {sphere_index}, count {sphere_count}")
            if sphere_count > 90:
                # logger.warning(f"Overflow, spheres type {70+i}.")
                force=True
            if sphere_count < 20:
                logger.warning(f"Not enough spheres of type {70+i}.")
                perform=False
        # logger.warning(f"Perform: {perform} | Force: {force}")
        # memory.main.wait_frames(120)
        if force or perform:
            perform=True
            # memory.main.wait_frames(120)
            if levels > 10:
                # open_grid(x)
                destination = None
                locks = base_locks
                if x == 6:
                    # Rikku has a specific path to follow.
                    if grid_instance.get_node(407).current_content_id == 0x28:
                        locks=4
                        destination=450
                    elif game.state == 'Nem_Farm' and game.step >= 8:
                        if not grid_instance.get_node(7).unlocked_by_characters['Rikku']:
                            logger.warning(f"Check 4: {grid_instance.get_node(7).unlocked_by_characters['Rikku']}")
                            destination=7
                            locks=3
                        elif not grid_instance.get_node(21).unlocked_by_characters['Rikku']:
                            logger.warning(f"Check 5: {grid_instance.get_node(21).unlocked_by_characters['Rikku']}")
                            destination=21
                        elif not grid_instance.get_node(405).unlocked_by_characters['Rikku']:
                            logger.warning(f"Check 2: {grid_instance.get_node(405).unlocked_by_characters['Rikku']}")
                            destination=406
                        elif grid_instance.get_node(1).current_content_id == 0x27:
                            logger.warning(f"Check 3: {grid_instance.get_node(1).current_content_id}")
                            if not grid_instance.get_node(679).unlocked_by_characters['Rikku']:
                                logger.warning(f"Subcheck 3-1")
                                destination=677
                            else:
                                logger.warning(f"Subcheck 3-2")
                                destination=680
                                locks=4
                        elif not grid_instance.get_node(705).unlocked_by_characters['Rikku']:
                            if not (game.state == 'Nem_Farm' and game.step <= 12):
                                logger.warning(f"Check 6: {grid_instance.get_node(705).unlocked_by_characters['Rikku']}")
                                destination=706
                    else:
                        perform=False
                if x == 1:
                    # Yuna needs Use and Steal. Mostly just Use, but whatever.
                    if not grid_instance.get_node(449).unlocked_by_characters['Yuna']:
                        destination=449
                    elif not grid_instance.get_node(450).unlocked_by_characters['Yuna']:
                        destination=449
                    else:
                        perform=False
                # if x == 4:
                #     # Let's get Wakka moving towards strength and hp.
                #     # Obsolete, we have routed out Wakka :D
                #     if not grid_instance.get_node(742).unlocked_by_characters['Wakka']:
                #         destination=743
                #     elif not grid_instance.get_node(741).unlocked_by_characters['Wakka']:
                #         destination=205
                #     elif not grid_instance.get_node(580).unlocked_by_characters['Wakka']:
                #         destination=581
                #     elif not grid_instance.get_node(609).unlocked_by_characters['Wakka']:
                #         destination=608
                #     elif not grid_instance.get_node(705).unlocked_by_characters['Wakka']:
                #         if not (game.state == 'Nem_Farm' and game.step <= 12):
                #             destination=706
                
                # # In case we don't have a pre-planned path, path towards dead ends.
                # if destination == None:
                #     pref_path = grid_instance.find_path_to_nearest_dead_end(start_node=?, x)
                #     if pref_path is not None:
                #         destination = pref_path

                if perform:
                    ret_val = max_level_ups(
                        x, 
                        include_empty=fill_empty, 
                        locks=locks, 
                        dest_index=destination,
                        teleport=False
                    )
                    logger.info(f"Level ups returned value: {ret_val}")
                    if ret_val == "dest_reached":
                        return grid_check_early()
    if memory.main.s_grid_active():
        use_and_quit()

def rikku_provoke():
    grid_instance = get_grid() # Get the grid instance
    while not grid_instance.get_node(21).unlocked_by_characters['Rikku']:
        logger.debug("Attempting to teach Rikku Provoke")
        grid_check_early(force=True)
