import random

from discord.ext import commands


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
