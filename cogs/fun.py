import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import random
import asyncio

JOKES = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "I told my wife she was drawing her eyebrows too high. She looked surprised.",
    "What do you call a fake noodle? An impasta!",
    "Why did the scarecrow win an award? He was outstanding in his field.",
    "I used to hate facial hair, but then it grew on me.",
    "What do you call cheese that isn't yours? Nacho cheese!",
    "I'm reading a book about anti-gravity. It's impossible to put down.",
    "Why don't eggs tell jokes? They'd crack each other up!",
    "What do you call a bear with no teeth? A gummy bear!",
    "I only know 25 letters of the alphabet. I don't know Y.",
]

DAD_JOKES = [
    "I'm afraid for the calendar. Its days are numbered.",
    "Why do fathers take an extra pair of socks golfing? In case they get a hole in one.",
    "What do you call a man who can't stand? Neil.",
    "I don't trust stairs. They're always up to something.",
    "Did you hear about the restaurant on the moon? Great food, no atmosphere.",
    "How do you make a tissue dance? Put a little boogie in it.",
    "What's brown and sticky? A stick.",
    "I couldn't figure out how lightning works, then it struck me.",
    "Why do bees have sticky hair? Because they use honeycombs.",
    "What do you call a factory that makes okay products? A satisfactory.",
]

FACTS = [
    "Honey never spoils — archaeologists found 3,000-year-old edible honey in Egyptian tombs.",
    "A day on Venus is longer than a year on Venus.",
    "Octopuses have three hearts and blue blood.",
    "Bananas are berries, but strawberries aren't.",
    "A group of flamingos is called a flamboyance.",
    "Sharks are older than trees — they've existed for over 450 million years.",
    "Cleopatra lived closer in time to the Moon landing than to the Great Pyramid's construction.",
    "There are more possible chess games than atoms in the observable universe.",
    "Humans share 60% of their DNA with bananas.",
    "A jiffy is an actual unit of time: 1/100th of a second.",
]

QUOTES = [
    '"The only way to do great work is to love what you do." — Steve Jobs',
    '"In the middle of every difficulty lies opportunity." — Albert Einstein',
    '"You miss 100% of the shots you don\'t take." — Wayne Gretzky',
    '"Whether you think you can or you think you can\'t, you\'re right." — Henry Ford',
    '"It does not matter how slowly you go as long as you do not stop." — Confucius',
    '"Do or do not. There is no try." — Yoda',
    '"It always seems impossible until it\'s done." — Nelson Mandela',
    '"Not all those who wander are lost." — J.R.R. Tolkien',
]

WYR = [
    "Would you rather be able to fly or be invisible?",
    "Would you rather have unlimited money or unlimited time?",
    "Would you rather explore space or explore the deep ocean?",
    "Would you rather lose your sense of taste or your sense of smell?",
    "Would you rather have super strength or super speed?",
    "Would you rather fight 100 duck-sized horses or 1 horse-sized duck?",
    "Would you rather know the date you die or how you die?",
    "Would you rather live in the past or the future?",
]

TRUTHS = [
    "What's the most embarrassing thing you've ever done?",
    "Have you ever lied to get out of trouble?",
    "What's your biggest fear?",
    "Have you ever cheated on a test?",
    "What's the worst gift you've ever received?",
    "Do you sing in the shower?",
    "What's your guilty pleasure?",
    "Have you ever pretended to be sick to avoid something?",
    "Have you ever laughed at the completely wrong moment?",
]

DARES = [
    "Talk in an accent for the next 5 minutes.",
    "Send the last photo in your camera roll.",
    "Do 20 push-ups right now.",
    "Speak only in questions for the next 10 messages.",
    "Tell the last lie you told.",
    "Describe your current mood as a weather forecast.",
    "Do 10 jumping jacks and report back.",
    "Yell your own name as loud as you can.",
]

RIDDLES = [
    ("What has keys but no locks?", "A keyboard"),
    ("What gets wetter as it dries?", "A towel"),
    ("I'm tall when young, short when old. What am I?", "A candle"),
    ("What has hands but can't clap?", "A clock"),
    ("What can fill a room but takes up no space?", "Light"),
    ("What goes up but never comes down?", "Your age"),
    ("What has teeth but can't bite?", "A comb"),
    ("What has a head and tail but no body?", "A coin"),
    ("I have cities but no houses. What am I?", "A map"),
    ("What breaks when you say it?", "Silence"),
]

COMPLIMENTS = [
    "is an absolute legend 🌟", "has the energy of a thousand suns ☀️",
    "makes every room brighter just by being in it ✨", "is built different 💪",
    "has the best vibes in the entire server 🔥", "carries this server on their back fr 🏆",
    "gives the best kind of energy, always 🌈", "deserves the world, honestly 🌍",
]

ROASTS = [
    "is so slow, they have to speed up to stop 🐢",
    "has the personality of a wet sock 🧦",
    "is like a cloud — when they disappear, it's a beautiful day ☀️",
    "is the human version of a participation trophy 🏅",
    "is so average they make vanilla seem exotic 🍦",
    "has an ego the size of a planet but the bank account of an asteroid 💸",
    "types at the speed of someone who just discovered keyboards ⌨️",
    "has the energy of a phone on 2% battery 🔋",
]

NHIE = [
    "Never have I ever eaten an entire pizza by myself.",
    "Never have I ever stayed awake for more than 24 hours.",
    "Never have I ever lied to my parents about where I was.",
    "Never have I ever cried during a movie.",
    "Never have I ever cheated on an exam.",
    "Never have I ever eaten something off the floor.",
]

PARANOIA = [
    "I'm thinking of someone here who secretly judges your music taste…",
    "Who in this server would sell you out first in a zombie apocalypse?",
    "Who would survive the longest on a deserted island?",
    "Who is living the most secretly chaotic life?",
    "Who in this server is most likely to accidentally start drama?",
    "Who here is a secret genius that nobody knows about?",
]

TOPICS = [
    "What's the best video game of all time?",
    "If you could have any superpower, what would it be?",
    "Hot take: share an unpopular opinion you actually believe.",
    "If life had a save point, where would you save right now?",
    "If you could swap lives with anyone for a day, who would it be?",
    "What hobby have you always wanted to try but never have?",
]

EIGHT_BALL = [
    "It is certain. ✅", "Without a doubt. ✅", "Most likely. ✅", "Signs point to yes. ✅",
    "Reply hazy, try again. 🤔", "Ask again later. 🤔", "Concentrate and ask again. 🤔",
    "Don't count on it. ❌", "My reply is no. ❌", "Very doubtful. ❌",
]


class Fun(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    fun = app_commands.Group(name="fun", description="Fun and entertainment commands")

    @fun.command(name="8ball", description="Ask the magic 8-ball a question")
    async def eight_ball(self, interaction: discord.Interaction, question: str):
        embed = discord.Embed(title="🎱 Magic 8-Ball", color=discord.Color.dark_purple())
        embed.add_field(name="Question", value=question, inline=False)
        embed.add_field(name="Answer", value=random.choice(EIGHT_BALL), inline=False)
        await interaction.response.send_message(embed=embed)

    @fun.command(name="roll", description="Roll a die with a custom number of sides")
    async def roll(self, interaction: discord.Interaction, sides: int = 6):
        if sides < 2:
            await interaction.response.send_message("❌ A die must have at least 2 sides.", ephemeral=True)
            return
        await interaction.response.send_message(f"🎲 You rolled a **d{sides}** and got **{random.randint(1, sides)}**!")

    @fun.command(name="rps", description="Play rock, paper, scissors against the bot")
    @app_commands.choices(choice=[
        app_commands.Choice(name="Rock 🪨", value="rock"),
        app_commands.Choice(name="Paper 📄", value="paper"),
        app_commands.Choice(name="Scissors ✂️", value="scissors"),
    ])
    async def rps(self, interaction: discord.Interaction, choice: str):
        bot_choice = random.choice(["rock", "paper", "scissors"])
        wins = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
        emojis = {"rock": "🪨", "paper": "📄", "scissors": "✂️"}
        if choice == bot_choice:
            result, color = "🤝 Tie!", discord.Color.greyple()
        elif wins[choice] == bot_choice:
            result, color = "✅ You win!", discord.Color.green()
        else:
            result, color = "❌ You lose!", discord.Color.red()
        embed = discord.Embed(title="🪨📄✂️ Rock Paper Scissors", color=color)
        embed.add_field(name="You", value=f"{emojis[choice]} {choice.capitalize()}", inline=True)
        embed.add_field(name="Bot", value=f"{emojis[bot_choice]} {bot_choice.capitalize()}", inline=True)
        embed.add_field(name="Result", value=result, inline=False)
        await interaction.response.send_message(embed=embed)

    @fun.command(name="joke", description="Get a random joke")
    async def joke(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"😂 {random.choice(JOKES)}")

    @fun.command(name="dadjoke", description="Get a dad joke")
    async def dadjoke(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"👴 {random.choice(DAD_JOKES)}")

    @fun.command(name="fact", description="Get a random interesting fact")
    async def fact(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🧠 Random Fact", description=random.choice(FACTS), color=discord.Color.teal())
        await interaction.response.send_message(embed=embed)

    @fun.command(name="quote", description="Get an inspirational quote")
    async def quote(self, interaction: discord.Interaction):
        embed = discord.Embed(title="💬 Quote", description=random.choice(QUOTES), color=discord.Color.blurple())
        await interaction.response.send_message(embed=embed)

    @fun.command(name="wyr", description="Would you rather...?")
    async def wyr(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🤔 Would You Rather?", description=random.choice(WYR), color=discord.Color.purple())
        await interaction.response.send_message(embed=embed)

    @fun.command(name="truth", description="Get a truth question for truth or dare")
    async def truth(self, interaction: discord.Interaction):
        embed = discord.Embed(title="💬 Truth", description=random.choice(TRUTHS), color=discord.Color.blue())
        await interaction.response.send_message(embed=embed)

    @fun.command(name="dare", description="Get a dare challenge")
    async def dare(self, interaction: discord.Interaction):
        embed = discord.Embed(title="😈 Dare", description=random.choice(DARES), color=discord.Color.red())
        await interaction.response.send_message(embed=embed)

    @fun.command(name="riddle", description="Get a riddle to solve")
    async def riddle(self, interaction: discord.Interaction):
        q, a = random.choice(RIDDLES)
        embed = discord.Embed(title="🧩 Riddle", description=q, color=discord.Color.purple())
        embed.set_footer(text="Type your answer below — you have 30 seconds!")
        await interaction.response.send_message(embed=embed)

        def check(m):
            return m.author.id == interaction.user.id and m.channel.id == interaction.channel_id

        try:
            reply = await self.bot.wait_for("message", timeout=30, check=check)
            if a.split()[1].lower() in reply.content.lower() or a.lower() in reply.content.lower():
                await interaction.followup.send(f"✅ Correct! The answer was **{a}**! 🎉")
            else:
                await interaction.followup.send(f"❌ Not quite! The answer was **{a}**.")
        except asyncio.TimeoutError:
            await interaction.followup.send(f"⏰ Time's up! The answer was **{a}**.")

    @fun.command(name="rate", description="Rate something out of 10")
    async def rate(self, interaction: discord.Interaction, thing: str):
        score = random.randint(0, 10)
        bar = "█" * score + "░" * (10 - score)
        embed = discord.Embed(title=f"⭐ Rating: {thing}", description=f"`{bar}` **{score}/10**", color=discord.Color.gold())
        await interaction.response.send_message(embed=embed)

    @fun.command(name="choose", description="Choose between options (separate with |)")
    async def choose(self, interaction: discord.Interaction, options: str):
        choices = [o.strip() for o in options.split("|") if o.strip()]
        if len(choices) < 2:
            await interaction.response.send_message("❌ Separate options with `|`. Example: `pizza | tacos | sushi`", ephemeral=True)
            return
        await interaction.response.send_message(f"🎯 I choose... **{random.choice(choices)}**!")

    @fun.command(name="iq", description="Check someone's (random) IQ")
    async def iq(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        score = random.randint(1, 200)
        label = "💀 Oof..." if score < 70 else "😐 Average" if score < 100 else "🧠 Smart!" if score < 130 else "🎓 Galaxy brain"
        await interaction.response.send_message(f"🧠 **{member.display_name}**'s IQ: **{score}** — {label}")

    @fun.command(name="sus", description="How sus is someone?")
    async def sus(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        score = random.randint(0, 100)
        await interaction.response.send_message(f"📮 **{member.display_name}** is **{score}%** sus. {'Voted out! 🚀' if score > 75 else 'Probably safe. 🟢'}")

    @fun.command(name="vibe", description="Check someone's vibe")
    async def vibe(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        vibes = ["✅ Vibes check passed!", "❌ Vibes check FAILED.", "🌊 Ocean vibes — chill.", "🔥 Absolute fire vibes.", "💀 Negative vibes detected.", "🌈 Rainbow energy.", "⚡ Chaotic energy, but make it work."]
        await interaction.response.send_message(f"🎵 **{member.display_name}**: {random.choice(vibes)}")

    @fun.command(name="compliment", description="Compliment someone")
    async def compliment(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        await interaction.response.send_message(f"💛 **{member.display_name}** {random.choice(COMPLIMENTS)}")

    @fun.command(name="roast", description="Roast someone (all in good fun)")
    async def roast(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        await interaction.response.send_message(f"🔥 **{member.display_name}** {random.choice(ROASTS)}")

    @fun.command(name="ship", description="Check the compatibility of two people")
    async def ship(self, interaction: discord.Interaction, member1: discord.Member, member2: Optional[discord.Member] = None):
        member2 = member2 or interaction.user
        score = sum(ord(c) for c in member1.display_name + member2.display_name) % 101
        bar = "❤️" * (score // 10) + "🖤" * (10 - score // 10)
        label = "💍 Soulmates!" if score > 85 else "💕 Great match!" if score > 60 else "👫 It could work." if score > 40 else "💔 Rough."
        await interaction.response.send_message(f"💘 **{member1.display_name}** x **{member2.display_name}**: **{score}%** {label}\n`{bar}`")

    @fun.command(name="nhie", description="Get a Never Have I Ever statement")
    async def nhie(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🙈 Never Have I Ever", description=random.choice(NHIE), color=discord.Color.purple())
        embed.set_footer(text="React ✅ if you have, ❌ if you haven't!")
        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")

    @fun.command(name="paranoia", description="Get a paranoia prompt for the server")
    async def paranoia(self, interaction: discord.Interaction):
        embed = discord.Embed(title="😰 Paranoia", description=random.choice(PARANOIA), color=discord.Color.dark_red())
        embed.set_footer(text="Who is it? Tag them below 👇")
        await interaction.response.send_message(embed=embed)

    @fun.command(name="f", description="Press F to pay respects")
    async def f(self, interaction: discord.Interaction, reason: Optional[str] = None):
        msg = f"**{interaction.user.display_name}** has paid their respects"
        if reason:
            msg += f" for **{reason}**"
        msg += ". 🪦"
        await interaction.response.send_message(msg)
        sent = await interaction.original_response()
        await sent.add_reaction("🇫")

    @fun.command(name="topic", description="Get a conversation starter topic")
    async def topic(self, interaction: discord.Interaction):
        embed = discord.Embed(title="💬 Conversation Starter", description=random.choice(TOPICS), color=discord.Color.green())
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Fun(bot))
