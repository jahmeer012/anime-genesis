import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import random
import asyncio
from cogs.utils import load_data, save_data, get_user


class Social(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    social = app_commands.Group(name="social", description="Social interaction commands — hug, kiss, marry, duel and more")

    @social.command(name="hug", description="Give someone a warm hug")
    async def hug(self, interaction: discord.Interaction, member: discord.Member):
        msgs = ["gave a warm hug to 🤗", "wrapped their arms around", "squeezed (lovingly) 🥰"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** {random.choice(msgs)} **{member.display_name}**!", color=discord.Color.pink())
        await interaction.response.send_message(embed=embed)

    @social.command(name="kiss", description="Kiss someone")
    async def kiss(self, interaction: discord.Interaction, member: discord.Member):
        msgs = ["kissed 💋", "planted a big smooch on 😘", "gave a surprise kiss to"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** {random.choice(msgs)} **{member.display_name}**!", color=discord.Color.red())
        await interaction.response.send_message(embed=embed)

    @social.command(name="slap", description="Slap someone")
    async def slap(self, interaction: discord.Interaction, member: discord.Member):
        msgs = ["slapped 👋", "gave a solid slap to", "smacked the taste out of"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** {random.choice(msgs)} **{member.display_name}**!", color=discord.Color.orange())
        await interaction.response.send_message(embed=embed)

    @social.command(name="pat", description="Give someone a head pat")
    async def pat(self, interaction: discord.Interaction, member: discord.Member):
        msgs = ["gave a gentle head pat to 😊", "patted on the head", "gave good-boy pats to"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** {random.choice(msgs)} **{member.display_name}**!", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @social.command(name="poke", description="Poke someone")
    async def poke(self, interaction: discord.Interaction, member: discord.Member):
        msgs = ["poked 👉", "gave a sneaky poke to", "repeatedly poked"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** {random.choice(msgs)} **{member.display_name}**!", color=discord.Color.pink())
        await interaction.response.send_message(embed=embed)

    @social.command(name="punch", description="Throw a punch at someone")
    async def punch(self, interaction: discord.Interaction, member: discord.Member):
        hits = ["a soft jab", "a haymaker 🥊", "a devastating uppercut", "a sneaky sucker punch"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** threw {random.choice(hits)} at **{member.display_name}**! 💥", color=discord.Color.red())
        await interaction.response.send_message(embed=embed)

    @social.command(name="yeet", description="Yeet someone into the distance")
    async def yeet(self, interaction: discord.Interaction, member: discord.Member):
        distances = ["5 feet", "into the sun ☀️", "across the server", "into next week 📅", "into low Earth orbit 🛸"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** yeeted **{member.display_name}** {random.choice(distances)}!", color=discord.Color.blurple())
        await interaction.response.send_message(embed=embed)

    @social.command(name="bonk", description="Bonk someone on the head")
    async def bonk(self, interaction: discord.Interaction, member: discord.Member):
        embed = discord.Embed(description=f"**{interaction.user.display_name}** bonked **{member.display_name}** on the head! 🔨", color=discord.Color.orange())
        await interaction.response.send_message(embed=embed)

    @social.command(name="cuddle", description="Cuddle with someone")
    async def cuddle(self, interaction: discord.Interaction, member: discord.Member):
        embed = discord.Embed(description=f"**{interaction.user.display_name}** cuddled up with **{member.display_name}** 🥰", color=discord.Color.pink())
        await interaction.response.send_message(embed=embed)

    @social.command(name="wave", description="Wave at someone")
    async def wave(self, interaction: discord.Interaction, member: discord.Member):
        embed = discord.Embed(description=f"**{interaction.user.display_name}** waved at **{member.display_name}** 👋", color=discord.Color.blue())
        await interaction.response.send_message(embed=embed)

    @social.command(name="highfive", description="High five someone")
    async def highfive(self, interaction: discord.Interaction, member: discord.Member):
        embed = discord.Embed(description=f"**{interaction.user.display_name}** high-fived **{member.display_name}** 🙌", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @social.command(name="shoot", description="Shoot someone with a fun weapon")
    async def shoot(self, interaction: discord.Interaction, member: discord.Member):
        weapons = ["a nerf gun 🎯", "a finger gun 👉", "a water pistol 💦", "a spud gun 🥔"]
        embed = discord.Embed(description=f"**{interaction.user.display_name}** shot **{member.display_name}** with {random.choice(weapons)}! 💥", color=discord.Color.red())
        await interaction.response.send_message(embed=embed)

    @social.command(name="tickle", description="Tickle someone")
    async def tickle(self, interaction: discord.Interaction, member: discord.Member):
        embed = discord.Embed(description=f"**{interaction.user.display_name}** tickled **{member.display_name}**! 😂 Stop stop STOP—", color=discord.Color.yellow())
        await interaction.response.send_message(embed=embed)

    @social.command(name="throw", description="Throw something at someone")
    async def throw(self, interaction: discord.Interaction, member: discord.Member, item: str = "a shoe"):
        embed = discord.Embed(description=f"**{interaction.user.display_name}** threw **{item}** at **{member.display_name}**! 🎯", color=discord.Color.orange())
        await interaction.response.send_message(embed=embed)

    @social.command(name="marry", description="Propose to someone")
    async def marry(self, interaction: discord.Interaction, member: discord.Member):
        if member == interaction.user:
            await interaction.response.send_message("❌ You can't marry yourself.", ephemeral=True)
            return
        if member.bot:
            await interaction.response.send_message("❌ Bots don't do marriage.", ephemeral=True)
            return
        data = load_data()
        proposer = get_user(data, interaction.user.id)
        target = get_user(data, member.id)
        if proposer["marriage"]:
            await interaction.response.send_message("❌ You're already married! Use `/social divorce` first.", ephemeral=True)
            return
        if target["marriage"]:
            await interaction.response.send_message(f"❌ **{member.display_name}** is already taken!", ephemeral=True)
            return
        embed = discord.Embed(title="💍 Marriage Proposal!", description=f"**{interaction.user.display_name}** proposed to **{member.display_name}**!\n{member.mention}, do you accept? React ✅ or ❌ in 30 seconds.", color=discord.Color.pink())
        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")

        def check(reaction, user):
            return user == member and str(reaction.emoji) in ["✅", "❌"] and reaction.message.id == msg.id

        try:
            reaction, _ = await self.bot.wait_for("reaction_add", timeout=30, check=check)
        except asyncio.TimeoutError:
            await interaction.followup.send("💔 No response. Proposal expired.")
            return
        if str(reaction.emoji) == "✅":
            proposer["marriage"] = str(member.id)
            target["marriage"] = str(interaction.user.id)
            save_data(data)
            await interaction.followup.send(f"🎉 **{interaction.user.display_name}** and **{member.display_name}** are now married! 💍")
        else:
            await interaction.followup.send(f"💔 **{member.display_name}** said no. Ouch.")

    @social.command(name="divorce", description="Divorce your current spouse")
    async def divorce(self, interaction: discord.Interaction):
        data = load_data()
        user = get_user(data, interaction.user.id)
        if not user["marriage"]:
            await interaction.response.send_message("❌ You're not married!", ephemeral=True)
            return
        spouse_id = user["marriage"]
        spouse_data = get_user(data, spouse_id)
        spouse = interaction.guild.get_member(int(spouse_id))
        spouse_name = spouse.display_name if spouse else f"User {spouse_id}"
        user["marriage"] = None
        spouse_data["marriage"] = None
        save_data(data)
        await interaction.response.send_message(f"💔 **{interaction.user.display_name}** and **{spouse_name}** are now divorced. 📝")

    @social.command(name="spouse", description="Check who someone is married to")
    async def spouse(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        data = load_data()
        user = get_user(data, member.id)
        save_data(data)
        if not user["marriage"]:
            await interaction.response.send_message(f"💔 **{member.display_name}** is single.")
            return
        spouse = interaction.guild.get_member(int(user["marriage"]))
        spouse_name = spouse.display_name if spouse else f"User {user['marriage']}"
        await interaction.response.send_message(f"💍 **{member.display_name}** is married to **{spouse_name}**!")

    @social.command(name="duel", description="Challenge someone to a coin duel")
    async def duel(self, interaction: discord.Interaction, target: discord.Member, bet: int):
        if target == interaction.user or target.bot:
            await interaction.response.send_message("❌ Invalid opponent.", ephemeral=True)
            return
        if bet <= 0:
            await interaction.response.send_message("❌ Bet must be greater than 0.", ephemeral=True)
            return
        data = load_data()
        challenger = get_user(data, interaction.user.id)
        defender = get_user(data, target.id)
        if challenger["balance"] < bet:
            await interaction.response.send_message(f"❌ You need **{bet:,} coins** to duel.", ephemeral=True)
            return
        if defender["balance"] < bet:
            await interaction.response.send_message(f"❌ **{target.display_name}** can't afford this duel.", ephemeral=True)
            return
        embed = discord.Embed(title="⚔️ Duel Challenge!", description=f"**{interaction.user.display_name}** challenged **{target.display_name}** for **{bet:,} coins**!\n{target.mention}, react ✅ to accept or ❌ to decline.", color=discord.Color.orange())
        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")

        def check(reaction, user):
            return user == target and str(reaction.emoji) in ["✅", "❌"] and reaction.message.id == msg.id

        try:
            reaction, _ = await self.bot.wait_for("reaction_add", timeout=30, check=check)
        except asyncio.TimeoutError:
            await interaction.followup.send("⏰ Duel expired — no response.")
            return
        if str(reaction.emoji) == "❌":
            await interaction.followup.send(f"🐔 **{target.display_name}** chickened out!")
            return
        moves = ["⚡ Lightning Strike", "🔥 Fire Blast", "💧 Water Whip", "🌪️ Tornado Kick", "🗡️ Sword Slash", "🛡️ Shield Bash"]
        winner = random.choice([interaction.user, target])
        loser = target if winner == interaction.user else interaction.user
        get_user(data, winner.id)["balance"] += bet
        get_user(data, loser.id)["balance"] -= bet
        save_data(data)
        embed2 = discord.Embed(title="⚔️ Duel Result!", color=discord.Color.gold())
        embed2.add_field(name=interaction.user.display_name, value=random.choice(moves), inline=True)
        embed2.add_field(name=target.display_name, value=random.choice(moves), inline=True)
        embed2.add_field(name="🏆 Winner", value=f"**{winner.display_name}** wins **{bet:,} coins**!", inline=False)
        await interaction.followup.send(embed=embed2)


async def setup(bot):
    await bot.add_cog(Social(bot))
