import asyncio
import os

import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv

from cogs.economy import Economy
from cogs.fun import Fun
from cogs.moderation import Moderation
from cogs.reminders import Reminders, check_reminders
from cogs.utility import Utility


load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

intents = discord.Intents.default()
intents.message_content = True


# Creates the bot with the m! prefix and configured intents
class MarshalBot(commands.Bot):
    # Loads all command cogs and starts reminder checks during client setup
    async def setup_hook(self):
        await self.add_cog(Utility(self))
        await self.add_cog(Moderation(self))
        await self.add_cog(Fun(self))
        await self.add_cog(Reminders(self))
        await self.add_cog(Economy(self))
        self.reminder_task = asyncio.create_task(check_reminders(self))


bot = MarshalBot(command_prefix='m!', intents=intents, help_command=None)


# Activity messages shown during status rotation
statuses = [
    "try /help",
    "vote for me on top.gg",
    "thanks for using me",
    "helping servers",
    "marshal? is that music band?"
]

status_index = 0


# Rotates the bot's activity every 10 minutes
@tasks.loop(seconds=600)
async def change_status():
    global status_index

    await bot.change_presence(
        activity=discord.Game(name=statuses[status_index])
    )

    status_index += 1

    if status_index >= len(statuses):
        status_index = 0


# Syncs application commands and starts activity rotation
@bot.event
async def on_ready():
    synced = await bot.tree.sync()

    if not change_status.is_running():
        change_status.start()

    print(f"{bot.user.name} has been enabled.")
    print(f"Synchronized {len(synced)} commands.")


# Handles command errors and reports unknown commands
@bot.event
async def on_command_error(ctx, error):
    error_text = (
        f"There's no command called `{ctx.invoked_with}`"
    )
    if isinstance(error, commands.CommandNotFound):
        embed = discord.Embed(
            title="🔴 Invalid Command",
            description=error_text,
            color=discord.Color.brand_red()
        )
        embed.set_footer(text="Marshal - Invalid Command", icon_url=bot.user.display_avatar.url)
        await ctx.send(embed=embed)

    else:
        print(f"Error: {error}")


# Responds to direct mentions and processes prefix commands
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    text_idk = (
        "# hi! <:MarshalWave:1570572904234483812>\n"
        "I'm **Marshal**, Discord bot with fun, useful, moderation, quality-life tools.\n\n"
        "-#     Prefix: `m!`\n"
        "-#     Developed by: <@1445793411197304935>\n\n"
        " Use `m!help` to see my commands and `m!links` for links."

    )
    if bot.user in message.mentions and message.reference is None:
        embed = discord.Embed(
            title="",
            description=text_idk,
            color=discord.Color(0x5A5A5A)
        )
        embed.set_footer(text=f"Marshal -  Welcome", icon_url=bot.user.display_avatar.url)
        await message.channel.send(embed=embed)

    await bot.process_commands(message)


if __name__ == "__main__":
    bot.run(TOKEN)
