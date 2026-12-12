import json
import os
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

PROFILE_PATH = "data/profile.json"
ACTIVITY_MULTIPLIERS = {
    "Sedentary": 1.2,
    "Lightly Active": 1.375,
    "Moderately Active": 1.55,
    "Very Active": 1.725,
}


def load_profile():
    with open(PROFILE_PATH) as f:
        return json.load(f)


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


class MainPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.parent = app
        self.title_label = tk.Label(self, text="Main Page", justify="center")
        self.title_label.pack(fill="x", pady=10)

        self.info_label = tk.Label(self, text="", justify="left")
        self.info_label.pack(fill="both", expand=True, padx=10, pady=10)

        self.reset_btn = ttk.Button(
            self, text="Reset profile", command=self.reset_profile
        )
        self.reset_btn.pack(pady=10)

        self.setting_btn = ctk.CTkButton(self, text="Settings", command=self.settings)
        self.setting_btn.pack(pady=10)

        # Only load and show profile if it exists
        if profile_exists():
            self.load_and_show_profile()
        else:
            self.info_label.config(text="No profile found. Please complete setup.")

    def load_and_show_profile(self):
        profile = load_profile()
        gender = profile["gender"]
        weight = profile["weight_kg"]
        height = profile["height_cm"]
        age = profile["age"]
        bodyfat = profile["bodyfat_percent"]
        activity_level = profile["activity_level"]

        bmr, tdee = calculate_bmr_tdee(
            gender, weight, height, age, bodyfat, activity_level
        )
        protein, fat, carbs = calculate_macro(tdee, 0.30, 0.25, 0.45)
        info = (
            f"Gender: {gender}\n"
            f"Weight: {weight} kg\n"
            f"Height: {height} cm\n"
            f"Age: {age}\n"
            f"Body Fat: {bodyfat} %\n\n"
            f"BMR: {bmr:.1f} kcal/day\n"
            f"TDEE: {tdee:.1f} kcal/day\n"
            f"Macro Split:\n    Protein: {protein}g\n    Fat: {fat}g\n    Carbs: {carbs}g"
        )
        self.info_label.config(text=info)

    def reset_profile(self):
        if os.path.exists(PROFILE_PATH):
            os.remove(PROFILE_PATH)

        self.info_label.config(text="")
        self.parent.show_frame(SetupPage)

    def settings(self):
        self.parent.show_frame(SettingPage)


# bmr - resting metabolism - mifflin st jeor equation (used when no bf entered)
def calculate_bmr_tdee(gender, weight, height, age, bodyfat, activity_level):
    if bodyfat == 0.0:
        if gender == "Male":
            bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
        elif gender == "Female":
            bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
        else:
            # resort to male
            bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5

    else:
        # Katch-McArdle equation
        LBM = weight * (1 - bodyfat / 100.0)  # bodyfat as percent
        bmr = 370 + 21.6 * LBM

    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    TDEE = bmr * multiplier
    return bmr, TDEE


# macronutrient split
def calculate_macro(tdee, protein, fat, carbs):
    PROTEIN_ENERGY, CARB_ENERGY = 4, 4  # 4 kcal per gram
    FAT_ENERGY = 9  # 9 kcal per gram

    print("Tdee:", tdee)
    protein_grams = (tdee * protein) / PROTEIN_ENERGY
    fat_grams = (tdee * fat) / FAT_ENERGY
    carb_grams = (tdee * carbs) / CARB_ENERGY

    return protein_grams, fat_grams, carb_grams
