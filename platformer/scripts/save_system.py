import json
import os

SAVE_FILE = "save.json"

DEFAULT_SAVE = {
    "current_level": 1,
    "unlocked_levels": 1,
    "best_times": {}
}

def load_save():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
                # fill missing keys
                for k, v in DEFAULT_SAVE.items():
                    if k not in data:
                        data[k] = v
                return data
        except Exception:
            pass
    return dict(DEFAULT_SAVE)

def write_save(data):
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=2)

def save_level_complete(save_data, level, time_left):
    """Call when player finishes a level."""
    key = str(level)
    prev = save_data["best_times"].get(key, 0)
    if time_left > prev:
        save_data["best_times"][key] = round(time_left, 2)
    next_level = level + 1
    if next_level > save_data.get("unlocked_levels", 1):
        save_data["unlocked_levels"] = next_level
    save_data["current_level"] = next_level
    write_save(save_data)
    return save_data
