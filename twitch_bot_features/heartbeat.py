import sys
import logging
import json
import random
import os
import asyncio
from datetime import datetime
from pathlib import Path
STATUS_FILE = (
    Path(__file__).resolve().parent / "twitch_connection_status.txt"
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

def write_connection_status(status: str):
    """Overwrite the status file with the latest connection status."""

    timestamp = datetime.now().astimezone().strftime(
        "%I:%M %p"
    )

    message = f"{timestamp}: {status}"

    try:
        STATUS_FILE.write_text(message + "\n", encoding="utf-8")
    except Exception as e:
        log_helper(f"Failed to write connection status: {e}", "error")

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


def get_heartbeat_message(json_path="twitch_bot_features/heartbeat_messages.json") -> str:
    """
    Loads messages from a JSON file, rotates sequentially through categories 
    (stream -> help -> quotes -> subscribe), picks a random message from the active category,
    and updates the state index in the JSON file.
    """
    if not os.path.exists(json_path):
        return "Heartbeat message file missing!"
        
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error loading heartbeat json: {e}")
        return "Hello chat! Still running smoothly."

    # Fallback structure validation
    if "control" not in data or "messages" not in data:
        return "Hello chat! Still running smoothly."

    control = data["control"]
    categories = control.get("categories", ["stream", "help", "quotes", "subscribe"])
    current_index = control.get("index", 0)

    # Get the active category based on sequence index
    active_category = categories[current_index]
    messages_dict = data["messages"]
    
    messages = messages_dict.get(active_category, [])

    if not messages:
        # Fallback if a category is empty
        messages = ["Hello chat! Still running smoothly."]
    
    selected_message = random.choice(messages)

    # Advance index for the next heartbeat tick and save back to JSON
    control["index"] = (current_index + 1) % len(categories)
    
    try:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving heartbeat rotation state: {e}")

    return selected_message


async def _chat_is_connected(bot) -> bool:
    try:
        if not bot._connection.is_alive:
            return False

        expected = {
            channel.lower().lstrip("#")
            for channel in bot.twitch_channels
        }

        joined = {
            channel.lower().lstrip("#")
            for channel in bot._joined_twitch_channels
        }

        return bool(expected) and expected.issubset(joined)

    except Exception:
        return False


async def handle_event_disconnect(bot, log_helper, reason="Connection issue"):
    """Schedule one recovery attempt, avoiding overlapping tasks."""

    task = getattr(bot, "_recovery_task", None)

    if task is not None and not task.done():
        return

    write_connection_status("DISCONNECTED - Recovery pending")
    log_helper(f"Twitch connection issue detected: {reason}", "warning")

    bot._joined_twitch_channels.clear()

    bot._recovery_task = asyncio.create_task(
        hard_reconnect(bot, log_helper)
    )


async def hard_reconnect(bot, log_helper):
    """Wait 20 seconds, then make exactly one reconnect attempt."""

    if getattr(bot, "_recovery_lock", None) is None:
        bot._recovery_lock = asyncio.Lock()

    async with bot._recovery_lock:
        bot._is_reconnecting = True

        try:
            write_connection_status("RECOVERING - Waiting 20 seconds")
            log_helper("Waiting 20 seconds for Twitch automatic recovery.")

            await asyncio.sleep(20)

            if await _chat_is_connected(bot):
                write_connection_status("CONNECTED - Natural recovery")
                log_helper("Twitch connection recovered naturally.", "info")
                return

            write_connection_status("RECOVERING - Attempting reconnect")
            log_helper("Attempting one hard reconnect.")

            try:
                bot._connection._initial_channels = list(
                    bot.twitch_channels
                )

                await bot.connect()

                # Allow up to 30 seconds for authentication and channel join.
                for _ in range(15):
                    await asyncio.sleep(2)

                    if await _chat_is_connected(bot):
                        write_connection_status(
                            "CONNECTED - Reconnected successfully"
                        )
                        log_helper("Twitch successfully reconnected.", "info")
                        return

                write_connection_status("ERROR - Reconnection failed")
                log_helper(
                    "Reconnect attempt did not restore channel membership. "
                    "Will check again at the next heartbeat.",
                    "warning"
                )

            except Exception as e:
                write_connection_status("ERROR - Reconnection failed")
                log_helper(f"Reconnect attempt failed: {e}", "error")

        finally:
            bot._is_reconnecting = False


async def connection_monitor_loop(bot, log_helper, get_heartbeat_message_func):
    """Twenty-minute heartbeat and connection watchdog."""

    HEARTBEAT_INTERVAL = 1200

    log_helper(
        f"Connection monitor started. Interval: {HEARTBEAT_INTERVAL}s."
    )

    while True:
        try:
            await asyncio.sleep(HEARTBEAT_INTERVAL)

            if bot._is_reconnecting:
                continue

            # Preserve existing game/process monitoring.
            for attr_name in ("game", "process"):
                process = getattr(bot, attr_name, None)

                if process is not None:
                    exit_code = process.poll()

                    if exit_code is not None:
                        log_helper(
                            f"{attr_name} terminated. Exit code: {exit_code}"
                        )
                        setattr(bot, attr_name, None)
                        await bot.kill(None)

            if not await _chat_is_connected(bot):
                await handle_event_disconnect(
                    bot, log_helper, "Heartbeat detected lost connection"
                )
                continue

            try:
                channel = bot.connected_channels[0]

                await asyncio.wait_for(
                    channel.send(get_heartbeat_message_func()),
                    timeout=15.0
                )

                write_connection_status("CONNECTED - Heartbeat successful")
                log_helper("Twitch heartbeat sent successfully.")

            except Exception as e:
                await handle_event_disconnect(
                    bot, log_helper, f"Heartbeat send failed: {e}"
                )

        except asyncio.CancelledError:
            log_helper("Connection monitor cancelled.")
            break

        except Exception as e:
            log_helper(f"Connection monitor exception: {e}", "error")



'''
async def hard_reconnect(bot, log_helper) -> None:
    return None

async def handle_event_disconnect(bot, log_helper) -> None:
    return None

async def connection_monitor_loop(bot, log_helper, get_heartbeat_message_func) -> None:
    """Periodically checks if the bot is still connected, health-checking it safely."""
    HEARTBEAT_INTERVAL = 1200  # 20 minutes
    
    log_helper(f"Connection monitor task started successfully (Interval: {HEARTBEAT_INTERVAL}s).")
    while True:
        try:
            await asyncio.sleep(HEARTBEAT_INTERVAL)
            
            # Skip if a reconnection is already handling things
            if getattr(bot, "_is_reconnecting", False):
                continue

            log_helper("Heartbeat loop tick...")

            try:
                if bot.game is not None:
                    exit_code = bot.game.poll()
                    if exit_code is None:
                        print(f"TBOT > bot.game still running")
                    else:
                        print(f"TBOT > bot.game complete. Attempting stream reset.")
                        log_helper(f"Game process has terminated with exit code: {exit_code}")
                        bot.game = None
                        await bot.kill(None)
                        print(f"TBOT > bot.game complete. Success")

                if bot.process is not None:
                    exit_code = bot.process.poll()
                    if exit_code is None:
                        print(f"TBOT > bot.process still running")
                    else:
                        print(f"TBOT > bot.process complete. Attempting stream reset.")
                        log_helper(f"Child process has terminated with exit code: {exit_code}")
                        bot.process = None
                        await bot.kill(None)
                        print(f"TBOT > bot.process complete. Success")
            except Exception as e:
                print(f"TBOT > bot state error: {e}")

            channels = list(getattr(bot, "connected_channels", []))
            
            if not channels:
                log_helper("Connection monitor detected loss of channels. Waiting for game/process to finish before rebooting...")
                
                # Wait loop: poll and wait for bot.game and bot.process to finish terminating
                while bot.game is not None or bot.process is not None:
                    if bot.game is not None:
                        if bot.game.poll() is not None:
                            log_helper("Game process finished during disconnect wait.")
                            bot.game = None
                            try:
                                await bot.kill(None)
                            except Exception:
                                pass
                    if bot.process is not None:
                        if bot.process.poll() is not None:
                            log_helper("Child process finished during disconnect wait.")
                            bot.process = None
                            try:
                                await bot.kill(None)
                            except Exception:
                                pass
                    
                    if bot.game is not None or bot.process is not None:
                        await asyncio.sleep(5.0) # Check every 5 seconds until processes clear

                log_helper("All processes cleared. Initiating system reboot sequence.")
                await bot.reboot()
                return
            else:
                channel = channels[0]
                try:
                    await asyncio.wait_for(
                        channel.send(get_heartbeat_message_func()), 
                        timeout=15.0
                    )
                except asyncio.TimeoutError:
                    log_helper("Heartbeat send timed out (network stall).")
                
        except asyncio.CancelledError:
            log_helper("Connection monitor task was cancelled.")
            break
        except Exception as e:
            import traceback
            tb_str = traceback.format_exc()
            log_helper(f"Monitor encountered an exception: {e}\n{tb_str}")
            
            if not getattr(bot, "_is_reconnecting", False):
                log_helper("Triggering emergency hard reboot due to monitor exception...")
                try:
                    # Wait for processes to clear even on exception before rebooting
                    while bot.game is not None or bot.process is not None:
                        if bot.game and bot.game.poll() is not None:
                            bot.game = None
                        if bot.process and bot.process.poll() is not None:
                            bot.process = None
                        await asyncio.sleep(5.0)

                    await bot.reboot()
                    return
                except Exception as recon_err:
                    log_helper(f"==== [ERROR] Emergency reboot failed: {recon_err}")
'''