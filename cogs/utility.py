import discord
from discord.ext import commands


# version komenda mowi wersje
wersja = "not released yet."


# Groups general utility commands
class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Displays the current bot version
    @commands.hybrid_command(name="version", description="Displays the bot version")
    async def version(self, ctx):
        version_text = f"Current Version of {self.bot.user.name} - {wersja}"
        embed = discord.Embed(
            title="Version Information",
            description=version_text,
            color=discord.Color(0x5A5A5A)
        )

        embed.set_footer(text="Marshal - Version", icon_url=self.bot.user.display_avatar.url)


        await ctx.send(embed=embed)



    # help komenda z embedem
    # Lists the available commands and invite link
    @commands.hybrid_command(name="help", description="Shows the list of commands")
    async def help(self, ctx):
        help_text = (
            "__General Commands__:\n"
            "\n**m!version** - Displays the bot version.\n"
            "**m!help** - Shows the list of commands (You are in it now).\n"
            "**m!links** - Shows every link related to the bot.\n\n"
            "__Moderation__:\n"
            "\n**m!mute <member> <time> <reason>** - Mutes chosen member.\n"
            "**m!unmute <member> <reason>** - Unmutes chosen muted member.\n"
            "**m!warn <member> <reason>** - Warns chosen member.\n"
            "**m!warns <member>** - Checks every warn of chosen member.\n\n"
            "__Fun__:\n"
            "\n**m!dice <max number>** - Chooses random number from 1 to chosen number."
            "**m!calc <number> <sign> <number>** - Calculates numbers.\n"
            "**m!roast <member_roasting> <member_roasted>** - Roasts people.\n\n"
            "__Utility__:\n"
            "\n**m!remind <time> <reason>** - Reminds you after chosen time."
            "**m!delete_reminder <reason>** - Deletes one of your reminders.\n"
        )

        embed = discord.Embed(
            title="Bot Commands:",
            description=help_text,
            color=discord.Color(0x5A5A5A)
        )

        embed.set_footer(text="Marshal - Help", icon_url=self.bot.user.display_avatar.url)

        view = discord.ui.View()

        invite_button = discord.ui.Button(
            label="Invite the bot to your server",
            url="https://discord.com/oauth2/authorize?client_id=1564700466061778965&permissions=8&integration_type=0&scope=bot+applications.commands"
        )
        view.add_item(invite_button)
        await ctx.send(embed=embed, view=view)

    # Displays the bot's related links
    @commands.hybrid_command(name="links", description="Shows every link connected to the bot")
    async def links(self, ctx):
        links_text = (
            "**[Invite Bot](https://discord.com/oauth2/authorize?client_id=1564700466061778965&permissions=8&integration_type=0&scope=bot+applications.commands)** – Add the     bot to your server\n\n"
            "**[Support Server](https://dsc.gg/mgsbots)** – Get help and newest news about the bot. ( soon )\n\n"
            "**[Website](https://marshalbot.pages.dev/)** – Visit bot website for more information. ( soon )\n\n"
            "**[Youtube Channel](https://www.youtube.com/@MarshalDiscordBot)** – Check official youtube channel of the bot.\n\n"
            "**[Vote on Top.gg](https://top.gg/)** – Help the bot by voting. ( soon )\n\n"
            "**[Terms of Service](https://marshalbot.pages.dev/)** & **[Privacy Policy](https://marshalbot.pages.dev/privacypolicy)**"
        )
        embed = discord.Embed (
            title="Every link you need:",
            description=links_text,
            color=discord.Color(0x5A5A5A)
        )
        embed.set_footer(text=f"Marshal - Links", icon_url=self.bot.user.display_avatar.url)
        await ctx.send(embed=embed)
