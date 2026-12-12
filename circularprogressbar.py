import tkinter as tk


class CircularProgressBar(tk.Frame):
    def __init__(
        self,
        root,
        percent=0,
        color1="#2ecc71",
        color2="#d3d3d3",
        background=None,
        tdee=1600,
        calories_left=500,
    ):
        super().__init__(root, bg=background or root.cget("bg"))

        self.percent = percent
        self.color1 = color1
        self.color2 = color2
        self.background = background or root.cget("bg")
        self.tdee = tdee
        self.calories_left = calories_left

        self.canvas = tk.Canvas(
            self, width=180, height=180, bg=self.background, highlightthickness=0
        )
        self.canvas.pack()

        self.draw()

    def draw(self):
        self.canvas.delete("all")

        self.canvas.create_oval(15, 15, 165, 165, outline=self.color2, width=15)

        self.canvas.create_arc(
            15,
            15,
            165,
            165,
            start=90,
            extent=-(min(self.percent, 100) * 3.6),
            style="arc",
            outline=self.color1,
            width=15,
        )

        self.canvas.create_text(90, 65, text="Calories")

        self.canvas.create_text(
            90,
            85,
            text=f"{self.tdee:.0f} kcal",
            fill="white",
            font=("Arial", 14, "bold"),
        )

        self.canvas.create_text(
            90,
            108,
            text=f" {self.calories_left:.0f} left",
            fill="white",
            font=("FiraCode Nerd Font", 11),
        )

        self.canvas.create_text(
            90, 130, text=f"{self.percent:.0f}%", fill="white", font=("Arial", 11)
        )

    def change(self, newpercent):
        self.percent = max(0, newpercent)
        self.draw()
