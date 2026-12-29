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
bot.run(TOKEN)
