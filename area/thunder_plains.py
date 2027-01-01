import logging

from tqdm import tqdm
from tqdm.contrib.logging import logging_redirect_tqdm

import battle.main
import memory.main
import memory.equipment
from memory.main import p2p_distance
import menu
import pathing
import vars
import xbox
import save_sphere
from json_ai_files.write_seed import write_big_text
from paths import ThunderPlainsAgency, ThunderPlainsNorth, ThunderPlainsSouth
from players import Auron, Tidus, Wakka
from area.dream_zan import split_timer
import reset

from json_ai_files.write_seed import write_big_text

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()

FFXC = xbox.controller_handle()


def south_pathing():
    if game_vars.story_mode():
        memory.main.wait_seconds(62)
    memory.main.click_to_control_3()


    next_enc_dist,_ = memory.main.distance_to_encounter()
    #next_enc_dist = 380  # Testing only
    logger.warning(f"Next encounter distance: {next_enc_dist}")

    game_vars.set_l_strike(memory.main.l_strike_count())

    memory.main.update_formation(Tidus, Wakka, Auron)
    memory.main.close_menu()
    count_dodges = memory.main.l_strike_count()
    if game_vars.platinum():
        total_dodges = 200
    else:
        total_dodges = 50
    checkpoint = 0
    save_touched = False
    battle_count = 0

    
    travel_distance = 0
    while memory.main.get_actor_coords(actor_index=0)[1] == 0:
        pass
    last_position = memory.main.get_actor_coords(actor_index=0)
    new_position = last_position
    travel_on = False
    last_map = memory.main.get_map()


    with logging_redirect_tqdm():
        with tqdm(total=total_dodges) as pbar:
            while not memory.main.get_map() in [256,263]:
                if memory.main.user_control():
                    if not travel_on:
                        travel_on = True
                        if memory.main.get_actor_coords(actor_index=0) != new_position:
                            # travel_distance += p2p_distance(last_position,new_position)
                            last_position = memory.main.get_actor_coords(actor_index=0)
                            logger.debug(f"Control regained, Distance travelled: {round(travel_distance,2)}")

                    new_position = memory.main.get_actor_coords(actor_index=0)

                    # Lightning dodging
                    if memory.main.dodge_lightning(game_vars.get_l_strike()):
                        game_vars.set_l_strike(memory.main.l_strike_count())
                        if checkpoint == 34:
                            count_dodges = memory.main.l_strike_count()
                            pbar.update(1)
                            write_big_text(f"Dodging {count_dodges}/{total_dodges}")
                    elif checkpoint == 2 and game_vars.nemesis():
                        checkpoint = 20
                    elif checkpoint == 2 and game_vars.platinum():
                        checkpoint = 20
                    # elif checkpoint == 2 and game_vars.story_mode():
                    #     checkpoint = 20
                    elif checkpoint == 3 and not save_touched:
                        if next_enc_dist in range(375,415):
                            while not memory.main.battle_active():
                                FFXC.set_movement(0,1)
                            FFXC.set_neutral()
                            battle.main.flee_all()
                            if memory.main.game_over():
                                return 999
                            battle.main.wrap_up()
                        save_sphere.touch_and_go()
                        save_touched = True
                    #elif checkpoint == 2 and not game_vars.get_blitz_win():
                    #    checkpoint = 20
                    elif checkpoint == 21:
                        memory.main.touch_save_sphere()
                        save_touched = True
                        checkpoint += 1
                    elif checkpoint == 25:
                        pathing.approach_actor_by_id(actor_id=8219, button='x')
                        memory.main.wait_frames(30)
                        if not memory.main.battle_active():
                            logger.info("One cactuar released!")
                            checkpoint += 1
                        else:
                            logger.info("Cactuar attempt failed.")
                    elif checkpoint == 33:
                        pathing.approach_actor_by_id(actor_id=8219, button='x')
                        memory.main.wait_frames(30)
                        if not memory.main.battle_active():
                            logger.info("Two cactuar released!")
                            checkpoint += 1
                        else:
                            logger.info("Cactuar attempt failed.")
                        logger.info("Now ready to dodge some lightning.")
                    elif checkpoint == 34:
                        memory_dodges = memory.main.consecutive_reached()
                        if memory_dodges == 50 and game_vars.nemesis():
                            checkpoint += 1
                        elif memory_dodges == 200 and game_vars.platinum():
                            checkpoint += 1
                        if memory_dodges == 50 and game_vars.story_mode():
                            checkpoint += 1
                        else:
                            FFXC.set_neutral()
                    elif checkpoint == 39:  # Back to the normal path
                        checkpoint = 10
                        write_big_text("")

                    # General pathing
                    elif memory.main.user_control():
                        if pathing.set_movement(ThunderPlainsSouth.execute(checkpoint)):
                            travel_distance += p2p_distance(last_position,new_position)
                            last_position = new_position
                            logger.debug(f"Reached Checkpoint {checkpoint}, Distance travelled: {round(travel_distance,2)}")
                            checkpoint += 1
                            if checkpoint == 34:
                                write_big_text(f"Dodging {memory.main.l_strike_count()}/{total_dodges}")
                else:
                    FFXC.set_neutral()
                    if memory.main.game_over():
                        reset.game_over_recover()
                        checkpoint = 0
                    if travel_on:
                        travel_on = False
                        travel_distance += p2p_distance(last_position,new_position)
                        last_position = new_position
                        logger.debug(f"Lost control. Distance travelled: {round(travel_distance,2)}")
                    
                    if last_map != memory.main.get_map():
                        logger.warning(f"Map change. Distance for last map: {travel_distance}")
                        travel_distance = 0
                        last_map = memory.main.get_map()

                    if (
                        memory.main.diag_skip_possible()
                        and not memory.main.battle_active()
                        and not game_vars.story_mode()
                    ):
                        xbox.tap_confirm()
                    elif memory.main.battle_active():
                        if not battle.main.thunder_plains(
                            1, battle_count=battle_count
                        ):
                            checkpoint = 0
                    elif memory.main.menu_open():
                        xbox.tap_b()
    
    travel_distance += p2p_distance(last_position,new_position)
    logger.debug(f"End of section. Distance travelled: {round(travel_distance,2)}")
    memory.main.await_control()

    if memory.main.get_map() == 256:
        logger.info("Outside agency")
        while not pathing.set_movement([-73, 14]):
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.menu_b()
        while not pathing.set_movement([-83, 29]):
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.menu_b()
        while not memory.main.get_map() == 263:
            FFXC.set_movement(-1, 1)
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.menu_b()
    logger.warning("Inside agency")
    FFXC.set_neutral()
    # menu.auto_sort_equipment()
    return battle_count


def agency_shop():
    speed_count = memory.main.get_speed()

    # 15 plus two (Spherimorph, Flux), minus 1 because it starts on 1
    speed_needed = max(0, min(2, 14 - speed_count))
    grenade_slot = memory.main.get_item_slot(35)
    if grenade_slot == 255:
        cur_grenades = 0
    else:
        cur_grenades = memory.main.get_item_count_slot(grenade_slot)
    total_grenades_needed = 3 + speed_needed - cur_grenades
    # Don't panic if we have more grenades than expected.
    if total_grenades_needed < 0:
        total_grenades_needed = 0
    if game_vars.story_mode():
        memory.main.wait_seconds(1)
        xbox.tap_confirm()
    else:
        memory.main.click_to_diag_progress(92)
    while memory.main.shop_menu_dialogue_row() != 2:
        xbox.tap_down()  # Select "Got any items?"
    while not memory.main.item_shop_menu() == 7:
        xbox.menu_b()  # Click through until items menu comes up
    while not memory.main.item_shop_menu() == 10:
        xbox.menu_b()  # Select buy command

    # For safety (Wendigo is the worst), buying extra phoenix downs first.
    while memory.main.equip_buy_row() != 1:  # Buy some phoenix downs first
        if memory.main.equip_buy_row() < 1:
            xbox.tap_down()
        else:
            xbox.tap_up()
    while not memory.main.item_shop_menu() == 16:
        xbox.tap_b()
    while memory.main.purchasing_amount_items() != 4:
        if memory.main.purchasing_amount_items() < 4:
            xbox.tap_right()
        else:
            xbox.tap_left()
    while not memory.main.item_shop_menu() == 10:
        # Should result in +8 phoenix downs. Can be dialed in later.
        xbox.tap_b()

    if total_grenades_needed:
        # Then buying grenades for multiple uses through the rest of the run.
        while memory.main.equip_buy_row() != 6:
            if memory.main.equip_buy_row() < 6:
                xbox.tap_down()
            else:
                xbox.tap_up()
        while not memory.main.item_shop_menu() == 16:
            xbox.tap_b()
        while memory.main.purchasing_amount_items() != total_grenades_needed:
            if memory.main.purchasing_amount_items() < total_grenades_needed:
                xbox.tap_right()
            else:
                xbox.tap_left()
        while not memory.main.item_shop_menu() == 10:
            xbox.tap_b()
    memory.main.close_menu()


def agency_shop_part_2():  # We'll grab Auron's weapon from O'aka, Macalania Woods
    # Next, Grab Auron's weapon
    xbox.skip_dialog(0.1)
    FFXC.set_neutral()
    memory.main.click_to_diag_progress(90)
    memory.main.click_to_diag_progress(92)
    while memory.main.shop_menu_dialogue_row() != 1:
        xbox.tap_down()
    all_equipment = memory.equipment.all_equipment()
    tidus_longsword = [
        i
        for i, handle in enumerate(all_equipment)
        if (handle.abilities() == [255, 255, 255, 255] and handle.owner() == 0)
    ][0]
    logger.debug(f"Tidus Longsword in slot: {tidus_longsword}")
    auron_katana = [
        i
        for i, handle in enumerate(all_equipment)
        if (handle.abilities() == [0x800B, 255, 255, 255] and handle.owner() == 2)
    ][0]
    logger.debug(f"Auron Katana in slot: {auron_katana}")
    other_slots = [
        i
        for i, handle in enumerate(all_equipment)
        if (
            i not in [tidus_longsword, auron_katana]
            and handle.equip_status == 255
            and not handle.is_brotherhood()
        )
    ]
    logger.debug(f"Sellable Items in slot: {other_slots}")
    menu.sell_weapon(tidus_longsword)
    # menu.sell_weapon(auron_katana)
    if game_vars.get_blitz_win() and memory.main.get_gil_value() < 8725:
        for loc in other_slots:
            menu.sell_weapon(loc)
            if memory.main.get_gil_value() >= 8725:
                break
    elif not game_vars.get_blitz_win() and memory.main.get_gil_value() < 9550:
        for loc in other_slots:
            menu.sell_weapon(loc)
            if memory.main.get_gil_value() >= 9550:
                break
    if not game_vars.get_blitz_win():
        menu.buy_weapon(0, equip=False)
    menu.buy_weapon(5, equip=False)
    memory.main.close_menu()


def agency():
    logger.info("Arriving at travel agency")
    # Arrive at the travel agency
    memory.main.click_to_control()
    checkpoint = 0
    sigil_obtained = not game_vars.platinum()

    while memory.main.get_map() != 162:
        str_count = memory.main.get_item_count_slot(memory.main.get_item_slot(87))
        if memory.main.user_control():
            if checkpoint == 1:
                pathing.approach_actor_by_id(8250, range=26)
                # while not memory.main.diag_skip_possible():
                #     pathing.set_movement([2, -31])
                #     xbox.tap_b()
                #     memory.main.wait_frames(3)
                FFXC.set_neutral()
                while not memory.main.diag_skip_possible():
                    pass
                agency_shop()
                checkpoint += 1
            elif checkpoint == 4:
                FFXC.set_movement(0, 1)
                memory.main.await_event()
                FFXC.set_neutral()
                memory.main.click_to_control()
                checkpoint += 1
                memory.main.set_game_speed(0)
            elif checkpoint == 7:
                if not game_vars.csr():
                    kimahri_affection = memory.main.affection_array()[3]
                    logger.debug(f"Kimahri affection, {kimahri_affection}")
                    while memory.main.affection_array()[3] == kimahri_affection:
                        pathing.set_movement([27, -44])
                        xbox.tap_b()
                    logger.debug("Updated, full affection array:")
                    logger.debug(memory.main.affection_array())
                checkpoint += 1
            elif checkpoint == 8:
                if memory.main.get_map() == 263:
                    memory.main.check_near_actors_print(max_dist=60, super_coords=True)
                    pathing.approach_actor_by_id(7)
                # while memory.main.user_control():
                #     pathing.set_movement([3, -52])
                #     xbox.tap_b()
                else:
                    FFXC.set_neutral()
                    memory.main.click_to_control()
                    if (
                        game_vars.nemesis() or 
                        game_vars.platinum()
                    ):
                        # Back in and out to spawn the chest
                        FFXC.set_movement(-1, 1)
                        while memory.main.get_map() != 263:
                            pass
                        FFXC.set_neutral()
                        memory.main.wait_frames(3)
                        while memory.main.get_map() != 256:
                            pathing.set_movement([3, -150])
                            xbox.tap_b()
                        FFXC.set_neutral()
                        memory.main.await_control()
                    checkpoint += 1
            elif (
                checkpoint == 9
                and (game_vars.nemesis())
                and str_count < 3
            ):
                pathing.set_movement([-73, 45])
                xbox.tap_b()
            elif (
                checkpoint == 9
                and not sigil_obtained
            ):
                item_index = memory.main.get_item_slot(9)
                item_count = 0
                
                if item_index == 255:
                    while memory.main.get_item_slot(9) == 255:
                        logger.debug(f"A - Index: {item_index} | Count: {item_count}")
                        pathing.approach_coords([-70,45])
                        FFXC.set_neutral()
                        #memory.main.click_to_control()
                else:
                    item_count = memory.main.get_item_count_slot(item_index)
                    while memory.main.get_item_count_slot(item_index) == item_count:
                        logger.debug(f"B - Index: {item_index} | Count: {item_count}")
                        pathing.approach_coords([-70,45])
                        FFXC.set_neutral()
                        #memory.main.click_to_control()
                
                logger.debug("Next one should be Lulu's item.")
                # Now we have all items except Lulu's celestial. One more time.
                pathing.approach_coords([-70,45])
                FFXC.set_neutral()
                logger.debug("Got it. Let's get going!")
                #memory.main.click_to_control()
                sigil_obtained = True
            elif checkpoint == 11:
                pathing.approach_actor_by_id(16452)  # Pick up shield
                memory.main.click_to_control_3()
                checkpoint += 1
                # FFXC.set_movement(0, 1)  # To next map
                # memory.main.click_to_event()

            elif pathing.set_movement(ThunderPlainsAgency.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()
            elif checkpoint in [9,11]:
                xbox.tap_confirm()
    memory.main.preferred_game_speed()

def check_speed():
    return memory.main.get_speed()

def north_pathing(battle_count: int):
    memory.main.click_to_control()
    menu.equip_armor(character=0, ability=0x8028)

    l_strike_count = memory.main.l_strike_count()
    lunar_slot = memory.main.get_item_slot(56) != 255
    speed_count = check_speed()
    
    travel_distance = 0
    last_position = memory.main.get_actor_coords(actor_index=0)
    new_position = last_position
    travel_on = False
    last_map = memory.main.get_map()
    last_story = memory.main.get_story_progress()

    checkpoint = 0
    while memory.main.get_map() != 110:
        if memory.main.user_control():
            if not travel_on:
                travel_on = True
                if memory.main.get_actor_coords(actor_index=0) != new_position:
                    # travel_distance += p2p_distance(last_position,new_position)
                    last_position = memory.main.get_actor_coords(actor_index=0)
                    logger.debug(f"Control regained, Distance travelled: {round(travel_distance,2)}")

            new_position = memory.main.get_actor_coords(actor_index=0)
            
            # Lightning dodging
            if memory.main.dodge_lightning(l_strike_count):
                logger.debug("Dodge")
                l_strike_count = memory.main.l_strike_count()
                
            elif (
                checkpoint >= 19 and 
                memory.main.get_speed() < 3 and
                memory.main.get_item_slot(35) != 255
            ):
                checkpoint = 17
                logger.debug(f"Low on speed spheres. Checkpoint {checkpoint}")
            #elif game_vars.csr() and checkpoint == 14:
            #    checkpoint = 24
            elif checkpoint == 19 and not game_vars.get_blitz_win() and not lunar_slot:
                checkpoint -= 2
                logger.debug(f"No lunar curtain. Checkpoint {checkpoint}")
                

            # General pathing
            elif pathing.set_movement(ThunderPlainsNorth.execute(checkpoint)):
                travel_distance += p2p_distance(last_position,new_position)
                last_position = new_position
                logger.debug(f"Reached Checkpoint {checkpoint}, Distance travelled: {round(travel_distance,2)}")
                checkpoint += 1
        else:
            FFXC.set_neutral()
            if travel_on:
                travel_on = False
                travel_distance += p2p_distance(last_position,new_position)
                last_position = new_position
                logger.debug(f"Lost control. Distance travelled: {round(travel_distance,2)}")
            
            # if last_story != memory.main.get_story_progress():
            #     logger.warning(f"Map/Story change. Distance for last map: {travel_distance}")
            #     memory.main.await_control()
            #     last_story = memory.main.get_story_progress()
            #     travel_distance = 0
            #     new_position = memory.main.get_actor_coords(actor_index=0)
            #     last_position = new_position
            
            if memory.main.diag_skip_possible() and not memory.main.battle_active() and not game_vars.story_mode():
                xbox.menu_b()
            if memory.main.battle_active():
                result = battle.main.thunder_plains(1, battle_count=battle_count)
                if not result:
                    reset.game_over_recover()
                    checkpoint = 0
                lunar_slot = memory.main.get_item_slot(56) != 255
                speed_count = check_speed()
            elif memory.main.menu_open():
                xbox.tap_b()

    FFXC.set_neutral()
    travel_distance += p2p_distance(last_position,new_position)
    logger.debug(f"End of section. Distance travelled: {round(travel_distance,2)}")
    split_timer()
    memory.main.await_control()
    logger.info("Thunder Plains North complete. Moving to the Macalania save sphere.")
    if not game_vars.csr() and not game_vars.story_mode():
        FFXC.set_movement(0, 1)
        xbox.skip_dialog(6)
        FFXC.set_neutral()

        # Conversation with Auron about Yuna being hard to guard.
        memory.main.click_to_control_3()

        FFXC.set_movement(1, 1)
        memory.main.wait_frames(30 * 2)
        FFXC.set_movement(0, 1)
        xbox.skip_dialog(6)
        FFXC.set_neutral()  # Approaching the party

    else:
        while not pathing.set_movement([258, -7]):
            pass
    return True
