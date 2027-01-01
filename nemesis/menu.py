import logging

import memory.main
import menu
from menu_grid import (
    grid_up, grid_down, grid_left, grid_right,
    move_first, use_first,
    move_and_use, use_and_move,
    coords_movement, use_and_use_again,
    sel_sphere, use_and_quit,
    use_shift_left
) 
import vars
import xbox
from json_ai_files.write_seed import write_big_text
from sphere_grid.completion_functions import (
    get_grid
)

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()

FFXC = xbox.controller_handle()


def await_move():
    logger.debug("Sphere Grid: Waiting for Move command to be highlighted")
    while not memory.main.s_grid_active():
        logger.debug("The Sphere Grid isn't even open! Awaiting manual recovery.")
        memory.main.wait_frames(30 * 1)
    complete = False
    while not complete:
        menu_val = memory.main.s_grid_menu()
        if menu_val == 11 or menu_val == 255:
            xbox.menu_b()
        elif menu_val == 7:
            cursor_loc = memory.main.cursor_location()
            if cursor_loc[0] == 51 or cursor_loc[1] == 243:
                xbox.menu_up()
            xbox.menu_b()
            complete = True
            memory.main.wait_frames(30 * 0.25)
    logger.debug("Move command highlighted. Good to go.")


def await_use():
    logger.debug("Sphere Grid: Waiting for Use command to be highlighted")
    while not memory.main.s_grid_active():
        logger.debug("The Sphere Grid isn't even open! Awaiting manual recovery.")
        memory.main.wait_frames(30 * 1)
    complete = False
    while not complete:
        menu_val = memory.main.s_grid_menu()
        logger.debug(f"Menu value: {menu_val}")
        if menu_val == 7:
            cursor_loc = memory.main.cursor_location()
            if cursor_loc[0] == 102 or cursor_loc[1] == 14:
                xbox.menu_down()
            xbox.menu_b()
            complete = True
            memory.main.wait_frames(30 * 0.25)
        else:
            xbox.menu_b()
    logger.debug("Use command highlighted. Good to go.")


def await_quit_sg():
    logger.debug("Sphere Grid: attempting to quit")
    while memory.main.s_grid_active():
        menu_val = memory.main.s_grid_menu()
        if menu_val == 255:
            xbox.menu_a()
        elif menu_val == 11:
            xbox.menu_b()
        else:
            xbox.menu_a()
    logger.debug("Back to the main menu")


def open_grid(character, check_levels:bool=True):
    FFXC.set_neutral()
    while not memory.main.s_grid_active():
        if memory.main.user_control() and not memory.main.menu_open():
            xbox.tap_y()
        elif memory.main.menu_number() == 5:  # Cursor on main menu
            while memory.main.get_menu_cursor_pos() != 0:
                memory.main.menu_direction(memory.main.get_menu_cursor_pos(), 0, 11)
            while memory.main.menu_number() == 5:
                xbox.tap_b()
        elif memory.main.menu_number() == 7:  # Cursor selecting party member
            logger.debug("Selecting party member")
            target_pos = memory.main.get_character_index_in_main_menu(character)
            while memory.main.get_char_cursor_pos() != target_pos:
                if (
                    memory.main.get_story_progress() == 2528
                ):  # After B&Y, party size is evaluated weird.
                    memory.main.menu_direction(
                        memory.main.get_char_cursor_pos(), target_pos, 7
                    )
                elif memory.main.party_size() < 3:
                    xbox.menu_down()
                else:
                    # Not working. Use this instead.
                    memory.main.menu_direction(
                        memory.main.get_char_cursor_pos(), target_pos, 7
                    )
            while memory.main.menu_number() == 7:
                xbox.menu_b()
            FFXC.set_neutral()
    FFXC.set_neutral()
    if not check_levels:
        return True
    if confirm_grid_start_point():
        return True
    else:
        use_and_quit()
        memory.main.close_menu()
        return False

# ------------------------------------------------------------
# Nemesis Control functions

def confirm_grid_start_point():
    coords = memory.main.s_grid_cursor_coords()
    if game_vars.nem_checkpoint_ap() != 1 and coords == [340,-669]:
        game_vars.set_nem_checkpoint_ap(1)
    elif game_vars.nem_checkpoint_ap() != 2 and coords == [850,-908]:
        game_vars.set_nem_checkpoint_ap(2)
    elif game_vars.nem_checkpoint_ap() != 3 and coords == [923,-982]:
        game_vars.set_nem_checkpoint_ap(3)
    elif game_vars.nem_checkpoint_ap() != 4 and coords == [898,-601]:
        game_vars.set_nem_checkpoint_ap(4)
    elif game_vars.nem_checkpoint_ap() != 5 and coords == [594,-526]:
        game_vars.set_nem_checkpoint_ap(5)
    elif game_vars.nem_checkpoint_ap() != 6 and coords == [1226,-601]:
        game_vars.set_nem_checkpoint_ap(6)
    elif game_vars.nem_checkpoint_ap() != 7 and coords == [989,-264]:
        game_vars.set_nem_checkpoint_ap(7)
    elif game_vars.nem_checkpoint_ap() != 8 and coords == [1053,-81]:
        game_vars.set_nem_checkpoint_ap(8)
    elif game_vars.nem_checkpoint_ap() != 9 and coords == [1169,-25]:
        game_vars.set_nem_checkpoint_ap(9)
    elif game_vars.nem_checkpoint_ap() != 10 and coords == [778,300]:
        game_vars.set_nem_checkpoint_ap(10)
    elif game_vars.nem_checkpoint_ap() != 11 and coords == [1067,822]:
        game_vars.set_nem_checkpoint_ap(11)
    elif game_vars.nem_checkpoint_ap() != 12 and coords == [224,235]:
        game_vars.set_nem_checkpoint_ap(12)
    elif game_vars.nem_checkpoint_ap() != 13 and coords == [-703,220]:
        game_vars.set_nem_checkpoint_ap(13)
    elif game_vars.nem_checkpoint_ap() != 14 and coords == [-543,292]:
        game_vars.set_nem_checkpoint_ap(14)
    elif game_vars.nem_checkpoint_ap() != 15 and coords == [-808,643]:
        game_vars.set_nem_checkpoint_ap(15)
    elif game_vars.nem_checkpoint_ap() != 16 and coords == [-437,791]:
        game_vars.set_nem_checkpoint_ap(16)
    elif game_vars.nem_checkpoint_ap() != 17 and coords == [-323,652]:
        game_vars.set_nem_checkpoint_ap(17)
    elif game_vars.nem_checkpoint_ap() != 18 and coords == [123,897]:
        game_vars.set_nem_checkpoint_ap(18)
    elif game_vars.nem_checkpoint_ap() != 19 and coords == [-235,-199]:
        game_vars.set_nem_checkpoint_ap(19)
    elif game_vars.nem_checkpoint_ap() != 20 and coords == [111,-564]:
        game_vars.set_nem_checkpoint_ap(20)
    elif game_vars.nem_checkpoint_ap() != 21 and coords == [553,-432]:
        game_vars.set_nem_checkpoint_ap(21)
    elif game_vars.nem_checkpoint_ap() != 22 and coords == [-397,-923]:
        game_vars.set_nem_checkpoint_ap(22)
    elif game_vars.nem_checkpoint_ap() != 23 and coords == [-966,-963]:
        game_vars.set_nem_checkpoint_ap(23)
    elif game_vars.nem_checkpoint_ap() != 24 and coords == [-667,-691]:
        game_vars.set_nem_checkpoint_ap(24)
    elif game_vars.nem_checkpoint_ap() != 25 and coords == [-1122,-498]:
        game_vars.set_nem_checkpoint_ap(25)
    elif game_vars.nem_checkpoint_ap() != 26 and coords == [-990,-55]:
        game_vars.set_nem_checkpoint_ap(26)

    logger.info(f"Next grid confirmed: {game_vars.nem_checkpoint_ap()}")
    return confirm_grid_ready()

def confirm_grid_ready():
    logger.debug(f"Next Version: {game_vars.nem_checkpoint_ap()}")
    logger.debug(f"Current S.lvls: {memory.main.get_tidus_slvl()}")
    logger.debug(f"Needed  S.lvls: {next_ap_needed(game_vars.nem_checkpoint_ap())}")
    if memory.main.get_tidus_slvl() >= next_ap_needed(game_vars.nem_checkpoint_ap()):
        return True
    return False

def perform_next_grid(limit: int = None):
    # Conditions to hard disregard further evaluations.
    if game_vars.nem_checkpoint_ap() == 0:
        logger.debug(f"Something wrong: {game_vars.nem_checkpoint_ap()}")
        game_vars.set_nem_checkpoint_ap(1)
        return perform_next_grid()

    # If the above checks are passed, check Tidus level and do sphere grid.
    if confirm_grid_ready():
        performed = False
        logger.info(f"Attemping Nemesis Grid #{game_vars.nem_checkpoint_ap()}")
        if game_vars.nem_checkpoint_ap() <= 26:
            write_big_text(f"Performing Nemesis grid #{game_vars.nem_checkpoint_ap()}")
        if game_vars.nem_checkpoint_ap() == 1:
            if nem_gridding_1():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 2:
            if nem_gridding_2():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 3:
            if nem_gridding_3():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 4:
            if nem_gridding_4():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 5:
            if nem_gridding_5():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 6:
            if nem_gridding_6():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 7:
            if nem_gridding_7():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 8:
            if nem_gridding_8():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 9:
            if nem_gridding_9():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 10:
            if nem_gridding_10():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 11:
            if nem_gridding_11():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 12:
            if nem_gridding_12():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 13:
            if nem_gridding_13():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 14:
            if nem_gridding_14():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 15:
            if nem_gridding_15():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 16:
            if nem_gridding_16():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 17:
            if nem_gridding_17():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 18:
            if nem_gridding_18():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 19:
            if nem_gridding_19():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 20:
            if nem_gridding_20():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 21:
            if nem_gridding_21():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 22:
            if nem_gridding_22():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 23:
            if nem_gridding_23():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 24:
            if nem_gridding_24():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 25:
            if nem_gridding_25():
                performed = True
        elif game_vars.nem_checkpoint_ap() == 26:
            if nem_gridding_26():
                performed = True
        else:
            performed = False
            logger.info("End of sphere grid, no further grid logic programmed.")
            # game_vars.set_nem_checkpoint_ap(
            #     game_vars.nem_checkpoint_ap() - 1
            # )  # Decrement
        logger.debug(f"Performed for {game_vars.nem_checkpoint_ap()}: {performed}")
        if performed:
            # Increment
            game_vars.set_nem_checkpoint_ap(game_vars.nem_checkpoint_ap() + 1)
            if confirm_grid_ready():
                return perform_next_grid()
            use_and_quit()
            memory.main.close_menu()
        write_big_text("")
        return performed


def next_ap_needed(checkpoint):
    if checkpoint == 1:
        return 13
    if checkpoint == 2:
        return 2
    if checkpoint == 3:
        return 15
    if checkpoint == 4:
        return 25
    if checkpoint == 5:
        return 13
    if checkpoint == 6:
        return 12
    if checkpoint == 7:
        return 9
    if checkpoint == 8:
        return 21
    if checkpoint == 9:
        return 22
    if checkpoint == 10:
        return 18
    if checkpoint == 11:
        return 14
    if checkpoint == 12:
        return 18
    if checkpoint == 13:
        return 4
    if checkpoint == 14:
        return 17
    if checkpoint == 15:
        return 18
    if checkpoint == 16:
        return 10
    if checkpoint == 17:
        return 25
    if checkpoint == 18:
        return 26
    if checkpoint == 19:
        return 17
    if checkpoint == 20:
        return 20
    if checkpoint == 21:
        return 19
    if checkpoint == 22:
        return 24
    if checkpoint == 23:
        return 11
    if checkpoint == 24:
        return 22
    if checkpoint == 25:
        return 22
    if checkpoint == 26:
        return 60
    return 100  # If no further grids are possible, continue indefinitely.


def determine_current_grid():
    # We should now be able to determine the starting point
    # of the sphere grid, specifically when loading into
    # a save file.
    grid_positions = [
        [9999,9999],  # There is no grid zero
        [340,-669],
        [850,-908],
        [923,-982],
        [898,-601],
        [594,-526],
        [1226,-601],
        [989,-264],
        [1053,-81],
        [1169,-25],
        [778,300],
        [1067,822],
        [224,235],
        [-703,220],
        [-543,292],
        [-808,643],
        [-437,791],
        [-363,612],
        [123,897],
        [-235,-199],
        [111,-564],
        [553,-432],
        [-397,-923],
        [-966,-963],
        [-667,-691],
        [-1122,-498],
        [-990,-55],
        [-396,-582]
    ]

    open_grid(character=0)
    game_vars.set_nem_checkpoint_ap(1)
    memory.main.wait_seconds(3)
    for i in range(len(grid_positions)):
        if grid_positions[i] == memory.main.s_grid_cursor_coords():
            game_vars.set_nem_checkpoint_ap(i)
    
    logger.warning(f"Nemesis Sphere Grid checkpoint: {game_vars.nem_checkpoint_ap()}")
    memory.main.wait_seconds(3)
    xbox.tap_back()
    xbox.tap_confirm()
    memory.main.close_menu()
            


# ------------------------------------------------------------
# Nemesis menus


def nem_gridding_1():
    if memory.main.get_power() < 4 or memory.main.get_speed() < 4:
        logger.warning(f"Low on spheres: {memory.main.get_power()} {memory.main.get_speed()}")
        return
    # Requires X levels
    menu.auto_sort_items()
    if open_grid(character=0):
        if game_vars.nem_checkpoint_ap() != 1:
            return perform_next_grid()
        move_first()
        coords_movement([453,-703])
        move_and_use()
        # sel_sphere('power','none') #HP sphere
        # use_and_use_again()
        sel_sphere("lv3", "none")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
            use_and_move()
            coords_movement([776,-833])
            move_and_use()
            sel_sphere("power", "none")
            use_and_move()
            coords_movement([810,-868])
            move_and_use()
            sel_sphere("power", "none")
        use_and_move()
        coords_movement([906,-908])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([850,-908])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_2():
    # Requires 2 levels
    if open_grid(character=0):
        if game_vars.nem_checkpoint_ap() != 2:
            return perform_next_grid()
        move_first()
        coords_movement([923,-982])
        move_and_use()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_3():
    # Starts between the two accuracy nodes, top right of the grid.
    # Requires 13 levels to perform.
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 3:
            return perform_next_grid()
        move_first()
        coords_movement([1106,-645])
        move_and_use()
        sel_sphere("speed", "none")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        use_and_move()
        coords_movement([898,-601])
        move_and_use()
        sel_sphere("power", "none")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        return True
    return False


def nem_gridding_4():
    # Starts on created HP node, just north of Auron.
    # Requires 11 levels to perform.
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 4:
            return perform_next_grid()
        move_first()
        coords_movement([724,-601])
        move_and_use()
        sel_sphere("speed", "none")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        use_and_move()
        coords_movement([594,-526])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        if game_vars.platinum():
            sel_sphere("power", "none")
            use_and_use_again()
        sel_sphere("power", "right")
        return True
    return False


def nem_gridding_5():
    # Starts west of Auron.
    # Requires 11 levels to perform.
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 5:
            return perform_next_grid()
        move_first()
        coords_movement([1062,-541])
        move_and_use()
        sel_sphere("power", "left")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        use_and_move()
        coords_movement([1226,-601])
        move_and_use()
        sel_sphere("power", "down")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        return True
    return False

def nem_gridding_6():
    grid_instance = get_grid() # Get the grid instance
    # Starts east of Auron, on an HP node in the right corner.
    # Requires 9 levels to perform.
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 6:
            return perform_next_grid()
        move_first()
        coords_movement([1062,-437])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("mana", "none")
        use_and_move()
        coords_movement([989,-368])
        move_and_use()
        sel_sphere("power", "left")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        use_and_move()
        coords_movement([989,-264])
        move_and_use()
        sel_sphere("power", "right")
        if grid_instance.get_node(744).current_content_id == 0x27:
            use_and_use_again()
            sel_sphere("lv1", "none")
        return True
    return False


def nem_gridding_7():
    # Starts in the center of the circle, near end of any% grid.
    # Requires 9 levels to perform.
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 7:
            return perform_next_grid()
        move_first()
        coords_movement([1062,-189])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([949,-224])
        move_and_use()
        sel_sphere("mana", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
        use_and_move()
        coords_movement([1053,-81])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_8():
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 8:
            return perform_next_grid()
        move_first()
        coords_movement([1285,241])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([1125,79])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([1057,35])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("lv1", "none")
        use_and_move()
        coords_movement([1169,-25])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_9():  # Ends near Wakka
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 9:
            return perform_next_grid()
        move_first()
        coords_movement([614,136])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([658,256])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([778,300])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_10():  # Starts near Wakka
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 10:
            return perform_next_grid()
        move_first()
        coords_movement([730,416])
        move_and_use()
        sel_sphere("lv2", "none")
        use_and_move()
        coords_movement([882,564])
        move_and_use()
        sel_sphere("lv2", "none")
        use_and_move()
        coords_movement([826,564])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([922,604])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([882,668])
        move_and_use()
        sel_sphere("lv4", "none")
        use_and_move()
        coords_movement([842,790])
        move_and_use()
        sel_sphere("lv4", "none")
        use_and_move()
        coords_movement([874,822])
        move_and_use()
        sel_sphere("lv4", "none")
        use_and_move()
        coords_movement([1067,822])
        move_and_use()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_11():  # Back from Ultima to Wakka's grid
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 11:
            return perform_next_grid()
        move_first()
        coords_movement([502,300])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([288,299])
        move_and_use()
        sel_sphere("lv1", "none")
        use_and_move()
        coords_movement([224,235])
        move_and_use()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_12():  # Through Kimahri's grid to Rikku's.
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 12:
            return perform_next_grid()
        move_first()
        coords_movement([79,108])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-81,108])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-149,304])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("mana", "none")
        use_and_move()
        coords_movement([-703,220])
        move_and_use()
        sel_sphere("ability", "none")
        use_and_use_again()
        sel_sphere("ability", "none")
        return True
    return False


def nem_gridding_13():  # Start on the Steal command
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 13:
            return perform_next_grid()
        move_first()
        coords_movement([-543,292])
        move_and_use()
        sel_sphere("power", "right")
        use_and_use_again()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_14():
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 14:
            return perform_next_grid()
        move_first()
        coords_movement([-631,292])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("mana", "none")
        use_and_move()
        coords_movement([-703,452])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-922,529])
        move_and_use()
        sel_sphere("mana", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-808,643])
        move_and_use()
        sel_sphere("mana", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_15():  # Weird off-shoot with the three +1 strength nodes
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 15:
            return perform_next_grid()
        move_first()
        coords_movement([-775,678])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-584,635])
        move_and_use()
        sel_sphere("power", "right")
        use_and_use_again()
        sel_sphere("power", "right")
        use_and_use_again()
        sel_sphere("power", "left")
        use_and_move()
        coords_movement([-633,827])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-437,791])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_16():
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 16:
            return perform_next_grid()
        move_first()
        coords_movement([-363,612])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-323,652])
        move_and_use()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_17():  # Ends near Lulu
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 17:
            return perform_next_grid()
        move_first()
        coords_movement([-173,767])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-105,1013])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("mana", "none")
        use_and_move()
        coords_movement([7,1073])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([7,1013])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([87,1093])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([123,897])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        return True


def nem_gridding_18():  # All the way back to Kimahri grid
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 18:
            return perform_next_grid()
        move_first()
        coords_movement([-81,-52])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-235,-199])
        move_and_use()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_19():
    grid_instance = get_grid() # Get the grid instance
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 19:
            return perform_next_grid()
        move_first()
        coords_movement([-90,-350])
        move_and_use()
        sel_sphere("power", "left")
        use_and_move()
        coords_movement([63,-268])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        if grid_instance.get_node(1).current_content_id == 0x27:
            grid_left()
            grid_left()
            move_and_use()
            sel_sphere("lv1", "none")
            use_and_move()
            grid_up()
            grid_up()
        coords_movement([-61,-564])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([111,-564])
        move_and_use()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_20():  # Starts next to Haste node
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 20:
            return perform_next_grid()
        move_first()
        coords_movement([380,-525])
        move_and_use()  # Into Auron's grid
        sel_sphere("power", "none")
        if game_vars.platinum():
            use_and_use_again()
            sel_sphere("power", "none")
            use_and_move()
            coords_movement([276,-629])
            move_and_use()
            sel_sphere("power", "none")
            use_and_move()
            coords_movement([306,-385])
            move_and_use()
            sel_sphere("power", "none")
            use_and_use_again()
            sel_sphere("speed", "none")
        use_and_move()
        coords_movement([553,-432])
        move_and_use()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_21():  # Auron's grid back to Tidus
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 21:
            return perform_next_grid()
        move_first()
        coords_movement([-45,-608])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-214,-807])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-397,-923])
        move_and_use()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_22():
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 22:
            return perform_next_grid()
        move_first()
        coords_movement([-641,-843])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-641,-1003])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-926,-1027])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-926,-923])
        move_and_use()
        sel_sphere("lv3", "none")
        use_and_move()
        coords_movement([-966,-963])
        move_and_use()
        sel_sphere("power", "none")
        return True
    return False


def nem_gridding_23():
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 23:
            return perform_next_grid()
        move_first()
        coords_movement([-982,-923])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-740,-721])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-667,-691])
        move_and_use()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_24():
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 24:
            return perform_next_grid()
        move_first()
        coords_movement([-740,-561])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-740,-673])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-814,-542])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-1194,-658])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-1122,-498])
        move_and_use()
        sel_sphere("speed", "none")
        return True
    return False


def nem_gridding_25():  # End Tidus grid, Quick Hit
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 25:
            return perform_next_grid()
        move_first()
        coords_movement([-1078,-542])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-1078,-482])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_move()
        coords_movement([-892,-354])
        move_and_use()
        sel_sphere("speed", "none")
        use_and_use_again()
        sel_sphere("lv3", "none")
        use_and_move()
        coords_movement([-892,-306])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-932,-210])
        move_and_use()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-990,-55])
        move_and_use()
        sel_sphere("ability", "none")
        use_and_use_again()
        sel_sphere("lv3", "none")
        return True
    return False


# Backtrack to Auto-life, or can go through Yuna's grid on refactor.
def nem_gridding_26():
    if (
        memory.main.get_item_slot(84) == 255
        or memory.main.get_item_count_slot(memory.main.get_item_slot(84)) == 1
    ):
        return False
    if open_grid(0):
        if game_vars.nem_checkpoint_ap() != 26:
            return perform_next_grid()
        move_first()
        if game_vars.platinum():
            coords_movement([-537,-298])
            move_and_use()
            sel_sphere("ability", "none")
            use_and_move()
        coords_movement([-284,-582])
        move_and_use()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-340,-526])
        move_and_use()
        sel_sphere("lv4", "none")
        use_and_move()
        coords_movement([-396,-582])
        move_and_use()
        sel_sphere("ability", "none")
        return True
    return False

def auron_beef_up():
    open_grid(2,check_levels=False)
    move_first()
    coords_movement([668,-497])
    move_and_use()
    sel_sphere("power", "left")
    use_and_move()
    coords_movement([1018,-557])
    move_and_use()
    sel_sphere("power", "right")
    use_and_move()
    coords_movement([645,-28])
    move_and_use()
    sel_sphere("power", "none")
    use_and_move()
    coords_movement([467,35])
    move_and_use()
    sel_sphere("power", "none")
    use_and_move()
    coords_movement([363,-69])
    move_and_use()
    sel_sphere("power", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_quit()
    memory.main.close_menu()


def lulu_bribe():
    grid_instance = get_grid() # Get the grid instance
    open_grid(5,check_levels=False)
    logger.warning(grid_instance.get_node(527).unlocked_by_characters['Lulu'])
    if not grid_instance.get_node(527).unlocked_by_characters['Lulu']:
        move_first()
        coords_movement([268,1045])
        move_and_use()
        sel_sphere("ability", "none")
    use_and_quit()


def kimahri_dispel():
    open_grid(3,check_levels=False)
    move_first()
    # grid_up()
    # grid_left()
    # grid_left()
    coords_movement([-751.0, 336.0])
    move_and_use()
    sel_sphere("lv2", "none")
    use_and_move()
    # grid_left()
    # grid_down()
    coords_movement([-851.0, 410.0])
    move_and_use()
    sel_sphere("ability", "none")
    use_and_use_again()
    sel_sphere("ret", coords=[-1.0, -136.0])
    use_shift_left("rikku")
    # This should always lead into rikku_all()

def rikku_all():
    # Kimahri must have returned to Lancet first to make this work.
    # This should always occur immediately after kimahri_dispel()
    
    # open_grid(character=6,check_levels=False)
    use_first()
    sel_sphere("friend", coords=[-1.0, -136.0])
    use_and_move()
    # logger.warning("SOMEONE PLEASE CHECK THIS!!! PROGRAM FORCE-ENDING!!!")
    # quit()
    coords_movement([-117,-448])
    move_and_use()
    sel_sphere("ability", "none")
    use_and_move()
    coords_movement([-45,-608])
    move_and_use()
    sel_sphere("ability", "none")
    use_and_quit()
    memory.main.close_menu()


def yuna_use_command():
    if game_vars.platinum():
        return
    open_grid(1,check_levels=False)
    use_first()
    sel_sphere("friend", "none")
    use_and_move()
    grid_right()
    move_and_use()
    sel_sphere("ability", "none")
    use_and_use_again()
    sel_sphere("ability", "none")
    use_and_quit()
    memory.main.close_menu()


def wakka_aim_command():
    if game_vars.platinum():
        return
    open_grid(4,check_levels=False)
    move_first()
    grid_right()
    grid_up()
    move_and_use()
    sel_sphere("ability", "none")
    use_and_quit()
    memory.main.close_menu()


def rikku_nulblaze():
    if game_vars.platinum():
        return
    open_grid(6,check_levels=False)
    move_first()
    grid_down()
    grid_down()
    grid_left()
    grid_left()
    grid_left()
    move_and_use()
    sel_sphere("lv2", "none")
    use_and_move()
    grid_left()
    grid_left()
    grid_left()
    grid_left()
    grid_up()
    grid_left()
    grid_left()
    grid_down()
    move_and_use()
    sel_sphere("ability", "none")
    use_and_quit()
    memory.main.close_menu()


def str_boost():
    open_grid(0,check_levels=False)
    use_first()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_move()
    coords_movement([-267.0, -656.0])
    move_and_use()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_move()
    coords_movement([-340.0, -478.0])
    move_and_use()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("strength", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_use_again()
    sel_sphere("power", "none")
    use_and_use_again()
    sel_sphere("power", "none")

    if game_vars.platinum():
        use_and_move()
        coords_movement([-414,-656])
        move_and_use()
        sel_sphere("strength", "none")
        use_and_use_again()
        sel_sphere("strength", "none")
        use_and_use_again()
        sel_sphere("strength", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_move()
        coords_movement([-537,-410])
        move_and_use()
        sel_sphere("strength", "none")
        use_and_use_again()
        sel_sphere("power", "none")
        use_and_use_again()
        sel_sphere("ability", "none")
        use_and_use_again()
        sel_sphere("ability", "none")
        use_and_move()
        coords_movement([-581,-342])
        move_and_use()
        sel_sphere("ability", "none")
        use_and_use_again()
        sel_sphere("strength", "none")
        use_and_use_again()
        sel_sphere("power", "none")

        # Now to update some nodes in memory
        grid_instance = get_grid()
        grid_instance.check_all_node_types()  # General update
        current_node = grid_instance.get_node(341)  # Usually needs fixing
        current_node.change_node_type(0x05)
        current_node.set_unlocked_status(character_id="Tidus", status=True)
        
        current_node = grid_instance.get_node(338)  # Usually needs fixing
        current_node.set_unlocked_status(character_id="Tidus", status=True)


    use_and_quit()
        
    memory.main.close_menu()


# ------------------------------
# Nemesis menus


def arena_purchase_1():
    memory.main.wait_frames(60)
    xbox.tap_b()
    memory.main.wait_frames(15)
    xbox.tap_b()  # Tidus catcher
    memory.main.wait_frames(15)
    xbox.tap_up()
    xbox.tap_b()  # Confirm
    memory.main.wait_frames(15)
    xbox.tap_b()  # Do not equip
    memory.main.wait_frames(15)
    xbox.tap_down()
    xbox.tap_b()  # Yuna catcher
    memory.main.wait_frames(15)
    xbox.tap_up()
    xbox.tap_b()  # Confirm
    memory.main.wait_frames(15)
    xbox.tap_up()
    xbox.tap_b()  # Do equip
    memory.main.wait_frames(15)
    xbox.tap_a()
    memory.main.wait_frames(15)
    xbox.tap_a()
    memory.main.wait_frames(15)
    xbox.tap_up()
    xbox.tap_a()
    memory.main.wait_frames(15)
    xbox.tap_b()
    memory.main.wait_frames(60)


def remove_all_nea():
    menu.remove_all_nea()
