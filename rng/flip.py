from memory.main import (
    check_near_actors,
    wait_frames,
    user_control,
    battle_wrap_up_active,
    battle_active,
    turn_ready,
    arena_cursor_2,
    get_map
)
from pathing import (
    approach_actor_by_id,
    set_movement
)
from battle.main import flee_all_tutorial
import xbox
FFXC = xbox.controller_handle()

def reverse_battle_rng(realign=True):
    FFXC.set_neutral()
    check_near_actors()
    approach_actor_by_id(actor_id=20496)
    FFXC.set_neutral()
    wait_frames(63)

    # Start battle
    while not battle_active():
        cursor = arena_cursor_2()
        if cursor < 120:
            xbox.tap_down()
        elif cursor > 150:
            xbox.tap_up()
        else:
            xbox.menu_b()

    while not turn_ready():
        xbox.menu_b()

    # Escape and back out of menu
    flee_all_tutorial()
    while not user_control():
        if battle_wrap_up_active():
            xbox.tap_b()
        else:
            xbox.tap_a()

    if realign:
        # Back to alginment with the path
        this_map = get_map()
        if this_map == 171:  # Miihen agency
            while not set_movement([12,-28]):
                pass
        elif this_map == 59:  # Miihen crossroads
            while not set_movement([-69,156]):
                pass
        elif this_map == 263:  # Thunder Plains Agency
            while not set_movement([-14,-34]):
                pass
        # Nothing for Bikanel Desert.