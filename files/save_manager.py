import json
import os

SAVE_FILE = "save_data.json"

def save_game(level, coins, skin_idx=0, unlocked=[0], auto_skip=False):
    data = {
        "level": level,
        "total_coins": coins,
        "skin_index": skin_idx,
        "unlocked": unlocked,
        "auto_skip": auto_skip
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)

def load_game():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as f:
            try:
                data = json.load(f)
                return (data.get("level", 1),
                        data.get("total_coins", 0),
                        data.get("skin_index", 0),
                        data.get("unlocked", [0]),
                        data.get("auto_skip", False)) # Defaults to False if it's a new save
            except: pass
    return 1, 0, 0, [0], False