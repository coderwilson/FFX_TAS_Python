import logging
import sys
import yaml

try:
    from yaml import CLoader as Loader
except ImportError:
    from yaml import Loader

logger = logging.getLogger(__name__)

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


class BotConfig:
    def __init__(self, config_path: str):
        self.data = {}
        # Open the config file and parse the yaml contents
        try:
            with open(config_path) as config_file:
                try:
                    self.data = yaml.load(config_file, Loader=Loader)
                except Exception as E:
                    log_helper(f"Error: Failed to parse config file {config_path}")
                    logger.exception(E)
        except Exception:
            log_helper(f"Didn't find config file {config_path}, using default values.")

class BotVars:
    def __init__(self):
        # Static script variables
        self.SCRIPT_PATH = "main.py"
        self.CHOCO_PATH = "z_choco_races_test.py"
        self.BLITZ_PATH = "x_blitz_only.py"
        self.CSR_PATH = "C:\\Users\\coder\\Documents\\FFXCutsceneRemover.exe"
        self.GAME_PATH = "C:\\Program Files (x86)\\Steam\\steamapps\\common\\FINAL FANTASY FFX&FFX-2 HD Remaster"
        self.CONFIG_FILE_PATH = "twitch_bot_features\\bot-config.yaml"
        self.MARBLES_PATH = "C:\\Users\\coder\\Desktop\\Python_projects\\marbles_on_stream"
        self.LANGUAGE_FILE = "C:\\Users\\coder\\Documents\\SQUARE ENIX\\FINAL FANTASY X&X-2 HD Remaster"
        self.TIMER_PATH = "C:\\Users\\coder\\Documents\\"

        # Dynamic execution start state (i.e. run type variables)
        self._chosen_seed_num = 999
        self.language = "en"
        self.run_type = ""
        self.start_state = ""
        self.start_step = ""
        self.just_blitz = False

    def clear_configs(self):
        self._chosen_seed_num = 999
        self.language = "en"
        self.run_type = ""
        self.start_state = ""
        self.start_step = ""
        self.just_blitz = False

    def chosen_seed(self) -> int:
        """Safely get the current chosen seed number."""
        return self._chosen_seed_num

    def set_chosen_seed(self, seed: int):
        """Set a new chosen seed number, ensuring it's stored as an int."""
        self._chosen_seed_num = int(seed)

    def set_language(self, language="en"):
        if language.lower() in ["en", "english"]:
            self.language = "en"
            return
        if language.lower() in ["ch", "chinese"]:
            self.language = "ch"
            return
        self.language = "en"

    def get_language(self):
        return self.language

bot_vars = BotVars()