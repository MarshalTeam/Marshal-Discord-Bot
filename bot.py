import random
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Ładowanie tokenu z pliku .env
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# Konfiguracja uprawnień (intents)
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='m!', intents=intents, help_command=None)

@bot.event
async def on_ready():
    print(f'Bot {bot.user.name} jest już online!')

@bot.command()
async def ping(ctx):
    await ctx.send('Pong! 🏓')

tekst = "hello!"

@bot.command()
async def test(ctx):
    await ctx.send(tekst)


wersja = "6.7.0"

@bot.command()
async def version(ctx):
    await ctx.send(wersja)

@bot.command()
async def dice(ctx):
    wynik = random.randint(1, 100)
    await ctx.send(wynik)


@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title="📚 help center",
        description="modslist: !ping, !test, !version, !dice, !guess, !rules",
        color=discord.Color.blue()

    )

    embed.add_field(
        name="!ping",
        value="Answers with 'Pong!'.",
        inline=False
    )

    embed.add_field(
        name="!dice",
        value="chooses random number from 1 to 100.",
        inline=False
    )

    embed.add_field(
        name="!test",
        value="Sends test message.",
        inline=False
    )

    embed.add_field(
        name="!rules",
        value="Displays the server rules.",
        inline=False
    )

    embed.set_footer(text="My bot - Help")


    await ctx.send(embed=embed)



@bot.command()
async def guess(ctx, number: int):
    wynik = random.randint(1, 100)
    if number == wynik:
        await ctx.send("Congrats! You guessed the number!")
    else:
        await ctx.send(f"Sorry, the number was {wynik}")

@bot.command()
async def rules(ctx):
    embed = discord.Embed(
        title="📜 Rules",
        description="Here are the rules of the server:",
        color=discord.Color.blue()
    )

    embed.add_field(
        name="Rule 1",
        value="test rule 1",
        inline=False
    )

    embed.add_field(
        name="Rule 2",
        value="test rule 2",
        inline=False
    )

    embed.add_field(
        name="Rule 3",
        value="test rule 3",
        inline=False
    )

    embed.set_footer(text="My bot - Rules")

    await ctx.send(embed=embed)

bot.run(TOKEN)
