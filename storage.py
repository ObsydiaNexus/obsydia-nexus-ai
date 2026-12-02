import json
import os
from datetime import datetime

DATA_DIR = "data"
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")


def initialize_storage():
    os.makedirs(DATA_DIR, exist_ok=True)

    for path, default in [
        (HISTORY_FILE, []),
        (SETTINGS_FILE, {"reserve_rate": 56})
    ]:
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as file:
                json.dump(default, file, indent=4)


def load_history():
    initialize_storage()

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_history(history):
    initialize_storage()

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def add_history(action, details):
    history = load_history()

    history.append({
        "date": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "action": str(action),
        "details": str(details)
    })

    save_history(history)


def load_settings():
    initialize_storage()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {"reserve_rate": 56}


def save_settings(settings):
    initialize_storage()

    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4, ensure_ascii=False)