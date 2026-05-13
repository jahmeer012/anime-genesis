import json
import os

DATA_FILE = "data/balances.json"
STARTING_BALANCE = 500

SHOP_ITEMS = {
    "lucky_charm": {"name": "🍀 Lucky Charm", "price": 500, "desc": "+5% gambling winrate"},
    "rich_hat": {"name": "🎩 Rich Hat", "price": 1000, "desc": "Cosmetic flex item"},
    "thief_kit": {"name": "🔫 Thief Kit", "price": 750, "desc": "+15% rob success rate"},
    "work_boost": {"name": "⚡ Work Boost", "price": 2000, "desc": "2x work earnings for 24 hours"},
    "shield": {"name": "🛡️ Shield", "price": 600, "desc": "Blocks one rob attempt"},
}


def load_data():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    os.makedirs("data", exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_user(data, user_id):
    uid = str(user_id)
    if uid not in data:
        data[uid] = {}
    defaults = {
        "balance": STARTING_BALANCE,
        "bank": 0,
        "daily_last": None,
        "weekly_last": None,
        "work_last": None,
        "crime_last": None,
        "inventory": [],
        "marriage": None,
        "afk": None,
        "work_boost_until": None,
        "shield_active": False,
    }
    for key, val in defaults.items():
        if key not in data[uid]:
            data[uid][key] = val
    return data[uid]
