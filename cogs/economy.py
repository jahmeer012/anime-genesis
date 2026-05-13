import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta
from typing import Optional
import random
from cogs.utils import load_data, save_data, get_user, SHOP_ITEMS


class Economy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="balance", description="Check your coin balance or someone else's")
    async def balance(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        data = load_data()
        user = get_user(data, member.id)
        save_data(data)
        embed = discord.Embed(title=f"{member.display_name}'s Wallet", color=discord.Color.gold())
        embed.add_field(name="💰 Cash", value=f"{user['balance']:,} coins", inline=True)
        embed.add_field(name="🏦 Bank", value=f"{user['bank']:,} coins", inline=True)
        embed.add_field(name="💎 Total", value=f"{user['balance'] + user['bank']:,} coins", inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="daily", description="Claim your daily 200 coins (resets every 24h)")
    async def daily(self, interaction: discord.Interaction):
        data = load_data()
        user = get_user(data, interaction.user.id)
        now = datetime.utcnow()
        if user["daily_last"]:
            last = datetime.fromisoformat(user["daily_last"])
            diff = now - last
            if diff < timedelta(hours=24):
                remaining = timedelta(hours=24) - diff
                h, r = divmod(int(remaining.total_seconds()), 3600)
                m = r // 60
                embed = discord.Embed(description=f"⏰ Come back in **{h}h {m}m** for your daily!", color=discord.Color.red())
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
        user["balance"] += 200
        user["daily_last"] = now.isoformat()
        save_data(data)
        embed = discord.Embed(title="✅ Daily Claimed!", description=f"+**200 coins** → Balance: **{user['balance']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="weekly", description="Claim your weekly 1,500 coins (resets every 7 days)")
    async def weekly(self, interaction: discord.Interaction):
        data = load_data()
        user = get_user(data, interaction.user.id)
        now = datetime.utcnow()
        if user["weekly_last"]:
            last = datetime.fromisoformat(user["weekly_last"])
            diff = now - last
            if diff < timedelta(days=7):
                remaining = timedelta(days=7) - diff
                d, h = remaining.days, remaining.seconds // 3600
                embed = discord.Embed(description=f"⏰ Come back in **{d}d {h}h** for your weekly!", color=discord.Color.red())
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
        user["balance"] += 1500
        user["weekly_last"] = now.isoformat()
        save_data(data)
        embed = discord.Embed(title="✅ Weekly Claimed!", description=f"+**1,500 coins** → Balance: **{user['balance']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="work", description="Work a job to earn coins (1 hour cooldown)")
    async def work(self, interaction: discord.Interaction):
        jobs = [
            ("👨‍💻 Software Developer", 80, 160), ("🍕 Pizza Delivery", 50, 110),
            ("🏗️ Construction Worker", 60, 130), ("🎨 Freelance Artist", 40, 150),
            ("🚗 Uber Driver", 55, 120), ("📦 Warehouse Worker", 70, 140),
            ("🎮 Twitch Streamer", 30, 200), ("🐕 Dog Walker", 40, 90),
            ("✏️ Tutor", 60, 120), ("🛒 Grocery Clerk", 50, 100),
        ]
        data = load_data()
        user = get_user(data, interaction.user.id)
        now = datetime.utcnow()
        if user["work_last"]:
            last = datetime.fromisoformat(user["work_last"])
            if now - last < timedelta(hours=1):
                m = int((timedelta(hours=1) - (now - last)).total_seconds()) // 60
                await interaction.response.send_message(embed=discord.Embed(description=f"⏰ Too tired! Work again in **{m}m**.", color=discord.Color.red()), ephemeral=True)
                return
        job, low, high = random.choice(jobs)
        earned = random.randint(low, high)
        boost = user.get("work_boost_until") and datetime.utcnow() < datetime.fromisoformat(user["work_boost_until"])
        if boost:
            earned *= 2
        user["balance"] += earned
        user["work_last"] = now.isoformat()
        save_data(data)
        extra = " ⚡ *Work Boost active!*" if boost else ""
        embed = discord.Embed(title=job, description=f"You earned **{earned:,} coins**!{extra}\nBalance: **{user['balance']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="crime", description="Commit a crime for big rewards — or get caught (45m cooldown)")
    async def crime(self, interaction: discord.Interaction):
        crimes = [
            ("🏧 ATM Skimming", 150, 350), ("🚗 Car Theft", 200, 400),
            ("🏪 Shop Robbery", 100, 300), ("💻 Hacking", 250, 500),
            ("🃏 Card Scam", 100, 250),
        ]
        data = load_data()
        user = get_user(data, interaction.user.id)
        now = datetime.utcnow()
        if user["crime_last"]:
            last = datetime.fromisoformat(user["crime_last"])
            if now - last < timedelta(minutes=45):
                m = int((timedelta(minutes=45) - (now - last)).total_seconds()) // 60
                await interaction.response.send_message(embed=discord.Embed(description=f"⏰ Lay low for **{m}m** before your next crime.", color=discord.Color.red()), ephemeral=True)
                return
        crime, low, high = random.choice(crimes)
        user["crime_last"] = now.isoformat()
        if random.random() < 0.45:
            fine = min(random.randint(100, 200), user["balance"])
            user["balance"] -= fine
            save_data(data)
            embed = discord.Embed(title=f"🚔 {crime} — Caught!", description=f"Paid a **{fine:,} coin** fine!\nBalance: **{user['balance']:,}**", color=discord.Color.red())
        else:
            earned = random.randint(low, high)
            user["balance"] += earned
            save_data(data)
            embed = discord.Embed(title=f"😈 {crime} — Success!", description=f"Got away with **{earned:,} coins**!\nBalance: **{user['balance']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="give", description="Give coins to another user")
    async def give(self, interaction: discord.Interaction, member: discord.Member, amount: int):
        if member == interaction.user:
            await interaction.response.send_message("❌ You can't give coins to yourself.", ephemeral=True)
            return
        if member.bot:
            await interaction.response.send_message("❌ Bots don't accept coins.", ephemeral=True)
            return
        if amount <= 0:
            await interaction.response.send_message("❌ Amount must be greater than 0.", ephemeral=True)
            return
        data = load_data()
        giver = get_user(data, interaction.user.id)
        receiver = get_user(data, member.id)
        if giver["balance"] < amount:
            await interaction.response.send_message(f"❌ You only have **{giver['balance']:,} coins**.", ephemeral=True)
            return
        giver["balance"] -= amount
        receiver["balance"] += amount
        save_data(data)
        embed = discord.Embed(title="💸 Transfer Complete", description=f"**{interaction.user.display_name}** gave **{amount:,} coins** to **{member.display_name}**!", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="leaderboard", description="See the top 10 richest players")
    async def leaderboard(self, interaction: discord.Interaction):
        await interaction.response.defer()
        data = load_data()
        members = {uid: get_user(data, uid) for uid in data}
        sorted_users = sorted(
            members.items(),
            key=lambda x: x[1]["balance"] + x[1]["bank"],
            reverse=True,
        )[:10]

        if not sorted_users:
            await interaction.followup.send("No data yet!")
            return

        top_total = sorted_users[0][1]["balance"] + sorted_users[0][1]["bank"]
        rank_styles = [
            ("👑", 0xFFD700, "─── **#1 ─ THE RICHEST** ───"),
            ("🥈", 0xC0C0C0, "─── **#2** ───"),
            ("🥉", 0xCD7F32, "─── **#3** ───"),
        ]

        lines = []
        for i, (uid, user) in enumerate(sorted_users):
            # Try cache first, then fetch from Discord API
            member = interaction.guild.get_member(int(uid))
            if not member:
                try:
                    member = await interaction.guild.fetch_member(int(uid))
                except Exception:
                    member = None
            name = member.display_name if member else f"Unknown User"

            total = user["balance"] + user["bank"]
            pct = total / top_total if top_total > 0 else 0
            bar_len = 12
            filled = max(1, int(pct * bar_len))
            bar = "█" * filled + "░" * (bar_len - filled)

            if i == 0:
                prefix = "👑"
                name_fmt = f"**{name}**"
            elif i == 1:
                prefix = "🥈"
                name_fmt = f"**{name}**"
            elif i == 2:
                prefix = "🥉"
                name_fmt = f"**{name}**"
            else:
                prefix = f"`#{i+1:02d}`"
                name_fmt = name

            lines.append(
                f"{prefix} {name_fmt}\n"
                f"　`{bar}` **{total:,}** coins"
            )

        # Caller's rank
        caller_uid = str(interaction.user.id)
        caller_rank = next(
            (i + 1 for i, (uid, _) in enumerate(
                sorted(members.items(), key=lambda x: x[1]["balance"] + x[1]["bank"], reverse=True)
            ) if uid == caller_uid),
            None,
        )
        caller_total = members.get(caller_uid, {}).get("balance", 0) + members.get(caller_uid, {}).get("bank", 0)

        embed = discord.Embed(
            title="🏆  W E A L T H  L E A D E R B O A R D",
            description="\n\n".join(lines),
            color=0xFFD700,
        )
        if interaction.guild.icon:
            embed.set_thumbnail(url=interaction.guild.icon.url)
        if caller_rank:
            embed.set_footer(
                text=f"Your rank: #{caller_rank} • {caller_total:,} coins",
                icon_url=interaction.user.display_avatar.url,
            )
        await interaction.followup.send(embed=embed)

    @app_commands.command(name="shop", description="View the item shop")
    async def shop(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🛒 Shop", description="Use `/buy <item_id>` to purchase.", color=discord.Color.blurple())
        for item_id, item in SHOP_ITEMS.items():
            embed.add_field(name=f"{item['name']} — {item['price']:,} coins", value=f"`{item_id}` — {item['desc']}", inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="buy", description="Buy an item from the shop")
    async def buy(self, interaction: discord.Interaction, item_id: str):
        item_id = item_id.lower().replace(" ", "_")
        if item_id not in SHOP_ITEMS:
            await interaction.response.send_message("❌ Item not found. Use `/shop` to see available items.", ephemeral=True)
            return
        item = SHOP_ITEMS[item_id]
        data = load_data()
        user = get_user(data, interaction.user.id)
        if user["balance"] < item["price"]:
            await interaction.response.send_message(f"❌ You need **{item['price']:,} coins** but only have **{user['balance']:,}**.", ephemeral=True)
            return
        user["balance"] -= item["price"]
        user["inventory"].append(item_id)
        if item_id == "shield":
            user["shield_active"] = True
        if item_id == "work_boost":
            user["work_boost_until"] = (datetime.utcnow() + timedelta(hours=24)).isoformat()
        save_data(data)
        embed = discord.Embed(title="✅ Purchased!", description=f"You bought **{item['name']}** for **{item['price']:,} coins**!\nBalance: **{user['balance']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="inventory", description="View your inventory or someone else's")
    async def inventory(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        data = load_data()
        user = get_user(data, member.id)
        save_data(data)
        if not user["inventory"]:
            await interaction.response.send_message(f"🎒 **{member.display_name}**'s inventory is empty.")
            return
        from collections import Counter
        counts = Counter(user["inventory"])
        embed = discord.Embed(title=f"🎒 {member.display_name}'s Inventory", color=discord.Color.blurple())
        for item_id, count in counts.items():
            item = SHOP_ITEMS.get(item_id, {"name": item_id, "desc": "Unknown item"})
            embed.add_field(name=f"{item['name']} x{count}", value=item["desc"], inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="deposit", description="Deposit coins into your bank (use 'all' for everything)")
    async def deposit(self, interaction: discord.Interaction, amount: str):
        data = load_data()
        user = get_user(data, interaction.user.id)
        amt = user["balance"] if amount.lower() == "all" else (int(amount) if amount.isdigit() else None)
        if amt is None or amt <= 0:
            await interaction.response.send_message("❌ Invalid amount.", ephemeral=True)
            return
        if user["balance"] < amt:
            await interaction.response.send_message(f"❌ You only have **{user['balance']:,} coins** in cash.", ephemeral=True)
            return
        user["balance"] -= amt
        user["bank"] += amt
        save_data(data)
        embed = discord.Embed(title="🏦 Deposit", description=f"Deposited **{amt:,} coins**!\nBank: **{user['bank']:,}** | Cash: **{user['balance']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="withdraw", description="Withdraw coins from your bank (use 'all' for everything)")
    async def withdraw(self, interaction: discord.Interaction, amount: str):
        data = load_data()
        user = get_user(data, interaction.user.id)
        amt = user["bank"] if amount.lower() == "all" else (int(amount) if amount.isdigit() else None)
        if amt is None or amt <= 0:
            await interaction.response.send_message("❌ Invalid amount.", ephemeral=True)
            return
        if user["bank"] < amt:
            await interaction.response.send_message(f"❌ You only have **{user['bank']:,} coins** in the bank.", ephemeral=True)
            return
        user["bank"] -= amt
        user["balance"] += amt
        save_data(data)
        embed = discord.Embed(title="🏦 Withdraw", description=f"Withdrew **{amt:,} coins**!\nCash: **{user['balance']:,}** | Bank: **{user['bank']:,}**", color=discord.Color.green())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="scratch", description="Buy a scratch card for 50 coins")
    async def scratch(self, interaction: discord.Interaction):
        cost = 50
        data = load_data()
        user = get_user(data, interaction.user.id)
        if user["balance"] < cost:
            await interaction.response.send_message("❌ Scratch cards cost **50 coins** — you're broke!", ephemeral=True)
            return
        user["balance"] -= cost
        symbols = ["🍒", "🍋", "⭐", "💎", "🎰", "🤑"]
        grid = [random.choice(symbols) for _ in range(9)]
        from collections import Counter
        counts = Counter(grid)
        most_common, freq = counts.most_common(1)[0]
        if freq >= 3:
            prizes = {"🤑": 500, "💎": 300, "🎰": 200, "⭐": 100, "🍒": 75, "🍋": 60}
            prize = prizes.get(most_common, 50) * (freq - 2)
            user["balance"] += prize
            result = f"🎉 **{freq}x {most_common}** — You won **{prize:,} coins**!"
            color = discord.Color.green()
        else:
            result = "😔 No match — better luck next time!"
            color = discord.Color.red()
        save_data(data)
        display = f"{grid[0]} {grid[1]} {grid[2]}\n{grid[3]} {grid[4]} {grid[5]}\n{grid[6]} {grid[7]} {grid[8]}"
        embed = discord.Embed(title="🎟️ Scratch Card", description=f"{display}\n\n{result}\nBalance: **{user['balance']:,}**", color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="beg", description="Beg for a few coins")
    async def beg(self, interaction: discord.Interaction):
        fails = ["Everyone ignored you. 😔", "Someone told you to get a job. 💼", "A pigeon stole your sign. 🐦", "Too shy to beg this time. 😶"]
        if random.random() < 0.3:
            await interaction.response.send_message(f"🙏 {random.choice(fails)}")
            return
        messages = ["A kind stranger gave you **{} coins**. 🫶", "You found **{} coins** on the ground! 🪙", "A billionaire tossed you **{} coins**. 🤑", "Street magic earned you **{} coins**! 🎩"]
        amount = random.randint(5, 75)
        data = load_data()
        user = get_user(data, interaction.user.id)
        user["balance"] += amount
        save_data(data)
        await interaction.response.send_message(f"🙏 {random.choice(messages).format(amount)} Balance: **{user['balance']:,}**")

    @app_commands.command(name="income", description="See all the ways to earn coins")
    async def income(self, interaction: discord.Interaction):
        embed = discord.Embed(title="💡 Ways to Earn Coins", color=discord.Color.gold())
        embed.add_field(name="🗓️ Free", value="`/daily` — 200 coins (24h)\n`/weekly` — 1,500 coins (7d)\n`/beg` — 5–75 coins", inline=False)
        embed.add_field(name="💼 Work", value="`/work` — 40–200 coins (1h)\n`/crime` — 100–500 coins, risky (45m)", inline=False)
        embed.add_field(name="🎰 Gambling", value="`/coinflip` `/slots` `/dice` `/blackjack` `/roulette` `/highlow` `/wheel` `/war` `/crash` `/horserace` `/mines`", inline=False)
        embed.add_field(name="🦹 PvP", value="`/rob @user` — steal coins\n`/duel @user` — fight for coins", inline=False)
        await interaction.response.send_message(embed=embed)


    @app_commands.command(name="profile", description="View a full stats profile for yourself or another member")
    async def profile(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        data = load_data()
        user = get_user(data, member.id)
        save_data(data)
        now = datetime.utcnow()

        # ── Wealth ──────────────────────────────────────────
        cash = user["balance"]
        bank = user["bank"]
        total = cash + bank
        wealth_bar_len = 16
        max_wealth = max(
            max((u.get("balance", 0) + u.get("bank", 0)) for u in data.values()),
            1,
        )
        filled = max(1, int((total / max_wealth) * wealth_bar_len))
        wealth_bar = "█" * filled + "░" * (wealth_bar_len - filled)

        # ── Cooldowns ────────────────────────────────────────
        def cooldown_str(last_iso, delta):
            if not last_iso:
                return "✅ Ready"
            diff = now - datetime.fromisoformat(last_iso)
            if diff >= delta:
                return "✅ Ready"
            remaining = delta - diff
            h, rem = divmod(int(remaining.total_seconds()), 3600)
            m = rem // 60
            return f"⏰ {h}h {m}m"

        daily_status = cooldown_str(user.get("daily_last"), timedelta(hours=24))
        weekly_status = cooldown_str(user.get("weekly_last"), timedelta(days=7))
        work_status = cooldown_str(user.get("work_last"), timedelta(hours=1))
        crime_status = cooldown_str(user.get("crime_last"), timedelta(minutes=45))

        # ── Marriage ──────────────────────────────────────────
        marriage_str = "💔 Single"
        if user.get("marriage"):
            spouse = interaction.guild.get_member(int(user["marriage"]))
            spouse_name = spouse.display_name if spouse else f"User {user['marriage']}"
            marriage_str = f"💍 Married to **{spouse_name}**"

        # ── Inventory ─────────────────────────────────────────
        from collections import Counter
        inv = user.get("inventory", [])
        if inv:
            counts = Counter(inv)
            inv_str = " · ".join(
                f"{SHOP_ITEMS.get(k, {'name': k})['name']} x{v}" for k, v in counts.items()
            )
        else:
            inv_str = "Empty"

        # ── Work boost ────────────────────────────────────────
        boost_str = "None"
        if user.get("work_boost_until"):
            boost_end = datetime.fromisoformat(user["work_boost_until"])
            if now < boost_end:
                diff = boost_end - now
                h, rem = divmod(int(diff.total_seconds()), 3600)
                m = rem // 60
                boost_str = f"⚡ Active — {h}h {m}m left"

        # ── Rank on server ────────────────────────────────────
        sorted_all = sorted(data.items(), key=lambda x: x[1].get("balance", 0) + x[1].get("bank", 0), reverse=True)
        rank = next((i + 1 for i, (uid, _) in enumerate(sorted_all) if uid == str(member.id)), "?")

        embed = discord.Embed(
            title=f"  {member.display_name}'s Profile",
            color=member.color if member.color.value else discord.Color.blurple(),
        )
        embed.set_thumbnail(url=member.display_avatar.url)

        embed.add_field(
            name="💰 Wallet",
            value=(
                f"Cash: **{cash:,}** coins\n"
                f"Bank: **{bank:,}** coins\n"
                f"Total: **{total:,}** coins\n"
                f"`{wealth_bar}` (Rank **#{rank}**)"
            ),
            inline=False,
        )
        embed.add_field(
            name="⏱️ Cooldowns",
            value=(
                f"Daily: {daily_status}\n"
                f"Weekly: {weekly_status}\n"
                f"Work: {work_status}\n"
                f"Crime: {crime_status}"
            ),
            inline=True,
        )
        embed.add_field(
            name="❤️ Personal",
            value=(
                f"{marriage_str}\n"
                f"Shield: {'🛡️ Active' if user.get('shield_active') else '❌ None'}\n"
                f"Work Boost: {boost_str}"
            ),
            inline=True,
        )
        embed.add_field(name="🎒 Inventory", value=inv_str, inline=False)
        embed.set_footer(
            text=f"Requested by {interaction.user.display_name}",
            icon_url=interaction.user.display_avatar.url,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Economy(bot))
