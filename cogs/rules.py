import discord
from discord.ext import commands
from discord import app_commands

RULES_CHANNEL_ID = 1504174192147435761

RULES = {
    "📕 General Rules & Terms": (
        discord.Color.red(),
        (
            "• The Anime Genesis Discord server follows the **Terms of Service** and **Community Guidelines**.\n"
            "• Please try to talk within the server in **English**, and avoid using other languages.\n"
            "• Please avoid **spamming** within the server.\n"
            "• Use each category, voice channel, and text channel to their **specified purpose**.\n"
            "• Please don't make **sexual comments** or engage in sexual activities with members in & outside the server.\n"
            "• **No impersonation** is allowed — staff, community figures & members.\n"
            "• No **inappropriate names** or **profile pictures**."
        ),
    ),
    "📗 Respect & Engagement": (
        discord.Color.green(),
        (
            "• Always be **respectful** towards everyone no matter their role or place within the server.\n"
            "• Use **common sense** and think about what you're sending before you send it.\n"
            "• Do not be unnecessarily **toxic or offensive** towards other members, even if it's jokes or for comedic purpose.\n"
            "• Do whatever it takes to not start or engage within **unnecessary drama**."
        ),
    ),
    "📙 Guidelines": (
        discord.Color.orange(),
        (
            "• Do **not** ask for levels, staff roles like mod, roles, or anything — you can obtain these through time, dedication, & maturity.\n"
            "• Do **not** post **NSFW content** anywhere within the server. Breaking this rule will result in being e-quarantined, and could lead to a ban.\n"
            "• Do **not** use **alt accounts** to access the server. You will be banned permanently on them and your main account. You may only use alts if your main account has been suspended."
        ),
    ),
    "📘 Discord Terms & Guidelines": (
        discord.Color.blue(),
        (
            "• **Raiding** any servers will lead to a permanent ban. This goes for any form of targeted harassment.\n"
            "• Do not post any form of **derogatory slurs** intended to harm and offend a certain group or individual.\n"
            "• Do not discuss or joke about topics related to **rape, terrorism**, and other sensitive topics.\n"
            "• All users must be **over the age of 13** to use Discord.\n"
            "• Do **not** attack a person or community based on race, ethnicity, nationality, gender, religion, or disabilities — this will lead to a **permanent ban**."
        ),
    ),
    "📓 Privacy & Involvement": (
        discord.Color.purple(),
        (
            "• Do **not** bring any third-party members into the server to cause unnecessary drama and distress within our staff.\n"
            "• Do **not** bypass mutes, bans, or kicks within the server."
        ),
    ),
    "📔 E-Quarantined System & Punishments": (
        discord.Color.dark_red(),
        (
            "• The **e-quarantined** role is given to any user who has broken a rule that requires a more serious punishment.\n"
            "• With the role you will have **no access** to any public channels until the role is removed — only access to a quarantined chat.\n"
            "• You will keep the role for **up to 24 hours**. If you refuse to comply you will be **banned immediately**.\n\n"
            "**✰ Specific Server Punishments ✰**\n\n"
            "**✰ Warns ✰**\n"
            "Text Wall · Slur Bait · Role Begging · Self Promo outside specified channel\n"
            "*(1st: warn | 2nd: 15m mute)*\n\n"
            "**✰ Mutes ✰**\n"
            "Bypassing Blacklisted Words *(30m → 1h → 6h)* · General Harassment *(30m → 1h)* · Spamming *(15m)* · Soft NSFW *(1h)* · Excessive Weirdness *(15m → 30m)* · Promoting Suicide *(1h)*\n\n"
            "**✰ Instant Bans ✰**\n"
            "Pedophilia · Incest · Zoophilia · Homophobia · Using Slurs in Discrimination · Disrespecting the Dead · 9/11 Jokes · School Shooter Jokes · NSFW · R\\*pe Jokes · Sexual Harassment · Doxxing · Alt Accounts/Ban Evasion · Flashing guns on camera · Supporting discriminatory/unlawful acts"
        ),
    ),
}

RULE_OPTIONS = [
    discord.SelectOption(label=name.split(" ", 1)[1], emoji=name[0], value=name)
    for name in RULES
]


RULES_GIF_URL = "https://media.tenor.com/zfF9prNjYc4AAAAM/chace-crawford-the-boys.gif"


def build_rules_embed():
    embed = discord.Embed(
        title="Server Guidelines",
        description=(
            "**Welcome to Anime Genesis! We are glad you are here.**\n\n"
            "Here you will find the primary guidelines that help maintain a respectful, safe, and enjoyable environment for all members. "
            "Please ensure you follow these rules, as violations may result in disciplinary actions.\n\n"
            "While the list provided covers the most important expectations, it is not exhaustive. "
            "Staff may enforce additional rules or take action at their discretion when necessary to preserve a positive and orderly community atmosphere.\n\n"
            "If you are ever uncertain about a rule, or if you wish to raise concerns, suggestions, or questions, please feel free to reach out to any staff member. "
            "We are here to help ensure that your experience in Anime Genesis is both enjoyable and welcoming."
        ),
        color=discord.Color.dark_theme(),
    )
    embed.set_image(url=RULES_GIF_URL)
    return embed


class RulesSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Make A Selection",
            min_values=1,
            max_values=1,
            options=RULE_OPTIONS,
            custom_id="rules_select",
        )

    async def callback(self, interaction: discord.Interaction):
        chosen = self.values[0]
        color, text = RULES[chosen]
        embed = discord.Embed(
            title=chosen,
            description=text,
            color=color,
        )
        embed.set_footer(text="Anime Genesis Server Rules")
        await interaction.response.send_message(embed=embed, ephemeral=True)


class RulesView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(RulesSelect())


async def post_and_pin_rules(channel: discord.TextChannel):
    await channel.purge(limit=20, check=lambda m: m.author == channel.guild.me)

    msg = await channel.send(embed=build_rules_embed(), view=RulesView())
    try:
        await msg.pin()
    except discord.Forbidden:
        pass
    return msg


class Rules(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.add_view(RulesView())

    @commands.Cog.listener()
    async def on_ready(self):
        channel = self.bot.get_channel(RULES_CHANNEL_ID)
        if not channel:
            print(f"Rules: channel {RULES_CHANNEL_ID} not found.")
            return

        async for msg in channel.history(limit=20):
            if msg.author == self.bot.user and msg.embeds:
                if msg.embeds[0].title and "Server Guidelines" in msg.embeds[0].title:
                    print("Rules: panel already posted, skipping.")
                    return

        await post_and_pin_rules(channel)
        print(f"Rules: posted and pinned rules panel to #{channel.name}")

    @app_commands.command(name="rules", description="View the Anime Genesis server rules")
    async def rules(self, interaction: discord.Interaction):
        await interaction.response.send_message(embed=build_rules_embed(), view=RulesView())

    @app_commands.command(name="rules_refresh", description="[Admin] Delete and repost the pinned rules panel")
    async def rules_refresh(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ You need administrator permission to do that.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)
        channel = self.bot.get_channel(RULES_CHANNEL_ID)
        if not channel:
            await interaction.followup.send("❌ Rules channel not found.", ephemeral=True)
            return

        await post_and_pin_rules(channel)
        await interaction.followup.send(f"✅ Rules panel refreshed and pinned in {channel.mention}!", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Rules(bot))
