import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import random
import asyncio
import math
import sys

HOROSCOPES = ["♈ Aries","♉ Taurus","♊ Gemini","♋ Cancer","♌ Leo","♍ Virgo","♎ Libra","♏ Scorpio","♐ Sagittarius","♑ Capricorn","♒ Aquarius","♓ Pisces"]
HOROSCOPE_READINGS = [
    "Today is your lucky day — everything will go suspiciously well. Don't question it.",
    "Mercury is in retrograde, and so is your life. But it'll pass.",
    "A great opportunity is coming — you'll probably miss it scrolling Discord.",
    "Your vibe today: chaotic neutral. Embrace it.",
    "Someone is thinking about you. Whether that's good or bad is unclear.",
    "The stars say: touch grass. Just once.",
    "You are on the right path. Unfortunately it leads through a swamp.",
    "Financial prosperity is near. The stars didn't say *your* finances though.",
    "Today is a great day to start something new. Like a nap.",
    "Someone will say something that makes no sense today. Nod anyway.",
]
WEATHER = [
    "☀️ Sunny and warm — perfect for going outside (but you won't).",
    "⛈️ Thunderstorms with a chance of existential dread.",
    "🌫️ Foggy, like your Monday morning brain.",
    "🌪️ Tornado warning — great excuse to stay in.",
    "❄️ Blizzard incoming — cozy vibes only.",
    "🌧️ Light drizzle — perfect excuse to cancel plans.",
    "🔥 Heatwave — 47°C. Stay inside, stay hydrated.",
    "🌈 Partly cloudy with a rainbow — good omen, probably.",
    "🌬️ Windy — any outdoor plans just got cancelled by the universe.",
]
TRIVIA = [
    {"q": "What is the capital of Australia?", "a": "canberra"},
    {"q": "How many sides does a hexagon have?", "a": "6"},
    {"q": "What is the largest ocean on Earth?", "a": "pacific"},
    {"q": "What element does 'O' represent on the periodic table?", "a": "oxygen"},
    {"q": "How many bones are in the adult human body?", "a": "206"},
    {"q": "What planet is the Red Planet?", "a": "mars"},
    {"q": "Who wrote Romeo and Juliet?", "a": "shakespeare"},
    {"q": "What is the square root of 144?", "a": "12"},
    {"q": "What is the fastest land animal?", "a": "cheetah"},
    {"q": "In what year did World War II end?", "a": "1945"},
    {"q": "What is the smallest prime number?", "a": "2"},
    {"q": "What language is spoken in Brazil?", "a": "portuguese"},
    {"q": "What is H2O commonly known as?", "a": "water"},
    {"q": "What is the longest river in the world?", "a": "nile"},
]


class Misc(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.start_time = __import__("datetime").datetime.utcnow()

    @app_commands.command(name="ping", description="Check the bot's latency")
    async def ping(self, interaction: discord.Interaction):
        ms = round(self.bot.latency * 1000)
        color = discord.Color.green() if ms < 100 else discord.Color.orange() if ms < 200 else discord.Color.red()
        embed = discord.Embed(title="🏓 Pong!", description=f"Latency: **{ms}ms**", color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="serverinfo", description="View information about this server")
    async def serverinfo(self, interaction: discord.Interaction):
        g = interaction.guild
        embed = discord.Embed(title=f"📊 {g.name}", color=discord.Color.blurple())
        embed.add_field(name="Owner", value=g.owner.mention, inline=True)
        embed.add_field(name="Members", value=f"{g.member_count:,}", inline=True)
        embed.add_field(name="Channels", value=f"{len(g.text_channels)} text, {len(g.voice_channels)} voice", inline=True)
        embed.add_field(name="Roles", value=len(g.roles), inline=True)
        embed.add_field(name="Created", value=g.created_at.strftime("%b %d, %Y"), inline=True)
        embed.add_field(name="Boost Level", value=f"Level {g.premium_tier}", inline=True)
        if g.icon:
            embed.set_thumbnail(url=g.icon.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="View information about a user")
    async def userinfo(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        embed = discord.Embed(title=f"👤 {member.display_name}", color=member.color)
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="Username", value=str(member), inline=True)
        embed.add_field(name="ID", value=member.id, inline=True)
        embed.add_field(name="Joined", value=member.joined_at.strftime("%b %d, %Y"), inline=True)
        embed.add_field(name="Created", value=member.created_at.strftime("%b %d, %Y"), inline=True)
        embed.add_field(name="Top Role", value=member.top_role.mention, inline=True)
        embed.add_field(name="Bot?", value="✅" if member.bot else "❌", inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="avatar", description="Get a user's avatar")
    async def avatar(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        embed = discord.Embed(title=f"🖼️ {member.display_name}'s Avatar", color=discord.Color.blurple())
        embed.set_image(url=member.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="poll", description="Create a poll")
    async def poll(self, interaction: discord.Interaction, question: str):
        embed = discord.Embed(title="📊 Poll", description=question, color=discord.Color.blurple())
        embed.set_footer(text=f"Asked by {interaction.user.display_name}")
        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()
        await msg.add_reaction("👍")
        await msg.add_reaction("👎")
        await msg.add_reaction("🤷")

    @app_commands.command(name="botinfo", description="View information about this bot")
    async def botinfo(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🤖 Bot Info", color=discord.Color.blurple())
        embed.add_field(name="Servers", value=len(self.bot.guilds), inline=True)
        embed.add_field(name="Commands", value=len(self.bot.tree.get_commands()), inline=True)
        embed.add_field(name="Ping", value=f"{round(self.bot.latency*1000)}ms", inline=True)
        embed.add_field(name="Library", value="discord.py 2.x", inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="membercount", description="Show the server member count")
    async def membercount(self, interaction: discord.Interaction):
        bots = sum(1 for m in interaction.guild.members if m.bot)
        humans = interaction.guild.member_count - bots
        embed = discord.Embed(title=f"👥 {interaction.guild.name} Members", color=discord.Color.green())
        embed.add_field(name="Total", value=interaction.guild.member_count, inline=True)
        embed.add_field(name="Humans", value=humans, inline=True)
        embed.add_field(name="Bots", value=bots, inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="color", description="Show a random or specific hex color")
    async def color(self, interaction: discord.Interaction, hex_code: Optional[str] = None):
        if hex_code:
            hex_code = hex_code.strip("#")
            try:
                r, g, b = int(hex_code[0:2], 16), int(hex_code[2:4], 16), int(hex_code[4:6], 16)
            except (ValueError, IndexError):
                await interaction.response.send_message("❌ Invalid hex. Example: `ff5733`", ephemeral=True)
                return
        else:
            r, g, b = random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)
            hex_code = f"{r:02x}{g:02x}{b:02x}"
        color_int = (r << 16) + (g << 8) + b
        embed = discord.Embed(title=f"🎨 #{hex_code.upper()}", description=f"RGB: ({r}, {g}, {b})", color=color_int)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="calculate", description="Calculate a math expression")
    async def calculate(self, interaction: discord.Interaction, expression: str):
        if not all(c in "0123456789+-*/().% " for c in expression):
            await interaction.response.send_message("❌ Only basic math operators allowed.", ephemeral=True)
            return
        try:
            result = eval(expression)
            await interaction.response.send_message(f"🧮 `{expression}` = **{result}**")
        except Exception:
            await interaction.response.send_message("❌ Invalid expression.", ephemeral=True)

    @app_commands.command(name="afk", description="Set your AFK status")
    async def afk(self, interaction: discord.Interaction, reason: str = "AFK"):
        from cogs.utils import load_data, save_data, get_user
        data = load_data()
        user = get_user(data, interaction.user.id)
        user["afk"] = reason
        save_data(data)
        await interaction.response.send_message(f"💤 **{interaction.user.display_name}** is now AFK: *{reason}*")

    @app_commands.command(name="weather", description="Check the (fake) weather somewhere")
    async def weather(self, interaction: discord.Interaction, location: str = "your city"):
        condition = random.choice(WEATHER)
        temp_c = random.randint(-10, 45)
        temp_f = int(temp_c * 9 / 5 + 32)
        embed = discord.Embed(title=f"🌍 Weather in {location.title()}", description=condition, color=discord.Color.blue())
        embed.add_field(name="Temperature", value=f"{temp_c}°C / {temp_f}°F", inline=True)
        embed.add_field(name="Humidity", value=f"{random.randint(10, 100)}%", inline=True)
        embed.add_field(name="Wind", value=f"{random.randint(0, 80)} km/h", inline=True)
        embed.set_footer(text="⚠️ Completely made up.")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="horoscope", description="Get your (fake) horoscope")
    async def horoscope(self, interaction: discord.Interaction, sign: Optional[str] = None):
        if sign:
            match = [h for h in HOROSCOPES if sign.lower() in h.lower()]
            sign = match[0] if match else random.choice(HOROSCOPES)
        else:
            sign = random.choice(HOROSCOPES)
        luck = random.randint(1, 10)
        embed = discord.Embed(title=f"{sign} Horoscope", description=random.choice(HOROSCOPE_READINGS), color=discord.Color.purple())
        embed.add_field(name="Luck Today", value="⭐" * luck + "☆" * (10 - luck), inline=False)
        embed.set_footer(text="Cosmic accuracy: 50% ¯\\_(ツ)_/¯")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="rpgroll", description="Roll D&D ability scores (4d6 drop lowest)")
    async def rpgroll(self, interaction: discord.Interaction):
        stats = ["Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"]
        embed = discord.Embed(title="🎲 RPG Stat Roll", color=discord.Color.gold())
        total = 0
        for stat in stats:
            rolls = sorted([random.randint(1, 6) for _ in range(4)])
            value = sum(rolls[1:])
            total += value
            mod = math.floor((value - 10) / 2)
            mod_str = f"+{mod}" if mod >= 0 else str(mod)
            embed.add_field(name=stat, value=f"**{value}** ({mod_str})", inline=True)
        embed.set_footer(text=f"Total: {total} | Average: {total//6}")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="trivia", description="Answer a trivia question")
    async def trivia(self, interaction: discord.Interaction):
        q = random.choice(TRIVIA)
        embed = discord.Embed(title="🧠 Trivia", description=q["q"], color=discord.Color.teal())
        embed.set_footer(text="Type your answer below — you have 30 seconds!")
        await interaction.response.send_message(embed=embed)

        def check(m):
            return m.author.id == interaction.user.id and m.channel.id == interaction.channel_id

        try:
            reply = await self.bot.wait_for("message", timeout=30, check=check)
            if q["a"] in reply.content.lower():
                await interaction.followup.send(f"✅ **Correct!** The answer was **{q['a'].title()}**! 🎉")
            else:
                await interaction.followup.send(f"❌ Wrong! The answer was **{q['a'].title()}**.")
        except asyncio.TimeoutError:
            await interaction.followup.send(f"⏰ Time's up! The answer was **{q['a'].title()}**.")

    @app_commands.command(name="anagram", description="Scramble a word into an anagram")
    async def anagram(self, interaction: discord.Interaction, word: str):
        letters = list(word.replace(" ", ""))
        random.shuffle(letters)
        scrambled = " ".join(letters)
        await interaction.response.send_message(f"🔤 Anagram of **{word}**: **{scrambled}**")

    @app_commands.command(name="ask", description="Ask the bot a yes/no question")
    async def ask(self, interaction: discord.Interaction, question: str):
        answers = ["Yes.", "No.", "Maybe.", "Absolutely not.", "Without a doubt.", "Ask again later.", "The answer is unclear.", "Signs point to yes.", "Don't count on it.", "Very likely."]
        await interaction.response.send_message(f"❓ **{question}**\n➡️ {random.choice(answers)}")

    @app_commands.command(name="decide", description="Let the bot decide between options (separate with |)")
    async def decide(self, interaction: discord.Interaction, options: str):
        choices = [o.strip() for o in options.split("|") if o.strip()]
        if len(choices) < 2:
            await interaction.response.send_message("❌ Separate at least 2 options with `|`.", ephemeral=True)
            return
        await interaction.response.send_message(f"🎯 **Decision:** {random.choice(choices)}")

    @app_commands.command(name="randomnumber", description="Generate a random number in a range")
    async def randomnumber(self, interaction: discord.Interaction, low: int = 1, high: int = 100):
        if low >= high:
            await interaction.response.send_message("❌ First number must be less than the second.", ephemeral=True)
            return
        await interaction.response.send_message(f"🎲 Random number between **{low}** and **{high}**: **{random.randint(low, high)}**")

    @app_commands.command(name="uptime", description="Check how long the bot has been running")
    async def uptime(self, interaction: discord.Interaction):
        now = __import__("datetime").datetime.utcnow()
        diff = now - self.start_time
        h, rem = divmod(int(diff.total_seconds()), 3600)
        m, s = divmod(rem, 60)
        await interaction.response.send_message(f"⏱️ Uptime: **{h}h {m}m {s}s**")

    @app_commands.command(name="announce", description="Post an announcement embed (requires Manage Messages)")
    async def announce(self, interaction: discord.Interaction, message: str):
        if not interaction.user.guild_permissions.manage_messages:
            await interaction.response.send_message("❌ You need Manage Messages permission.", ephemeral=True)
            return
        embed = discord.Embed(title="📢 Announcement", description=message, color=discord.Color.gold())
        embed.set_footer(text=f"By {interaction.user.display_name}")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="commands_list", description="See all command categories")
    async def commands_list(self, interaction: discord.Interaction):
        embed = discord.Embed(title="📋 All Command Categories", color=discord.Color.blurple())
        embed.add_field(name="💰 Economy", value="`/balance` `/daily` `/weekly` `/work` `/crime` `/give` `/leaderboard` `/shop` `/buy` `/inventory` `/deposit` `/withdraw` `/scratch` `/beg` `/income`", inline=False)
        embed.add_field(name="🎰 Gambling", value="`/coinflip` `/slots` `/dice` `/blackjack` `/roulette` `/highlow` `/wheel` `/war` `/crash` `/horserace` `/mines` `/rob`", inline=False)
        embed.add_field(name="🎮 Fun", value="`/fun joke` `/fun riddle` `/fun rps` `/fun 8ball` `/fun wyr` `/fun ship` and more!", inline=False)
        embed.add_field(name="🤝 Social", value="`/social hug` `/social kiss` `/social marry` `/social duel` and more!", inline=False)
        embed.add_field(name="🎵 Music", value="`/play` `/pause` `/resume` `/skip` `/stop` `/queue` `/nowplaying` `/volume` `/loop` `/shuffle`", inline=False)
        embed.add_field(name="🛠️ Misc", value="`/ping` `/serverinfo` `/userinfo` `/snipe` `/poll` `/weather` `/horoscope` and more!", inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="snipe", description="Show the last deleted message in this channel")
    async def snipe(self, interaction: discord.Interaction):
        snipe = self.bot.snipe_cache.get(interaction.channel_id)
        if not snipe:
            await interaction.response.send_message("🔍 Nothing to snipe — no messages were deleted recently.", ephemeral=True)
            return
        embed = discord.Embed(
            description=snipe["content"],
            color=discord.Color.red(),
            timestamp=snipe["timestamp"],
        )
        embed.set_author(name=snipe["author"], icon_url=snipe["author_avatar"])
        embed.set_footer(text=f"Deleted in #{interaction.channel.name}")
        if snipe["attachments"]:
            embed.set_image(url=snipe["attachments"][0])
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Misc(bot))
