import random
import discord
from discord.ext import commands
import asyncio
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


# Adds two numbers
def add(a, b):
    return a + b

# Subtracts the second number from the first
def subtract(a, b):
    return a - b

# Divides the first number by the second
def divide(a, b):
    return a / b

# Multiplies two numbers
def multiply(a, b):
    return a * b


# Groups the fun and calculation commands
class Fun(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Chooses a random number within the requested range
    @commands.hybrid_command(name="dice", description="Chooses random number from 1 to a chosen number")
    async def dice(self, ctx, max_number: int = 100):

        if max_number < 2:
            return await ctx.send("Choose a number higher than 1!")

        number = random.randint(1, max_number)
        await ctx.send(str(number))

    # Reports invalid dice arguments
    @dice.error
    async def dice_error(self, ctx, error):
        if isinstance(error, commands.BadArgument):
            await ctx.send("Please type a valid number.")

    # Calculates a result using the selected operator
    @commands.hybrid_command(name="calc", description="Do some basic math calculations")
    async def calc(self, ctx, first_number: float, operation: str, second_number: float):
        result = None

        if operation == "+":
            result = add(first_number, second_number)
        elif operation == "-":
            result = subtract(first_number, second_number)
        elif operation == "*":
            result = multiply(first_number, second_number)
        elif operation == "/":
            if second_number == 0:
                return await ctx.send("Cannot divide by 0.")
            result = divide(first_number, second_number)
        else:
            return await ctx.send("Use +, -, * or / as the operation.")

        await ctx.send(str(result))
    
    @commands.hybrid_command(name="roast", description="Roasts the chosen person.")
    async def roast(self, ctx, member_a: discord.Member, member_b: discord.Member):
        
        if member_a == member_b:
            await ctx.send(f"Bro, are you serious right now? Don't commit suicide. Get help.")
            return
        
        answers_b = [
    "are rivals",
    "lost a game to them",
    "got ragebaited by them",
    "are dumb",
    "ate their food",
    "are feeling silly",
    "have nothing better to do"
    ]
        
        answers_a = [
    "Your brain is still buffering",
    "Even Internet Explorer is faster than you",
    "Your last brain cell is on vacation",
    "You have the reaction time of a loading screen",
    "Even autocorrect gave up on you",
    "Your strategy needs a software update",
    "You're the reason tutorials have tutorials",
    "Your common sense is currently offline",
    "You could lose a game of solitaire",
    "Your skill level is still in early access"
    ]
        


    
        chosen_a = random.choice(answers_a)
        chosen_b = random.choice(answers_b)
        await ctx.send(f'{member_a.mention} says "{chosen_a}" to {member_b.mention} because they {chosen_b}.')

    @commands.hybrid_command(name="coinflip", description="Flips a coin (Heads or Tails).")
    async def coinflip(self, ctx):
        
        
        
        coinflips = [
            "Heads.",
            "Tails."
        ]

        message = await ctx.send("🪙 Flipping coin...")

        await asyncio.sleep(1)
        
        chosen = random.choice(coinflips)
        await ctx.send(f"{chosen}")

