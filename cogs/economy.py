import asyncio
import math
import random
import time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import discord
from discord.ext import commands

from utils.database import add_coins, load_cooldowns, load_economy, save_cooldowns, save_economy


# Defines available cooking rewards and cooldowns
PRODUCTS_TO_COOK = {
    "Hamburger": {"reward": 35, "cooldown": 35},
    "Pizza": {"reward": 50, "cooldown": 45},
    "Steak": {"reward": 75, "cooldown": 60},
    "Sandwich": {"reward": 20, "cooldown": 30},
    "Cake": {"reward": 60, "cooldown": 50}
}


# Groups the server economy commands
class Economy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Cooks a random item and awards its coin reward
    @commands.hybrid_command(name="cook", description="Allows you to cook food and earn money")
    @commands.guild_only()
    async def cook(self, ctx):
        cooldowns = load_cooldowns()
        user_id = str(ctx.author.id)
        guild_id = str(ctx.guild.id)
        current_time = time.time()

        if guild_id not in cooldowns:
            cooldowns[guild_id] = {}
            
        if user_id not in cooldowns[guild_id]:
            cooldowns[guild_id][user_id] = {}   

        if "cook" in cooldowns[guild_id][user_id]:
            saved_cooldown_end = cooldowns[guild_id][user_id]["cook"]

            if current_time < saved_cooldown_end:
                
                embed = discord.Embed(
                    title="Cooking Cooldown",
                    description=f"You can cook again <t:{int(saved_cooldown_end)}:R>.",
                    color=discord.Color(0x5A5A5A)
                )
                embed.set_footer(text="Marshal • Economy")
                    
                
                await ctx.send(embed=embed)
                return

        product = random.choice(list(PRODUCTS_TO_COOK.keys()))
        reward = PRODUCTS_TO_COOK[product]["reward"]
        cooldown = PRODUCTS_TO_COOK[product]["cooldown"]

        cooldown_seconds = cooldown * 60
        cooldown_end = current_time + cooldown_seconds

        cooldowns[guild_id][user_id]["cook"] = cooldown_end
        save_cooldowns(cooldowns)

        embed = discord.Embed(
            title="Cooking...",
            description=f"You are preparing a **{product}**.",
            color=discord.Color(0x5A5A5A)
        )

        embed.set_footer(text="Marshal • Economy")

        message = await ctx.send(embed=embed)

        await asyncio.sleep(3)

        add_coins(guild_id, ctx.author.id, reward)

        embed = discord.Embed(
            title="Cooking completed!",
            description=f"You successfully prepared a **{product}**.",
            color=discord.Color(0x5A5A5A)
        )

        embed.add_field(
            name="Reward",
            value=f"**+{reward} coins**",
            inline=True
        )

        embed.add_field(
            name="Cooldown",
            value=f"{cooldown} minutes",
            inline=True
        )

        embed.set_footer(text="Marshal • Economy")

        await message.edit(embed=embed)

    # Transfers coins to another server member
    @commands.hybrid_command(name="donate", description="Donate coins to another user")
    @commands.guild_only()
    async def donate(self, ctx, member: discord.Member, amount: int):

        economy = load_economy()
        sender_id = str(ctx.author.id)
        receiver_id = str(member.id)
        guild_id = str(ctx.guild.id)

        if amount <= 0:
            await ctx.send("Amount must be higher than 0!")
            return

        if sender_id == receiver_id:
            await ctx.send("You cannot donate coins to yourself!")
            return

        if guild_id not in economy or sender_id not in economy[guild_id]:
            await ctx.send("You don't have any coins!")
            return

        if economy[guild_id][sender_id] < amount:
            await ctx.send("You don't have enough coins!")
            return

        if receiver_id not in economy[guild_id]:
            economy[guild_id][receiver_id] = 0

        economy[guild_id][sender_id] -= amount
        economy[guild_id][receiver_id] += amount
        save_economy(economy)

        embed = discord.Embed(
            title="Transfer Completed!",
            description="The coins have been successfully transferred.",
            color=discord.Color(0x5A5A5A)
        )
        embed.add_field(
            name="Sender",
            value=ctx.author.mention,
            inline=True
        )
        
        embed.add_field(
            name="Receiver",
            value=member.mention,
            inline=True
        )
        coin_text = "coin" if amount == 1 else "coins"
        
        embed.add_field(
            name="Amount",
            value=f"**{amount:,} {coin_text}**",
            inline=False
        )
        embed.set_footer(text="Marshal • Economy")
        await ctx.send(embed=embed)


    # Displays member balances with interactive pages
    @commands.hybrid_command(name="leaderboard", description="Shows the server economy leaderboard")
    @commands.guild_only()
    async def leaderboard(self, ctx):
        economy = load_economy()
        guild_id = str(ctx.guild.id)

        if not economy.get(guild_id):
            await ctx.send("There is no one with coins on this server!")
            return

        server_economy = economy[guild_id]

        ranking = sorted(
            server_economy.items(),
            key=lambda x: x[1],
            reverse=True
        )

        page = 1
        per_page = 10
        total_pages = math.ceil(len(ranking) / per_page)

        def create_embed(page):
            description = ""

            start = (page - 1) * per_page
            end = start + per_page
            page_ranking = ranking[start:end]

            for position, (user_id, coins) in enumerate(page_ranking, start + 1):
                coin_text = "coin" if coins == 1 else "coins"
                description += f"**{position}.** <@{user_id}> ({coins:,} {coin_text})\n"

            embed = discord.Embed(
                description=description,
                color=discord.Color(0x5A5A5A)
            )

            embed.set_author(
                name=f"Economy Leaderboard for {ctx.guild.name}",
                icon_url=ctx.guild.icon.url if ctx.guild.icon else None
            )

            embed.set_footer(
                text=f"Page {page} of {total_pages}"
            )

            return embed

        embed = create_embed(page)

        view = discord.ui.View(timeout=120)

        previous_button = discord.ui.Button(
            label="« Previous",
            style=discord.ButtonStyle.secondary,
            disabled=page <= 1
        )
        view.add_item(previous_button)

        next_button = discord.ui.Button(
            label="Next »",
            style=discord.ButtonStyle.success,
            disabled=page >= total_pages
        )
        view.add_item(next_button)

        # Moves the leaderboard to its next page
        async def next_callback(interaction: discord.Interaction):
            nonlocal page

            if interaction.user.id != ctx.author.id:
                await interaction.response.send_message(
                    "Only the user who opened this leaderboard can use these buttons!",
                    ephemeral=True
                )
                return

            if page >= total_pages:
                await interaction.response.send_message(
                    "You can't go to the next page!",
                    ephemeral=True
                )
                return

            page += 1

            previous_button.disabled = page <= 1
            next_button.disabled = page >= total_pages

            await interaction.response.edit_message(
                embed=create_embed(page),
                view=view
            )

        next_button.callback = next_callback

        # Moves the leaderboard to its previous page
        async def previous_callback(interaction: discord.Interaction):
            nonlocal page

            if interaction.user.id != ctx.author.id:
                await interaction.response.send_message(
                    "Only the user who opened this leaderboard can use these buttons!",
                    ephemeral=True
                )
                return

            if page <= 1:
                await interaction.response.send_message(
                    "You can't go back!",
                    ephemeral=True
                )
                return

            page -= 1

            previous_button.disabled = page <= 1
            next_button.disabled = page >= total_pages

            await interaction.response.edit_message(
                embed=create_embed(page),
                view=view
            )

        previous_button.callback = previous_callback

        # Disables the page buttons after the view expires
        async def on_timeout():
            previous_button.disabled = True
            next_button.disabled = True
            await message.edit(view=view)

        view.on_timeout = on_timeout

        message = await ctx.send(embed=embed, view=view)
        
    @commands.hybrid_command(name="balance", description="Shows your or another user's balance.")
    @commands.guild_only()
    async def balance(self, ctx, member: discord.Member = None):
        

        if member is None:
            member = ctx.author
            
        economy = load_economy()
        guild_id = str(ctx.guild.id)
        user_id = str(member.id)

        server_economy = economy.get(guild_id, {})
        coins = server_economy.get(user_id, 0)
        
        
        embed = discord.Embed(
            title="Wallet",
            color=discord.Color(0x5A5A5A)
        )

        embed.add_field(
            name="Account",
            value=member.display_name,
            inline=False
        )

        embed.add_field(
            name="Balance",
            value=f"**{coins:,} coins**",
            inline=False
        )

        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_footer(text="Marshal • Server Economy")

        await ctx.send(embed=embed)

    @commands.hybrid_command(name="daily", description="Claims your daily coin reward.")
    @commands.guild_only()
    async def daily(self, ctx):

        
        REWARD = 100
        COOLDOWN = 86400 # 24 hours in seconds

        cooldowns = load_cooldowns()

        user_id = str(ctx.author.id)
        guild_id = str(ctx.guild.id)

        current_time = time.time()

        if guild_id not in cooldowns:
            cooldowns[guild_id] = {}
            
        if user_id not in cooldowns[guild_id]:
            cooldowns[guild_id][user_id] = {}

        if "daily" in cooldowns[guild_id][user_id]:
            cooldown_end = cooldowns[guild_id][user_id]["daily"]

            if current_time < cooldown_end:
                remaining_time = int(cooldown_end - current_time)

                hours = remaining_time // 3600
                minutes = (remaining_time % 3600) // 60
                seconds = remaining_time % 60

                await ctx.send(
                    f"You have already claimed your daily reward!\n"
                    f"Come back in **{hours}h {minutes}m {seconds}s**."
                )
                return

        # Add coins to the user's account
        add_coins(guild_id, ctx.author.id, REWARD)

        # Save the new cooldown
        cooldowns[guild_id][user_id]["daily"] = current_time + COOLDOWN
        save_cooldowns(cooldowns)

        # Create reward embed
        embed = discord.Embed(
            title="Daily Reward",
            description=(
                f"Congratulations {ctx.author.mention}!\n\n"
                f"You received **{REWARD} coins**!\n\n"
                f"Come back tomorrow for another reward!"
            ),
            color=discord.Color(0x5A5A5A)
        )

        embed.set_thumbnail(url=ctx.author.display_avatar.url)
        embed.set_footer(text="Marshal • Server Economy")

        await ctx.send(embed=embed)