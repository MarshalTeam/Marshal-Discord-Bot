import json
import os


WARNINGS_FILE = "database/warns.json"

# Loads warning data and converts stored IDs to integers
def load_warnings():
    try:
        with open(WARNINGS_FILE, "r", encoding="utf-8") as warns_file:
            data = json.load(warns_file)
        loaded = {}
        for guild_id, members in data.items():
            loaded[int(guild_id)] = {}
            for member_id, reasons in members.items():
                loaded[int(guild_id)][int(member_id)] = reasons
        return loaded
    except FileNotFoundError:
        return {}



# Saves warning data to its JSON file
def save_warnings():
    with open(WARNINGS_FILE, "w", encoding="utf-8") as warns_file:
        json.dump(warnings, warns_file, ensure_ascii=False, indent=2)

warnings = load_warnings()


# Saves reminders after validating the existing JSON file
def save_reminders(reminders):
    load_reminders()
    with open("database/reminders.json", "w", encoding="utf-8") as file:
        json.dump(reminders, file, indent=4, ensure_ascii=False)


# Loads reminders and rejects malformed or unexpected data
def load_reminders():
    if not os.path.exists("database/reminders.json"):
        return []

    try:
        with open("database/reminders.json", "r", encoding="utf-8") as file:
            data = json.load(file)

            if isinstance(data, list):
                return data

            raise ValueError("reminders.json must contain a JSON list")

    except json.JSONDecodeError:
        print("Error: reminders.json contains invalid JSON!")
        raise


# Loads server economy data from JSON
def load_economy():
    try:
        with open("database/economy.json", "r") as file:
            economy = json.load(file)
        return economy

    except FileNotFoundError:
        return {}

# Saves server economy data to JSON
def save_economy(economy):
    with open("database/economy.json", "w") as file:
        json.dump(economy, file, indent=4)

# Adds coins to a member's server balance
def add_coins(guild_id, user_id, amount):
    economy = load_economy()
    user_id = str(user_id)
    guild_id = str(guild_id)

    if guild_id not in economy:
        economy[guild_id] = {}

    if user_id not in economy[guild_id]:
        economy[guild_id][user_id] = 0

    economy[guild_id][user_id] += amount
    save_economy(economy)

# Loads command cooldown timestamps from JSON
def load_cooldowns():
    try:
        with open("database/cooldowns.json", "r") as file:
            cooldown = json.load(file)
        return cooldown

    except FileNotFoundError:
        return {}


# Saves command cooldown timestamps to JSON
def save_cooldowns(cooldowns):
    with open("database/cooldowns.json", "w") as file:
        json.dump(cooldowns, file, indent=4)
