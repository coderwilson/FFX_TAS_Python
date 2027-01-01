import discord
from discord.ext import commands
import asyncio

class DiscordBridge:
    def __init__(self, bot_instance, config: dict):
        self.twitch_bot = bot_instance
        self.config = config
        self.token = config.get("discord_token")
        self.channel_id = config.get("discord_alert_channel_id")
        
        # Ensure admin IDs are integers so ctx.author.id comparison matches correctly
        raw_admins = config.get("discord_admin_ids", [])
        self.admin_ids = [int(uid) for uid in raw_admins if str(uid).isdigit()]

        # Setup Discord bot client
        intents = discord.Intents.default()
        intents.message_content = True
        self.client = commands.Bot(command_prefix="!", intents=intents)

        self._alert_lock = asyncio.Lock()
        self._last_alert_at = 0.0
        self._alert_interval = 1.0

        @self.client.event
        async def on_ready():
            print(f"TBOT > Discord bridge successfully logged in as {self.client.user}")
            print(f"Channel ID check: {self.channel_id}")

        @self.client.command(name="reboot")
        @commands.has_permissions(administrator=True)
        async def discord_reboot(ctx):
            """Remote system reboot command from Discord."""
            # Bridge the gap: give Discord's ctx a .words property for Twitch-tailored routines
            ctx.words = ctx.message.content.split()

            await ctx.send("💻 Remote reboot command received via Discord. Initiating shutdown sequence...")
            await self.send_alert("Remote reboot triggered via Discord command.", level="WARNING")
            
            # Fire the core sequence with the bridge context
            asyncio.create_task(self.twitch_bot.core_reboot_sequence())

        
        @discord_reboot.error
        async def reboot_error(ctx, error):
            if isinstance(error, commands.MissingPermissions):
                await ctx.send("❌ You do not have Administrator permissions to execute a system reboot.")
            elif isinstance(error, commands.NoPrivateMessage):
                await ctx.send("❌ This command can only be used inside a server channel.")
            else:
                await ctx.send(f"❌ An error occurred: {error}")


        @self.client.command(name="status")
        async def discord_status(ctx):
            """Check the active state of the game, process, and Twitch connection."""
            if self.admin_ids and ctx.author.id not in self.admin_ids:
                return

            game_status = "Running" if self.twitch_bot.game and self.twitch_bot.game.poll() is None else "Inactive"
            process_status = "Running" if self.twitch_bot.process and self.twitch_bot.process.poll() is None else "Inactive"
            channels = list(getattr(self.twitch_bot, "connected_channels", []))
            twitch_status = f"Connected ({channels[0].name if channels else 'None'})"

            status_msg = (
                f"📊 **TBOT Current Status:**\n"
                f"• Twitch: {twitch_status}\n"
                f"• FFX Game (.exe): {game_status}\n"
                f"• TAS Process: {process_status}"
            )
            await ctx.send(status_msg)

    async def send_alert(self, message: str, level: str = "INFO"):
        """Push alerts to Discord, limited to one per second."""

        if not self.channel_id or str(self.channel_id).startswith("YOUR_"):
            return

        # Enforce a one-second interval between alert attempts.
        async with self._alert_lock:
            loop = asyncio.get_running_loop()
            now = loop.time()

            if now - self._last_alert_at < self._alert_interval:
                print(f"TBOT > Discord alert dropped (rate limit): {message}")
                return

            # Reserve this time slot before sending.
            self._last_alert_at = now

        try:
            channel = self.client.get_channel(int(self.channel_id))

            if channel is None:
                return

            color = discord.Color.blue()
            lvl = level.lower()

            if lvl == "debug":
                color = discord.Color.light_gray()
            elif lvl == "info":
                color = discord.Color.green()
            elif lvl == "warning":
                color = discord.Color.gold()
            elif lvl in ["error", "critical"]:
                color = discord.Color.red()

            title_prefix = (
                "📢 [TBOT LOG]"
                if lvl in ["debug", "info"]
                else f"🚨 [TBOT ALERT - {level.upper()}]"
            )

            embed = discord.Embed(
                title=title_prefix,
                description=message,
                color=color
            )

            await channel.send(embed=embed)

        except Exception as e:
            print(f"TBOT > Failed to dispatch Discord alert: {e}")

    async def start(self):
        """Starts the Discord client background service."""
        if self.token and not str(self.token).startswith("YOUR_"):
            try:
                await self.client.start(self.token)
            except Exception as e:
                print(f"TBOT > Discord client error: {e}")
        else:
            print("TBOT > Valid Discord token not found in YAML config. Discord bridge disabled.")