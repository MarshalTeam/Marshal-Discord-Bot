import asyncio
import re
from datetime import datetime

import discord
from discord.ext import commands

from utils.database import load_reminders, save_reminders


# Checks for expired reminders and delivers them by direct message
async def check_reminders(bot):
    await bot.wait_until_ready()

    while not bot.is_closed():
        reminders = load_reminders()
        current_time = datetime.now().timestamp()

        remaining_reminders = []

        for reminder in reminders:
            if reminder["remind_at"] <= current_time:
                try:
                    user = await bot.fetch_user(reminder["user_id"])
                    await user.send(f"Reminder: {reminder['reason']}")

                    print(f"Reminder sent to {user}")

                except discord.Forbidden:
                    print(f"Could not DM user {reminder['user_id']}")
                    reminder["attempts"] = reminder.get("attempts", 0) + 1

                    if reminder["attempts"] < 3:
                        remaining_reminders.append(reminder)
                    else:
                        print("Reminder deleted after 3 failed attempts.")

                except discord.NotFound:
                    print(f"User {reminder['user_id']} not found")

                except discord.HTTPException as error:
                    print(f"Discord API error: {error}")
                    reminder["attempts"] = reminder.get("attempts", 0) + 1

                    if reminder["attempts"] < 3:
                        remaining_reminders.append(reminder)
                    else:
                        print("Reminder deleted after 3 failed attempts.")

            else:
                remaining_reminders.append(reminder)

        save_reminders(remaining_reminders)

        await asyncio.sleep(5)


# Groups reminder commands
class Reminders(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # Stores a reminder for the requested delay
    @commands.hybrid_command(name="remind", description="Reminds you with reason after chosen time")
    async def remind(self, ctx, time: str, *, reason: str):

        matches = re.findall(r'(\d+)([smhd])', time)

        if not matches or ''.join(number + unit for number, unit in matches) != time:
            return await ctx.send(
                "Invalid time format! Use: 30s, 10m, 2h, 3d or 1h30m."
            )

        total_seconds = 0

        for number, unit in matches:
            number = int(number)

            if unit == "s":
                total_seconds += number
            elif unit == "m":
                total_seconds += number * 60
            elif unit == "h":
                total_seconds += number * 3600
            elif unit == "d":
                total_seconds += number * 86400

        if total_seconds <= 0:
            return await ctx.send("Time must be higher than 0.")

        remind_at = datetime.now().timestamp() + total_seconds

        reminders = load_reminders()

        reminders.append({
            "user_id": ctx.author.id,
            "reason": reason,
            "remind_at": remind_at,
            "attempts": 0
        })

        save_reminders(reminders)

        await ctx.send(f"Reminder set! I'll remind you in {time}.")

    @commands.hybrid_command(name="delete_reminder", description="Deletes one of your reminders")
    async def delete_reminder(self, ctx, *, reason: str):
        await ctx.send("Delete reminder command is working!") 
        
        reminders = load_reminders()
        matching_reminders = [
        
        reminder for reminder in reminders
        
        if str(reminder["user_id"]) == str(ctx.author.id)
        and reminder["reason"].casefold() == reason.strip().casefold()
    ]
        if not matching_reminders:
            return await ctx.send("Reminder not found!")

        if len(matching_reminders) > 1:
            return await ctx.send(
                "Make your reminder more unique,\n"
                "some of them are the same.")
            
        await ctx.send(f"Reminder deleted: {reason}")
            
        reminders.remove(matching_reminders[0])

        save_reminders(matching_reminders[0])