import logging

import battle.boss
import battle.main
import logs
import memory.main
from memory.main import p2p_distance
import memory.equipment
import menu
import pathing
import rng_track
import save_sphere
import screen
import vars
import xbox
from paths import (
    CalmLands,
    CalmLandsNemesis,
    CalmLandsPlatinum,
    DefenderX,
    GagazetCave,
    GagazetDreamSeq,
    GagazetPeak,
    GagazetPostDream,
    GagazetSnow,
    KelkRonso,
    SeymourFlux,
)
from players import Auron, CurrentPlayer, Kimahri, Rikku, Tidus, Wakka, Yuna
from area.ne_armor import next_green
from json_ai_files.write_seed import write_big_text

logger = logging.getLogger(__name__)
game_vars = vars.vars_handle()
from nemesis.changes import gagazet_lv_4_chest

FFXC = xbox.controller_handle()

def check_gems():
    gem_slot = memory.main.get_item_slot(34)
    if gem_slot < 200:
        gems = memory.main.get_item_count_slot(gem_slot)
    else:
        gems = 0

    gem_slot = memory.main.get_item_slot(28)
    if gem_slot < 200:
        gems += memory.main.get_item_count_slot(gem_slot)
    logger.debug(f"Total gems: {gems}")
    return gems

def has_max_in_both(arr):
    # If the array is empty or has only one element, 
    # it can't have values in both even and odd positions.
    if len(arr) < 2:
        return False

    # Find the maximum value in the entire array
    overall_max = max(arr)

    # Slice the array into even and odd indices
    # even_indices: 0, 2, 4...
    # odd_indices:  1, 3, 5...
    evens = arr[0::2]
    odds = arr[1::2]

    # Check if the overall maximum exists in both slices
    result = (overall_max in evens) and (overall_max in odds)
    # logger.warning(f"Both check: {result}")
    # memory.main.wait_frames(300)
    return result

def calm_lands(checkpoint = 0, plat_second_pass=False):
    memory.main.await_control()
    logger.warning(f"STORY: {memory.main.get_story_progress()}")
    # memory.main.wait_frames(2000)

    # Start by getting away from the save sphere
    if memory.main.get_map() == 329:
        while memory.main.get_map() != 223:
            coords = memory.main.get_coords()
            if coords[1] < (5.5714 * coords[0]) + 122.43:
                pathing.set_movement([35,200])
            else:
                pathing.set_movement([-3,-5])
    FFXC.set_neutral()
    needed_levels = game_vars.get_calm_levels_needed()
    # if game_vars.story_mode():
    #     needed_levels += 1
    
    memory.main.update_formation(Tidus, Rikku, Auron, full_menu_close=False)
    battle.main.heal_up(full_menu_close=True)
    
    # Determine variables for the path forward.
    _, defender_x_drop, _, _, paths = rng_track.nea_track()
    skip_manip = has_max_in_both(paths)
    
    # Enter the cutscene where Yuna muses about ending her journey.
    if not (memory.main.get_coords()[1] >= -1620 and memory.main.user_control()):
        checkpoint = 0
    calm_report()

    travel_distance = 0
    last_position = memory.main.get_coords()
    new_position = last_position
    travel_on = False
    last_map = memory.main.get_map()

    dest_map = 279
    if (game_vars.nemesis() or game_vars.platinum()) and checkpoint <= 2:
        dest_map = 307
    while memory.main.get_map() != dest_map:
        if memory.main.user_control():
            if not travel_on:
                travel_on = True
                if memory.main.get_coords() != new_position:
                    # travel_distance += p2p_distance(last_position,new_position)
                    last_position = memory.main.get_coords()
                    logger.debug(f"Control regained, Distance travelled: {round(travel_distance,2)}")

            new_position = memory.main.get_coords()

            # This accounts for the cutscene on entrance to calm lands.
            if checkpoint < 2 and memory.main.get_coords()[0] < 450:
                checkpoint = 2

            if game_vars.nemesis() or game_vars.platinum():
                if pathing.set_movement(CalmLandsNemesis.execute(checkpoint)):
                    logger.debug(f"Reached Checkpoint {checkpoint}")
                    if checkpoint == 17:
                        if check_gems() < 2 or memory.main.get_yuna_slvl() < needed_levels:
                            checkpoint -= 1
                            FFXC.set_movement(-1, -1)
                            memory.main.wait_frames(60)
                        elif defender_x_drop and memory.main.next_chance_rng_10() != 0:
                            FFXC.set_movement(-1, -1)
                            memory.main.wait_frames(60)
                    else:
                        checkpoint += 1
            else:
                if pathing.set_movement(CalmLands.execute(checkpoint)):
                    travel_distance += p2p_distance(last_position,new_position)
                    last_position = new_position
                    logger.debug(f"Reached Checkpoint {checkpoint}, Distance travelled: {round(travel_distance,2)}")
                    checkpoint += 1
                    if checkpoint == 17:
                        if check_gems() < 2:
                            checkpoint -= 1
                            write_big_text(f"Not enough gems: {check_gems()}/{2}")
                            FFXC.set_movement(-1, -1)
                            memory.main.wait_frames(60)
                        elif memory.main.get_yuna_slvl() < needed_levels:
                            checkpoint -= 1
                            write_big_text(f"Yuna under-level: {memory.main.get_yuna_slvl()}/{needed_levels}")
                            FFXC.set_movement(-1, -1)
                            memory.main.wait_frames(60)
                        elif (
                            not skip_manip and 
                            defender_x_drop == bool(memory.main.next_chance_rng_10() != 0)
                        ):
                            checkpoint -= 1
                            write_big_text(f"Misaligned drop: {defender_x_drop} - {memory.main.next_chance_rng_10()}\n{paths}")
                            FFXC.set_movement(-1, -1)
                            memory.main.wait_frames(60)
                    logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if travel_on:
                travel_on = False
                if memory.main.get_story_progress() != 2385:
                    travel_distance += p2p_distance(last_position,new_position)
                last_position = new_position
                logger.debug(f"Lost control. Distance travelled: {round(travel_distance,2)}")
            
            if last_map != memory.main.get_map():
                logger.warning(f"Map change. Distance for last map: {travel_distance}")
                travel_distance = 0
                last_map = memory.main.get_map()
            if memory.main.battle_active():
                while not memory.main.turn_ready() and not memory.main.game_over():
                    pass
                enc_id = memory.main.get_encounter_id()
                if check_gems() < 2 and enc_id in [273,275,281,283]:
                    logger.info(f"Gems battle")
                    # memory.main.wait_frames(150)
                    battle.main.calm_lands_gems()
                # elif game_vars.story_mode():
                #     logger.info(f"Story mode! Blast 'em!")
                #     # memory.main.wait_frames(150)
                #     battle.main.calm_impulse()
                elif game_vars.mrr_skip_val() and memory.main.get_yuna_slvl() < needed_levels:
                    # We expect to be under levelled on Battle Site logic.
                    logger.info(f"Under-Levelled battle (A)")
                    # memory.main.wait_frames(150)
                    battle.main.calm_impulse()
                elif memory.main.get_yuna_slvl() < needed_levels:
                    # This is to catch if we are under level for some other reason. Needs improvement.
                    logger.info(f"Under-Levelled battle (B)")
                    # memory.main.wait_frames(150)
                    battle.main.calm_impulse()
                elif skip_manip:
                    logger.info(f"Manip not necessary")
                    # memory.main.wait_frames(150)
                    battle.main.flee_all()
                else:
                    logger.info(f"Manip Battls")
                    # memory.main.wait_frames(150)
                    battle.main.calm_lands_manip()
                memory.main.click_to_control_3()
                calm_report()
                memory.main.update_formation(Tidus, Rikku, Auron, full_menu_close=True)
                battle.main.heal_up(full_menu_close=True)
                _, defender_x_drop, _, _, paths = rng_track.nea_track()
                skip_manip = has_max_in_both(paths)
                logger.warning(f"Checkpoint test: {checkpoint}")
                
            elif memory.main.menu_open():
                xbox.tap_confirm()
            elif memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.menu_b()
    travel_distance += p2p_distance(last_position,new_position)
    logger.debug(f"End of section. Distance travelled: {round(travel_distance,2)}")
            

def calm_report():
    rng_track.print_manip_info()

def calm_report_old():
    # Let's report after battle the big text on screen.
    _, defender_x_drop, ronso_first, _, paths = rng_track.nea_track()
    report_str = f"Need to steal {max(0,2 - check_gems())} gem(s).\n"
    report_str += "NEA: "
    if ronso_first:
        report_str += "After Ronso, "
    else:
        report_str += "Before Ronso, "
    if defender_x_drop:
        report_str += "yes drop on X"
    else:
        report_str += "no drop on X"
    rng10_array = memory.main.next_chance_rng_10_full()
    align_array = []
    for i in range(12):
        if i in rng10_array:
            align_array.append(i)
    # logger.warning(f"Array check: {align_array}")

    report_str += f"\nDrop Alignments: {align_array}"
    report_str += f"\nPaths: {paths}"

    write_big_text(report_str)

def defender_x():
    memory.main.await_control()
    menu.prep_calm_lands()
    memory.main.update_formation(Tidus, Wakka, Auron)
    while not pathing.set_movement([67, -255]):
        pass
    FFXC.set_movement(0, 1)
    
    memory.main.await_event()
    FFXC.set_neutral()

    if game_vars.story_mode():
        while not memory.main.turn_ready():
            pass
    else:
        xbox.click_to_battle()
    battle.boss.defender_x()
    FFXC.set_movement(0, 1)
    memory.main.click_to_control()
    rng_track.print_manip_info(pre_x=False)
    next_green()


def to_the_ronso(checkpoint: int = 2):
    rng_track.print_manip_info()
    if checkpoint < 6:
        while memory.main.get_map() != 259:
            if memory.main.user_control():
                if pathing.set_movement(DefenderX.execute(checkpoint)):
                    checkpoint += 1
                    logger.debug(f"Checkpoint {checkpoint}")
            else:
                FFXC.set_neutral()
                if memory.main.diag_skip_possible() and not game_vars.story_mode():
                    xbox.tap_confirm()

    # Now in screen with Ronso
    checkpoint = 0
    logger.manip(memory.main.rng_array_from_index(index=13, array_len=20))
    # memory.main.wait_frames(300)
    while memory.main.get_map() != 244:
        if memory.main.user_control():
            if pathing.set_movement(KelkRonso.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.turn_ready():
                if battle.boss.biran_yenke():
                    logger.warning(f"NE Armor check: {game_vars.ne_armor()}")
                    if game_vars.ne_armor() == 255:
                        rng_track.print_manip_info()
                        logger.manip(memory.main.rng_array_from_index(index=13, array_len=10))
                        # memory.main.wait_frames(300)
                        return
                else:
                    return to_the_ronso(checkpoint=6)
                
            elif memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()


def climb_check_rikku():
    if memory.main.overdrive_state()[6] == 100 or memory.main.get_item_slot(39) != 255:
        return False
    # At some point, we should look ahead and see if there is a good encounter.
    # For now, keep the logic simple.
    return True

def climb_check_yuna(first_check:bool=False):
    if first_check and game_vars.story_mode():
        return True
    if memory.main.get_yuna_slvl() < 4:
        return True
    return False


def gagazet_climb(checkpoint: int = 0):
    # Should appear on the map just before the Ronso hymn
    write_big_text("")
    talk_wantz = bool(game_vars.nemesis() or game_vars.story_mode() or game_vars.platinum())
    braska_sphere = game_vars.platinum()
    charge_rikku = climb_check_rikku()

    # yuna_needs_levels = bool(memory.main.get_slvl_yuna() <= 3)
    yuna_needs_levels = climb_check_yuna(first_check=True)
    nea_equipped_start = not(charge_rikku or yuna_needs_levels)

    memory.main.await_control()
    logger.info("Gagazet path section")
    if not yuna_needs_levels:
        menu.after_ronso()

    if nea_equipped_start:
        if game_vars.ne_armor() < 10:
            if not memory.equipment.equipped_armor_has_ability(
                char_num=game_vars.ne_armor(), ability_num=32797
            ):
                menu.equip_armor(character=game_vars.ne_armor(), ability=32797)
    elif game_vars.ne_armor() < 10 and memory.equipment.equipped_armor_has_ability(
        char_num=game_vars.ne_armor(), ability_num=32797
    ):
        menu.equip_armor(character=game_vars.ne_armor(), ability=99)
    if not charge_rikku:
        memory.main.update_formation(Tidus, Kimahri, Auron, full_menu_close=True)
    else:
        memory.main.update_formation(Tidus, Rikku, Auron, full_menu_close=True)
    
    # Path to the summit starts here.
    while memory.main.get_map() != 285:
        if memory.main.user_control():
            if checkpoint == 10 and braska_sphere:
                checkpoint = 40
                if game_vars.ne_armor() == 255:
                    memory.main.set_game_speed(0)
            elif checkpoint == 44:
                FFXC.set_neutral()
                if game_vars.ne_armor() != 255:
                    pathing.approach_actor_by_id(20549)
                else:
                    memory.main.wait_frames(10)
                    if memory.main.user_control():
                        FFXC.set_movement(1,1)
                        memory.main.wait_frames(4)
                        FFXC.set_neutral()
                        memory.main.wait_frames(10)
                        if memory.main.user_control():
                            while memory.main.user_control():
                                xbox.tap_confirm()
                            memory.main.click_to_control()
                            checkpoint += 1
                            memory.main.preferred_game_speed()
            elif checkpoint == 48:
                checkpoint = 10
                braska_sphere = False
            elif checkpoint == 19 and talk_wantz:
                memory.main.check_near_actors()
                if pathing.approach_actor_by_id(8413):
                    while memory.main.diag_progress_flag() != 35:
                        if game_vars.nemesis() or game_vars.platinum():
                            xbox.tap_confirm()
                    memory.main.wait_seconds(1)
                    xbox.tap_a()
                    xbox.tap_b()
                    talk_wantz = False
            if checkpoint == 22 and (game_vars.nemesis() or game_vars.platinum()):
                gagazet_lv_4_chest()
                checkpoint += 1
            elif pathing.set_movement(GagazetSnow.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.menu_open():
                xbox.tap_confirm()
            elif memory.main.battle_active():
                # Charge Rikku until full, impulse for Yuna levels, otherwise flee all
                if charge_rikku:
                    # Silence grenade negates the need for overdrive here.
                    battle.main.gagazet_path()
                    memory.main.click_to_control()
                    if memory.main.overdrive_state_2()[6] == 100:
                        memory.main.update_formation(Tidus, Kimahri, Auron, full_menu_close=False)
                        if not yuna_needs_levels:
                            menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                        charge_rikku=False
                    else:
                        memory.main.update_formation(Tidus, Rikku, Auron)
                elif yuna_needs_levels:
                    battle.main.calm_impulse()
                    memory.main.click_to_control()
                    yuna_needs_levels = climb_check_yuna()
                    if not yuna_needs_levels:
                        memory.main.update_formation(Tidus, Kimahri, Auron, full_menu_close=False)
                        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D, full_menu_close=False)
                        menu.after_ronso()
                    else:
                        memory.main.update_formation(Tidus, Kimahri, Auron, full_menu_close=True)
                else:
                    battle.main.flee_all()
                    memory.main.click_to_control()
                    memory.main.update_formation(Tidus, Kimahri, Auron, full_menu_close=False)
                    if not charge_rikku and not yuna_needs_levels and game_vars.ne_armor() != 255:
                        menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)
                    memory.main.close_menu()
            elif memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()
    logger.debug("Should now be on the map with Seymour Flux.")


def flux() -> bool:
    logger.info("Flux screen - ready for Seymour again.")
    logger.info(f"REMINDER, VERSION: {game_vars.end_game_version()}")
    FFXC.set_neutral()
    if game_vars.end_game_version() == 3:
        memory.main.update_formation(Tidus, Kimahri, Wakka)
    else:
        memory.main.update_formation(Tidus, Yuna, Auron)
    checkpoint = 0
    get_crest = game_vars.platinum()
    while checkpoint < 8:
        if memory.main.user_control():
            if checkpoint == 7:
                FFXC.set_movement(0, 1)
                FFXC.set_neutral()
                save_sphere.touch_and_go()
                checkpoint += 1
            elif checkpoint == 6 and get_crest:
                pathing.approach_actor_by_id(20482)
                memory.main.click_to_control_3()
                get_crest = False
            # elif checkpoint == 8:
            #    while memory.main.user_control():
            #        FFXC.set_movement(1, 1)
            #    FFXC.set_neutral()
            elif pathing.set_movement(SeymourFlux.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.battle_active():
                logger.info("Flux battle start")
                if not battle.boss.seymour_flux():
                    return False
                # FFXC.set_movement(0,1)
                memory.main.click_to_control()
                # Removed for Terra
                #if game_vars.end_game_version() != 3:
                #    menu.after_flux()
                memory.main.update_formation(Tidus, Kimahri, Auron)
            elif memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()
            elif memory.main.menu_open():
                xbox.tap_confirm()
    return True


def dream(checkpoint: int = 0):
    logger.info("Start of dream segment.")
    if memory.main.get_map() == 285:
        while memory.main.get_map() == 285:
            pathing.set_movement([20,-680])
        FFXC.set_neutral()
    logger.info("Dream should be starting now.")
    memory.main.click_to_control()

    while memory.main.get_map() != 309:
        if memory.main.get_story_progress() == 2590:
            # Outdoors, before finding the kid.
            if memory.main.user_control():
                coords = memory.main.get_coords()
                # Outdoor map
                if coords[0] < -1 and coords[1] > 130:
                    pathing.set_movement([3,126])
                elif coords[0] < 20 and coords[1] > 12:
                    pathing.set_movement([12,10])
                elif coords[0] < 125:
                    pathing.set_movement([129,-1])
                elif coords[0] < 195:
                    pathing.set_movement([200,1])
                else:
                    pathing.set_movement([248,26])
        elif memory.main.get_story_progress() == 2595:
            # Indoors, entering the home.
            if memory.main.user_control():
                coords = memory.main.get_coords()
                if coords[1] < -15:
                    pathing.set_movement([62,-10])
                else:
                    pathing.set_movement([30,10])
            else:
                FFXC.set_neutral()
                if not game_vars.story_mode():
                    xbox.tap_confirm()
        elif memory.main.get_story_progress() == 2600:
            if memory.main.get_map() == 165:
                # Indoors, after talking to boy
                if memory.main.user_control():
                    coords = memory.main.get_coords()
                    if coords[0] < 60:
                        pathing.set_movement([62,-10])
                    elif coords[1] > -45:
                        pathing.set_movement([66,-48])
                    else:
                        pathing.set_movement([150,-48])
                else:
                    FFXC.set_neutral()
                    if not game_vars.story_mode():
                        xbox.tap_confirm()
            else:
                # Outdoors, go talk again.
                if memory.main.user_control():
                    coords = memory.main.get_coords()
                    if coords[1] > 12:
                        pathing.set_movement([226,3])
                    elif coords[0] < 235 and coords[1] > -24:
                        pathing.set_movement([237,-26])
                    elif coords[0] < 285:
                        pathing.set_movement([290,-26])
                    elif pathing.set_movement([315,-12]):
                        pathing.approach_coords([326,0],quick_return=True)
                else:
                    FFXC.set_neutral()
                    if not game_vars.story_mode():
                        xbox.tap_confirm()
    logger.info("Dream sequence over")
    memory.main.click_to_control()



def dream_old(checkpoint: int = 0):
    if game_vars.csr():
        while memory.main.get_map() != 309:
            FFXC.set_movement(1, 1)
    else:
        while not memory.main.cutscene_skip_possible():
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()
            elif memory.main.user_control():
                FFXC.set_movement(1, 1)
        xbox.skip_scene()
    
    FFXC.set_neutral()
    memory.main.click_to_control()
    logger.info("Dream sequence")
    memory.main.wait_frames(3)

    while memory.main.get_map() != 309:
        if memory.main.user_control():
            if checkpoint == 11:
                FFXC.set_movement(-1, 1)
                memory.main.await_event()
                FFXC.set_neutral()
                checkpoint += 1
            elif checkpoint == 15:
                FFXC.set_movement(0, 1)
                memory.main.await_event()
                FFXC.set_neutral()
                checkpoint += 1
            elif checkpoint == 19:
                FFXC.set_movement(-1, -1)
                memory.main.await_event()
                FFXC.set_neutral()
                checkpoint += 1
            elif pathing.set_movement(GagazetDreamSeq.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")

            # Start the final dialog
            if checkpoint == 25:
                xbox.tap_confirm()
        else:
            xbox.tap_confirm()  # Skip all dialog
    logger.info("Dream sequence over")


def cave(checkpoint:int = 0):
    FFXC.set_neutral()
    logger.warning(f"Map: {memory.main.get_map()}")
    if memory.main.get_map() == 309:
        # Standard start point, right after Tidus nap/dream.
        while memory.main.get_map() != 272:
            if memory.main.user_control():
                if memory.main.get_map() == 309 and memory.main.get_coords()[0] > 1160:
                    FFXC.set_movement(0.5, 1)
                    memory.main.wait_frames(3)
                    FFXC.set_movement(0, 1)
                    memory.main.wait_frames(6)
                elif pathing.set_movement(GagazetPostDream.execute(checkpoint)):
                    checkpoint += 1
                    logger.debug(f"Checkpoint {checkpoint}")
            else:
                FFXC.set_neutral()
                if memory.main.diag_skip_possible() and not game_vars.story_mode():
                    xbox.tap_confirm()
                elif memory.main.menu_open():
                    xbox.tap_confirm()
        return cave()
    elif checkpoint == 0:
        if memory.main.get_map() == 272:
            memory.main.await_control()
            # memory.main.wait_frames(90)
            if pathing.distance_coords([-152,-1494]) < 30:
                # Standard start spot, approaching from Sactuary Keeper.
                checkpoint = 0
                logger.warning("Mark 1")
            elif pathing.distance_coords([178,-352]) < 30:
                # After first trial
                checkpoint = 43
                logger.warning("Mark 2")
            else:
                # After second trial
                checkpoint = 43
                logger.warning("Mark 3")
        elif memory.main.get_map() == 310:
            memory.main.await_control()
            if pathing.distance_coords([-72,-459]) > 30:
                # Before first trial
                checkpoint = 8
            else:
                # Before second trial
                checkpoint = 30
        else:
            # Default. Anything we can do with this?
            checkpoint = 0
    
    if game_vars.ne_armor() in range(7):
        if not memory.equipment.equipped_armor_has_ability(
            char_num=game_vars.ne_armor(), ability_num=0x801D
        ):
            menu.equip_armor(character=game_vars.ne_armor(), ability=0x801D)

    memory.main.await_control()
    logger.info(f"Gagazet cave section: {checkpoint}")
    # memory.main.wait_frames(90)

    power_needed = 6
    while memory.main.get_map() != 311:
        if memory.main.user_control():
            if checkpoint == 7:
                if memory.main.get_map() == 310:
                    logger.debug("Now in the trials map.")
                    checkpoint += 1
                else:
                    logger.debug("Into swimming map, first trial.")
                    FFXC.set_movement(0, 1)
                    memory.main.wait_frames(30 * 0.5)
            elif checkpoint == 12:
                logger.info("Trial 1 - Let's Go!!!")
                while memory.main.user_control():
                    FFXC.set_movement(0, 1)
                FFXC.set_neutral()

                logger.debug("Now the trial has started.")
                if game_vars.story_mode():
                    memory.main.wait_seconds(2)
                    xbox.tap_confirm()
                    xbox.tap_confirm()
                    xbox.tap_confirm()
                    xbox.tap_confirm()
                else:
                    xbox.skip_dialog(2)

                # Need logic here for when to start the trial

                FFXC.set_neutral()
                while not memory.main.user_control():
                    if (
                        memory.main.gt_outer_ring() < 2.3
                        and memory.main.gt_outer_ring() > 2.05
                    ):
                        if (
                            memory.main.gt_inner_ring() < 2.9
                            and memory.main.gt_inner_ring() > 1.3
                        ):
                            xbox.tap_confirm()
                        elif (
                            memory.main.gt_inner_ring() < 0.1
                            and memory.main.gt_inner_ring() > -1.6
                        ):
                            xbox.tap_confirm()
                    elif (
                        memory.main.gt_outer_ring() < -0.7
                        and memory.main.gt_outer_ring() > -1.1
                    ):
                        if (
                            memory.main.gt_inner_ring() < 2.9
                            and memory.main.gt_inner_ring() > 1.3
                        ):
                            xbox.tap_confirm()
                        elif (
                            memory.main.gt_inner_ring() < 0.1
                            and memory.main.gt_inner_ring() > -1.6
                        ):
                            xbox.tap_confirm()

                logger.info("First trial complete")
                checkpoint += 1
            elif checkpoint == 17:
                if memory.main.get_map() == 272:
                    logger.info("Leaving the trials map.")
                    checkpoint += 1
                else:
                    logger.info("Back to main map after first trial.")
                    FFXC.set_movement(0, -1)
                    memory.main.wait_frames(30 * 0.5)
            elif checkpoint == 29:
                if memory.main.get_map() == 310:
                    logger.info("Now in the trials map.")
                    checkpoint += 1
                else:
                    logger.info("Into swimming map, second trial.")
                    FFXC.set_movement(0, 1)
                    memory.main.wait_frames(30 * 0.5)
            elif checkpoint == 35:
                FFXC.set_movement(-1, 1)

            elif checkpoint == 42:
                logger.info("Out of swimming map, second trial.")
                if memory.main.get_map() == 272:
                    logger.info("Leaving the trials map.")
                    checkpoint += 1
                else:
                    FFXC.set_movement(0, -1)
                    memory.main.wait_frames(30 * 0.5)
            elif checkpoint == 59:  # Just before sanctuary keeper
                FFXC.set_neutral()
                logger.info("Prepping for Sanctuary Keeper")
                memory.main.update_formation(Tidus, Yuna, Auron)
                checkpoint += 1

                # Determine drops from Yunalesca
                # logs.open_rng_track()
                # import rng_track
                # zombie_results = rng_track.zombie_track(report=True)
                # logs.write_rng_track("Final results:"+str(zombie_results))
            elif pathing.set_movement(GagazetCave.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if checkpoint == 35:
                if memory.main.diag_progress_flag() == 2:
                    logger.info("Second trial start")
                    if game_vars.csr():
                        logger.warning("Version 1")
                        FFXC.set_value("d_pad", 8)
                        memory.main.wait_frames(100)
                        FFXC.set_neutral()
                    else:
                        logger.warning("Version 2")
                        memory.main.wait_frames(90)
                        xbox.menu_b()
                        FFXC.set_value("d_pad", 8)
                        memory.main.wait_frames(90)
                    FFXC.set_neutral()
                    memory.main.click_to_control_dumb()
                    checkpoint += 1
                    logger.info("Second trial is complete")
                elif memory.main.diag_progress_flag() == 3:
                    logger.warning("Version 3")
                    # CSR second trial
                    FFXC.set_value("d_pad", 8)
                    memory.main.wait_frames(10)
                    FFXC.set_neutral()
                    memory.main.click_to_control_dumb()
                    checkpoint += 1
                elif memory.main.battle_active():
                    battle.main.flee_all()
                elif memory.main.diag_skip_possible() and not game_vars.story_mode():
                    xbox.tap_confirm()
            elif memory.main.battle_active():
                if memory.main.get_power() < power_needed:
                    if memory.main.get_encounter_id() == 351:
                        # Two maelstroms and a splasher
                        battle.main.gagazet_cave("down")
                    elif memory.main.get_encounter_id() == 353:
                        # Two glowey guys, two splashers.
                        battle.main.gagazet_cave("right")
                    elif memory.main.get_encounter_id() == 354:
                        # Four groups of splashers
                        battle.main.gagazet_cave("none")
                    elif memory.main.overdrive_state_2()[6] != 100:
                        if memory.main.get_encounter_id() in [351, 352, 353, 354]:
                            battle.main.cave_charge_rikku()
                        else:
                            battle.main.flee_all()
                    else:
                        battle.main.flee_all()
                else:
                    battle.main.flee_all()
                if memory.main.game_over():
                    return checkpoint
            elif memory.main.menu_open():
                xbox.tap_confirm()
            elif checkpoint == 6 or checkpoint == 54:
                if memory.main.battle_active():
                    battle.main.flee_all()
                elif memory.main.diag_skip_possible():
                    # So we don't override the second trial
                    xbox.tap_confirm()

    xbox.click_to_battle()
    if battle.boss.s_keeper():
        return 999
    return 44


def wrap_up():
    logger.info("Cave section complete and Sanctuary Keeper is down.")
    logger.info("Now onward to Zanarkand.")

    checkpoint = 0
    while memory.main.get_map() != 132:
        if memory.main.get_map() == 381:
            FFXC.set_neutral()
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()
        elif memory.main.user_control():
            if memory.main.get_map() == 312 and checkpoint < 6:
                logger.info("Move forward to next map. Final path before making camp.")
                checkpoint = 7
            elif checkpoint == 3:
                # Story progress:
                # - 2635 before hug
                # - 2650 after hug
                # - 2678 after the Mi'ihen scene
                if memory.main.get_story_progress() >= 2651:
                    checkpoint += 1
                    logger.debug(f"Checkpoint {checkpoint}")
                else:
                    pathing.set_movement([786, -819])
                    xbox.tap_confirm()
            elif checkpoint == 6:
                if memory.main.get_map() == 312:
                    logger.info("Final path before making camp.")
                    FFXC.set_neutral()
                    checkpoint += 1
                else:
                    FFXC.set_movement(1, 1)
            elif pathing.set_movement(GagazetPeak.execute(checkpoint)):
                checkpoint += 1
                logger.debug(f"Checkpoint {checkpoint}")
        else:
            FFXC.set_neutral()
            if memory.main.diag_skip_possible() and not game_vars.story_mode():
                xbox.tap_confirm()

    # Resting point before Zanarkand
    logger.debug("Camp")
    FFXC.set_neutral()
    memory.main.await_control()
    memory.main.wait_frames(20)

    last = 999
    next = 999
    credits = False
    next = memory.main.get_map()
    while next != 363:
        if last != next:
            logger.debug(f"Map change: {next}")
            last=next
        if next == 132:
            if memory.main.get_coords()[1] > 160:
                pathing.set_movement([-31,155])
            else:
                pathing.set_movement([-5,75])
        if memory.main.user_control():
            FFXC.set_movement(0, 1)
        else:
            FFXC.set_neutral()
            if (
                next == 132 and
                not credits and
                memory.main.get_story_progress() == 2700
            ):
                credits = True
                sleep_time = 4
                logger.info("Sadness cutscene")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("This is gunna be a while.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Maybe you should go get a drink or something.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Like... what even is this???")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("I just")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("I just can't")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Do you realize that some poor soul")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("not only wrote the entire program for this by himself")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("And then wasted ten minutes to put in this ridiculous dialog?")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Talk about not having a life.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "Ah well, still have some time. Might as well shout out a few people."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "First and most importantly, my wife for putting up with me "
                    + " for two years through this project.",
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info("My wife is the best!")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Next, DwangoAC. He encouraged me to write my own code to do this.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "And he put together the TASbot community which has been hugely helpful."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Shout out to DwangoAC and the TASbot Community. You guys rock!!!")
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "Specifically from the TASbot Community, Inverted "
                    + "wrote the pathing logic for the Egg Hunt section.",
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info("You will see Inverted's work right before the final bosses.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Next, some people from the FFX speedrunning community.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "CrimsonInferno, current world record holder for this category. "
                    + "Dude knows everything about this run!"
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "Crimson re-wrote a great many boss fights for this project. "
                    + "From Spherimorph to Evrae Altana, and probably more."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "Also, 'Rossy__' from the same community. "
                    + "Rossy helped me find a great many things in memory."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "He also taught me a number of things about memory scans, pointers, etc. "
                    + "Dude is super smart."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info("Peppy too. He has found a few key things in memory too.")
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "And last, Mr Tyton from the FFX speedrun community "
                    + "has re-written many pieces of my code."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "He has also done a lot of optimizations I just couldn't get back to."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info(
                    "Legitimately Tyton pushed this project from decent towards "
                    + "excellent when I was running out of steam."
                )
                memory.main.wait_frames(30 * sleep_time)
                logger.info("OK that wraps it up for this bit. I'll catch you when it's done.")
        next = memory.main.get_map()

    logger.info("End of Gagazet section.")

    # if not game_vars.csr():
    #     FFXC.set_movement(0, 1)  # Start of the sadness cutscene.
    #     memory.main.await_event()
    #     FFXC.set_neutral()

    #     memory.main.wait_frames(30 * sleep_time)

    #     memory.main.click_to_control()
    #     logger.info("OMG finally! Let's get to it! (Do kids say that any more?)")
