import os
import asyncio
import discord
from discord.ext import commands, tasks
from discord import app_commands
from collections import defaultdict

import discord as _discord_opus_loader
for _opus_name in ("libopus.so.0", "libopus.so", "libopus"):
    try:
        _discord_opus_loader.opus.load_opus(_opus_name)
        if _discord_opus_loader.opus.is_loaded():
            print(f"Opus loaded: {_opus_name}")
            break
    except Exception:
        continue

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = 1504174202033274920
MESSAGE = "# Daily reminder u get rewarded for being a carrier go apply in <#1440110451936460982> ✌️"

ALLOWED_ROLE_ID = 1413291269136056431
ADMIN_COMMANDS = {"announce", "sendnow"}

# Snipe storage: channel_id → {content, author, timestamp, attachments}
snipe_cache = {}

intents = discord.Intents.default()
intents.message_content = True


class CustomTree(app_commands.CommandTree):
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        # Always allow server admins
        if interaction.user.guild_permissions.administrator:
            return True

        cmd = interaction.command.name if interaction.command else ""

        # Admin-only commands need Manage Messages
        if cmd in ADMIN_COMMANDS:
            if interaction.user.guild_permissions.manage_messages:
                return True
            await interaction.response.send_message(
                "❌ You need the **Manage Messages** permission to use that command.",
                ephemeral=True,
            )
            return False

        # All other commands require the allowed role
        # Use _roles (raw IDs from interaction payload) — doesn't need guild cache
        member_role_ids = getattr(interaction.user, "_roles", None)
        if member_role_ids is not None:
            has_role = ALLOWED_ROLE_ID in member_role_ids
        else:
            has_role = any(r.id == ALLOWED_ROLE_ID for r in interaction.user.roles)
        if has_role:
            return True

        await interaction.response.send_message(
            "❌ You don't have the required role to use bot commands.",
            ephemeral=True,
        )
        return False


bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None,
    tree_cls=CustomTree,
)
# Snipe cache stored on bot object so cogs can access without circular import
bot.snipe_cache = {}

COGS = [
    "cogs.economy",
    "cogs.gambling",
    "cogs.fun",
    "cogs.social",
    "cogs.misc",
    "cogs.music",
    "cogs.playlists",
    "cogs.rules",
    "cogs.tickets",
]


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

    # Sync only to guilds (instant) — avoids duplicating with global commands
    for guild in bot.guilds:
        try:
            bot.tree.copy_global_to(guild=guild)
            synced = await bot.tree.sync(guild=guild)
            print(f"Synced {len(synced)} commands to {guild.name}")
        except Exception as e:
            print(f"Guild sync failed for {guild.name}: {e}")

    # Clear stale global commands so they don't appear alongside guild ones
    try:
        bot.tree.clear_commands(guild=None)
        await bot.tree.sync()
        print("Cleared old global commands (no more duplicates)")
    except Exception as e:
        print(f"Global clear failed: {e}")

    if not send_message.is_running():
        send_message.start()


@bot.event
async def on_message(message):
    if message.author.bot:
        return
    from cogs.utils import load_data, save_data, get_user
    data = load_data()
    user = get_user(data, message.author.id)
    if user.get("afk"):
        user["afk"] = None
        save_data(data)
        try:
            await message.channel.send(
                f"👋 Welcome back, **{message.author.display_name}**! AFK removed.",
                delete_after=5,
            )
        except Exception:
            pass
    await bot.process_commands(message)


@bot.event
async def on_message_delete(message):
    if message.author.bot:
        return
    bot.snipe_cache[message.channel.id] = {
        "content": message.content or "*[no text]*",
        "author": str(message.author),
        "author_avatar": str(message.author.display_avatar.url),
        "timestamp": discord.utils.utcnow(),
        "attachments": [a.url for a in message.attachments],
    }


@bot.event
async def on_guild_join(guild):
    # Auto-sync commands to any new guild the bot joins
    try:
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
        print(f"Auto-synced commands to new guild: {guild.name}")
    except Exception as e:
        print(f"Auto-sync failed for {guild.name}: {e}")


@tasks.loop(hours=1)
async def send_message():
    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        await channel.send(MESSAGE)


@bot.tree.command(name="sendnow", description="[Admin] Manually send the carrier reminder message")
async def sendnow(interaction: discord.Interaction):
    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        await channel.send(MESSAGE)
    await interaction.response.send_message("✅ Reminder sent!", ephemeral=True)


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    msg = str(error)
    try:
        if not interaction.response.is_done():
            await interaction.response.send_message(f"❌ {msg}", ephemeral=True)
        else:
            await interaction.followup.send(f"❌ {msg}", ephemeral=True)
    except Exception:
        pass


async def main():
    async with bot:
        for cog in COGS:
            await bot.load_extension(cog)
            print(f"Loaded {cog}")
        await bot.start(TOKEN)


if not TOKEN:
    raise ValueError("DISCORD_TOKEN environment variable is not set")

asyncio.run(main())
