import logging
import sys

logger = logging.getLogger(__name__)

from twitch_bot_features.config import (
    bot_vars
)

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



def update_timer_category(category:str="csr_speedrun"):
    prefix = '   <SplitsFile gameName="Final Fantasy X" categoryName="REPLACE" lastTimingMethod="GameTime" lastHotkeyProfile="Default">'
    postfix = '</SplitsFile>\n '

    with open(bot_vars.TIMER_PATH + 'LiveSplit_1.8.29\\settings.cfg','r') as f:
        contents=f.read()

    opentag='<RecentSplits>\n'
    closetag=' </RecentSplits>'
    oldtext=contents[contents.find(opentag)+16:contents.find(closetag)]

    if category=="platinum":
        file_name='Final Fantasy X - PC - Platinum.lss'
        category_name = 'PC Platinum%'
    if category=="nemesis":
        file_name='Final Fantasy X - PC - Nemesis.lss'
        category_name = 'PC Nemesis%'
    elif category=="non_csr_speedrun":
        file_name='Final Fantasy X - PC - Non-CSR.lss'
        category_name = 'PC'
    elif category=="csr_speedrun":
        file_name='Final Fantasy X - PC - CSR.lss'
        category_name = 'Cutscene Remover'
    elif category=="story":
        file_name='Final Fantasy X - PC - Story.lss'
        category_name = 'Story%'
    
    prefix = prefix.replace('REPLACE',category_name)
    cat_str = prefix + bot_vars.TIMER_PATH + file_name + postfix

    contents=contents.replace(oldtext,cat_str)
    
    with open(bot_vars.TIMER_PATH + 'LiveSplit_1.8.29\\settings.cfg','w') as f:
        f.write(contents)
