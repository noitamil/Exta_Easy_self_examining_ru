import json
import os
from datetime import datetime

PROFILE_FILE = "users/profiles.json"


def ensure_storage_exists():
    os.makedirs("users", exist_ok=True)

    if not os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, ensure_ascii=False, indent=4)


def load_profiles():
    ensure_storage_exists()

    with open(PROFILE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_profiles(data):
    ensure_storage_exists()

    with open(PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def save_profile(user_id: int, username: str | None, raw_answers: list, processed_params: dict, final_text: str):
    data = load_profiles()

    data[str(user_id)] = {
        "user_id": user_id,
        "username": username,
        "updated_at": datetime.utcnow().isoformat(),
        "raw_answers": raw_answers,
        "processed_params": processed_params,
        "final_text": final_text
    }

    save_profiles(data)


def get_profile(user_id: int):
    data = load_profiles()
    return data.get(str(user_id))