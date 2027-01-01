import random
from json_ai_files.update_leaderboard import TrackerManager
import sys
import os
import json
import time
import logging
import psutil
from json_ai_files.write_seed import write_big_text, write_custom_message
from json_ai_files.write_seed_results import check_ml_heals

logger = logging.getLogger(__name__)

# Define the path to the Python script to run
from twitch_bot_features.config import bot_vars
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("bot_connection.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("BotMonitor")

def log_helper(message:str, level:str='debug'):
    print(f"TBOT > {message}")
    if level == 'debug':
        logger.debug(message)
    if level == 'info':
        logger.info(message)
    if level == 'warning':
        logger.warning(message)
    if level == 'error':
        logger.error(message)



def evaluate_next_run(ctx, force_english:bool=False):
    """
    Master pipeline: Decides run type via schedule/message, 
    evaluates seed, sets language, and stores state in bot_vars.
    """

    content = ctx.message.content.lower()
    
    # 1. Determine Run Type based on user specification
    bot_vars.run_type = ""
    if bot_vars.just_blitz:
        bot_vars.run_type = "blitz"
    elif "story" in content:
        bot_vars.run_type = "story"
    elif "plat" in content:
        bot_vars.run_type = "platinum"
    elif "nem" in content:
        bot_vars.run_type = "nemesis"
    elif "classic" in content:
        bot_vars.run_type = "classic"
    elif "speed" in content:
        bot_vars.run_type = "speed"  # Default generic run
        
    # 2. Apply Daily Schedule if no explicit blocking keywords are present
    if bot_vars.run_type == "":
        now = datetime.now()
        day = now.weekday()
        hour = now.hour
        is_specialty_window = bool(4 <= hour < 14)
        
        if is_specialty_window:
            if day == 1: bot_vars.run_type = "classic"
            elif day == 3: bot_vars.run_type = "nemesis"
            elif day == 4: bot_vars.run_type = "story"
            elif day == 5: bot_vars.run_type = "platinum"
            else: bot_vars.run_type = "speed"
        else:
            bot_vars.run_type = "speed"
    write_custom_message(f"New Run Pending!\n{bot_vars.run_type}")

    # 3. Decide Seed (Updates bot_vars.chosen_seed)
    decide_seed(ctx)
    
    # 4. Extract optional state/step arguments if present
    bot_vars.start_state = ""
    bot_vars.start_step = ""

    args = ctx.message.content.split()
    for i in range(len(args)):
        low = args[i].lower()
        if low in ["state", "stage"] and i + 1 < len(args):
            bot_vars.start_state = args[i + 1]
        elif low == "step" and i + 1 < len(args):
            bot_vars.start_step = args[i + 1]

    # 5. Determine & Apply Language Based on Run Type / Flags
    chosen_lang = None
    if force_english:
        chosen_lang = 'english'
    elif bot_vars.just_blitz:
        chosen_lang = 'english'
    else:
        # Set by user
        if "chinese" in content:
            chosen_lang = 'chinese'
        elif "english" in content:
            chosen_lang = 'chinese'

        # Mid-run tests always in English
        elif bot_vars.start_state != "":
            chosen_lang = 'english'

        # Language specific to the run type
        elif bot_vars.run_type in ["speed","nemesis", "classic"]:
            chosen_lang = 'chinese'
        elif bot_vars.run_type in ["story", "platinum"]:
            chosen_lang = 'english'

        # Default to English
        else:
            chosen_lang = 'english'

    bot_vars.set_language(chosen_lang)

    return content

def terminate_ff_processes():
    """Identify and terminate processes with 'marbles' in their names (case-insensitive)."""
    terminated = []
    for process in psutil.process_iter(attrs=["pid", "name"]):
        try:
            process_name = process.info["name"]
            if "ffx" in process_name.lower():
                process.terminate()  # Request termination
                terminated.append(process.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue  # Process might have ended or can't be accessed
    
    if terminated:
        log_helper(f"Terminated processes: {terminated}")
    else:
        log_helper("No processes with 'marbles' in their names found.")

def decide_seed(ctx):
    CHOSEN_SEED_NUM = bot_vars.chosen_seed()
    if CHOSEN_SEED_NUM != 999:
        return
    args = ctx.message.content.lower().split()
    
    log_helper("\n=== Deciding Seed ===")
    
    # 1. Priority: Manual Seed Override
    for i in range(len(args)):
        try:
            if args[i] == "seed":
                CHOSEN_SEED_NUM = str(args[i + 1])
                ret_text = f"=== Manual Seed Passed: {CHOSEN_SEED_NUM} ==="
                log_helper(ret_text)
                write_big_text(ret_text)
                bot_vars.set_chosen_seed(CHOSEN_SEED_NUM)
                return
        except (IndexError, ValueError):
            pass

    # 2. Check for specialty runs that don't use the "Missing Seed" logic
    run_types = ["classic", "story", "nem", "plat", "godrng"]
    is_specialty = any(x in args for x in run_types)
    tm = TrackerManager()

    # 3. If it's a regular run (or we want to force a missing seed)
    if not is_specialty:
        missing = tm.find_missing_seeds()
        if missing:
            CHOSEN_SEED_NUM = random.choice(missing)
            ret_text = f"=== Missing Seed Selected: {CHOSEN_SEED_NUM} ==="
            log_helper(ret_text)
            write_big_text(ret_text)
            bot_vars.set_chosen_seed(CHOSEN_SEED_NUM)
            return

    # 4. Fallback: lottery
    winner = tm.run_lottery()
    ret_text = f"=== LOTTERY SELECTION: {winner['seed_num']} ===\n"
    ret_text += f"=== RANK: {winner['position']} ===\n"
    ret_text += f"=== ADJ-TIME: {winner['best_adj']} ===\n"
    log_helper(ret_text)
    write_big_text(ret_text)
    CHOSEN_SEED_NUM = int(winner['seed_num'])
    time.sleep(3)
    bot_vars.set_chosen_seed(CHOSEN_SEED_NUM)
    return

def set_game_language():
    chosen = bot_vars.get_language()
    if not chosen:
        desired_str = "Language=en"
        search_str = "Language=ch"
    elif chosen == 'en':
        desired_str = "Language=en"
        search_str = "Language=ch"
    elif chosen == 'chinese':
        desired_str = "Language=ch"
        search_str = "Language=en"
    # Could add more later.
    else:  # For safety
        desired_str = "Language=ch"
        search_str = "Language=en"
    
    orig_dir = os.getcwd()
    log_helper(os.getcwd())
    os.chdir(bot_vars.LANGUAGE_FILE)
    log_helper(os.getcwd())
    log_helper(f"Running {desired_str} Mark 2")
    with open("GameSetting.ini",'r') as f:
        contents=f.read()

    contents=contents.replace(search_str,desired_str)
    
    with open("GameSetting.ini",'w') as f:
        f.write(contents)
    os.chdir(orig_dir)
    log_helper(os.getcwd())
    log_helper("=== Language has been set ====")
    time.sleep(0.1)


def oblitz_history():
    filepath = os.path.join("json_ai_files", "oblitz_results.json")
    with open(filepath, "r") as fp:
        rng_values = json.load(fp)
    return rng_values
