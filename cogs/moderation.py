import datetime
import re

import discord
from discord.ext import commands

from utils.database import save_warnings, warnings


# Groups the member moderation commands
class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Applies a timeout to a member
    @commands.hybrid_command(name="mute", description="Mute members.")
    @commands.guild_only()
    async def mute(self, ctx: commands.Context, member: discord.Member, duration: str, reason: str = "No reason provided."):
        if not ctx.author.guild_permissions.moderate_members:
            embed = discord.Embed(
                title="🔴 Missing Permissions",
                description="You are not allowed to use this command.",
                color=discord.Color(0xDD2E44)
            )
            embed.set_footer(text="Marshal - Invalid Command", icon_url=self.bot.user.display_avatar.url)
            await ctx.send(embed=embed)
            return

        if member.top_role >= ctx.me.top_role:
            embed = discord.Embed(
                title="🔴 Punishment not applied",
                description=f"{self.bot.user.name} can't mute members with higher roles.",
                color=discord.Color(0xDD2E44)
            )
            await ctx.send(embed=embed)
            return

        match = re.fullmatch(r"(\d+)([smhd])", duration.casefold())
        if not match:
            return await ctx.send("Use 's' for seconds, 'm' for minutes, 'h' for hours, or 'd' for days!")

        amount = int(match.group(1))
        unit = match.group(2)
        scale = {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
        if amount <= 0 or amount * scale > 28 * 86400:
            return await ctx.send("Choose a duration between 1 second and 28 days.")
        mute_time = datetime.timedelta(seconds=amount * scale)

        await member.timeout(mute_time, reason=reason)

        muted_text = (
            f"Duration: {duration}\n"
            f"Reason: {reason}"
        )
        embed = discord.Embed(
        title=f"🟢`{member.name}` muted",
        description=muted_text,
        color=discord.Color(0x77B255)
    )
        embed.set_footer(text=f"Marshal - {member.name} muted", icon_url=self.bot.user.display_avatar.url)
        await ctx.send(embed=embed)



    # Removes a member's active timeout
    @commands.hybrid_command(name="unmute", description="Unmute members.")
    @commands.guild_only()
    async def unmute(self, ctx: commands.Context, member: discord.Member, reason: str = "No reason provided."):
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send("You don't have permission to use this command!")
        if not member.timed_out_until:
            # TU MA BYC POZNIEJ EMBED
            return await ctx.send(f"{member.mention} is not muted!")

        await member.timeout(None, reason=reason)
        await ctx.send(f"{member.mention} has been unmuted\n Reason: {reason}")

    # Records a warning for a member
    @commands.hybrid_command(name="warn", description="Warns chosen member.")
    @commands.guild_only()
    async def warn(self, ctx: commands.Context, member: discord.Member, reason: str = "No reason provided."):
        if not ctx.author.guild_permissions.moderate_members:
            return await ctx.send("You don't have permission to use this command!")

        if ctx.guild.id not in warnings:
            warnings[ctx.guild.id] = {}
        if member.id not in warnings[ctx.guild.id]:
            warnings[ctx.guild.id][member.id] = []
        warnings[ctx.guild.id][member.id].append(reason)
        save_warnings()

        embed = discord.Embed(
            title=f":warning: `{member.name}` warned",
            description=f"Reason: {reason}",
            color=discord.Color(0xFFCC4D)
        )
        embed.set_footer(text=f"Marshal - {member.name} warned", icon_url=self.bot.user.display_avatar.url)
        await ctx.send(embed=embed)

    # Displays the stored warnings for a member
    @commands.hybrid_command(name="warns", description="Displays every warn of chosen member.")
    @commands.guild_only()
    async def warns(self, ctx: commands.Context, member: discord.Member):
        guild_warnings = warnings.get(ctx.guild.id, {})
        user_warnings = guild_warnings.get(member.id, [])

        if len(user_warnings) == 0:
            return await ctx.send(f"{member.mention} doesn't have any warns.")

        idk = (
            f"{member.display_avatar.url} {member.name} warns"
        )
        lista_tekst = ""
        for number, reason in enumerate(user_warnings, start=1):
            lista_tekst += f"{number}. {reason}\n"

        embed = discord.Embed(
            title="",
            description=f"{idk}, {lista_tekst}",
            color=discord.Color(0x5A5A5A)
        )

        embed.set_footer(text=f"Marshal - {member.name} warns", icon_url=self.bot.user.display_avatar.url)
        await ctx.send(embed=embed)
