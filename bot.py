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

bot = commands.Bot(command_prefix='!', intents=intents)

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
async def guess(ctx):
    number = int(input("choose a number between 1 and 100"))
    wynik = random.randint(1, 100)
    if number == wynik:
        await ctx.send("You chose the right number!")
    else:
        await ctx.send(f"You chose the wrong number! The correct number was {wynik}.")
bot.run(TOKEN)
