import discord
from discord.ext import commands

WELCOME_CHANNEL_ID = 1504174195066802248
GENERAL_CHANNEL_ID = 1504174202033274920
AUTO_ROLE_ID = 1504174172098527402


class Welcome(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        channel = self.bot.get_channel(WELCOME_CHANNEL_ID)

        embed = discord.Embed(
            title=f"Welcome to Anime Genesis, {member.display_name}! 🎉",
            description=(
                f"We're so glad to have you here, {member.mention}!\n"
                f"You are our **{member.guild.member_count:,}{'st' if member.guild.member_count % 10 == 1 else 'nd' if member.guild.member_count % 10 == 2 else 'rd' if member.guild.member_count % 10 == 3 else 'th'}** member."
            ),
            color=discord.Color.gold(),
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_image(url=member.display_avatar.url)
        embed.add_field(name="Username", value=str(member), inline=True)
        embed.add_field(name="User ID", value=member.id, inline=True)
        embed.add_field(
            name="Account Created",
            value=discord.utils.format_dt(member.created_at, style="R"),
            inline=True,
        )
        embed.add_field(
            name="Joined Server",
            value=discord.utils.format_dt(member.joined_at, style="R"),
            inline=True,
        )
        embed.add_field(name="Bot?", value="✅" if member.bot else "❌", inline=True)
        embed.set_footer(
            text=f"Anime Genesis • {member.guild.member_count:,} members",
            icon_url=member.guild.icon.url if member.guild.icon else None,
        )

        role = member.guild.get_role(AUTO_ROLE_ID)
        if role:
            try:
                await member.add_roles(role, reason="Auto-role on join")
            except discord.Forbidden:
                print(f"Welcome: missing permission to assign role {AUTO_ROLE_ID}")

        if channel:
            await channel.send(embed=embed)

        try:
            dm_embed = discord.Embed(
                title="Welcome to Anime Genesis! 🎉",
                description=(
                    f"Hey {member.display_name}, welcome to **Anime Genesis**!\n\n"
                    f"Head to <#{GENERAL_CHANNEL_ID}> to start talking to people. "
                    f"We hope you enjoy your stay!"
                ),
                color=discord.Color.gold(),
            )
            dm_embed.set_thumbnail(url=member.guild.icon.url if member.guild.icon else member.display_avatar.url)
            await member.send(embed=dm_embed)
        except discord.Forbidden:
            pass

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        channel = self.bot.get_channel(WELCOME_CHANNEL_ID)

        embed = discord.Embed(
            title=f"Goodbye, {member.display_name}. 👋",
            description=(
                f"**{member.mention}** has left the server.\n"
                f"We now have **{member.guild.member_count:,}** members."
            ),
            color=discord.Color.red(),
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_image(url=member.display_avatar.url)
        embed.add_field(name="Username", value=str(member), inline=True)
        embed.add_field(name="User ID", value=member.id, inline=True)
        embed.add_field(
            name="Account Created",
            value=discord.utils.format_dt(member.created_at, style="R"),
            inline=True,
        )
        if member.joined_at:
            embed.add_field(
                name="Joined Server",
                value=discord.utils.format_dt(member.joined_at, style="R"),
                inline=True,
            )
        embed.add_field(
            name="Roles",
            value=", ".join(r.mention for r in member.roles[1:]) or "None",
            inline=False,
        )
        embed.set_footer(
            text=f"Anime Genesis • {member.guild.member_count:,} members remaining",
            icon_url=member.guild.icon.url if member.guild.icon else None,
        )

        if channel:
            await channel.send(embed=embed)

        try:
            dm_embed = discord.Embed(
                title="We'll miss you! 💔",
                description=(
                    f"Hey {member.display_name},\n\n"
                    "I'm sad to see you go — hope you come back soon! "
                    "You're always welcome in **Anime Genesis**. 🙏"
                ),
                color=discord.Color.red(),
            )
            dm_embed.set_thumbnail(url=member.guild.icon.url if member.guild.icon else member.display_avatar.url)
            await member.send(embed=dm_embed)
        except discord.Forbidden:
            pass


async def setup(bot):
    await bot.add_cog(Welcome(bot))
