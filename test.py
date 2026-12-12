import json
import os

PROFILE_PATH = "data/profile.json"


def profile_exists():
    if not os.path.exists(PROFILE_PATH):
        return False
    if os.path.getsize(PROFILE_PATH) == 0:
        return False
    try:
        with open(PROFILE_PATH) as f:
            data = json.load(f)
        return isinstance(data, dict) and "gender" in data
    except (json.JSONDecodeError, OSError):
        return False


def load_profile():
    with open(PROFILE_PATH) as f:
        return json.load(f)


def submit(self):
    gender_val = self.gender_var.get()
    try:
        weight_val = float(self.weight_entry.get())
        height_val = float(self.height_entry.get())
        age_val = int(self.age_entry.get())
        bodyfat_val = float(self.bodyfat_entry.get())
    except ValueError:
        self.result_label.config(  # ty:ignore[unresolved-attribute]
            text="Please enter valid numbers for weight, height, age, and body fat."
        )
        return

    activity_val = self.activity_var.get()

    profile = {
        "gender": gender_val,
        "weight_kg": weight_val,
        "height_cm": height_val,
        "age": age_val,
        "bodyfat_percent": bodyfat_val,
        "activity_level": activity_val,
    }

    self.save_profile(profile)
    self.result_label.config(text="Profile saved.\n\n")


def save_profile(self, data: dict):
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)

    with open(PROFILE_PATH, "w") as f:
        json.dump(data, f, indent=2)
