import tkinter as tk
import random

class DesktopPet:
    def __init__(self, root):
        self.root = root
        self.size = 96
        self.bg_key = "#00ff00"  # Chroma-key color made 100% transparent

        # Frameless, always-on-top, transparent window
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", self.bg_key)
        self.root.config(bg=self.bg_key)

        # Screen & taskbar positioning
        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.taskbar_offset = 48
        self.x = self.screen_w // 2
        self.y = self.screen_h - self.size - self.taskbar_offset

        # Pet stats & state
        self.state = "IDLE"
        self.direction = 1
        self.xp = 0
        self.level = 1
        self.dragging = False
        self.frame = 0

        self.canvas = tk.Canvas(
            root, width=self.size, height=self.size,
            bg=self.bg_key, highlightthickness=0
        )
        self.canvas.pack()

        # Mouse interactions
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.canvas.bind("<Double-Button-1>", self.pet_action)
        self.canvas.bind("<Button-3>", self.open_menu)

        self.update_loop()

    def draw_pet(self):
        self.canvas.delete("all")
        bounce = -4 if (self.frame % 2 == 0 and self.state == "WALK") else 0

        # Placeholder body (replace with ImageTk.PhotoImage sprites later)
        body_color = "#ffb7c5" if self.state != "HAPPY" else "#ff69b4"
        self.canvas.create_oval(16, 24 + bounce, 80, 88 + bounce, fill=body_color, outline="#333", width=3)

        # Eyes
        eye_offset = 6 * self.direction
        if self.state == "SLEEP":
            self.canvas.create_line(32, 52, 42, 52, width=3, fill="#333")
            self.canvas.create_line(54, 52, 64, 52, width=3, fill="#333")
            self.canvas.create_text(74, 20, text="Zzz", font=("Arial", 10, "bold"), fill="#555")
        else:
            self.canvas.create_oval(34 + eye_offset, 46 + bounce, 40 + eye_offset, 54 + bounce, fill="#333")
            self.canvas.create_oval(54 + eye_offset, 46 + bounce, 60 + eye_offset, 54 + bounce, fill="#333")

        if self.state == "HAPPY":
            self.canvas.create_text(48, 12, text="♥ +10 XP", font=("Arial", 9, "bold"), fill="#ff1493")

    def start_drag(self, event):
        self.dragging = True
        self.state = "DRAG"
        self.drag_offset_x = event.x
        self.drag_offset_y = event.y

    def on_drag(self, event):
        if self.dragging:
            self.x = self.root.winfo_x() + (event.x - self.drag_offset_x)
            self.y = self.root.winfo_y() + (event.y - self.drag_offset_y)

    def stop_drag(self, event):
        self.dragging = False
        # Snap back down to taskbar level
        self.y = self.screen_h - self.size - self.taskbar_offset
        self.state = "IDLE"

    def pet_action(self, event):
        self.state = "HAPPY"
        self.xp += 10
        if self.xp >= self.level * 50:
            self.level += 1
            self.xp = 0
        self.root.after(1200, lambda: setattr(self, "state", "IDLE"))

    def open_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label=f"Level {self.level} (XP: {self.xp}/{self.level * 50})", state="disabled")
        menu.add_separator()
        menu.add_command(label="Feed Snack (+15 XP)", command=lambda: self.pet_action(None))
        menu.add_command(label="Sleep / Wake", command=self.toggle_sleep)
        menu.add_separator()
        menu.add_command(label="Exit", command=self.root.destroy)
        menu.tk_popup(event.x_root, event.y_root)

    def toggle_sleep(self):
        self.state = "IDLE" if self.state == "SLEEP" else "SLEEP"

    def update_loop(self):
        self.frame += 1

        if not self.dragging and self.state not in ("HAPPY", "SLEEP"):
            if random.random() < 0.04:
                self.state = random.choice(["IDLE", "WALK", "WALK"])
                self.direction = random.choice([-1, 1])

            if self.state == "WALK":
                self.x += 5 * self.direction
                if self.x <= 10:
                    self.direction = 1
                elif self.x >= self.screen_w - self.size - 10:
                    self.direction = -1

        self.draw_pet()
        self.root.geometry(f"{self.size}x{self.size}+{self.x}+{self.y}")
        self.root.after(100, self.update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    pet = DesktopPet(root)
    root.mainloop()