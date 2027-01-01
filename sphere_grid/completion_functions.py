from sphere_grid.sphere_grid_library import SphereGrid, NODE_TYPE_MAP
import memory.main
import memory.sphere_grid
from menu_grid import (
    move_first,
    use_first,
    move_and_use,
    use_and_move,
    use_and_use_again,
    move_and_quit,
    use_and_quit,
    use_and_wait,
    sel_sphere,
    coords_movement
)
from memory.unlocks import od_mode_unlocks
from menu import open_grid
import nemesis.arena_prep
import nemesis.arena_select
import logging
import battle.main
from players import (
    Rikku, Tidus, Wakka,
    Yuna, Auron, Lulu, Kimahri
)
from json_ai_files.write_seed import write_big_text, write_custom_message
import xbox
import menu
import vars
from memory.equipment import equipped_weapon_has_ability
game_vars = vars.vars_handle()

logger = logging.getLogger(__name__)

_grid = None  # Use an internal variable, convention for "private" globals
grid_file_path = "sphere_grid/grid_info.json"

def get_grid():
    """
    Returns the initialized SphereGrid instance.
    Initializes it if it hasn't been already.
    """
    global _grid
    if _grid is None:
        logger.info(f"Initializing SphereGrid from {grid_file_path}")
        _grid = SphereGrid(grid_file_path)
    return _grid

# Now, all functions needing 'grid' will call get_grid()
def stock_all_locks(limit:int=3, to_airship:bool=True):
    # Defaults to the first three, which we can do without unlocking Nemesis.
    if memory.main.get_map() == 307:
        starting_point = 'arena'
    elif memory.main.get_map() == 374:
        nemesis.arena_select.arena_return()
        starting_point = 'airship'
    else:
        starting_point = f'Unknown-{memory.main.get_map()}'
    
    need1 = 0
    need2 = 0
    need3 = 0
    need4 = 0

    grid_instance = get_grid()
    memory.main.update_formation(Tidus, Wakka, Rikku)

    need1 = grid_instance.get_node_count("Lv. 1 Lock")
    slot = memory.main.get_item_slot(81)
    current1 = memory.main.get_item_count_slot(slot)
    logger.manip(f"Stock 1: {need1} - {current1} = {need1-current1}")
    while current1 < need1:
        nemesis.arena_prep.arena_npc()
        nemesis.arena_select.arena_menu_select(1)
        nemesis.arena_select.start_fight(area_index=9, monster_index=1)
        battle.main.bribe_battle(spare_change_value=25000)
        nemesis.arena_select.arena_menu_select(4)
        memory.main.update_formation(Tidus, Wakka, Rikku)
        need1 = grid_instance.get_node_count("Lv. 1 Lock")
        slot = memory.main.get_item_slot(81)
        current1 = memory.main.get_item_count_slot(slot)
        logger.manip(f"Stock 1: {need1} - {current1} = {need1-current1}")

    if limit >= 2:
        need2 = grid_instance.get_node_count("Lv. 2 Lock")
        slot = memory.main.get_item_slot(82)
        current2 = memory.main.get_item_count_slot(slot)
        logger.manip(f"Stock 2: {need2} - {current2} = {need2-current2}")
        while current2 < need2:
            nemesis.arena_prep.arena_npc()
            nemesis.arena_select.arena_menu_select(1)
            nemesis.arena_select.start_fight(area_index=10, monster_index=8)
            battle.main.bribe_battle(spare_change_value=580000)
            nemesis.arena_select.arena_menu_select(4)
            memory.main.update_formation(Tidus, Wakka, Rikku)
            need2 = grid_instance.get_node_count("Lv. 2 Lock")
            slot = memory.main.get_item_slot(82)
            current2 = memory.main.get_item_count_slot(slot)
            logger.manip(f"Stock 2: {need2} - {current2} = {need2-current2}")

    if limit >= 3:
        need3 = grid_instance.get_node_count("Lv. 3 Lock")
        slot = memory.main.get_item_slot(83)
        current3 = memory.main.get_item_count_slot(slot)
        logger.manip(f"Stock 3: {need3} - {current3} = {need3-current3}")
        while current3 < need3:
            nemesis.arena_prep.arena_npc()
            nemesis.arena_select.arena_menu_select(1)
            nemesis.arena_select.start_fight(area_index=11, monster_index=4)
            battle.main.bribe_battle(spare_change_value=1125000)
            nemesis.arena_select.arena_menu_select(4)
            memory.main.update_formation(Tidus, Wakka, Rikku)
            need3 = grid_instance.get_node_count("Lv. 3 Lock")
            slot = memory.main.get_item_slot(83)
            current3 = memory.main.get_item_count_slot(slot)
            logger.manip(f"Stock 3: {need3} - {current3} = {need3-current3}")

    if limit >= 4:
        need4 = grid_instance.get_node_count("Lv. 4 Lock")
        slot = memory.main.get_item_slot(84)
        current4 = memory.main.get_item_count_slot(slot)
        write_big_text(f"Lv.4 Key Spheres - {current4}/{need4}")
        logger.manip(f"Stock 4: {need4} - {current4} = {need4-current4}")
        while current4 < need4:
            # if memory.main.get_gil_value() > 500000:
            #     memory.main.update_formation(Tidus, Yuna, Rikku)
            # else:
            memory.main.update_formation(Tidus, Wakka, Rikku)
            nemesis.arena_prep.arena_npc()
            nemesis.arena_select.arena_menu_select(1)
            # if memory.main.get_gil_value() > 500000:
            #     nemesis.arena_select.start_fight(area_index=8, monster_index=7)
            #     battle.main.bribe_battle(spare_change_value=245000)
            # else:
            nemesis.arena_select.start_fight(area_index=15, monster_index=7)
            battle.main.shadow_gem_farm()  # Same logic works both ways.
            nemesis.arena_select.arena_menu_select(4)
            if game_vars.check_plat_test_mode():
                # Only works if plat test mode is active.
                memory.main.set_item_count(item_num=84,quantity=90)
            need4 = grid_instance.get_node_count("Lv. 4 Lock")
            slot = memory.main.get_item_slot(84)
            current4 = memory.main.get_item_count_slot(slot)
            write_big_text(f"Lv.4 Key Spheres - {current4}/{need4}")
            logger.manip(f"Stock 4: {need4} - {current4} = {need4-current4}")
    
    menu.equip_weapon(character=6, ability=0x8019,full_menu_close=False)
    menu.equip_weapon(character=4, ability=0x8019,full_menu_close=False)
    menu.equip_weapon(character=0, ability=0x8019,full_menu_close=True)
    logger.debug(f"Returning to starting point: {starting_point}")
    if starting_point == 'airship' and to_airship:
        nemesis.arena_select.return_to_airship()

def stock_return_sphere():
    # Assume we start at the arena.
    nemesis.arena_prep.arena_npc()
    nemesis.arena_select.arena_menu_select(1)
    nemesis.arena_select.start_fight(area_index=9, monster_index=2)
    battle.main.bribe_battle(spare_change_value=50000)
    nemesis.arena_select.arena_menu_select(4)
    memory.main.update_formation(Tidus, Wakka, Rikku)

def check_for_activatable_nodes(actor_id, include_luck: bool = False):
    """
    Checks the current node and all immediately adjacent nodes 
    to see if any are eligible for activation.
    """
    grid_instance = get_grid()
    start_node_id = grid_instance.character_at_node(actor_id)
    char_name = memory.main.name_from_number(actor_id)
    
    # 1. Check current node first
    nodes_to_check = [start_node_id] + grid_instance.get_node(start_node_id).adjacent_node_ids
    
    for node_id in nodes_to_check:
        node = grid_instance.get_node(node_id)
        is_luck_node = (0x16 <= getattr(node, 'current_content_id', 0) <= 0x19)
        logger.info(f"Node Type: {getattr(node, 'current_content_id', 0)} - Is Luck: {is_luck_node}")
        if is_luck_node and not include_luck:
            continue
        # Check if the node exists and is not already unlocked by this character
        if node and not node.unlocked_by_characters.get(char_name, False):
            # If the node is traversable (e.g., not a locked gate that needs a key)
            if grid_instance._is_node_traversable(node_id):
                logger.info(f"Priority Activation: Node {node_id} is available for {char_name}. Activating now.")
                return True
    return False

def nearest_interesting_node(
    actor_id, include_empty:bool=True, locks:int=0, 
    target_node_id: int | None = None, clear_luck:bool=False,
    teleport:bool=True
):
    grid_instance = get_grid()
    dist_dict, nodes_dict = {}, {}
    start_node = grid_instance.character_at_node(actor_id)
    char_name = memory.main.name_from_number(actor_id)
    char_levels = memory.sphere_grid.char_sphere_levels(actor_id)
    
    target_path = []
    path_nodes = None
    final_target_id = target_node_id

    # 1. Determine Target/Path Priority
    if final_target_id is None:
        # LOOKAHEAD: Search for dead-end within depth of 4
        if locks >= 4:
            target_path = grid_instance.find_path_to_nearest_lv4_lock(start_node, actor_id, MAX_DISTANCE=7)
        if len(target_path) == 0:
            target_path = grid_instance.find_path_to_nearest_dead_end(start_node, actor_id, MAX_DISTANCE=7, include_luck=clear_luck)
            
        
        if target_path:
            final_target_id = target_path[-1]
            path_nodes = set(target_path)
    if final_target_id is not None and path_nodes is None:
        path_nodes = set(grid_instance.find_shortest_path(start_node, final_target_id) or [])
    
    logger.info(f"{actor_id}, Locks: {locks}, Target: {final_target_id}, Luck: {clear_luck}, Empty: {include_empty}")

    # --- 2. Find Nearest Nodes (Constrained by path_nodes) ---
    
    # Lock nodes
    if locks >= 1 and memory.main.get_item_slot(81) != 255:
        nodes_dict["lv1"], dist_dict["lv1"] = grid_instance.find_nearest_node_of_type(start_node, "Lv. 1 Lock", path_nodes)
    if locks >= 2 and memory.main.get_item_slot(82) != 255:
        nodes_dict["lv2"], dist_dict["lv2"] = grid_instance.find_nearest_node_of_type(start_node, "Lv. 2 Lock", path_nodes)
    if locks >= 3 and memory.main.get_item_slot(83) != 255:
        nodes_dict["lv3"], dist_dict["lv3"] = grid_instance.find_nearest_node_of_type(start_node, "Lv. 3 Lock", path_nodes)
    if locks >= 4 and memory.main.get_item_slot(84) != 255:
        nodes_dict["lv4"], dist_dict["lv4"] = grid_instance.find_nearest_node_of_type(start_node, "Lv. 4 Lock", path_nodes)
    
    # Luck node
    if clear_luck:
        nodes_dict["luck"], dist_dict["luck"] = grid_instance.find_nearest_node_of_type(start_node, "Luck_Up", path_nodes)
    
    # Multi-unlock nodes
    nodes_dict["single"], dist_dict["single"] = grid_instance.find_nearest_multi_unlock_for_character(start_node, char_name, 1, path_nodes, include_empty=include_empty)
    nodes_dict["double"], dist_dict["double"] = grid_instance.find_nearest_multi_unlock_for_character(start_node, char_name, 2, path_nodes, include_empty=include_empty)
    nodes_dict["triple"], dist_dict["triple"] = grid_instance.find_nearest_multi_unlock_for_character(start_node, char_name, 3, path_nodes, include_empty=include_empty)

    # --- 3. Determine Best Node (Shortest distance along the constrained path or general search) ---
    
    best_dist = None
    best_key = None
    logger.warning(dist_dict)

    # Initialize best_dist/best_key from the dict
    for key in dist_dict:
        current_dist = dist_dict[key]
        if current_dist is None:
            continue
            
        if best_dist is None or current_dist < best_dist:
            best_dist = current_dist
            best_key = key
            continue

        if current_dist > char_levels and not teleport:
            continue
        
        # Complex tie-breakers (Reincorporated exactly as you had them)
        elif key == "double" and best_key == "single" and current_dist - dist_dict.get("single", 0) == 1:
            best_dist = current_dist
            best_key = key
        elif key == "triple":
            if best_key == "double" and current_dist - dist_dict.get("double", 0) <= 1:
                best_dist = current_dist
                best_key = key
            elif best_key == "single" and current_dist - dist_dict.get("single", 0) <= 2:
                best_dist = current_dist
                best_key = key


    # --- 4. Final Decision and Path Traversal ---

    # Case A: A target path was set (explicit or dead-end)
    if final_target_id is not None:
        
        # If the best node is found *along* the constrained path, we need to travel along it.
        path_target_id = nodes_dict[best_key]
        # Get the full shortest path to the intermediate best node.
        full_path = grid_instance.find_shortest_path(start_node, path_target_id)
        if not full_path or len(full_path) == 0:
            logger.info(f"Cannot path to selected target {path_target_id}. Re-running without target.")
            return nearest_interesting_node(actor_id=actor_id, include_empty=include_empty, locks=locks, target_node_id = None, clear_luck=clear_luck, teleport=False)

        # Determine the maximum distance we can travel: min(char_levels, distance to target)
        travel_distance = min(char_levels, len(full_path) - 1)
            
        # The final node to land on is at the maximum travel distance
        final_node_id = full_path[travel_distance]
        
        logger.info(f"== Pathing along constrained path. Target: {path_target_id}. Max travel: {travel_distance} steps.")
        logger.info(f"Targeting final node: {final_node_id} (Type: {best_key})")
        return final_node_id, best_key, travel_distance


    # Case B: No target path was set (General Search / Priority 3)
    
    # If no interesting node was found at all
    if best_key is None:
        logger.debug(f"== No interesting nodes anywhere. Return (B)")
        return None, None, None
    
    # If best node is too far, but we have enough Sphere Levels (char_levels) to travel part of the way
    if best_dist > 16:
        # Find shortest path to the best overall node (regardless of distance)
        next_path = grid_instance.find_shortest_path(start_node, nodes_dict[best_key])
            
        # Check if there is a teleport option available.
        if teleport:
            tele_check, tele_node, tele_method = evaluate_teleport(
                target_node_id=next_path[-1],
                full_path=next_path,
                actor_id=actor_id
            )
            logger.info(f"Response from tele check: {tele_check}, {tele_node}, {tele_method}")
            if tele_check:
                return tele_node, tele_method, 1
            elif tele_method == "No_Spheres":
                return None, "No_Teleports", 0
        
        elif next_path and char_levels >= 1:
            final_node_index = min(char_levels, len(next_path) - 1)
            final_node = next_path[final_node_index]
            travel_dist = final_node_index
            # Otherwise, travel as far as possible along that path (up to char_levels)
            logger.info("== No interesting nodes in range. Traveling along path toward furthest goal.")
            logger.info(f"Targeting node {final_node} at distance {travel_dist}.")
            return final_node, "shortened_path", travel_dist
        
        # Fallback if char_levels is too low or no path exists
        else:
            logger.debug(f"== No interesting nodes in range and cannot travel. Return (C)")
            return None, None, None

    # Case C: Best node found is within char_levels range in the general search
    if char_levels is not None and best_dist <= char_levels:
        logger.info(f"== Best node identified: {nodes_dict[best_key]}")
        logger.info(f"== Type: {best_key} | Dist: {best_dist}")
        return nodes_dict[best_key], best_key, best_dist
    
    # Final checks
    logger.debug(f"== No interesting nodes in range and cannot travel. (X)")
    if teleport:
        return nearest_interesting_node(
            actor_id=actor_id, include_empty=include_empty, locks=locks, 
            target_node_id=target_node_id, clear_luck=clear_luck,
            teleport=False
        )
    elif char_levels == 0:
        # Can't move if we have no levels.
        return None, None, None

    # Finally, just move as far as we can towards any interesting node...
    # If the best node is found *along* the constrained path, we need to travel along it.
    path_target_id = nodes_dict[best_key]
    # Get the full shortest path to the intermediate best node.
    full_path = grid_instance.find_shortest_path(start_node, path_target_id)

    # Determine the maximum distance we can travel: min(char_levels, distance to target)
    travel_distance = min(char_levels, len(full_path) - 1)
        
    # The final node to land on is at the maximum travel distance
    final_node_id = full_path[travel_distance]
    
    logger.info(f"Moving as far as we can towards: {final_node_id} (Type: {best_key})")
    return final_node_id, best_key, travel_distance
    

def evaluate_teleport(target_node_id, full_path, actor_id):
    grid_instance = get_grid() # Get the grid instance
    # total_locked = sum(count_still_locked(actor_id=i) for i in range(7))
    actor_name = memory.main.name_from_number(actor_id)
    
    distance_to_target = len(full_path) - 1
    logger.debug(f"Teleport check - Distance: {distance_to_target}")
    
    # Check for Teleport Sphere or Return Sphere
    logger.info(f"Tele: {memory.main.get_item_count(98)} | Return: {memory.main.get_item_count(96)}")
    has_teleport = bool(memory.main.get_item_count(98) >= 1)
    has_return = bool(memory.main.get_item_count(96) >= 1)

    if not (has_teleport or has_return):
        return False, None, "No_Spheres"

    for node_id in reversed(full_path):
        unlocked_by = grid_instance.get_node_unlocked_by(node_id)
        logger.info(f"Testing Node {node_id} - {unlocked_by}")
        
        # Check specific unlock conditions
        actor_unlocked = unlocked_by.get(actor_name, False)
        other_unlocked = any(name != actor_name and unlocked for name, unlocked in unlocked_by.items())

        # Return sphere requires activation by the CURRENT actor
        if has_return and actor_unlocked:
            logger.debug("Returning return_sphere")
            return True, node_id, "return_sphere"
    
        # Teleport sphere requires activation by any OTHER actor (excluding current actor)
        if has_teleport and other_unlocked:
            logger.debug("Returning teleport_sphere")
            return True, node_id, "teleport_sphere"
        
    return False, None, None

def max_level_ups(
    actor_id, 
    include_empty:bool=True, 
    locks:int=0, 
    dest_index=None,
    clear_luck:bool=False,
    teleport:bool=True
) -> str:
    grid_instance = get_grid() # Get the grid instance
    # These will avoid opening the grid while on low spheres.
    count = memory.main.get_item_count(90)
    remaining_fillers = grid_instance.count_remaining_fillers()
    if count < min(3, remaining_fillers):
        logger.debug(f"No Mdef spheres, we haven't reached that point yet. ({count})")
        return "low_filler_spheres"
    if memory.main.get_item_count_slot(memory.main.get_item_slot(70)) < 4:
        logger.warning(f"Out of power spheres!")
        char_levels = 0
        return "low_spheres"
    if memory.main.get_item_count_slot(memory.main.get_item_slot(71)) < 4:
        logger.warning(f"Out of mana spheres!")
        char_levels = 0
        return "low_spheres"
    if memory.main.get_item_count_slot(memory.main.get_item_slot(72)) < 4:
        logger.warning(f"Out of speed spheres!")
        char_levels = 0
        return "low_spheres"

    grid_big_text_update()
    start = grid_instance.character_at_node(actor_id)
    char_levels = memory.sphere_grid.char_sphere_levels(actor_id)
    logger.debug(f"==== Starting max level up function for {actor_id}: {char_levels} ====")
    logger.debug(f"Include empty nodes:  {include_empty}")
    if not memory.main.s_grid_active() or actor_id != memory.main.s_grid_char():
        open_grid(actor_id)
        grid_instance.refresh_live_states()
    err_type = None
    if check_for_activatable_nodes(actor_id):
        use_first()
        target = grid_instance.character_at_node(actor_id)
        tar_type = "current_node"
    else:
        target, tar_type, dist = nearest_interesting_node(
            actor_id=actor_id, 
            include_empty=include_empty, 
            locks=locks,
            target_node_id=dest_index,
            clear_luck=clear_luck
        )
        logger.debug(f"{target} | {tar_type} | {grid_instance.get_node(target)}")
        if tar_type == "shortened_path":
            move_first()
            dest = list(grid_instance.get_node(target).position)
            logger.info(f"Moving to position: {dest}")
            coords_movement(dest)
            move_and_quit()
            memory.main.close_menu()
            grid_big_text_update(clear=True)
            return tar_type
        elif tar_type == "No_Teleports":
            move_and_quit()
            memory.main.close_menu()
            grid_big_text_update(clear=True)
            tar_type = "out_of_teleports"
            return tar_type
        elif target is None:
            move_and_quit()
            memory.main.close_menu()
            grid_big_text_update(clear=True)
            tar_type = "No_target_selected"
            return tar_type
        elif tar_type == "master_sphere":
            pass
        elif tar_type == "warp_sphere":
            perform_warp(sphere_type="warp", dest_node=target)
        elif tar_type == "teleport_sphere":
            perform_warp(sphere_type="tele", dest_node=target)
        elif tar_type == "return_sphere":
            perform_warp(sphere_type="ret", dest_node=target)
        else:
            move_first()
            try:
                dest = list(grid_instance.get_node(target).position)
                logger.info(f"Moving to position: {dest}")
                coords_movement(dest)
                move_and_use()
            except Exception as e:
                logger.warning(f"Error occurred: {e}")
                logger.warning(f"Target node: {target}")
                logger.error("Program terminating")
                quit()
                exit()

    while char_levels is not None and char_levels >= 1:
        grid_instance.check_all_node_types()
        remaining_fillers = grid_instance.count_remaining_fillers()
        if tar_type == "master_sphere":
            char_levels = memory.sphere_grid.char_sphere_levels(actor_id)
            while char_levels != 0:
                use_first()
                sel_sphere("master")
                update_completion_report()
                char_levels = count_still_locked(actor_id=actor_id)
            return "all_complete"
        elif memory.main.get_item_count_slot(memory.main.get_item_slot(70)) < 4:
            logger.warning(f"Out of power spheres!")
            char_levels = 0
            err_type = "low_spheres"
        elif memory.main.get_item_count_slot(memory.main.get_item_slot(71)) < 4:
            logger.warning(f"Out of mana spheres!")
            char_levels = 0
            err_type = "low_spheres"
        elif memory.main.get_item_count_slot(memory.main.get_item_slot(72)) < 4:
            logger.warning(f"Out of speed spheres!")
            char_levels = 0
            err_type = "low_spheres"
        elif memory.main.get_item_count(90) < min(2, remaining_fillers):
            logger.warning(f"Out of Mdef spheres! (remaining {remaining_fillers})")
            char_levels = 0
            err_type = "low_filler_spheres"
        elif not perform_level_up(
            tar_node=target,
            include_empty=include_empty,
            locks=locks,
            clear_luck=clear_luck
        ):
            update_completion_report()
            char_levels = 0
        else:
            char_levels = memory.sphere_grid.char_sphere_levels(actor_id)
            logger.debug(f"Remaining sphere levels: {char_levels}")
            try:
                target, tar_type, _ = nearest_interesting_node(
                    actor_id=actor_id,
                    include_empty=include_empty, 
                    locks=locks,
                    target_node_id=dest_index,
                    clear_luck=clear_luck,
                    teleport=teleport
                )
                if tar_type == "shortened_path":
                    use_and_move()
                    dest = list(grid_instance.get_node(target).position)
                    logger.info(f"Moving to position: {dest}")
                    coords_movement(dest)
                    move_and_quit()
                    grid_big_text_update(clear=True)
                    update_completion_report()
                    return tar_type
                elif tar_type == "No_Teleports":
                    move_and_quit()
                    memory.main.close_menu()
                    grid_big_text_update(clear=True)
                    tar_type = "out_of_teleports"
                    return tar_type
                elif tar_type == "master_sphere":
                    pass
                elif tar_type == "warp_sphere":
                    perform_warp(sphere_type="warp", dest_node=target)
                elif tar_type == "teleport_sphere":
                    perform_warp(sphere_type="tele", dest_node=target)
                elif tar_type == "return_sphere":
                    perform_warp(sphere_type="ret", dest_node=target)
                else:
                    logger.debug(f"{target} | {grid_instance.get_node(target)}")
                    if char_levels is None or target is None:
                        char_levels = 0
                    elif char_levels >= 1:
                        use_and_move()
                        
                        dest = list(grid_instance.get_node(target).position)
                        logger.info(f"Moving to position: {dest}")
                        coords_movement(dest)
                        move_and_use()
            except Exception as e:
                logger.error(f"max_level_ups error: {e}")
                break
        update_completion_report()
    
    update_completion_report()
    logger.info("Wrapping up sphere grid for this character.")
    use_and_wait()
    if err_type is not None:
        logger.warning(err_type)
        return err_type
    elif dest_index == grid_instance.character_at_node(actor_id):
        logger.warning("Reached destination!!!")
        return "dest_reached"
    elif char_levels is None or char_levels == 0:
        logger.warning("Out of levels!!!")
        return "levels"
    logger.warning("Unknown return state!")
    return "other"

def perform_warp(sphere_type, dest_node):
    logger.debug(f"perform_warp start: {sphere_type}, {dest_node}")
    use_first()
    grid_instance = get_grid() # Get the grid instance
    dest_coords = list(grid_instance.get_node(dest_node).position)
    logger.debug(f"Warp Dest coordinates: {dest_coords}")
    sel_sphere(sphere_type, coords=dest_coords)
    use_and_use_again()
    logger.debug(f"perform_warp end: {sphere_type}, {dest_node}")
    
def perform_level_up(tar_node, include_empty:bool=True, locks:int=0, clear_luck:bool=False):
    grid_big_text_update()
    grid_instance = get_grid() # Get the grid instance
    character_id = memory.main.s_grid_char()
    char_name = memory.main.name_from_number(character_id)
    str_count = memory.main.get_item_count(87)
    hp_count = memory.main.get_item_count(85)
    mp_count = memory.main.get_item_count(86)
    mdef_count = memory.main.get_item_count(90)
    lv4_count = memory.main.get_item_count(84)
    
    current_node = grid_instance.get_node(tar_node)
    unlock_array = []

    if current_node:
        logger.info(f"Unlocking for {char_name} ({clear_luck})")
        try:
            logger.info(f"Active node ({current_node.id()}) currently {current_node.current_node_type()}")
        except:
            pass
        use_sphere_type = current_node.get_unlock_sphere_id()
        logger.debug(f"Current node sphere type: {use_sphere_type}")
        logger.manip(f"Counts: {str_count}, {hp_count}, {mp_count}, {mdef_count}")
        if use_sphere_type == None:
            if include_empty:
                if str_count >= 1:
                    logger.warning(f"Filling with STR (1)")
                    unlock_array.append(87)
                    unlock_array.append(70)
                    current_node.change_node_type(0x05)
                    current_node.set_unlocked_status(character_id=char_name, status=True)
                    str_count -= 1
                elif hp_count >= 1:
                    logger.warning(f"Filling with HP (1)")
                    unlock_array.append(85)
                    unlock_array.append(70)
                    current_node.change_node_type(0x23)
                    current_node.set_unlocked_status(character_id=char_name, status=True)
                    hp_count -= 1
                elif mp_count >= 1:
                    logger.warning(f"Filling with MP (1)")
                    unlock_array.append(86)
                    unlock_array.append(71)
                    current_node.change_node_type(0x24)
                    current_node.set_unlocked_status(character_id=char_name, status=True)
                    mp_count -= 1
                elif mdef_count >= 1:
                    logger.warning(f"Filling with MDEF (1)")
                    unlock_array.append(90)
                    unlock_array.append(71)
                    current_node.change_node_type(0x11)
                    current_node.set_unlocked_status(character_id=char_name, status=True)
                    mdef_count -= 1
            else:
                # logger.debug("Skipping blank nodes.")
                pass
        elif clear_luck and use_sphere_type == 74:
            unlock_array.append(95)  # Clear sphere
            if str_count >= 1:
                logger.warning(f"Filling with STR (1A)")
                unlock_array.append(87)
                unlock_array.append(70)
                current_node.change_node_type(0x05)
                current_node.set_unlocked_status(character_id=char_name, status=True)
                str_count -= 1
            elif hp_count >= 1:
                logger.warning(f"Filling with HP (1A)")
                unlock_array.append(85)
                unlock_array.append(70)
                current_node.change_node_type(0x23)
                current_node.set_unlocked_status(character_id=char_name, status=True)
                hp_count -= 1
            elif mp_count >= 1:
                logger.warning(f"Filling with MP (1A)")
                unlock_array.append(86)
                unlock_array.append(71)
                current_node.change_node_type(0x24)
                current_node.set_unlocked_status(character_id=char_name, status=True)
                mp_count -= 1
            elif mdef_count >= 1:
                logger.warning(f"Filling with MDEF (1A)")
                unlock_array.append(90)
                unlock_array.append(71)
                current_node.change_node_type(0x11)
                current_node.set_unlocked_status(character_id=char_name, status=True)
                mdef_count -= 1

        elif not current_node.unlocked_by_characters.get(char_name, False):
            if memory.main.get_item_slot(current_node.get_unlock_sphere_id()) != 255:
                logger.debug(f"Attempting to use: {use_sphere_type}")
                unlock_array.append(use_sphere_type)
                if use_sphere_type in [70,71,72,73,74]:
                    current_node.set_unlocked_status(character_id=char_name, status=True)
    
        for neighbor_id in current_node.adjacent_node_ids:
            neighbor_node = grid_instance.get_node(neighbor_id)
            try:
                logger.info(f"Adjacent node ({neighbor_node.id()}) currently {neighbor_node.current_node_type()} ({neighbor_node.current_content_id()})")
            except:
                pass
            use_sphere_type = neighbor_node.get_unlock_sphere_id()
            if use_sphere_type == None:
                if include_empty:
                    if str_count >= 1:
                        logger.warning(f"Filling with STR (2)")
                        unlock_array.append(87)
                        unlock_array.append(70)
                        neighbor_node.change_node_type(0x05)
                        neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                        str_count -= 1
                    elif hp_count >= 1:
                        logger.warning(f"Filling with HP (2)")
                        unlock_array.append(85)
                        unlock_array.append(70)
                        neighbor_node.change_node_type(0x23)
                        neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                        hp_count -= 1
                    elif mp_count >= 1:
                        logger.warning(f"Filling with MP (2)")
                        unlock_array.append(86)
                        unlock_array.append(71)
                        neighbor_node.change_node_type(0x24)
                        neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                        mp_count -= 1
                    elif mdef_count >= 1:
                        logger.warning(f"Filling with MDEF (2)")
                        unlock_array.append(90)
                        unlock_array.append(71)
                        current_node.change_node_type(0x11)
                        current_node.set_unlocked_status(character_id=char_name, status=True)
                        mdef_count -= 1
                else:
                    # logger.debug("Skipping blank nodes.")
                    pass
            elif not neighbor_node.unlocked_by_characters.get(char_name, False):
                logger.debug(f"Check node {neighbor_id} - node type {use_sphere_type}")
                if (
                    use_sphere_type in [81,82,83,84] and
                    use_sphere_type - 80 > locks
                ):
                    logger.debug(f"No unlock for node {neighbor_id} | {locks}")
                    pass
                elif memory.main.get_item_slot(neighbor_node.get_unlock_sphere_id()) != 255:
                    logger.debug(f"Attempting to use: {use_sphere_type}")
                    if use_sphere_type == 84 and lv4_count >= 1:
                        unlock_array.append(use_sphere_type)
                        neighbor_node.change_node_type(0x01)
                        if include_empty:
                            if str_count >= 1:
                                logger.warning(f"Filling with STR (3)")
                                unlock_array.append(87)
                                unlock_array.append(70)
                                neighbor_node.change_node_type(0x05)
                                neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                str_count -= 1
                            elif hp_count >= 1:
                                logger.warning(f"Filling with HP (3)")
                                unlock_array.append(85)
                                unlock_array.append(70)
                                neighbor_node.change_node_type(0x23)
                                neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                hp_count -= 1
                            elif mp_count >= 1:
                                logger.warning(f"Filling with MP (3)")
                                unlock_array.append(86)
                                unlock_array.append(71)
                                neighbor_node.change_node_type(0x24)
                                neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                mp_count -= 1
                            elif mdef_count >= 1:
                                logger.warning(f"Filling with MDEF (3)")
                                unlock_array.append(90)
                                unlock_array.append(71)
                                current_node.change_node_type(0x11)
                                current_node.set_unlocked_status(character_id=char_name, status=True)
                                mdef_count -= 1
                    elif use_sphere_type in [81,82,83] and use_sphere_type-80 <= locks:
                        logger.debug(f"Adding unlock sphere to queue: {use_sphere_type}")
                        unlock_array.append(use_sphere_type)
                        neighbor_node.change_node_type(0x01)
                        if include_empty:
                            if str_count >= 1:
                                logger.warning(f"Filling with STR (5)")
                                unlock_array.append(87)
                                unlock_array.append(70)
                                neighbor_node.change_node_type(0x05)
                                neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                str_count -= 1
                            elif mp_count >= 1:
                                logger.warning(f"Filling with MP (5)")
                                unlock_array.append(86)
                                unlock_array.append(71)
                                neighbor_node.change_node_type(0x24)
                                neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                mp_count -= 1
                            elif mdef_count >= 1:
                                logger.warning(f"Filling with MDEF (5)")
                                unlock_array.append(90)
                                unlock_array.append(71)
                                current_node.change_node_type(0x11)
                                current_node.set_unlocked_status(character_id=char_name, status=True)
                                mdef_count -= 1
                    else:
                        unlock_array.append(use_sphere_type)
                        if use_sphere_type in [70,71,72,73,74]:
                            logger.debug(f"Regular node: {use_sphere_type}")
                            current_node.set_unlocked_status(character_id=char_name, status=True)
                        if use_sphere_type in [81,82,83,84]:
                            neighbor_node.change_node_type(0x01)
                            if include_empty:
                                if str_count >= 1:
                                    logger.warning(f"Filling with STR (4)")
                                    unlock_array.append(87)
                                    unlock_array.append(70)
                                    neighbor_node.change_node_type(0x05)
                                    neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                    str_count -= 1
                                elif mp_count >= 1:
                                    logger.warning(f"Filling with MP (4)")
                                    unlock_array.append(86)
                                    unlock_array.append(71)
                                    neighbor_node.change_node_type(0x24)
                                    neighbor_node.set_unlocked_status(character_id=char_name, status=True)
                                    mp_count -= 1
                                elif mdef_count >= 1:
                                    logger.warning(f"Filling with MDEF (4)")
                                    unlock_array.append(90)
                                    unlock_array.append(71)
                                    current_node.change_node_type(0x11)
                                    current_node.set_unlocked_status(character_id=char_name, status=True)
                                    mdef_count -= 1
    
    logger.debug(f"Using the following spheres: {unlock_array}")
    if len(unlock_array) == 0:
        xbox.menu_a()
        # use_and_quit()
        # memory.main.close_menu()
        logger.info(f"Nothing to unlock. Returning.")
        return False

    # Sort spheres by tier:
    # 1. Clear spheres (95)
    # 2. Key spheres (81-84)
    # 3. Attribute nodes (85-94)
    # 4. Any other nodes
    unlock_array = sorted(
        unlock_array,
        key=lambda x: (
            1 if x == 95 else (2 if 81 <= x <= 84 else (3 if 85 <= x <= 94 else 4))
        ),
    )

    for i in range(len(unlock_array)):
        if not sel_sphere(unlock_array[i], "none"):
            # This occurs if there was an issue unlocking a node.
            grid_instance.check_all_node_types()

            xbox.menu_a()
            xbox.menu_a()
            use_and_use_again()
        if i != len(unlock_array) - 1:
            use_and_use_again()

    logger.debug("Done leveling up from this node.")
    grid_big_text_update()
    return True


def restock_mp():
    if not equipped_weapon_has_ability(char_num=0, ability_num=32772):
        menu.equip_celestial(character=0)
    nemesis.arena_battles.mdef_farm()
    menu.equip_best_weapon(0)
    # menu.equip_weapon(character=0, ability=0x8011,full_menu_close=True)

def restock_spheres(sphere_type:int=70):

    logger.warning("Restocking spheres!")
    distiller_type = 0
    distiller_count = 0
    if sphere_type in [70,71,72,73]:
        distiller_type = sphere_type - 54
        distiller_index = memory.main.get_item_slot(distiller_type)
        if distiller_index < 150:
            distiller_count = memory.main.get_item_count_slot(distiller_index)
        if distiller_count <= 4:
            nemesis.arena_select.rin_equip_dump(stock_distillers=True)
    
    if memory.main.get_map() != 307:
        nemesis.arena_select.arena_return()
    
    # The four main spheres use distillers.
    if sphere_type in [70,71,72,73]:
        for i in range(4):
            distiller_type = sphere_type + i - 54

            # Determine initial sphere count
            sphere_index = memory.main.get_item_slot(sphere_type+i)
            if sphere_index != 255:
                sphere_count = 0
            else:
                sphere_count = memory.main.get_item_count_slot(sphere_index)
            while sphere_count < 60:
                nemesis.arena_select.arena_npc()
                nemesis.arena_select.arena_menu_select(1)
                nemesis.arena_select.start_fight(area_index=13, monster_index=2)
                battle.main.distiller_and_killer(distiller_type)
                nemesis.arena_select.arena_menu_select(4)

                # Re-identify sphere count.
                sphere_index = memory.main.get_item_slot(sphere_type+i)
                if sphere_index < 150:
                    sphere_count = memory.main.get_item_count_slot(sphere_index)
                else:
                    sphere_count = 0
    else:
        # We'll need to figure this out later.
        # Fortune spheres, for unlocking luck
        # lv4 steals from Nemesis
        # idk something else for filling in blanks?
        pass
    
def grid_big_text_update(clear:bool=False):
    if clear:
        write_big_text("")
        return
        
    out_text = "Grid Sphere check:\n"
    
    sphere_count = memory.main.get_item_count(70)
    out_text += f"Power: {sphere_count}\n"
    sphere_count = memory.main.get_item_count(71)
    out_text += f"Mana: {sphere_count}\n"
    sphere_count = memory.main.get_item_count(72)
    out_text += f"Speed: {sphere_count}\n"
    sphere_count = memory.main.get_item_count(73)
    out_text += f"Ability: {sphere_count}\n\n\n"
    sphere_count = memory.main.get_item_count(87)
    if sphere_count != 0:
        out_text += f"Strength: {sphere_count}\n"
    sphere_count = memory.main.get_item_count(85)
    if sphere_count != 0:
        out_text += f"HP: {sphere_count}\n"
    sphere_count = memory.main.get_item_count(86)
    if sphere_count != 0:
        out_text += f"MP: {sphere_count}\n"
    sphere_count = memory.main.get_item_count(90)
    if sphere_count != 0:
        out_text += f"Mdef: {sphere_count}"

    write_big_text(out_text)
    return


def count_still_locked(actor_id:int) -> int:
    grid_instance = get_grid() # Get the grid instance
    return grid_instance.count_all_unlockables(actor_id)

def update_completion_report():
    total_remaining = 0
    remaining_array = [0]*7
    for i in range(7):
        remaining_array[i] = count_still_locked(actor_id=i)
        total_remaining += remaining_array[i]
    completion = round((6020-total_remaining)/60.20,2)
    logger.info(f"Remaining sphere grid across all characters: {remaining_array}")
    report_str = f"Complete: {completion}% ({total_remaining} remain)\nPer-char: {remaining_array}"
    write_custom_message(report_str)