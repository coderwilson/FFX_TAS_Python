from twitchio.ext import commands
import subprocess
from json_ai_files.update_leaderboard import TrackerManager
from datetime import datetime
import sys
import os
import asyncio
import time
import logging
import re

import pyautogui
from timer_saver_logic.timer_reset import clickHeader
from typing import Dict
import psutil
import pygetwindow as gw
from json_ai_files.write_seed import write_big_text
from obswebsocket import obsws, requests

logger = logging.getLogger(__name__)

# Define the path to the Python script to run
from twitch_bot_features.config import (
    bot_vars,
    BotConfig
)
from twitch_bot_features.marbles import (
    terminate_marbles_processes
)
from twitch_bot_features.obs import (
    focus_obs,
    focus_coding,
    shut_down_obs,
    shut_down_stream
)
from twitch_bot_features.ffx_timer import (
    update_timer_category
)
from twitch_bot_features.ffx_controls import (
    terminate_ff_processes,
    evaluate_next_run,
    set_game_language
)
from twitch_bot_features.heartbeat import (
    get_heartbeat_message,
    hard_reconnect,
    handle_event_disconnect,
    connection_monitor_loop,
    write_connection_status
)
from twitch_bot_features.discord import DiscordBridge

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("bot_connection.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("BotMonitor")
_discord_bridge_ref = None

def log_helper(message: str, level: str = 'debug', send_discord: bool = False):
    print(f"TBOT > {message}")
    lvl = level.lower()
    
    if lvl == 'debug':
        logger.debug(message)
    elif lvl == 'info':
        logger.info(message)
    elif lvl == 'warning':
        logger.warning(message)
    elif lvl == 'error':
        logger.error(message)

    # Send to Discord if it's a warning/error OR if explicitly forced
    if _discord_bridge_ref and send_discord:
        try:
            asyncio.create_task(_discord_bridge_ref.send_alert(message, level=lvl))
        except Exception:
            pass

# Define the bot
class Bot(commands.Bot):
    def __init__(self, config: Dict):
        token: str = config.get("token", "YOUR_TOKEN_HERE")
        channels: str = config.get("channels", ["YOUR_CHANNEL_NAME"])
        # Define the users who are allowed to send commands
        self.allowed_users = config.get("allowed_users", ["YOUR_CHANNEL_NAME"])
        super().__init__(token=token, prefix="!", initial_channels=channels)
        self.process = None
        self.csr = None
        self.game = None
        self.timer = None
        self.marbles = None
        
        self.obs_pwd = config.get("obs_key", "YOUR_OBS_KEY")
        
        # Start connection monitor
        self.connection_check_task = None

        global _discord_bridge_ref
        self.discord_bridge = DiscordBridge(self, config)
        _discord_bridge_ref = self.discord_bridge

        self.twitch_channels = (
            [channels] if isinstance(channels, str) else list(channels or [])
        )

        self._is_reconnecting = False
        self._recovery_lock = asyncio.Lock()
        self._recovery_task = None

        self._joined_twitch_channels = set()

    async def event_ready(self):
        write_connection_status("STARTING - Connecting to Twitch")
        log_helper(f"Logged in as {self.nick}")
        asyncio.create_task(self.discord_bridge.start())
        log_helper(f"User id is {self.user_id}")
        log_helper("Ready for commands")
        
        for channel in self.connected_channels:
            try:
                await asyncio.wait_for(
                    channel.send("aVIna is now online! Ready for commands."),
                    timeout=15.0
                )
                log_helper(message="aVIna is now online! Ready for commands.")
                self._joined_twitch_channels = {
                    channel.name.lower()
                    for channel in self.connected_channels
                }
                write_connection_status("CONNECTED - Initialized")
            except asyncio.TimeoutError:
                log_helper("==== [ERROR] Timed out sending startup ready message.")

        # Safely start the connection monitor loop from the library
        if self.connection_check_task is None or self.connection_check_task.done():
            self.connection_check_task = asyncio.create_task(
                connection_monitor_loop(self, log_helper, get_heartbeat_message)
            )
            if self.connected_channels:
                try:
                    timestamp = datetime.now().strftime("%I:%M:%S %p")
                    # await asyncio.wait_for(
                    #     self.connected_channels[0].send(get_heartbeat_message()),
                    #     timeout=15.0
                    # )
                except Exception as e:
                    log_helper(f"==== [WARN] Failed to send initial boot heartbeat: {e}")


    # async def event_disconnect(self):
    #    await handle_event_disconnect(self, log_helper)

    async def event_reconnect(self):
        log_helper(
            "Twitch requested a WebSocket reconnect. "
            "Allowing TwitchIO to handle it."
        )

    async def event_channel_join_failure(self, channel: str):
        log_helper(
            f"Twitch channel join failed: {channel}",
            "warning"
        )
        await handle_event_disconnect(
            self, log_helper, f"Channel join failure: {channel}"
        )

    async def event_channel_joined(self, channel):
        self._joined_twitch_channels.add(channel.name.lower())
        log_helper(f"Successfully joined Twitch channel: {channel.name}")
    
    async def _reconnection_loop(self):
        await hard_reconnect(self, log_helper)

    async def end_obs(self):
        shut_down_stream()
        await self.change_obs_scene("FFX Idle")
        shut_down_obs()

    async def is_valid_user(self, ctx: commands.Context):
        # 1. Robust Game Check
        game_active = False
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] and "ffx.exe" in proc.info['name'].lower():
                    game_active = True
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # 2. Robust Subprocess Check
        process_active = False
        if self.process is not None:
            if self.process.poll() is None:
                process_active = True
            else:
                self.process = None # Cleanup

        # 3. Logic: If system is idle, anyone can access
        if not process_active and not game_active:
            return True

        # 4. If active, check permissions
        is_authorized = ctx.author.is_mod or ctx.author.name.lower() in [u.lower() for u in self.allowed_users]
        
        if not is_authorized:
            # Since this is now async, we can safely send the message
            await ctx.send(
                f"Sorry {ctx.author.name}, system is currently active (Game or Bot Script running). "
                "Please wait for the current session to finish."
            )
            return False
            
        return True

    async def core_reboot_sequence(self, ctx=None):
        try:
            # Run all your deep cleanup/kill steps
            await self.core_kill_all()
            await ctx.send("All processes halted.")
            
        except Exception as e:
            print(f"TBOT > Error during pre-reboot cleanup: {e}")

        if ctx:
            await ctx.send("Stopping stream and rebooting the system... 💻")
        await self.change_obs_scene("Stream Ending")
        
        time.sleep(302)
        await self.end_obs()
        
        # Reboot the system
        try:
            import os
            log_helper("Rebooting system...")
            os.system("shutdown /r /t 0")
        except Exception as e:
            print(f"TBOT > Failed to execute system shutdown: {e}")
        

    @commands.command(name="reboot")
    async def reboot(self, ctx: commands.Context = None):
        """Performs a full system reboot (Windows only) via Twitch."""
        if ctx:
            await ctx.send("Stopping stream and rebooting the system... 💻")
        
        # Run the core sequence asynchronously
        await self.core_reboot_sequence()

    @commands.command(name="reboot_old")
    async def reboot_old(self, ctx: commands.Context = None):
        """Performs a full system reboot (Windows only)."""

        try:
            await self.kill(ctx)

            if ctx:
                await ctx.send("Stopping stream and rebooting the system... 💻")
            await self.change_obs_scene("Stream Ending")
            
            time.sleep(302)
            await self.end_obs()
        except:
            print(f"TBOT > Error during pre-reboot cleanup: {e}")
        
        # Reboot the system
        try:
            import os
            log_helper("Rebooting system...")
            os.system("shutdown /r /t 0")
        except:
            print(f"TBOT > Failed to execute system shutdown: {e}")


    # Timer, cancel last split
    @commands.command(aliases=("undo","timer_undo"))
    async def undo_split(self, ctx: commands.Context):
        if await self.is_valid_user(ctx):
            await ctx.send("Undo command on last split.")
            pyautogui.press("num8")
        else:
            await ctx.send("Permissions error - must be a mod.")
            pass

    # Timer, cancel last split
    @commands.command(aliases=("skip","timer_skip"))
    async def skip_split(self, ctx: commands.Context):
        if await self.is_valid_user(ctx):
            await ctx.send("Advancing one split with no recorded time.")
            pyautogui.press("num2")
        else:
            await ctx.send("Permissions error - must be a mod.")
            pass

    @commands.command(aliases=("continue"))
    async def resume(self, ctx: commands.Context):
        if not await self.is_valid_user(ctx):
            return
        evaluate_next_run(ctx, force_english=True)
        await self.start_csr(ctx)
        time.sleep(1)
        await self.start_game(ctx)
        time.sleep(2)
        focus_obs()
        
        arg_array = []
        log_helper(ctx.message.content)
        time.sleep(2)
        arg_array.append("-state")
        arg_array.append("Nem_Farm")
        arg_array.append("-step")
        arg_array.append("13")
        arg_array.append("-platinum")
        arg_array.append("True")

        arg_array.append("-seed")
        arg_array.append("0")
        
        log_helper(arg_array)
        time.sleep(2)
        if self.process is None and self.marbles is None:
            log_helper(["python", bot_vars.SCRIPT_PATH] + arg_array)
            self.process = subprocess.Popen(["python", bot_vars.SCRIPT_PATH] + arg_array)
            #await ctx.send("FFX TAS started.")
            log_helper("aVIna FFX TAS started.")
        else:
            #await ctx.send("FFX TAS is already running.")
            log_helper("aVIna FFX TAS is already running.")
        return self.process
    
    @commands.command(aliases=("continue2"))
    async def resume3(self, ctx: commands.Context):
        if not await self.is_valid_user(ctx):
            return
        evaluate_next_run(ctx, force_english=True)
        await self.start_csr(ctx)
        time.sleep(1)
        await self.start_game(ctx)
        time.sleep(2)
        focus_obs()
        
        arg_array = []
        log_helper(ctx.message.content)
        time.sleep(2)

        arg_array.append("-state")
        arg_array.append("Nem_Farm")
        arg_array.append("-step")
        arg_array.append("121")
        arg_array.append("-platinum")
        arg_array.append("True")

        arg_array.append("-seed")
        arg_array.append("0")
        
        log_helper(arg_array)
        time.sleep(2)
        if self.process is None and self.marbles is None:
            log_helper(["python", bot_vars.SCRIPT_PATH] + arg_array)
            self.process = subprocess.Popen(["python", bot_vars.SCRIPT_PATH] + arg_array)
            #await ctx.send("FFX TAS started.")
            log_helper("aVIna FFX TAS started.")
        else:
            #await ctx.send("FFX TAS is already running.")
            log_helper("aVIna FFX TAS is already running.")
        return self.process
    
    @commands.command(aliases=("continue2"))
    async def resume2(self, ctx: commands.Context):
        if not await self.is_valid_user(ctx):
            return
        evaluate_next_run(ctx, force_english=True)
        await self.start_csr(ctx)
        time.sleep(1)
        await self.start_game(ctx)
        time.sleep(2)
        focus_obs()
        
        arg_array = []
        log_helper(ctx.message.content)
        time.sleep(2)

        arg_array.append("-state")
        arg_array.append("Nem_Farm")
        arg_array.append("-step")
        arg_array.append("100")
        arg_array.append("-platinum")
        arg_array.append("True")

        arg_array.append("-seed")
        arg_array.append("0")
        
        log_helper(arg_array)
        time.sleep(2)
        if self.process is None and self.marbles is None:
            log_helper(["python", bot_vars.SCRIPT_PATH] + arg_array)
            self.process = subprocess.Popen(["python", bot_vars.SCRIPT_PATH] + arg_array)
            #await ctx.send("FFX TAS started.")
            log_helper("aVIna FFX TAS started.")
        else:
            #await ctx.send("FFX TAS is already running.")
            log_helper("aVIna FFX TAS is already running.")
        return self.process
        
    # Define the start command
    @commands.command(aliases=("begin", "launch"))
    async def start(self, ctx: commands.Context):
        if not await self.is_valid_user(ctx):
            return
        
        evaluate_next_run(ctx)
            
        arg_array = []

        # I don't know if this still works or not. Replaces all other settings.
        if bot_vars.just_blitz:
            arg_array.extend(["-train_blitz", "True"])
        else:
            # Set the run type
            run_type = bot_vars.run_type
            if run_type == "platinum":
                arg_array.extend(["-platinum", "True"])
            elif run_type == "nemesis":
                arg_array.extend(["-nemesis", "True"])
            elif run_type == "story":
                arg_array.extend(["-story", "True"])
            elif run_type == "classic":
                arg_array.extend(["-classic", "True"])
            # If none of these, default to speed run.

            # Set the starting point
            if bot_vars.start_state != "":
                arg_array.extend(["-state", bot_vars.start_state])
                arg_array.extend(["-step", bot_vars.start_step])
        
        arg_array.extend(["-seed", str(bot_vars.chosen_seed())])
        
        bot_vars.clear_configs()

        if self.process is None and self.marbles is None:
            self.process = subprocess.Popen(["python", bot_vars.SCRIPT_PATH] + arg_array)
            log_helper(f"aVIna FFX TAS started with args: {arg_array}")
        else:
            log_helper("aVIna FFX TAS is already running.")
        return self.process

    # Alternate start command, Chocobo races
    @commands.command(aliases=("choco", "race", "races", "showcase"))
    async def chocobo(self, ctx: commands.Context):
        if self.process is None and self.marbles is None:
            log_helper(["python", bot_vars.CHOCO_PATH])
            await self.start_csr(ctx)
            await self.start_game(ctx)
            time.sleep(3)
            self.process = subprocess.Popen(["python", bot_vars.CHOCO_PATH])
            await ctx.send("FFX Showcase started.")
            log_helper("Showcase started.")
        else:
            #await ctx.send("FFX TAS is already running.")
            log_helper("TAS is already running.")
        return self.process

    async def exit_general(self):
        if self.process is not None:
            self.process.terminate()
            self.process.wait()
            self.process = None
            log_helper("aVIna FFX TAS stopped.")
        else:
            log_helper("aVIna FFX TAS is not running.")


    # Define the exit command
    @commands.command(aliases=("stop", "quit", "terminate"))
    async def exit(self, ctx: commands.Context=None):
        try:
            if ctx is not None:
                if not await self.is_valid_user(ctx):
                    return
        except:
            pass
        await self.exit_general()

    # Define the start-CSR command
    @commands.command(aliases=("csr_start", "csr_launch"))
    async def start_csr(self, ctx: commands.Context):
        if bot_vars.run_type == "story":
            log_helper("CSR undesirable for story mode.")
            return
        if bot_vars.run_type == "classic":
            log_helper("CSR undesirable for classic mode.")
            return
        arg_array = []
        if self.csr is None and self.marbles is None:
            log_helper(bot_vars.CSR_PATH)
            arg_array.append("--csr=true")
            arg_array.append("--truerng=false")
            self.csr = subprocess.Popen([bot_vars.CSR_PATH] + arg_array)
            #await ctx.send("CSR started.")
            log_helper("CSR started.")
        #else:
        #    await ctx.send("CSR is already running.")

    async def stop_csr_general(self):
        if self.csr is not None:
            self.csr.terminate()
            self.csr.wait()
            self.csr = None
            #await ctx.send("CSR stopped.")
            log_helper("CSR stopped.")
        #else:
        #    await ctx.send("CSR is not running.")

    # Define the stop-CSR command
    @commands.command(aliases=("csr_stop", "csr_halt"))
    async def stop_csr(self, ctx: commands.Context=None):
        await self.stop_csr_general()
    
    # Launch FFX
    @commands.command(aliases=("game_start", "launch_game"))
    async def start_game(self, ctx: commands.Context):
        if await self.get_current_obs_scene() != "FFX TAS runs":
            await self.change_obs_scene("FFX TAS runs")
        if self.game is None and self.marbles is None:
            set_game_language()
            
            cwd = os.getcwd()
            log_helper(cwd)
            os.chdir(bot_vars.GAME_PATH)
            log_helper(os.getcwd())
            launch_path = bot_vars.GAME_PATH + "\\FFX.exe"
            log_helper(launch_path)
            self.game = subprocess.Popen([launch_path])
            os.chdir(cwd)
            #await ctx.send("FFX started.")
            log_helper("FFX started.")
        else:
            #await ctx.send("FFX is already running.")
            log_helper("FFX is already running.")

    async def stop_game_general(self):
        if await self.get_current_obs_scene() == "FFX TAS runs":
            await self.change_obs_scene("FFX Idle")
        write_big_text("")
        if self.game is not None:
            self.game.terminate()
            self.game.wait()
            self.game = None
            terminate_ff_processes()
            #await ctx.send("FFX stopped.")
            log_helper("FFX stopped.")
        else:
            #await ctx.send("FFX is not running.")
            log_helper("FFX is not running.")

    # Kill FFX
    @commands.command(aliases=("game_stop", "halt_game"))
    async def stop_game(self, ctx: commands.Context=None):
        self.stop_game_general()

    # Launch timer
    @commands.command(aliases=("timer_start", "launch_timer"))
    async def start_timer(self, ctx: commands.Context):
        #await ctx.send("Timer is disabled while we rebuild save files.")
        #return
    
        '''
        if "story" in ctx.message.content:
            #await ctx.send("Timer undesirable for story mode.")
            return
        '''
        if bot_vars.start_state != "":
            #await ctx.send("Timer undesirable for starting mid run")
            return
        log_helper(f"Timer args check: {ctx.message.content}")

        if self.timer is None and self.marbles is None:
            if bot_vars.run_type == "platinum":
                cat = "platinum"
            elif bot_vars.run_type == "nemesis":
                cat = "nemesis"
            elif bot_vars.run_type == "story":
                cat = "story"
            elif bot_vars.run_type == "classic":
                cat = "non_csr_speedrun"
            else:
                cat = "csr_speedrun"
            await ctx.send(f"Initiating timer: {cat}")
            update_timer_category(category=cat)
            cwd = os.getcwd()
            log_helper(cwd)
            os.chdir(bot_vars.TIMER_PATH)  # Confirms path
            log_helper(os.getcwd())
            launch_path = bot_vars.TIMER_PATH + "\LiveSplit_1.8.29\LiveSplit.exe"
            log_helper(launch_path)
            self.timer = subprocess.Popen([launch_path])
            os.chdir(cwd)
            log_helper("Timer started.")
        else:
            #await ctx.send("Timer is already running.")
            log_helper("Timer is already running.")

    # Kill timer
    @commands.command(aliases=("timer_stop", "halt_timer"))
    async def stop_timer(self, ctx: commands.Context=None):
        try:
            if not await self.is_valid_user(ctx):
                return
        except:
            pass
        await self.stop_timer_general()
        
    async def stop_timer_general(self):
        clickHeader()
        log_helper("Save successful.")
        time.sleep(0.5)
        log_helper("Killing process.")
        if self.timer is not None:
            self.timer.terminate()
            self.timer.wait()
            self.timer = None
            #await ctx.send("Timer stopped.")
            log_helper("Timer stopped.")
        else:
            #await ctx.send("Timer is not running.")
            log_helper("Timer is not running.")

    # Define the help command
    @commands.command()
    async def help(self, ctx: commands.Context):
        await ctx.send(
            "Primary commands: !kill, !stuck, !all, !skip_split, !undo_split | " + \
            "Instructions for starting a run are on screen after running !stuck command."
        )
        
    @commands.command(aliases=("full_schedule"))
    async def schedule(self, ctx: commands.Context):
        response = "For the basic '!all' command, the bot will decide the type of run. "
        response += "Special runs occur between 4am and 2pm PST on the following days. "
        response += "Tuesday: Classic. Thursday: Nemesis. "
        response += "Friday: Story mode. Saturday: Platinum. "
        response += "If you'd like to force a regular run, type '!all speed' instead."
        await ctx.send(response)

    # Blitzball only mode!
    @commands.command(aliases=("begin_blitz", "blitz"))
    async def start_blitz(self, ctx: commands.Context):
        if not await self.is_valid_user(ctx):
            return
        await self.marbles_end(ctx)
        
        bot_vars.just_blitz = True
        
        evaluate_next_run(ctx, force_english=True)
        
        await self.start_game(ctx)
        time.sleep(1)

        focus_obs()
        await self.start(ctx)

    
    # Start All
    @commands.command(aliases=("begin_all", "all"))
    async def start_all(self, ctx: commands.Context):
        if not await self.is_valid_user(ctx):
            return
        
        await self.marbles_end(ctx)
        if "blitz" in ctx.message.content.lower():
            return await self.start_blitz(ctx)
        
        # 2. Decide the seed (uses our updated logic above)
        evaluate_next_run(ctx, force_english=True)
        
        await self.start_game(ctx)
        time.sleep(1)
        await self.start_csr(ctx)
        time.sleep(1)

        # if bot_vars.run_type == "platinum":
        #     # Temp, we don't want timer for Plat runs.
        #     pass
        if bot_vars.start_state != "":
            # No timer for mid-run testing.
            pass
        else:
            await self.start_timer(ctx)

        time.sleep(1)
        focus_obs()
        await self.start(ctx)

    async def core_kill_all(self):
        """Core logic to halt all processes, agnostic of platform."""
        print(f"TBOT > kill-all-1")
        await self.exit_general()
        print(f"TBOT > kill-all-2")
        await self.stop_csr_general()
        print(f"TBOT > kill-all-3")
        await self.stop_game_general()
        print(f"TBOT > kill-all-4")
        await self.stop_timer_general()
        print(f"TBOT > kill-all-5")
        focus_coding()
        print(f"TBOT > kill-all-6")

    # Kill All
    @commands.command(aliases=("kill_all","halt_all","stop_all"))
    async def kill(self, ctx: commands.Context):
        if await self.is_valid_user(ctx):
            await self.core_kill_all()
            await ctx.send("All processes halted.")
            
    @commands.command(aliases=("NEA", "Nea"))
    async def nea(self, ctx: commands.Context):
        await ctx.send(
            "NEA, or No-Encounters Armor, is one of the most important time-saving "
            + "parts of the Final Fantasy speedrun. By doing a number of steals and/or allowing "
            + "party characters to die, we manipulate randomness in a way that will line up "
            + "a certain drop at a certain time, right at the start of Calm Lands, to result "
            + "in this NEA equipment to drop for us. Overall time saved is around 12 minutes "
            + "even with the cutscenes removed."
        )
    
    @commands.command(aliases=("play_marbles"))
    async def play(self, ctx: commands.Context):
        # This is so we don't have to catch someone joining a game of marbles.
        pass
    
    # End Marbles
    @commands.command(aliases=("marbles_stop"))
    async def marbles_end(self, ctx: commands.Context):
        log_helper("Marbles End command received")
        try:
            if self.marbles is not None: # and self.marbles.poll() != None:
                self.marbles.terminate()
                self.marbles.wait()
                self.marbles = None
                log_helper("Reset handle, python process is no longer running.")
                terminate_marbles_processes()
                #self.game.terminate()
                #self.game.wait()
                #self.game = None
                log_helper("Reset handle, marbles executable is no longer running.")
            else:
                log_helper("Marbles was not launched or has completed.")
        except:
            log_helper("Process was never launched, this is normal.")
        logger.info (f"Reset logic complete - {self.marbles}")
    
    # Launch Marbles
    @commands.command(aliases=("marbles_start"))
    async def marbles(self, ctx: commands.Context):
        #await ctx.send("Sorry, Marbles is currently broken.")
        return
        
        await self.marbles_end(ctx)
        await self.change_obs_scene("Marbles scene")
        if self.marbles is None and self.game is None:
            '''
            # First need to launch the game.
            cwd = os.getcwd()
            log_helper(cwd)
            os.chdir(GAME_PATH)
            log_helper(os.getcwd())
            launch_path = MARBLES_EXE + "\Marbles on Stream"
            log_helper(launch_path)
            self.game = subprocess.Popen([launch_path])
            os.chdir(cwd)
            await ctx.send("FFX started.")
            log_helper("FFX started.")
            time.sleep(10)
            log_helper("Sleep check")
            '''

            # Now for the python code
            log_helper("Attempting process start.")
            await ctx.send("Launching marbles. Credit for background music: Rozen - Battle for Spira (feat. Julie Elven) https://youtu.be/TpXtRt6hM4Q?si=xkdA83vHXMZZ1J1E")
            cwd = os.getcwd()
            log_helper(cwd)
            os.chdir(bot_vars.MARBLES_PATH)
            log_helper(os.getcwd())
            launch_path = bot_vars.MARBLES_PATH
            log_helper(launch_path)
            self.marbles = subprocess.Popen(["python", "marblesMain.py"])
            os.chdir(cwd)
            log_helper("Marbles started.")
        else:
            log_helper("===  MARBLES ALREADY RUNNING  ===")
        
    # Stuck command
    @commands.command(aliases=("stuck_all"))
    async def stuck(self, ctx: commands.Context):
        #await ctx.send("Attempting to un-stuck the system. Stand by.")
        if await self.is_valid_user(ctx):
            await self.change_obs_scene("FFX Idle")
            await self.kill(ctx)
            # await self.marbles_end(ctx)
            await ctx.send("Everything should now be unstuck.")
        else:
            await ctx.send("Please check with a mod - need elevated permissions to unstuck.")
    
    async def get_current_obs_scene(self) -> str:
        try:
            ws = obsws("localhost", 4455, self.obs_pwd)
            ws.connect()

            response = ws.call(requests.GetCurrentProgramScene())
            current_scene = response.getSceneName()

            ws.disconnect()
            log_helper(f"Current OBS scene: {current_scene}")
            return current_scene

        except Exception as e:
            log_helper(f"[ERROR] Could not get current OBS scene: {e}")
            return None
    
    @commands.command()
    async def scene(self, ctx: commands.Context):
        last_scene = await self.get_current_obs_scene()
        if last_scene != "FFX TAS runs":
            await self.change_obs_scene("FFX TAS runs")
        else:
            await self.change_obs_scene("FFX Idle")

    def try_change_scene(scene_name:str):
        try:
            self.change_obs_scene(scene_name=scene_name)
        except:
            pass
    
    async def change_obs_scene(self, scene_name: str, host="localhost", port=4455, timeout=5):
        """
        Change OBS program scene, verify success, and return True/False.
        Runs blocking obswebsocket calls in a thread so the event loop is not blocked.
        """
        loop = asyncio.get_running_loop()

        def _blocking_change():
            try:
                ws = obsws(host, port, self.obs_pwd)
                ws.connect()
            except Exception as e:
                return {"ok": False, "error": f"Could not connect to OBS WebSocket: {e}"}

            try:
                # Try to get list of scenes
                try:
                    scenes_resp = ws.call(requests.GetSceneList())
                    # try a few different ways to extract names depending on library version
                    try:
                        scenes = [s.getSceneName() for s in scenes_resp.getScenes()]
                    except Exception:
                        # fallback if objects are dicts
                        scenes = [s.get("sceneName") or s.get("name") for s in scenes_resp.getScenes()]
                except Exception as e:
                    ws.disconnect()
                    return {"ok": False, "error": f"GetSceneList failed: {e}"}

                # Debug: return available scenes if not found
                if scene_name not in scenes:
                    ws.disconnect()
                    return {"ok": False, "error": "Scene not found", "available_scenes": scenes}

                # Set the scene
                try:
                    ws.call(requests.SetCurrentProgramScene(sceneName=scene_name))
                except Exception as e:
                    ws.disconnect()
                    return {"ok": False, "error": f"SetCurrentProgramScene failed: {e}"}

                # Verify
                try:
                    cur = ws.call(requests.GetCurrentProgramScene())
                    try:
                        cur_name = cur.getSceneName()
                    except Exception:
                        # fallback to dict access if needed
                        cur_name = cur.get("currentProgramScene") or cur.get("sceneName") or None
                except Exception as e:
                    ws.disconnect()
                    return {"ok": False, "error": f"GetCurrentProgramScene failed: {e}"}

                ws.disconnect()
                return {"ok": True, "current_scene": cur_name}
            except Exception as e:
                try:
                    ws.disconnect()
                except Exception:
                    pass
                return {"ok": False, "error": f"Unexpected error: {e}"}

        # run blocking work in default ThreadPoolExecutor
        result = await loop.run_in_executor(None, _blocking_change)

        # logger.info/log useful debug info
        if not result.get("ok"):
            log_helper(f"[OBS] change_obs_scene failed: {result.get('error')}")
            if "available_scenes" in result:
                log_helper(f"[OBS] Available scenes: {result['available_scenes']}")
            return False

        cur = result.get("current_scene")
        log_helper(f"[OBS] Successfully switched. Current scene: {cur}")
        return True

    
    async def event_message(self, message):
        """Handle first-time chatters, mentions, and Bits Cheers."""

        if message.echo:
            return

        content = message.content or ""
        username = message.author.name
        lower_content = content.casefold()
        tags = getattr(message, "tags", {}) or {}

        is_first_message = tags.get("first-msg") == "1"

        is_mention = bool(
            re.search(r"(?<!\w)@coderwilson(?!\w)", lower_content)
        )

        try:
            bits = int(tags.get("bits", 0) or 0)
        except (ValueError, TypeError):
            bits = 0

        discord_messages = []
        chat_responses = []

        # First-time chatter
        if is_first_message:
            chat_responses.append(
                f"Welcome to the community, @{username}! "
                "Glad you're here! I'm not always watching chat, "
                "but I'll make sure important messages get passed along."
            )

            discord_messages.append(
                f"NEW CHATTER: @{username}\n"
                f"First message: {content}"
            )

        # Direct mention
        if is_mention:
            chat_responses.append(
                f"Thanks for the ping, @{username}! "
                "I've passed your message along to Discord. "
                "I'm not always watching chat!"
            )

            discord_messages.append(
                f"DIRECT MENTION from @{username}:\n{content}"
            )

        # Bits Cheer
        if bits > 0:
            bit_text = "Bit" if bits == 1 else "Bits"

            chat_responses.append(
                f"Thank you so much for the {bits} {bit_text}, "
                f"@{username}! We really appreciate the support! 💜"
            )

            discord_messages.append(
                f"CHEER / BITS DONATION!\n"
                f"User: @{username}\n"
                f"Amount: {bits} Bits\n"
                f"Message: {content}"
            )

        # Combined Discord notification
        if discord_messages:
            bridge = getattr(self, "discord_bridge", None)

            if bridge:
                try:
                    await bridge.send_alert(
                        "\n\n".join(discord_messages),
                        level="WARNING" if bits > 0 or is_mention else "INFO"
                    )
                except Exception as e:
                    log_helper(
                        f"Failed to forward chat notification: {e}",
                        "error"
                    )

        # Twitch chat responses
        for response in chat_responses:
            try:
                await message.channel.send(response)
            except Exception as e:
                log_helper(
                    f"Failed to respond in Twitch chat: {e}",
                    "error"
                )

        # Preserve existing Twitch commands
        await self.handle_commands(message)


    async def event_raw_usernotice(self, channel, tags):
        """Handle Twitch subscription and gifted subscription notifications."""

        tags = tags or {}

        subscription_type = tags.get("msg-id", "").lower()

        subscription_events = {
            "sub": "NEW SUBSCRIPTION",
            "resub": "RESUBSCRIPTION",
            "subgift": "GIFTED SUBSCRIPTION",
            "anonsubgift": "ANONYMOUS GIFT SUBSCRIPTION",
            "submysterygift": "COMMUNITY GIFT SUBSCRIPTIONS",
            "giftpaidupgrade": "GIFT SUB UPGRADE",
            "anongiftpaidupgrade": "ANONYMOUS GIFT UPGRADE",
        }

        if subscription_type not in subscription_events:
            return

        username = (
            tags.get("display-name")
            or tags.get("login")
            or "Anonymous"
        )

        recipient = tags.get("msg-param-recipient-display-name", "")
        months = tags.get("msg-param-cumulative-months", "")
        if not months:
            months = tags.get("msg-param-months", "")

        tier = tags.get("msg-param-sub-plan", "")
        gift_count = tags.get("msg-param-mass-gift-count", "")

        event_name = subscription_events[subscription_type]

        # Build public thank-you message
        if subscription_type == "sub":
            response = f"Thank you for subscribing, @{username}! 💜"

        elif subscription_type == "resub":
            response = (
                f"Thank you for resubscribing, @{username}! "
                f"We appreciate your continued support! 💜"
            )

        elif subscription_type in ("subgift", "anonsubgift"):
            if recipient:
                response = (
                    f"Thank you for gifting a subscription to "
                    f"@{recipient}, @{username}! 💜"
                )
            else:
                response = (
                    f"Thank you for gifting a subscription, "
                    f"@{username}! 💜"
                )

        elif subscription_type == "submysterygift":
            response = (
                f"Thank you for gifting subscriptions to the community, "
                f"@{username}! 💜"
            )

        else:
            response = (
                f"Thank you for supporting the channel, "
                f"@{username}! 💜"
            )

        # Send Twitch thank-you
        try:
            await channel.send(response)
        except Exception as e:
            log_helper(
                f"Failed to send subscription thank-you: {e}",
                "error"
            )

        # Build Discord notification
        details = [
            f"SUBSCRIPTION EVENT: {event_name}",
            f"User: @{username}"
        ]

        if recipient:
            details.append(f"Recipient: {recipient}")

        if months:
            details.append(f"Months: {months}")

        if tier:
            details.append(f"Tier: {tier}")

        if gift_count:
            details.append(f"Gift count: {gift_count}")

        details.append(
            f"Original message: {tags.get('system-msg', 'No message supplied')}"
        )

        bridge = getattr(self, "discord_bridge", None)

        if bridge:
            try:
                await bridge.send_alert(
                    "\n".join(details),
                    level="WARNING"
                )
            except Exception as e:
                log_helper(
                    f"Failed to forward subscription notification: {e}",
                    "error"
                )


# Main entry point of script
if __name__ == "__main__":
    conf = BotConfig(bot_vars.CONFIG_FILE_PATH)

    bot = Bot(conf.data)
    bot.run()
