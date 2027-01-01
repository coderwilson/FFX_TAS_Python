import sys
import logging
import psutil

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


def terminate_marbles_processes():
    """Identify and terminate processes with 'marbles' in their names (case-insensitive)."""
    terminated = []
    for process in psutil.process_iter(attrs=["pid", "name"]):
        try:
            process_name = process.info["name"]
            if "marbles" in process_name.lower():
                process.terminate()  # Request termination
                terminated.append(process.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue  # Process might have ended or can't be accessed
    
    if terminated:
        log_helper(f"Terminated processes: {terminated}")
    else:
        log_helper("No processes with 'marbles' in their names found.")
