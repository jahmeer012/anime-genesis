import discord
from discord.ext import commands
from discord import app_commands

TICKET_CATEGORY_NAME = "Tickets"
STAFF_ROLE_NAME = "Staff"


async def get_or_create_category(guild: discord.Guild) -> discord.CategoryChannel:
    category = discord.utils.get(guild.categories, name=TICKET_CATEGORY_NAME)
    if category is None:
        category = await guild.create_category(TICKET_CATEGORY_NAME)
    return category


async def create_ticket_channel(
    guild: discord.Guild,
    user: discord.Member,
    ticket_type: str,
) -> discord.TextChannel:
    category = await get_or_create_category(guild)
    safe_name = user.name.lower().replace(" ", "-")
    channel_name = f"{ticket_type}-{safe_name}"

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
    }
    staff_role = discord.utils.get(guild.roles, name=STAFF_ROLE_NAME)
    if staff_role:
        overwrites[staff_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

    channel = await guild.create_text_channel(
        channel_name,
        category=category,
        overwrites=overwrites,
    )
    return channel


class StaffApplicationModal(discord.ui.Modal, title="Staff Application"):
    roblox_username = discord.ui.TextInput(
        label="Your Roblox Username",
        placeholder="e.g. AnimeGenesisPlayer123",
        required=True,
        max_length=50,
    )
    age = discord.ui.TextInput(
        label="Your Age",
        placeholder="e.g. 16",
        required=True,
        max_length=3,
    )
    why_staff = discord.ui.TextInput(
        label="Why do you want to be staff?",
        style=discord.TextStyle.paragraph,
        placeholder="Tell us why you'd make a great staff member...",
        required=True,
        max_length=500,
    )
    experience = discord.ui.TextInput(
        label="Previous moderation experience?",
        style=discord.TextStyle.paragraph,
        placeholder="List any previous mod/admin roles you've held...",
        required=False,
        max_length=300,
    )
    extra = discord.ui.TextInput(
        label="Anything else you'd like to add?",
        style=discord.TextStyle.paragraph,
        placeholder="Optional extra info...",
        required=False,
        max_length=300,
    )

    async def on_submit(self, interaction: discord.Interaction):
        channel = await create_ticket_channel(interaction.guild, interaction.user, "staff-app")
        embed = discord.Embed(
            title="📋 Staff Application",
            color=discord.Color.blurple(),
        )
        embed.set_author(name=str(interaction.user), icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="Roblox Username", value=self.roblox_username.value, inline=True)
        embed.add_field(name="Age", value=self.age.value, inline=True)
        embed.add_field(name="Why Staff?", value=self.why_staff.value, inline=False)
        embed.add_field(name="Experience", value=self.experience.value or "*None provided*", inline=False)
        embed.add_field(name="Anything Else?", value=self.extra.value or "*None provided*", inline=False)
        embed.set_footer(text="Staff team — review and close this ticket when done.")

        close_view = CloseTicketView()
        await channel.send(
            content=f"📩 New staff application from {interaction.user.mention}! A staff member will review this shortly.",
            embed=embed,
            view=close_view,
        )
        await interaction.response.send_message(
            f"✅ Your staff application has been submitted! Head to {channel.mention} to track it.",
            ephemeral=True,
        )


class ReportPlayerModal(discord.ui.Modal, title="Report a Player"):
    reported_discord = discord.ui.TextInput(
        label="Reported User's Discord ID or Username",
        placeholder="e.g. 123456789012345678 or username#0000",
        required=True,
        max_length=100,
    )
    reported_roblox = discord.ui.TextInput(
        label="Reported User's Roblox Username",
        placeholder="e.g. RobloxPlayer456 (if applicable)",
        required=False,
        max_length=50,
    )
    reason = discord.ui.TextInput(
        label="Reason for Report",
        style=discord.TextStyle.paragraph,
        placeholder="Describe what this person did in detail...",
        required=True,
        max_length=500,
    )
    proof = discord.ui.TextInput(
        label="Evidence / Proof",
        style=discord.TextStyle.paragraph,
        placeholder="Paste image links, screenshot URLs, or describe your evidence...",
        required=True,
        max_length=500,
    )

    async def on_submit(self, interaction: discord.Interaction):
        channel = await create_ticket_channel(interaction.guild, interaction.user, "report")
        embed = discord.Embed(
            title="🚨 Player Report",
            color=discord.Color.red(),
        )
        embed.set_author(name=str(interaction.user), icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="Reported Discord", value=self.reported_discord.value, inline=True)
        embed.add_field(name="Reported Roblox", value=self.reported_roblox.value or "*Not provided*", inline=True)
        embed.add_field(name="Reason", value=self.reason.value, inline=False)
        embed.add_field(name="Evidence / Proof", value=self.proof.value, inline=False)
        embed.set_footer(text="Staff team — review and close this ticket when done.")

        close_view = CloseTicketView()
        await channel.send(
            content=f"🚨 New player report from {interaction.user.mention}! A staff member will review this shortly.",
            embed=embed,
            view=close_view,
        )
        await interaction.response.send_message(
            f"✅ Your report has been submitted! Head to {channel.mention} to track it.",
            ephemeral=True,
        )


class GeneralSupportModal(discord.ui.Modal, title="General Support"):
    subject = discord.ui.TextInput(
        label="Subject",
        placeholder="Brief summary of your issue...",
        required=True,
        max_length=100,
    )
    description = discord.ui.TextInput(
        label="Describe your issue",
        style=discord.TextStyle.paragraph,
        placeholder="Provide as much detail as possible...",
        required=True,
        max_length=600,
    )
    proof = discord.ui.TextInput(
        label="Evidence / Proof (if applicable)",
        style=discord.TextStyle.paragraph,
        placeholder="Links to screenshots or other evidence (optional)...",
        required=False,
        max_length=400,
    )

    async def on_submit(self, interaction: discord.Interaction):
        channel = await create_ticket_channel(interaction.guild, interaction.user, "support")
        embed = discord.Embed(
            title="🎫 Support Ticket",
            color=discord.Color.green(),
        )
        embed.set_author(name=str(interaction.user), icon_url=interaction.user.display_avatar.url)
        embed.add_field(name="Subject", value=self.subject.value, inline=False)
        embed.add_field(name="Description", value=self.description.value, inline=False)
        embed.add_field(name="Evidence", value=self.proof.value or "*None provided*", inline=False)
        embed.set_footer(text="Staff team — review and close this ticket when done.")

        close_view = CloseTicketView()
        await channel.send(
            content=f"🎫 New support ticket from {interaction.user.mention}! A staff member will be with you shortly.",
            embed=embed,
            view=close_view,
        )
        await interaction.response.send_message(
            f"✅ Your support ticket has been created! Head to {channel.mention}.",
            ephemeral=True,
        )


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.danger, emoji="🔒", custom_id="close_ticket")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.manage_channels:
            staff_role = discord.utils.get(interaction.guild.roles, name=STAFF_ROLE_NAME)
            is_staff = staff_role in interaction.user.roles if staff_role else False
            if not is_staff:
                await interaction.response.send_message(
                    "❌ Only staff can close tickets.", ephemeral=True
                )
                return
        await interaction.response.send_message("🔒 Closing ticket in 5 seconds...")
        import asyncio
        await asyncio.sleep(5)
        await interaction.channel.delete()


class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Apply for Staff", style=discord.ButtonStyle.primary, emoji="📋", custom_id="ticket_staff")
    async def staff_application(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(StaffApplicationModal())

    @discord.ui.button(label="Report a Player", style=discord.ButtonStyle.danger, emoji="🚨", custom_id="ticket_report")
    async def report_player(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ReportPlayerModal())

    @discord.ui.button(label="General Support", style=discord.ButtonStyle.secondary, emoji="🎫", custom_id="ticket_support")
    async def general_support(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(GeneralSupportModal())


class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot.add_view(TicketView())
        bot.add_view(CloseTicketView())

    @app_commands.command(name="ticket_setup", description="[Admin] Post the ticket panel in this channel")
    async def ticket_setup(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ You need administrator permission to do that.", ephemeral=True)
            return

        embed = discord.Embed(
            title="🎫 Anime Genesis Support & Applications",
            description=(
                "Need help or want to get involved? Click a button below to open a ticket.\n\n"
                "📋 **Apply for Staff** — Want to join the team? Fill out an application.\n"
                "🚨 **Report a Player** — Report a rule-breaker with evidence.\n"
                "🎫 **General Support** — Got an issue or question? Let us know.\n\n"
                "*Your ticket will be private and only visible to you and staff.*"
            ),
            color=discord.Color.gold(),
        )
        embed.set_footer(text="Anime Genesis — Open a ticket and we'll get back to you shortly.")

        await interaction.channel.send(embed=embed, view=TicketView())
        await interaction.response.send_message("✅ Ticket panel posted!", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Tickets(bot))
