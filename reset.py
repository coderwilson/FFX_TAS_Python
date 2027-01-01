import datetime
import logging

import logs
import memory.main
from memory.main import user_control, turn_ready, battle_wrap_up_active
import vars
import xbox
from json_ai_files.write_seed import write_big_text

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()

FFXC = xbox.controller_handle()

def game_over_recover(load_autosave:bool=True):
    logger.info("game_over_recover: start")
    starting_map = memory.main.get_map()
    # if memory.main.get_story_progress() <= 8:
    #     logger.info("game_over_recover: early_reset")
    #     return False  # Can't game over before the first battle
    if memory.main.user_control():
        logger.info("game_over_recover: user control")
        return False
    while memory.main.get_map() != 23:
        test_str = "game_over_recover: "
        test_str += f"{memory.main.game_over()} | "
        test_str += f"{memory.main.battle_wrap_up_active()} | "
        test_str += f"{memory.main.battle_active()} | "
        test_str += f"{memory.main.user_control()}"
        logger.debug(test_str)
        if not memory.main.game_over():
            logger.info("game_over_recover: trigger error")
            return False
        # if memory.main.battle_wrap_up_active():
        #     logger.debug("Wrap up is active!!!")
        #     return False
        # if memory.main.battle_active():
        #     logger.debug("Battle is active again!!!")
        #     return False
        if memory.main.user_control():
            memory.main.wait_frames(9)
            if memory.main.user_control():
                logger.info("game_over_recover: User Control Achieved")
                return False
        xbox.tap_confirm()
    logger.info("game_over_recover: Splash screen achieved.")

    if load_autosave:
        logger.debug(f"game_over_recover (A): {starting_map} > {memory.main.get_map()}.")
        new_game(gamestate="reload_autosave")
        while memory.main.get_map() == 23:
            logger.debug(f"game_over_recover (B): {starting_map} > {memory.main.get_map()}.")
            FFXC.set_neutral()
            xbox.tap_confirm()
    memory.main.game_over_reset()
    logger.debug(f"Map: {starting_map} > {memory.main.get_map()}.")
    return True


def mid_run_reset(land_run: bool = False, start_time=datetime.datetime.now()):
    logger.info("mid_run_reset")
    if land_run:
        end_time = logs.time_stamp()
        total_time = end_time - start_time
        logs.write_stats("Total time:")
        logs.write_stats(str(total_time))
        logger.info(f"The game duration was: {total_time}")
        logger.info(
            "This duration is intended for comparison reference only, "
            + "not as a true timer."
        )
        logger.info("Please do not use this as your submitted time.")
        memory.main.wait_frames(30)
        logger.info("--------")
        logger.info("In order to conform with speedrun standards,")
        memory.main.wait_frames(60)
        logger.info("we now wait until the end of the credits and stuff")
        memory.main.wait_frames(60)
        logger.info("and then will open up the list of saves.")
        memory.main.wait_frames(60)
        logger.info(
            "This will show the autosave values, which conforms to the speedrun rules."
        )
        # Bring up auto-save
        while memory.main.get_map() != 23:
            if memory.main.get_map() in [348, 349]:
                xbox.tap_start()
            elif memory.main.cutscene_skip_possible():
                xbox.skip_scene()
        memory.main.wait_frames(180)
        while not memory.main.save_menu_open():
            xbox.tap_b()
        memory.main.wait_frames(180)
        xbox.menu_a()
        xbox.menu_a()
        xbox.menu_a()
    else:
        
        memory.main.wait_frames(60)
        # reset_to_main_menu()
        game_over_recover()

    # Now to re-start (no longer functional as of CSR 1.5.2)
    # game_vars.set_start_vars()
    # rng_seed = memory.main.rng_seed()
    # if land_run:
    #     rng_seed += 0
    #     if rng_seed == 256:
    #         rng_seed = 0
    # logs.reset_stats_log()
    # logs.next_stats(rng_seed)  # Start next stats file
    # if game_vars.rng_mode() in ["set", "preferred"]:
    #     memory.main.set_rng_seed(rng_seed)
    # logger.info(f"This run will be using RNG seed: {rng_seed}")
    # logs.next_stats(rng_seed)
    # logs.write_stats("RNG seed:")
    # logs.write_stats(rng_seed)
    # gamestate = "none"
    # step_counter = 1

    # notice_str = "Game over resulting in\naVIna learning more about\nseed "
    # notice_str += str(game_vars.rng_seed_num())
    # notice_str += "\nPlease re-run this same seed."
    # write_big_text(notice_str)
    # quit()

    try:
        return gamestate, step_counter
    except:
        return None, None


def _attempt_reset():
    logger.info("_attempt_reset")
    memory.main.wait_frames(30 * 0.07)
    if memory.main.s_grid_active():
        logger.debug("Reset: S-grid open")
        from menu_grid import (
            ready_use_sphere,
            first_position,
            quit_grid_ready,
            move_use_menu,
            move_ready,
            move_active,
            move_complete,
            use_ready,
            ready_select_sphere,
        )

        while memory.main.s_grid_active():
            if ready_use_sphere():
                logger.debug("Using the current item.")
                xbox.menu_b()
            elif first_position():
                logger.debug("Opening the Quit menu")
                xbox.menu_a()
            elif quit_grid_ready():
                logger.debug("quitting sphere grid")
                xbox.menu_b()
            elif (
                move_use_menu()
                or move_ready()
                or move_active()
                or move_complete()
                or use_ready()
                or ready_select_sphere()
            ):
                xbox.menu_a()
        while memory.main.menu_number() != 5:
            pass
    if memory.main.game_over() and memory.main.get_map() != 374:
        logger.debug("Reset: game over")
        while memory.main.get_map() not in [23, 62, 348, 349]:
            if memory.main.user_control():
                return
            xbox.tap_b()
            return
    if battle_wrap_up_active():
        logger.debug("Reset: end of battle")
        while battle_wrap_up_active():
            xbox.menu_b()
    if memory.main.menu_open():
        logger.debug("Reset: menu open")
        memory.main.close_menu()
    while not (user_control() or turn_ready()) and memory.main.get_map() not in [
        23,
        62,
        348,
        349,
    ]:
        logger.debug(f"Wrong map: {memory.main.get_map()} | {user_control()} | {turn_ready()} | {memory.main.battle_active()}")

    while memory.main.get_map() not in [23, 348, 349]:
        logger.info("Attempting reset")
        logger.info(f"FFX map: {memory.main.get_map()}")
        memory.main.set_map_reset()
        memory.main.wait_frames(30)
        memory.main.force_map_load()
        memory.main.wait_frames(30)


def reset_to_main_menu():
    logger.info("reset_to_main_menu")
    FFXC.set_neutral()
    if memory.main.user_control():
        return
    if memory.main.get_story_progress() <= 8:
        logger.debug("Early game reset")
        _attempt_reset()
    elif memory.main.game_over() and memory.main.get_map() != 374:
        logger.debug("Game Over reset")
        while not memory.main.get_map() in [21,23]:
            if memory.main.user_control():
                return
            xbox.menu_b()
    elif memory.main.battle_active():
        logger.info("Battle Active reset (force game over)")
        while not memory.main.turn_ready():
            if memory.main.user_control():
                return
            xbox.menu_a()
        memory.main.reset_battle_end()
        while memory.main.get_map() not in [23, 348, 349]:
            if memory.main.user_control():
                return
            xbox.menu_b()

    else:
        logger.debug("Basic Reset")
        _attempt_reset()
    logger.info("Resetting")


def reset_no_battles():
    logger.info("reset_no_battles")
    memory.main.wait_frames(90)
    while not (user_control() or turn_ready()) and memory.main.get_map() not in [
        23,
        62,
        348,
        349,
    ]:
        xbox.tap_a()

    while memory.main.get_map() not in [23, 348, 349]:
        logger.info("Attempting reset")
        logger.info(f"FFX map: {memory.main.get_map()}")
        memory.main.set_map_reset()
        memory.main.wait_frames(30 * 0.1)
        memory.main.force_map_load()
        memory.main.wait_frames(30 * 1)


def new_game(gamestate):
    logger.info("Starting the game")
    logger.debug(f"Gamestate: {gamestate}")

    last_message = 0
    # New version
    if gamestate == "none":  # New Game
        while memory.main.get_map() != 0:
            if memory.main.get_map() != 23:
                if last_message != 1:
                    last_message = 1
                    logger.info("Attempting to get to New Game screen")
                FFXC.set_value("btn_start", 1)
                memory.main.wait_frames(1)
                FFXC.set_value("btn_start", 0)
                memory.main.wait_frames(1)
            elif memory.main.save_menu_open():
                if last_message != 2:
                    last_message = 2
                    logger.info("Load Game menu is open. Backing out.")
                xbox.tap_a()
            elif memory.main.save_menu_cursor() == 1:
                if last_message != 3:
                    last_message = 3
                    logger.info("New Game is not selected. Switching.")
                xbox.menu_up()
            else:
                if last_message != 4:
                    last_message = 4
                    logger.info("New Game is selected. Starting game.")
                xbox.menu_b()
        if game_vars.use_legacy_soundtrack():
            memory.main.click_to_diag_progress(6,force=True)
            # tts.message("Setting original soundtrack")
            memory.main.wait_frames(3)
            xbox.tap_down()
            memory.main.wait_frames(3)
            memory.main.click_to_diag_progress(8,force=True)
        else:
            memory.main.click_to_diag_progress(7,force=True)
            #for i in range(8):
            #    xbox.tap_b()
    else:  # Load Game
        while not memory.main.save_menu_open():
            if memory.main.get_map() != 23:
                FFXC.set_value("btn_start", 1)
                memory.main.wait_frames(1)
                FFXC.set_value("btn_start", 0)
                memory.main.wait_frames(1)
            elif memory.main.save_menu_cursor() == 0:
                xbox.menu_down()
            else:
                xbox.menu_b()
