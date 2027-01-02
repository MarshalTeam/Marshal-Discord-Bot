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

    if isinstance(error, commands.CommandNotFound):
        title = "Invalid Command"
        description = (
            f"There's no command called `{ctx.invoked_with}`.\n"
            "Use `m!help` to see available commands."
        )

    elif isinstance(error, commands.MissingRequiredArgument):
        title = "Missing Argument"
        description = f"Missing required argument: `{error.param.name}`."

    elif isinstance(error, commands.BadArgument):
        title = "Invalid Argument"

        if isinstance(error, commands.BadBoolArgument):
            description = "Please provide a valid true or false value."

        elif isinstance(error, commands.MemberNotFound):
            description = "The specified server member could not be found."

        elif isinstance(error, commands.UserNotFound):
            description = "The specified user could not be found."

        elif isinstance(error, commands.BadColourArgument):
            description = "Please provide a valid color."

        elif str(error).startswith('Converting to "int"'):
            description = "Please enter a valid whole number."

        elif str(error).startswith('Converting to "float"'):
            description = "Please enter a valid number."

        else:
            description = str(error)

    elif isinstance(error, commands.TooManyArguments):
        title = "Too Many Arguments"
        description = "You provided too many arguments."

    elif isinstance(error, commands.MissingPermissions):
        title = "Missing Permissions"
        permissions = ", ".join(error.missing_permissions)
        description = f"You need the following permissions:\n`{permissions}`"

    elif isinstance(error, commands.BotMissingPermissions):
        title = "Missing Bot Permissions"
        permissions = ", ".join(error.missing_permissions)
        description = f"I need the following permissions:\n`{permissions}`"

    elif isinstance(error, commands.NoPrivateMessage):
        title = "Server Only"
        description = "This command can only be used in a server."

    elif isinstance(error, commands.PrivateMessageOnly):
        title = "DM Only"
        description = "This command can only be used in direct messages."

    elif isinstance(error, commands.CommandOnCooldown):
        title = "Command on Cooldown"
        description = f"Try again in **{error.retry_after:.1f} seconds**."

    elif isinstance(error, commands.DisabledCommand):
        title = "Command Disabled"
        description = "This command is currently disabled."

    elif isinstance(error, commands.CheckFailure):
        title = "Access Denied"
        description = "You cannot use this command."

    else:
        print(f"Error: {error}")
        title = "Unexpected Error"
        description = (
            "Something went wrong while executing this command. "
            "Please report this issue to the support team."
        )

    embed = discord.Embed(
        title=title,
        description=description,
        color=discord.Color.brand_red()
    )

    embed.set_footer(
        text="Marshal • Command Error",
        icon_url=bot.user.display_avatar.url
    )

    await ctx.send(embed=embed)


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
    if message.content.strip() in (f"<@{bot.user.id}>", f"<@!{bot.user.id}>") and message.reference is None:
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
