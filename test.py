import json
import os
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

import circularprogressbar
from CTkPieChart import *  # noqa: F403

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


class App:
    def __init__(self, root):
        self.root = root
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        self.frames = {}

        for F in (MainPage, SettingPage):
            frame = F(self.root, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        if profile_exists():
            self.show_frame(MainPage)

    def show_frame(self, cont):
        self.frames[cont].tkraise()

    def refresh_main_page(self):
        main = self.frames[MainPage]

        if profile_exists():
            main.load_and_show_profile()
        else:
            main.info_label.config(text="No profile found. Please complete setup.")


class MainPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.parent = app

        # Title
        self.title_label = ctk.CTkLabel(self, text="Main Page")
        self.title_label.pack(fill="x", pady=10)

        # Profile information
        self.info_label = ctk.CTkLabel(self, text="", justify="left")
        self.info_label.pack(fill="x", padx=10, pady=5)

        # Dashboard frame
        self.dashboard_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.dashboard_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Two equal columns
        self.dashboard_frame.grid_columnconfigure(0, weight=1)
        self.dashboard_frame.grid_columnconfigure(1, weight=1)

        # ---------------- CALORIE PROGRESS ----------------

        self.progress_frame = ctk.CTkFrame(self.dashboard_frame, fg_color="transparent")
        self.progress_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.calorie_title = ctk.CTkLabel(self.progress_frame, text="Calorie Progress")
        self.calorie_title.pack(pady=10)
        self.calories_consumed = 1500
        self.tdee = 2000

        self.myload = circularprogressbar.CircularProgressBar(
            self.progress_frame,
            percent=0,
            color1="#2ecc71",
            color2="#444444",
            background="#323232",
            tdee=self.tdee,
            calories_left=self.tdee - self.calories_consumed,
        )
        self.myload.pack(pady=10)

        # ---------------- MACRO CHART ----------------

        self.chart_frame = ctk.CTkFrame(self.dashboard_frame, fg_color="transparent")
        self.chart_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self.chart_title = ctk.CTkLabel(self.chart_frame, text="Daily Macronutrients")
        self.chart_title.pack(pady=10)

        self.protein = 100
        self.fat = 40
        self.carbs = 300

        self.macro_chart = CTkPieChart(  # noqa: F405
            self.chart_frame,
            values={
                "Protein": {"value": self.protein, "color": "#e67e22"},
                "Fat": {"value": self.fat, "color": "#2ecc71"},
                "Carbs": {"value": self.carbs, "color": "#3498db"},
            },
            radius=170,
            line_width=55,
            border_width=3,
            border_color="#323232",
        )

        self.macro_chart.pack(pady=10)

        # Reset profile button
        self.reset_btn = ctk.CTkButton(
            self, text="Reset Profile", command=self.reset_profile
        )
        self.reset_btn.pack(pady=5)

        # Settings button
        self.setting_btn = ctk.CTkButton(self, text="Settings", command=self.settings)
        self.setting_btn.pack(pady=5)

        # Load profile
        if profile_exists():
            self.load_and_show_profile()
        else:
            self.info_label.configure(text="No profile found. Please complete setup.")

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

        info = (  # noqa: F841
            f"Gender: {gender}\n"
            f"Weight: {weight} kg\n"
            f"Height: {height} cm\n"
            f"Age: {age}\n"
            f"Body Fat: {bodyfat}%\n\n"
            f"BMR: {bmr:.1f} kcal/day\n"
            f"TDEE: {tdee:.1f} kcal/day"
        )

        self.tdee = tdee

        calorie_percentage = (self.calories_consumed / self.tdee) * 100
        calories_left = self.tdee - self.calories_consumed

        self.myload.tdee = round(self.tdee)
        self.myload.calories_left = round(calories_left)

        self.myload.change(calorie_percentage)

    def reset_profile(self):
        if os.path.exists(PROFILE_PATH):
            os.remove(PROFILE_PATH)

        self.info_label.configure(text="")
        print("Setup page")

    def settings(self):
        self.parent.show_frame(SettingPage)


class SettingPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.parent = app

        # load existing profile information
        if profile_exists():
            profile = load_profile()
        else:
            profile = {
                "gender": "Male",
                "weight_kg": 67,
                "height_cm": 178,
                "age": 17,
                "bodyfat_percent": 0,
                "activity_level": "Sedentary",
            }

        # Title
        self.title_label = ctk.CTkLabel(self, text="Settings", font=("Arial", 22))
        self.title_label.grid(row=0, column=0, columnspan=2, pady=15)

        # Gender
        ttk.Label(self, text="Gender:").grid(
            row=1, column=0, sticky="w", padx=10, pady=5
        )

        self.gender_var = tk.StringVar(value=profile["gender"])

        ctk.CTkRadioButton(
            self, text="Male", variable=self.gender_var, value="Male"
        ).grid(row=1, column=1, sticky="w")

        ctk.CTkRadioButton(
            self, text="Female", variable=self.gender_var, value="Female"
        ).grid(row=1, column=2, sticky="w")

        # Weight
        ttk.Label(self, text="Weight (kg):").grid(
            row=2, column=0, sticky="w", padx=10, pady=5
        )

        self.weight_entry = ttk.Entry(self)
        self.weight_entry.grid(row=2, column=1, columnspan=2, padx=10, pady=5)
        self.weight_entry.insert(0, str(profile["weight_kg"]))

        # Height
        ttk.Label(self, text="Height (cm):").grid(
            row=3, column=0, sticky="w", padx=10, pady=5
        )

        self.height_entry = ttk.Entry(self)
        self.height_entry.grid(row=3, column=1, columnspan=2, padx=10, pady=5)
        self.height_entry.insert(0, str(profile["height_cm"]))

        # Age
        ttk.Label(self, text="Age:").grid(row=4, column=0, sticky="w", padx=10, pady=5)

        self.age_entry = ttk.Entry(self)
        self.age_entry.grid(row=4, column=1, columnspan=2, padx=10, pady=5)
        self.age_entry.insert(0, str(profile["age"]))

        # Body fat
        ttk.Label(self, text="Body Fat (%):").grid(
            row=5, column=0, sticky="w", padx=10, pady=5
        )

        self.bodyfat_entry = ttk.Entry(self)
        self.bodyfat_entry.grid(row=5, column=1, columnspan=2, padx=10, pady=5)
        self.bodyfat_entry.insert(0, str(profile["bodyfat_percent"]))

        # Activity level
        ttk.Label(self, text="Activity Level:").grid(
            row=6, column=0, sticky="w", padx=10, pady=5
        )

        levels = ["Sedentary", "Lightly Active", "Moderately Active", "Very Active"]

        self.activity_var = tk.StringVar(value=profile["activity_level"])

        self.activity_entry = tk.OptionMenu(self, self.activity_var, *levels)
        self.activity_entry.grid(
            row=6, column=1, columnspan=2, sticky="ew", padx=10, pady=5
        )

        # Save button
        self.save_btn = ctk.CTkButton(
            self, text="Save Changes", command=self.save_settings
        )
        self.save_btn.grid(row=7, column=0, columnspan=3, pady=15)

        # Home button
        self.home_btn = ctk.CTkButton(self, text="Home", command=self.main)
        self.home_btn.grid(row=8, column=0, columnspan=3, pady=5)

        # Result message
        self.result_label = ttk.Label(self, text="", justify="center")
        self.result_label.grid(row=9, column=0, columnspan=3, pady=5)

    def save_settings(self):
        try:
            gender = self.gender_var.get()
            weight = float(self.weight_entry.get())
            height = float(self.height_entry.get())
            age = int(self.age_entry.get())
            bodyfat = float(self.bodyfat_entry.get())
            activity = self.activity_var.get()

            # validate input values
            if weight <= 0 or height <= 0 or age <= 0:
                raise ValueError

            if bodyfat < 0 or bodyfat > 100:
                raise ValueError

            profile = {
                "gender": gender,
                "weight_kg": weight,
                "height_cm": height,
                "age": age,
                "bodyfat_percent": bodyfat,
                "activity_level": activity,
            }

            # save updated profile to json
            os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)

            with open(PROFILE_PATH, "w") as f:
                json.dump(profile, f, indent=2)

            self.result_label.config(text="Settings saved successfully!")
            print("Updated profile settings")

            # recalculate and refresh main page
            self.parent.refresh_main_page()
            self.parent.show_frame(MainPage)

        except ValueError:
            self.result_label.config(text="Please enter valid values.")

    def main(self):
        self.parent.show_frame(MainPage)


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


if __name__ == "__main__":
    root = ctk.CTk()
    root.title("NutriTracker")
    root.minsize(500, 500)
    root.geometry("500x500")
    app = App(root)
    root.mainloop()
