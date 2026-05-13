import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import json
import os
import asyncio
import yt_dlp

PLAYLIST_FILE = "data/playlists.json"
YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "no_warnings": True,
    "default_search": "ytsearch",
    "source_address": "0.0.0.0",
}
FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}
MAX_PLAYLISTS = 10
MAX_SONGS = 50


def load_playlists():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(PLAYLIST_FILE):
        return {}
    with open(PLAYLIST_FILE, "r") as f:
        return json.load(f)


def save_playlists(data):
    os.makedirs("data", exist_ok=True)
    with open(PLAYLIST_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_user_playlists(data, user_id):
    uid = str(user_id)
    if uid not in data:
        data[uid] = {}
    return data[uid]


def duration_str(seconds):
    if not seconds:
        return "?"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


async def fetch_song_info(query):
    loop = asyncio.get_event_loop()
    if not query.startswith("http"):
        query = f"ytsearch:{query}"
    with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
        data = await loop.run_in_executor(None, lambda: ydl.extract_info(query, download=False))
    if "entries" in data:
        data = data["entries"][0]
    return {
        "title": data.get("title", "Unknown"),
        "webpage_url": data.get("webpage_url", query),
        "duration": data.get("duration"),
        "thumbnail": data.get("thumbnail"),
    }


playlist_group = app_commands.Group(name="playlist", description="Create and manage your song playlists")


class Playlists(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @playlist_group.command(name="list", description="View all your playlists")
    async def playlist_list(self, interaction: discord.Interaction):
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        if not playlists:
            await interaction.response.send_message("📭 You don't have any playlists yet. Use `/playlist create` to make one!")
            return
        embed = discord.Embed(title=f"🎵 {interaction.user.display_name}'s Playlists", color=discord.Color.green())
        lines = []
        for name, songs in playlists.items():
            total = sum(s.get("duration") or 0 for s in songs)
            lines.append(f"📀 **{name}** — {len(songs)} song(s) | {duration_str(total)}")
        embed.description = "\n".join(lines)
        embed.set_footer(text=f"{len(playlists)}/{MAX_PLAYLISTS} playlists used")
        await interaction.response.send_message(embed=embed)

    @playlist_group.command(name="create", description="Create a new playlist")
    async def playlist_create(self, interaction: discord.Interaction, name: str):
        name = name.strip()
        if len(name) > 30:
            await interaction.response.send_message("❌ Playlist name must be 30 characters or fewer.", ephemeral=True)
            return
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        if len(playlists) >= MAX_PLAYLISTS:
            await interaction.response.send_message(f"❌ You can only have {MAX_PLAYLISTS} playlists. Delete one first.", ephemeral=True)
            return
        if name.lower() in [k.lower() for k in playlists]:
            await interaction.response.send_message(f"❌ You already have a playlist called **{name}**.", ephemeral=True)
            return
        playlists[name] = []
        save_playlists(data)
        await interaction.response.send_message(f"✅ Created playlist **{name}**! Use `/playlist add {name}` to add songs.")

    @playlist_group.command(name="delete", description="Delete one of your playlists")
    async def playlist_delete(self, interaction: discord.Interaction, name: str):
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        match = next((k for k in playlists if k.lower() == name.lower()), None)
        if not match:
            await interaction.response.send_message(f"❌ No playlist called **{name}** found.", ephemeral=True)
            return
        del playlists[match]
        save_playlists(data)
        await interaction.response.send_message(f"🗑️ Deleted playlist **{match}**.")

    @playlist_group.command(name="rename", description="Rename one of your playlists")
    async def playlist_rename(self, interaction: discord.Interaction, old_name: str, new_name: str):
        old_name, new_name = old_name.strip(), new_name.strip()
        if len(new_name) > 30:
            await interaction.response.send_message("❌ Playlist name must be 30 characters or fewer.", ephemeral=True)
            return
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        match = next((k for k in playlists if k.lower() == old_name.lower()), None)
        if not match:
            await interaction.response.send_message(f"❌ No playlist called **{old_name}** found.", ephemeral=True)
            return
        if new_name.lower() in [k.lower() for k in playlists if k != match]:
            await interaction.response.send_message(f"❌ You already have a playlist called **{new_name}**.", ephemeral=True)
            return
        playlists[new_name] = playlists.pop(match)
        save_playlists(data)
        await interaction.response.send_message(f"✏️ Renamed **{match}** → **{new_name}**.")

    @playlist_group.command(name="add", description="Add a song to a playlist")
    async def playlist_add(self, interaction: discord.Interaction, playlist_name: str, query: str):
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        match = next((k for k in playlists if k.lower() == playlist_name.lower()), None)
        if not match:
            await interaction.response.send_message(f"❌ No playlist called **{playlist_name}**. Create it with `/playlist create` first.", ephemeral=True)
            return
        if len(playlists[match]) >= MAX_SONGS:
            await interaction.response.send_message(f"❌ **{match}** is full ({MAX_SONGS} songs max).", ephemeral=True)
            return
        await interaction.response.defer()
        try:
            song = await fetch_song_info(query)
        except Exception:
            await interaction.followup.send("❌ Could not find that song. Try a different search or URL.")
            return
        playlists[match].append(song)
        save_playlists(data)
        embed = discord.Embed(title="➕ Added to Playlist", description=f"[{song['title']}]({song['webpage_url']}) added to **{match}**", color=discord.Color.green())
        embed.add_field(name="Duration", value=duration_str(song.get("duration")), inline=True)
        embed.add_field(name="Position", value=f"#{len(playlists[match])}", inline=True)
        if song.get("thumbnail"):
            embed.set_thumbnail(url=song["thumbnail"])
        await interaction.followup.send(embed=embed)

    @playlist_group.command(name="remove", description="Remove a song from a playlist by position number")
    async def playlist_remove(self, interaction: discord.Interaction, playlist_name: str, position: int):
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        match = next((k for k in playlists if k.lower() == playlist_name.lower()), None)
        if not match:
            await interaction.response.send_message(f"❌ No playlist called **{playlist_name}** found.", ephemeral=True)
            return
        songs = playlists[match]
        if position < 1 or position > len(songs):
            await interaction.response.send_message(f"❌ Invalid position. **{match}** has {len(songs)} song(s).", ephemeral=True)
            return
        removed = songs.pop(position - 1)
        save_playlists(data)
        await interaction.response.send_message(f"🗑️ Removed **{removed['title']}** from **{match}**.")

    @playlist_group.command(name="show", description="View all songs in a playlist")
    async def playlist_show(self, interaction: discord.Interaction, playlist_name: str):
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        match = next((k for k in playlists if k.lower() == playlist_name.lower()), None)
        if not match:
            await interaction.response.send_message(f"❌ No playlist called **{playlist_name}** found.", ephemeral=True)
            return
        songs = playlists[match]
        if not songs:
            await interaction.response.send_message(f"📭 **{match}** is empty. Use `/playlist add {match}` to add songs.")
            return
        total = sum(s.get("duration") or 0 for s in songs)
        embed = discord.Embed(title=f"📀 {match}", color=discord.Color.blurple())
        lines = []
        for i, song in enumerate(songs[:20], 1):
            lines.append(f"`{i:02d}.` [{song['title']}]({song['webpage_url']}) — `{duration_str(song.get('duration'))}`")
        if len(songs) > 20:
            lines.append(f"*...and {len(songs) - 20} more*")
        embed.description = f"{len(songs)} song(s) | Total: {duration_str(total)}\n\n" + "\n".join(lines)
        embed.set_footer(text=f"Use /playlist play {match} to queue it all up!")
        await interaction.response.send_message(embed=embed)

    @playlist_group.command(name="play", description="Queue up an entire playlist and start playing")
    async def playlist_play(self, interaction: discord.Interaction, playlist_name: str):
        if not interaction.user.voice:
            await interaction.response.send_message("❌ You need to be in a voice channel first!", ephemeral=True)
            return
        data = load_playlists()
        playlists = get_user_playlists(data, interaction.user.id)
        match = next((k for k in playlists if k.lower() == playlist_name.lower()), None)
        if not match:
            await interaction.response.send_message(f"❌ No playlist called **{playlist_name}** found.", ephemeral=True)
            return
        songs = playlists[match]
        if not songs:
            await interaction.response.send_message(f"📭 **{match}** is empty.")
            return
        music_cog = self.bot.get_cog("Music")
        if not music_cog:
            await interaction.response.send_message("❌ Music system is not loaded.")
            return
        await interaction.response.defer()
        if not interaction.guild.voice_client:
            await interaction.user.voice.channel.connect()
        gm = music_cog.get_guild_music(interaction.guild.id)
        gm.text_channel_id = interaction.channel_id
        loaded, failed = 0, 0
        for song_info in songs:
            try:
                loop = asyncio.get_event_loop()
                query = song_info.get("webpage_url") or song_info.get("title", "")
                with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                    fresh = await loop.run_in_executor(None, lambda q=query: ydl.extract_info(q, download=False))
                if "entries" in fresh:
                    fresh = fresh["entries"][0]
                from cogs.music import Song
                song_obj = Song(
                    url=fresh.get("url") or fresh.get("webpage_url"),
                    title=fresh.get("title", song_info.get("title", "Unknown")),
                    duration=fresh.get("duration", song_info.get("duration")),
                    webpage_url=fresh.get("webpage_url", song_info.get("webpage_url", "")),
                    thumbnail=fresh.get("thumbnail", song_info.get("thumbnail")),
                    requester=interaction.user,
                )
                gm.queue.append(song_obj)
                loaded += 1
            except Exception:
                failed += 1
        vc = interaction.guild.voice_client
        if not vc.is_playing() and not vc.is_paused():
            music_cog.play_next(interaction.guild.id)
        result = f"✅ Queued **{loaded}** song(s) from **{match}**!"
        if failed:
            result += f" *({failed} failed to load)*"
        await interaction.followup.send(result)


async def setup(bot):
    bot.tree.add_command(playlist_group)
    await bot.add_cog(Playlists(bot))
