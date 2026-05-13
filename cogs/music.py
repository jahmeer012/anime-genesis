import discord
from discord.ext import commands
from discord import app_commands
import yt_dlp
import asyncio
from collections import deque
from datetime import datetime
import subprocess

FFMPEG_PATH = "ffmpeg"

FFMPEG_OPTIONS = {
    "executable": FFMPEG_PATH,
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "no_warnings": True,
    "default_search": "ytsearch",
    "source_address": "0.0.0.0",
}


def duration_str(seconds):
    if not seconds:
        return "?"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def progress_bar(elapsed, total, length=20):
    if not total or total == 0:
        return "░" * length
    pct = min(elapsed / total, 1.0)
    filled = int(pct * length)
    return "█" * filled + "░" * (length - filled)


class Song:
    def __init__(self, url, title, duration, webpage_url, thumbnail, requester):
        self.url = url
        self.title = title
        self.duration = duration
        self.webpage_url = webpage_url
        self.thumbnail = thumbnail
        self.requester = requester


class GuildMusic:
    def __init__(self):
        self.queue = deque()
        self.current = None
        self.loop = False
        self.volume = 0.5
        self.text_channel_id = None
        self.start_time = None


class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.guilds = {}

    def get_guild_music(self, guild_id):
        if guild_id not in self.guilds:
            self.guilds[guild_id] = GuildMusic()
        return self.guilds[guild_id]

    async def fetch_song(self, query, requester):
        loop = asyncio.get_event_loop()
        if not query.startswith("http"):
            query = f"ytsearch:{query}"

        def _fetch():
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                return ydl.extract_info(query, download=False)

        data = await loop.run_in_executor(None, _fetch)
        if "entries" in data:
            data = data["entries"][0]
        return Song(
            url=data.get("url") or data.get("webpage_url"),
            title=data.get("title", "Unknown"),
            duration=data.get("duration"),
            webpage_url=data.get("webpage_url", query),
            thumbnail=data.get("thumbnail"),
            requester=requester,
        )

    async def refetch_url(self, song: Song) -> str:
        """Re-fetch a fresh stream URL (yt-dlp URLs expire)."""
        loop = asyncio.get_event_loop()
        query = song.webpage_url

        def _fetch():
            with yt_dlp.YoutubeDL({**YDL_OPTIONS, "format": "bestaudio/best"}) as ydl:
                return ydl.extract_info(query, download=False)

        data = await loop.run_in_executor(None, _fetch)
        if "entries" in data:
            data = data["entries"][0]
        return data.get("url") or data.get("webpage_url")

    def play_next(self, guild_id: int):
        gm = self.get_guild_music(guild_id)
        guild = self.bot.get_guild(guild_id)
        vc = guild.voice_client if guild else None

        if not vc or not vc.is_connected():
            gm.current = None
            return

        if gm.loop and gm.current:
            gm.queue.appendleft(gm.current)

        if not gm.queue:
            gm.current = None
            gm.start_time = None
            return

        song = gm.queue.popleft()
        gm.current = song
        gm.start_time = datetime.utcnow()

        async def _play():
            try:
                # Refetch URL to avoid expiry issues
                fresh_url = await self.refetch_url(song)
                source = discord.FFmpegPCMAudio(fresh_url, **FFMPEG_OPTIONS)
                source = discord.PCMVolumeTransformer(source, volume=gm.volume)

                def after_playing(error):
                    if error:
                        print(f"[Music] Playback error: {error}")
                    self.bot.loop.call_soon_threadsafe(self.play_next, guild_id)

                vc.play(source, after=after_playing)

                channel = self.bot.get_channel(gm.text_channel_id)
                if channel:
                    await channel.send(embed=self.now_playing_embed(song, 0))
            except Exception as e:
                print(f"[Music] Failed to play {song.title}: {e}")
                channel = self.bot.get_channel(gm.text_channel_id)
                if channel:
                    await channel.send(f"❌ Failed to play **{song.title}**: `{e}`")
                # Try next song
                self.bot.loop.call_soon_threadsafe(self.play_next, guild_id)

        asyncio.run_coroutine_threadsafe(_play(), self.bot.loop)

    def now_playing_embed(self, song, elapsed):
        bar = progress_bar(elapsed, song.duration)
        embed = discord.Embed(
            title="🎵 Now Playing",
            description=f"[{song.title}]({song.webpage_url})",
            color=discord.Color.green(),
        )
        embed.add_field(
            name="Progress",
            value=f"`{bar}` {duration_str(elapsed)} / {duration_str(song.duration)}",
            inline=False,
        )
        embed.add_field(name="Duration", value=duration_str(song.duration), inline=True)
        embed.add_field(name="Requested by", value=song.requester.display_name, inline=True)
        if song.thumbnail:
            embed.set_thumbnail(url=song.thumbnail)
        return embed

    @app_commands.command(name="join", description="Join your voice channel")
    async def join(self, interaction: discord.Interaction):
        if not interaction.user.voice:
            await interaction.response.send_message("❌ Join a voice channel first!", ephemeral=True)
            return
        channel = interaction.user.voice.channel
        if interaction.guild.voice_client:
            await interaction.guild.voice_client.move_to(channel)
        else:
            await channel.connect()
        await interaction.response.send_message(f"✅ Joined **{channel.name}**!")

    @app_commands.command(name="leave", description="Leave the voice channel and clear the queue")
    async def leave(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc:
            await interaction.response.send_message("❌ I'm not in a voice channel.", ephemeral=True)
            return
        gm = self.get_guild_music(interaction.guild.id)
        gm.queue.clear()
        gm.current = None
        gm.start_time = None
        await vc.disconnect()
        await interaction.response.send_message("👋 Left and cleared the queue.")

    @app_commands.command(name="play", description="Play a song from YouTube — paste a URL or search by name")
    async def play(self, interaction: discord.Interaction, query: str):
        if not interaction.user.voice:
            await interaction.response.send_message("❌ Join a voice channel first!", ephemeral=True)
            return

        await interaction.response.defer()

        if not interaction.guild.voice_client:
            try:
                await interaction.user.voice.channel.connect()
            except Exception as e:
                await interaction.followup.send(f"❌ Couldn't join your voice channel: `{e}`")
                return

        gm = self.get_guild_music(interaction.guild.id)
        gm.text_channel_id = interaction.channel_id

        try:
            song = await self.fetch_song(query, interaction.user)
        except Exception as e:
            await interaction.followup.send(f"❌ Couldn't find that — try a different search or URL.\n`{e}`")
            return

        vc = interaction.guild.voice_client

        if vc.is_playing() or vc.is_paused():
            gm.queue.append(song)
            embed = discord.Embed(
                title="➕ Added to Queue",
                description=f"[{song.title}]({song.webpage_url})",
                color=discord.Color.blurple(),
            )
            embed.add_field(name="Duration", value=duration_str(song.duration), inline=True)
            embed.add_field(name="Queue position", value=f"#{len(gm.queue)}", inline=True)
            if song.thumbnail:
                embed.set_thumbnail(url=song.thumbnail)
            await interaction.followup.send(embed=embed)
        else:
            gm.queue.append(song)
            self.play_next(interaction.guild.id)
            await interaction.followup.send(f"▶️ Loading **{song.title}**...")

    @app_commands.command(name="pause", description="Pause the current song")
    async def pause(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if vc and vc.is_playing():
            vc.pause()
            await interaction.response.send_message("⏸️ Paused.")
        else:
            await interaction.response.send_message("❌ Nothing is playing.", ephemeral=True)

    @app_commands.command(name="resume", description="Resume the paused song")
    async def resume(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if vc and vc.is_paused():
            vc.resume()
            await interaction.response.send_message("▶️ Resumed.")
        else:
            await interaction.response.send_message("❌ Nothing is paused.", ephemeral=True)

    @app_commands.command(name="skip", description="Skip the current song")
    async def skip(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc or not (vc.is_playing() or vc.is_paused()):
            await interaction.response.send_message("❌ Nothing is playing.", ephemeral=True)
            return
        vc.stop()
        await interaction.response.send_message("⏭️ Skipped!")

    @app_commands.command(name="stop", description="Stop playback and clear the queue")
    async def stop(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc:
            await interaction.response.send_message("❌ I'm not in a voice channel.", ephemeral=True)
            return
        gm = self.get_guild_music(interaction.guild.id)
        gm.queue.clear()
        gm.current = None
        gm.start_time = None
        vc.stop()
        await interaction.response.send_message("⏹️ Stopped and cleared the queue.")

    @app_commands.command(name="queue", description="View the music queue")
    async def queue(self, interaction: discord.Interaction):
        gm = self.get_guild_music(interaction.guild.id)
        embed = discord.Embed(title="🎶 Music Queue", color=discord.Color.blurple())
        if gm.current:
            elapsed = int((datetime.utcnow() - gm.start_time).total_seconds()) if gm.start_time else 0
            bar = progress_bar(elapsed, gm.current.duration)
            embed.add_field(
                name="▶️ Now Playing",
                value=f"[{gm.current.title}]({gm.current.webpage_url})\n`{bar}` {duration_str(elapsed)} / {duration_str(gm.current.duration)}",
                inline=False,
            )
        else:
            embed.add_field(name="▶️ Now Playing", value="Nothing.", inline=False)

        if gm.queue:
            lines = []
            for i, song in enumerate(list(gm.queue)[:10], 1):
                lines.append(f"`{i}.` [{song.title}]({song.webpage_url}) — `{duration_str(song.duration)}`")
            if len(gm.queue) > 10:
                lines.append(f"*...and {len(gm.queue) - 10} more*")
            embed.add_field(name="📋 Up Next", value="\n".join(lines), inline=False)
        else:
            embed.add_field(name="📋 Up Next", value="Queue is empty.", inline=False)

        embed.set_footer(text=f"Loop: {'🔁 On' if gm.loop else '➡️ Off'} | Volume: {int(gm.volume * 100)}%")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="nowplaying", description="Show the current song with progress bar")
    async def nowplaying(self, interaction: discord.Interaction):
        gm = self.get_guild_music(interaction.guild.id)
        if not gm.current:
            await interaction.response.send_message("❌ Nothing is playing right now.", ephemeral=True)
            return
        elapsed = int((datetime.utcnow() - gm.start_time).total_seconds()) if gm.start_time else 0
        await interaction.response.send_message(embed=self.now_playing_embed(gm.current, elapsed))

    @app_commands.command(name="volume", description="Set the playback volume (0–100)")
    async def volume(self, interaction: discord.Interaction, level: int):
        if not 0 <= level <= 100:
            await interaction.response.send_message("❌ Volume must be between 0 and 100.", ephemeral=True)
            return
        gm = self.get_guild_music(interaction.guild.id)
        gm.volume = level / 100
        vc = interaction.guild.voice_client
        if vc and vc.source:
            vc.source.volume = gm.volume
        await interaction.response.send_message(f"🔊 Volume set to **{level}%**.")

    @app_commands.command(name="loop", description="Toggle loop mode for the current song")
    async def loop(self, interaction: discord.Interaction):
        gm = self.get_guild_music(interaction.guild.id)
        gm.loop = not gm.loop
        await interaction.response.send_message(f"🔁 Loop is now **{'on' if gm.loop else 'off'}**.")

    @app_commands.command(name="shuffle", description="Shuffle the music queue")
    async def shuffle(self, interaction: discord.Interaction):
        import random
        gm = self.get_guild_music(interaction.guild.id)
        if len(gm.queue) < 2:
            await interaction.response.send_message("❌ Need at least 2 songs in the queue.", ephemeral=True)
            return
        q = list(gm.queue)
        random.shuffle(q)
        gm.queue = deque(q)
        await interaction.response.send_message("🔀 Queue shuffled!")

    @app_commands.command(name="remove", description="Remove a song from the queue by position")
    async def remove(self, interaction: discord.Interaction, position: int):
        gm = self.get_guild_music(interaction.guild.id)
        if position < 1 or position > len(gm.queue):
            await interaction.response.send_message(f"❌ Invalid position. Queue has {len(gm.queue)} song(s).", ephemeral=True)
            return
        q = list(gm.queue)
        removed = q.pop(position - 1)
        gm.queue = deque(q)
        await interaction.response.send_message(f"🗑️ Removed **{removed.title}**.")

    @app_commands.command(name="mhelp", description="Show all music commands")
    async def mhelp(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🎵 Music Commands", color=discord.Color.green())
        embed.add_field(name="Playback", value="`/play` `/pause` `/resume` `/skip` `/stop` `/nowplaying`", inline=False)
        embed.add_field(name="Queue", value="`/queue` `/shuffle` `/remove` `/loop`", inline=False)
        embed.add_field(name="Bot", value="`/join` `/leave` `/volume`", inline=False)
        embed.set_footer(text="Paste a YouTube URL or type a song name into /play!")
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Music(bot))
