import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import random
import asyncio
from cogs.utils import load_data, save_data, get_user


def build_deck():
    suits = ["♠️", "♥️", "♦️", "♣️"]
    ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
    deck = [(r, s) for s in suits for r in ranks]
    random.shuffle(deck)
    return deck


def hand_value(hand):
    value, aces = 0, 0
    for rank, _ in hand:
        if rank in ["J", "Q", "K"]:
            value += 10
        elif rank == "A":
            aces += 1
            value += 11
        else:
            value += int(rank)
    while value > 21 and aces:
        value -= 10
        aces -= 1
    return value


def hand_str(hand, hide_first=False):
    if hide_first:
        return f"🂠 {hand[1][0]}{hand[1][1]}"
    return " ".join(f"{r}{s}" for r, s in hand)


class BlackjackView(discord.ui.View):
    def __init__(self, player, dealer, deck, bet, user_id):
        super().__init__(timeout=60)
        self.player = player
        self.dealer = dealer
        self.deck = deck
        self.bet = bet
        self.user_id = user_id

    def make_embed(self, title="🃏 Blackjack", color=discord.Color.blurple(), reveal=False):
        embed = discord.Embed(title=title, color=color)
        embed.add_field(name="Your Hand", value=f"{hand_str(self.player)} = **{hand_value(self.player)}**", inline=False)
        d_str = hand_str(self.dealer) if reveal else hand_str(self.dealer, hide_first=True)
        d_val = f" = **{hand_value(self.dealer)}**" if reveal else ""
        embed.add_field(name="Dealer's Hand", value=f"{d_str}{d_val}", inline=False)
        embed.set_footer(text=f"Bet: {self.bet:,} coins")
        return embed

    async def finish(self, interaction: discord.Interaction):
        while hand_value(self.dealer) < 17:
            self.dealer.append(self.deck.pop())
        pv, dv = hand_value(self.player), hand_value(self.dealer)
        data = load_data()
        user = get_user(data, self.user_id)
        if pv > 21:
            delta, result, color = -self.bet, "💀 Bust! You lose.", discord.Color.red()
        elif dv > 21 or pv > dv:
            delta, result, color = self.bet, "🎉 You win!", discord.Color.green()
        elif pv == dv:
            delta, result, color = 0, "🤝 Push — tie!", discord.Color.greyple()
        else:
            delta, result, color = -self.bet, "😔 Dealer wins.", discord.Color.red()
        user["balance"] += delta
        save_data(data)
        embed = self.make_embed(title=f"🃏 {result}", color=color, reveal=True)
        embed.add_field(name="Result", value=f"{'+'if delta>=0 else ''}{delta:,} coins → Balance: **{user['balance']:,}**", inline=False)
        await interaction.response.edit_message(embed=embed, view=None)
        self.stop()

    @discord.ui.button(label="Hit", style=discord.ButtonStyle.green, emoji="👆")
    async def hit(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Not your game!", ephemeral=True)
            return
        self.player.append(self.deck.pop())
        if hand_value(self.player) > 21:
            await self.finish(interaction)
        else:
            await interaction.response.edit_message(embed=self.make_embed())

    @discord.ui.button(label="Stand", style=discord.ButtonStyle.red, emoji="✋")
    async def stand(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Not your game!", ephemeral=True)
            return
        await self.finish(interaction)


class HighLowView(discord.ui.View):
    def __init__(self, card, bet, user_id):
        super().__init__(timeout=30)
        self.card = card
        self.bet = bet
        self.user_id = user_id
        self.names = {1: "Ace", 11: "Jack", 12: "Queen", 13: "King"}

    @discord.ui.button(label="Higher ⬆️", style=discord.ButtonStyle.green)
    async def higher(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.resolve(interaction, "higher")

    @discord.ui.button(label="Lower ⬇️", style=discord.ButtonStyle.red)
    async def lower(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.resolve(interaction, "lower")

    async def resolve(self, interaction: discord.Interaction, guess: str):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Not your game!", ephemeral=True)
            return
        next_card = random.randint(1, 13)
        c1 = self.names.get(self.card, str(self.card))
        c2 = self.names.get(next_card, str(next_card))
        if (guess == "higher" and next_card > self.card) or (guess == "lower" and next_card < self.card):
            delta, result, color = self.bet, f"✅ Correct! +**{self.bet:,} coins**", discord.Color.green()
        elif next_card == self.card:
            delta, result, color = 0, "🤝 Same card! Push.", discord.Color.greyple()
        else:
            delta, result, color = -self.bet, f"❌ Wrong! -**{self.bet:,} coins**", discord.Color.red()
        data = load_data()
        user = get_user(data, self.user_id)
        user["balance"] += delta
        save_data(data)
        embed = discord.Embed(title="🃏 High or Low — Result", description=f"First: **{c1}** | Next: **{c2}**\n{result}\nBalance: **{user['balance']:,}**", color=color)
        await interaction.response.edit_message(embed=embed, view=None)
        self.stop()


class CrashView(discord.ui.View):
    def __init__(self, bet, user_id, crash_point):
        super().__init__(timeout=60)
        self.bet = bet
        self.user_id = user_id
        self.crash_point = crash_point
        self.cashed_out = False
        self.cashout_mult = None

    @discord.ui.button(label="💰 Cash Out", style=discord.ButtonStyle.green)
    async def cashout(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Not your game!", ephemeral=True)
            return
        if self.cashed_out:
            return
        self.cashed_out = True
        button.disabled = True
        self.stop()
        await interaction.response.defer()


class MinesView(discord.ui.View):
    def __init__(self, mines_pos, bet, user_id):
        super().__init__(timeout=60)
        self.mines = mines_pos
        self.bet = bet
        self.user_id = user_id
        self.safe_picks = 0
        self.active = True
        self.multipliers = [1.5, 2.0, 3.5, 6.0, 12.0]
        for i in range(6):
            btn = discord.ui.Button(label=f"Tile {i+1}", style=discord.ButtonStyle.grey, custom_id=str(i), row=i // 3)
            btn.callback = self.make_callback(i)
            self.add_item(btn)
        cashout_btn = discord.ui.Button(label="Cash Out 💰", style=discord.ButtonStyle.blurple, row=2)
        cashout_btn.callback = self.cashout_cb
        self.add_item(cashout_btn)

    def make_callback(self, tile_index):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("Not your game!", ephemeral=True)
                return
            if not self.active:
                return
            for item in self.children:
                if hasattr(item, "custom_id") and item.custom_id == str(tile_index):
                    if tile_index in self.mines:
                        item.style = discord.ButtonStyle.red
                        item.label = "💣"
                        item.disabled = True
                        self.active = False
                        for child in self.children:
                            child.disabled = True
                        data = load_data()
                        user = get_user(data, self.user_id)
                        user["balance"] -= self.bet
                        save_data(data)
                        embed = discord.Embed(title="💣 BOOM! Hit a mine!", description=f"-**{self.bet:,} coins** → Balance: **{user['balance']:,}**", color=discord.Color.red())
                        await interaction.response.edit_message(embed=embed, view=self)
                    else:
                        item.style = discord.ButtonStyle.green
                        item.label = "✅"
                        item.disabled = True
                        self.safe_picks += 1
                        mult = self.multipliers[min(self.safe_picks - 1, len(self.multipliers) - 1)]
                        embed = discord.Embed(title="💎 Mines", description=f"Safe! **{self.safe_picks}** pick(s) — **{mult}x** multiplier\nCash out or keep going!", color=discord.Color.green())
                        embed.set_footer(text=f"Bet: {self.bet:,} | Win: {int(self.bet * mult):,} coins")
                        await interaction.response.edit_message(embed=embed, view=self)
                    return
        return callback

    async def cashout_cb(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("Not your game!", ephemeral=True)
            return
        if self.safe_picks == 0:
            await interaction.response.send_message("Pick at least one tile first!", ephemeral=True)
            return
        self.active = False
        for child in self.children:
            child.disabled = True
        mult = self.multipliers[min(self.safe_picks - 1, len(self.multipliers) - 1)]
        winnings = int(self.bet * mult)
        data = load_data()
        user = get_user(data, self.user_id)
        user["balance"] += winnings
        save_data(data)
        embed = discord.Embed(title="💰 Cashed Out!", description=f"**{mult}x** → +**{winnings:,} coins**!\nBalance: **{user['balance']:,}**", color=discord.Color.gold())
        await interaction.response.edit_message(embed=embed, view=self)
        self.stop()


class Gambling(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def check_bet(self, user, bet):
        if bet <= 0:
            return "❌ Bet must be greater than 0."
        if user["balance"] < bet:
            return f"❌ You only have **{user['balance']:,} coins**."
        return None

    @app_commands.command(name="coinflip", description="Flip a coin — bet on heads or tails")
    @app_commands.describe(bet="Amount to bet", choice="heads or tails")
    @app_commands.choices(choice=[app_commands.Choice(name="Heads", value="heads"), app_commands.Choice(name="Tails", value="tails")])
    async def coinflip(self, interaction: discord.Interaction, bet: int, choice: str):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        result = random.choice(["heads", "tails"])
        won = choice == result
        delta = bet if won else -bet
        user["balance"] += delta
        save_data(data)
        embed = discord.Embed(
            title=f"🪙 Coin Flip — {'You Won!' if won else 'You Lost!'}",
            description=f"Landed on **{result}**!\n{'+'if delta>=0 else ''}{delta:,} coins → Balance: **{user['balance']:,}**",
            color=discord.Color.green() if won else discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="slots", description="Spin the slot machine")
    async def slots(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        symbols = ["🍒", "🍋", "🍊", "🍇", "⭐", "💎"]
        weights = [30, 25, 20, 15, 7, 3]
        reels = random.choices(symbols, weights=weights, k=3)
        slot_display = f"| {reels[0]} | {reels[1]} | {reels[2]} |"
        if reels[0] == reels[1] == reels[2]:
            mult = {"💎": 10, "⭐": 5}.get(reels[0], 3)
            user["balance"] += bet * mult
            result_text = f"🎰 JACKPOT **{mult}x**! +**{bet*mult:,} coins**"
            color = discord.Color.gold()
        elif len(set(reels)) == 2:
            user["balance"] += bet
            result_text = f"Two of a kind! +**{bet:,} coins**"
            color = discord.Color.green()
        else:
            user["balance"] -= bet
            result_text = f"No match. -**{bet:,} coins**"
            color = discord.Color.red()
        save_data(data)
        embed = discord.Embed(title="🎰 Slot Machine", description=f"{slot_display}\n\n{result_text}\nBalance: **{user['balance']:,}**", color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="dice", description="Roll a die against the bot — higher roll wins")
    async def dice(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        pr, br = random.randint(1, 6), random.randint(1, 6)
        faces = ["", "1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]
        if pr > br:
            delta, result, color = bet, f"✅ Win! +**{bet:,}**", discord.Color.green()
        elif pr < br:
            delta, result, color = -bet, f"❌ Lose! -**{bet:,}**", discord.Color.red()
        else:
            delta, result, color = 0, "🤝 Tie! Bet returned.", discord.Color.greyple()
        user["balance"] += delta
        save_data(data)
        embed = discord.Embed(title="🎲 Dice Roll", color=color)
        embed.add_field(name="Your Roll", value=faces[pr], inline=True)
        embed.add_field(name="Bot's Roll", value=faces[br], inline=True)
        embed.add_field(name="Result", value=f"{result}\nBalance: **{user['balance']:,}**", inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="rob", description="Try to steal coins from another player (risky!)")
    async def rob(self, interaction: discord.Interaction, target: discord.Member):
        if target == interaction.user or target.bot:
            await interaction.response.send_message("❌ Invalid target.", ephemeral=True)
            return
        data = load_data()
        robber = get_user(data, interaction.user.id)
        victim = get_user(data, target.id)
        if victim.get("shield_active"):
            victim["shield_active"] = False
            if "shield" in victim["inventory"]:
                victim["inventory"].remove("shield")
            save_data(data)
            await interaction.response.send_message(f"🛡️ **{target.display_name}** blocked your rob with a Shield!")
            return
        if victim["balance"] < 50:
            await interaction.response.send_message(f"❌ **{target.display_name}** is too broke to rob.", ephemeral=True)
            return
        has_kit = "thief_kit" in robber.get("inventory", [])
        if random.random() < (0.55 if has_kit else 0.40):
            stolen = random.randint(50, min(300, victim["balance"]))
            robber["balance"] += stolen
            victim["balance"] -= stolen
            save_data(data)
            embed = discord.Embed(title="🦹 Rob Successful!", description=f"Stole **{stolen:,} coins** from {target.display_name}!\nYour balance: **{robber['balance']:,}**", color=discord.Color.green())
        else:
            fine = min(random.randint(50, 150), robber["balance"])
            robber["balance"] -= fine
            save_data(data)
            embed = discord.Embed(title="🚔 Caught!", description=f"Caught robbing {target.display_name} — **{fine:,} coin** fine!\nBalance: **{robber['balance']:,}**", color=discord.Color.red())
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="blackjack", description="Play a hand of blackjack against the dealer")
    async def blackjack(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        deck = build_deck()
        player = [deck.pop(), deck.pop()]
        dealer = [deck.pop(), deck.pop()]
        view = BlackjackView(player, dealer, deck, bet, interaction.user.id)
        await interaction.response.send_message(embed=view.make_embed(), view=view)

    @app_commands.command(name="roulette", description="Bet on red/black/green, even/odd, or a specific number")
    @app_commands.describe(bet="Amount to bet", choice="red, black, green, even, odd, or a number 0-36")
    async def roulette(self, interaction: discord.Interaction, bet: int, choice: str):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        choice = choice.lower()
        spin = random.randint(0, 36)
        reds = {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}
        color_str = "🟥 Red" if spin in reds else ("⬛ Black" if spin != 0 else "🟩 Green")
        won, mult = False, 1
        if choice in ["red", "r"] and spin in reds: won, mult = True, 2
        elif choice in ["black", "b"] and spin not in reds and spin != 0: won, mult = True, 2
        elif choice in ["green", "g"] and spin == 0: won, mult = True, 14
        elif choice.isdigit() and int(choice) == spin: won, mult = True, 35
        elif choice in ["even", "e"] and spin != 0 and spin % 2 == 0: won, mult = True, 2
        elif choice in ["odd", "o"] and spin % 2 == 1: won, mult = True, 2
        if won:
            user["balance"] += bet * mult - bet
            result = f"✅ Win! +**{bet*mult-bet:,} coins** ({mult}x)"
            embed_color = discord.Color.green()
        else:
            user["balance"] -= bet
            result = f"❌ Lose! -**{bet:,} coins**"
            embed_color = discord.Color.red()
        save_data(data)
        embed = discord.Embed(title="🎡 Roulette", color=embed_color)
        embed.add_field(name="Ball Landed", value=f"**{spin}** — {color_str}", inline=True)
        embed.add_field(name="Your Bet", value=choice.capitalize(), inline=True)
        embed.add_field(name="Result", value=f"{result}\nBalance: **{user['balance']:,}**", inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="highlow", description="Guess if the next card is higher or lower")
    async def highlow(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        card = random.randint(1, 13)
        names = {1: "Ace", 11: "Jack", 12: "Queen", 13: "King"}
        display = names.get(card, str(card))
        view = HighLowView(card, bet, interaction.user.id)
        embed = discord.Embed(title="🃏 High or Low?", description=f"Card: **{display}**\nWill the next card be higher or lower?", color=discord.Color.blurple())
        embed.set_footer(text=f"Bet: {bet:,} coins")
        await interaction.response.send_message(embed=embed, view=view)

    @app_commands.command(name="wheel", description="Spin the fortune wheel — big wins and big losses possible")
    async def wheel(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        segments = [("💀 Bankrupt", -1.0), ("❌ Lose", -0.5), ("❌ Lose", -0.5), ("🤝 Break Even", 0), ("✅ 1.5x", 0.5), ("✅ 2x", 1.0), ("✅ 2x", 1.0), ("⭐ 3x", 2.0), ("⭐ 5x", 4.0), ("💎 10x", 9.0)]
        weights = [3, 8, 8, 5, 15, 15, 15, 12, 10, 2]
        label, mult = random.choices(segments, weights=weights, k=1)[0]
        delta = int(bet * mult)
        user["balance"] += delta
        save_data(data)
        color = discord.Color.green() if delta > 0 else discord.Color.red() if delta < 0 else discord.Color.greyple()
        embed = discord.Embed(title="🎡 Wheel Spin", description=f"**{label}**\n{'+'if delta>=0 else ''}{delta:,} coins → Balance: **{user['balance']:,}**", color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="war", description="Draw a card against the bot — highest card wins")
    async def war(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        ranks = ["2","3","4","5","6","7","8","9","10","J","Q","K","A"]
        p, b = random.choice(ranks), random.choice(ranks)
        pi, bi = ranks.index(p), ranks.index(b)
        if pi > bi:
            user["balance"] += bet
            result, color = f"✅ You win with **{p}** vs **{b}**! +**{bet:,}**", discord.Color.green()
        elif pi < bi:
            user["balance"] -= bet
            result, color = f"❌ Bot wins with **{b}** vs **{p}**! -**{bet:,}**", discord.Color.red()
        else:
            result, color = f"🤝 Tie — both drew **{p}**!", discord.Color.greyple()
        save_data(data)
        embed = discord.Embed(title="⚔️ Card War", description=f"{result}\nBalance: **{user['balance']:,}**", color=color)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="crash", description="Watch the multiplier grow and cash out before it crashes!")
    async def crash(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        crash_point = round(random.uniform(1.1, 15.0), 2)
        view = CrashView(bet, interaction.user.id, crash_point)
        embed = discord.Embed(title="📈 Crash — 1.00x", description="`░░░░░░░░░░░░░░░░░░░░`\n⚡ Multiplier growing... cash out before it crashes!", color=discord.Color.green())
        embed.set_footer(text=f"Bet: {bet:,} coins")
        await interaction.response.send_message(embed=embed, view=view)
        mult = 1.0
        while not view.cashed_out and not view.is_finished():
            await asyncio.sleep(0.9)
            mult = round(mult * random.uniform(1.05, 1.3), 2)
            if mult >= crash_point:
                break
            prog = min(int((mult - 1) / max(crash_point - 1, 0.1) * 20), 20)
            bar = "🟩" * prog + "⬛" * (20 - prog)
            embed.title = f"📈 Crash — {mult:.2f}x"
            embed.description = f"`{bar}`\n⚡ Multiplier growing... cash out before it crashes!"
            try:
                await interaction.edit_original_response(embed=embed, view=view)
            except Exception:
                break
        data = load_data()
        user = get_user(data, interaction.user.id)
        for child in view.children:
            child.disabled = True
        if view.cashed_out:
            winnings = int(bet * mult) - bet
            user["balance"] += winnings
            save_data(data)
            embed = discord.Embed(title=f"💰 Cashed Out at {mult:.2f}x!", description=f"Crashed at **{crash_point:.2f}x** — you escaped!\n+**{winnings:,} coins** → Balance: **{user['balance']:,}**", color=discord.Color.green())
        else:
            user["balance"] -= bet
            save_data(data)
            embed = discord.Embed(title=f"💥 Crashed at {crash_point:.2f}x!", description=f"You didn't cash out in time!\n-**{bet:,} coins** → Balance: **{user['balance']:,}**", color=discord.Color.red())
        try:
            await interaction.edit_original_response(embed=embed, view=view)
        except Exception:
            pass

    @app_commands.command(name="horserace", description="Bet on a horse and watch the race!")
    @app_commands.describe(horse="Pick a horse: 1, 2, 3, or 4")
    async def horserace(self, interaction: discord.Interaction, bet: int, horse: int):
        if horse not in [1, 2, 3, 4]:
            await interaction.response.send_message("❌ Choose horse **1, 2, 3, or 4**.", ephemeral=True)
            return
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        names = ["⚡ Thunder", "🌪️ Storm", "🔥 Blaze", "🌊 Wave"]
        odds = [2, 3, 4, 5]
        positions = [0, 0, 0, 0]
        track_len = 10
        winner = None

        def render():
            lines = []
            for i, (name, pos) in enumerate(zip(names, positions)):
                bar = "▓" * min(pos, track_len) + "░" * (track_len - min(pos, track_len))
                lines.append(f"`{bar}` {name} (Horse {i+1})")
            return "\n".join(lines)

        embed = discord.Embed(title="🏇 Race Starting!", description=render(), color=discord.Color.blurple())
        await interaction.response.send_message(embed=embed)
        for _ in range(20):
            for i in range(4):
                if positions[i] < track_len:
                    positions[i] += random.randint(0, 2)
                    if positions[i] >= track_len and winner is None:
                        winner = i
            embed.description = render()
            try:
                await interaction.edit_original_response(embed=embed)
            except Exception:
                pass
            await asyncio.sleep(0.7)
            if winner is not None:
                break
        winning_horse = winner + 1
        mult = odds[winner]
        if horse == winning_horse:
            user["balance"] += bet * mult
            save_data(data)
            embed = discord.Embed(title=f"🏆 {names[winner]} wins!", description=f"Your horse won at **{mult}x**! +**{bet*mult:,} coins**\nBalance: **{user['balance']:,}**", color=discord.Color.gold())
        else:
            user["balance"] -= bet
            save_data(data)
            embed = discord.Embed(title=f"🏆 {names[winner]} wins!", description=f"Your horse (#{horse}) lost!\n-**{bet:,} coins** → Balance: **{user['balance']:,}**", color=discord.Color.red())
        await interaction.edit_original_response(embed=embed)

    @app_commands.command(name="mines", description="Pick safe tiles to multiply your bet — avoid the bombs!")
    async def mines(self, interaction: discord.Interaction, bet: int):
        data = load_data()
        user = get_user(data, interaction.user.id)
        err = self.check_bet(user, bet)
        if err:
            await interaction.response.send_message(err, ephemeral=True)
            return
        mine_positions = random.sample(range(6), 2)
        view = MinesView(mine_positions, bet, interaction.user.id)
        embed = discord.Embed(title="💎 Mines", description="Pick tiles — avoid the bombs! Cash out anytime.\nMultipliers: 1.5x → 2x → 3.5x → 6x → 12x", color=discord.Color.blurple())
        embed.set_footer(text=f"Bet: {bet:,} coins | 2 mines hidden in 6 tiles")
        await interaction.response.send_message(embed=embed, view=view)

    @app_commands.command(name="ghelp", description="Show all gambling commands")
    async def ghelp(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🎰 Gambling Commands", color=discord.Color.blurple())
        embed.add_field(name="Games", value=(
            "`/coinflip` — Coin flip\n`/slots` — Slot machine\n`/dice` — Dice roll\n"
            "`/blackjack` — Blackjack\n`/roulette` — Roulette\n`/highlow` — High or low\n"
            "`/wheel` — Fortune wheel\n`/war` — Card war\n`/crash` — Live crash game\n"
            "`/horserace` — Horse racing\n`/mines` — Minesweeper\n`/rob` — Rob someone"
        ), inline=False)
        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Gambling(bot))
