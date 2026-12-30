import json
import os
import tempfile
from pathlib import Path


DATABASE_DIR = Path(__file__).resolve().parent.parent / "database"
WARNINGS_FILE = DATABASE_DIR / "warns.json"
REMINDERS_FILE = DATABASE_DIR / "reminders.json"
ECONOMY_FILE = DATABASE_DIR / "economy.json"
COOLDOWNS_FILE = DATABASE_DIR / "cooldowns.json"


def _load_json(path, default):
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return default


def _save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Replace atomically so a crash cannot leave a half-written JSON file.
    fd, temporary_path = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary_path, path)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)

# Loads warning data and converts stored IDs to integers
def load_warnings():
    try:
        data = _load_json(WARNINGS_FILE, {})
        if not isinstance(data, dict):
            raise ValueError("warns.json must contain a JSON object")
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
    _save_json(WARNINGS_FILE, warnings)

warnings = load_warnings()


# Saves reminders after validating the existing JSON file
def save_reminders(reminders):
    if not isinstance(reminders, list):
        raise ValueError("reminders must be a list")
    _save_json(REMINDERS_FILE, reminders)


# Loads reminders and rejects malformed or unexpected data
def load_reminders():
    data = _load_json(REMINDERS_FILE, [])
    if isinstance(data, list):
        return data

    # Older/broken delete_reminder versions could persist a single reminder object.
    # Recover that shape without discarding the reminder.
    if isinstance(data, dict) and {"user_id", "reason", "remind_at"}.issubset(data):
        data.setdefault("attempts", 0)
        reminders = [data]
        save_reminders(reminders)
        return reminders

    raise ValueError("reminders.json must contain a JSON list")


# Loads server economy data from JSON
def load_economy():
    try:
        economy = _load_json(ECONOMY_FILE, {})
        if not isinstance(economy, dict):
            raise ValueError("economy.json must contain a JSON object")
        return economy

    except FileNotFoundError:
        return {}

# Saves server economy data to JSON
def save_economy(economy):
    _save_json(ECONOMY_FILE, economy)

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
        cooldown = _load_json(COOLDOWNS_FILE, {})
        if not isinstance(cooldown, dict):
            raise ValueError("cooldowns.json must contain a JSON object")
        return cooldown

    except FileNotFoundError:
        return {}


# Saves command cooldown timestamps to JSON
def save_cooldowns(cooldowns):
    _save_json(COOLDOWNS_FILE, cooldowns)
