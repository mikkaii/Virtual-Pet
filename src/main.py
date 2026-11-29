import tkinter as tk
import random
from pet import PetStats
from minigames import SnackCatchGame

class DesktopPet:
    def __init__(self, root):
        self.root = root
        self.stats = PetStats()

        self.width = 140
        self.height = 135
        self.bg_key = "#00ff00"  # Transparent chroma-key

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
        self.y = self.screen_h - self.height - self.taskbar_offset

        # State & animation tracking
        self.state = "IDLE"
        self.direction = 1
        self.dragging = False
        self.frame = 0
        self.toast_text = ""

        self.canvas = tk.Canvas(
            root, width=self.width, height=self.height,
            bg=self.bg_key, highlightthickness=0
        )
        self.canvas.pack()

        # Mouse controls
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.canvas.bind("<Double-Button-1>", self.pet_action)
        self.canvas.bind("<Button-3>", self.open_menu)

        # Start animation loop (10 FPS) and real-time needs timer (1s)
        self.update_loop()
        self.stats_tick()

    def draw_speech_bubble(self, text):
        # Rounded-style white bubble with dark outline and little pointer tail
        self.canvas.create_rectangle(10, 6, 130, 32, fill="#ffffff", outline="#333333", width=2)
        self.canvas.create_polygon(64, 32, 76, 32, 70, 40, fill="#ffffff", outline="#333333", width=2)
        self.canvas.create_line(65, 32, 75, 32, fill="#ffffff", width=2)  # Clean up inner tail border
        self.canvas.create_text(70, 19, text=text, font=("Segoe UI", 8, "bold"), fill="#222222")

    def draw_pet(self):
        self.canvas.delete("all")
        bounce = -4 if (self.frame % 2 == 0 and self.state == "WALK") else 0

        # Speech bubble or action pop-up text
        if self.toast_text:
            self.canvas.create_text(70, 24, text=self.toast_text, font=("Segoe UI", 9, "bold"), fill="#ff1493")
        else:
            bubble = self.stats.get_speech_bubble(self.state)
            if bubble:
                self.draw_speech_bubble(bubble)

        # Pet body (shifted down by 39px to sit cleanly at the bottom of the 135px canvas)
        y_off = 39 + bounce
        body_color = "#ff69b4" if self.state == "HAPPY" else "#ffb7c5"
        if self.stats.hunger <= 20 and self.state != "HAPPY":
            body_color = "#d8bfd8"  # Slightly pale when very hungry

        self.canvas.create_oval(38, 24 + y_off, 102, 88 + y_off, fill=body_color, outline="#333333", width=3)

        # Eyes
        eye_offset = 6 * self.direction
        if self.state == "SLEEP":
            self.canvas.create_line(54, 52 + y_off, 64, 52 + y_off, width=3, fill="#333333")
            self.canvas.create_line(76, 52 + y_off, 86, 52 + y_off, width=3, fill="#333333")
            self.canvas.create_text(104, 24 + y_off, text="Zzz", font=("Segoe UI", 10, "bold"), fill="#555555")
        else:
            self.canvas.create_oval(56 + eye_offset, 46 + y_off, 62 + eye_offset, 54 + y_off, fill="#333333")
            self.canvas.create_oval(76 + eye_offset, 46 + y_off, 82 + eye_offset, 54 + y_off, fill="#333333")

    def show_toast(self, message, duration=1400):
        self.toast_text = message
        self.root.after(duration, lambda: setattr(self, "toast_text", ""))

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
        self.y = self.screen_h - self.height - self.taskbar_offset
        self.state = "IDLE"

    def pet_action(self, event=None):
        if self.state == "SLEEP":
            self.state = "IDLE"
        self.state = "HAPPY"
        leveled = self.stats.add_xp(10)
        self.show_toast("LEVEL UP! ★" if leveled else "♥ +10 XP")
        self.root.after(1200, lambda: setattr(self, "state", "IDLE"))

    def feed_action(self):
        if self.state == "SLEEP":
            self.state = "IDLE"
        self.state = "HAPPY"
        leveled = self.stats.feed()
        self.show_toast("LEVEL UP! ★" if leveled else "Yum! +25 Hunger")
        self.root.after(1400, lambda: setattr(self, "state", "IDLE"))

    def toggle_sleep(self):
        self.state = "IDLE" if self.state == "SLEEP" else "SLEEP"
        self.stats.save()
        
    def play_minigame(self):
        if self.stats.energy < 10:
            self.show_toast("Too tired to play 💤")
            return
        self.stats.energy = max(0.0, self.stats.energy - 10.0)
        self.state = "HAPPY"
        SnackCatchGame(self.root, self.stats, self.on_minigame_end)

    def on_minigame_end(self):
        self.state = "IDLE"
        self.show_toast("Great game hehe")

    def quit_pet(self):
        self.stats.save()
        self.root.destroy()

    def open_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        xp_cap = self.stats.level * 50
        menu.add_command(label=f"{self.stats.name} • Lv.{self.stats.level} ({self.stats.xp}/{xp_cap} XP)", state="disabled")
        menu.add_command(label=f"Hunger: {int(self.stats.hunger)}%  |  Energy: {int(self.stats.energy)}%", state="disabled")
        menu.add_separator()
        menu.add_command(label="Feed Snack (+25 Hunger)", command=self.feed_action)
        menu.add_command(label="Play: Snack Catch (-10 Energy)", command=self.play_minigame)
        menu.add_command(label="Wake Up" if self.state == "SLEEP" else "Put to Sleep", command=self.toggle_sleep)
        menu.add_separator()
        menu.add_command(label="Save & Exit", command=self.quit_pet)
        menu.tk_popup(event.x_root, event.y_root)

    def stats_tick(self):
        self.stats.tick(self.state)

        # Auto-sleep if completely exhausted; wake up when fully rested
        if self.stats.energy <= 0 and self.state != "SLEEP":
            self.state = "SLEEP"
        elif self.stats.energy >= 100 and self.state == "SLEEP":
            self.state = "IDLE"
            self.show_toast("Fully rested!")

        # Auto-save every 15 seconds
        if self.frame % 150 == 0:
            self.stats.save()

        self.root.after(1000, self.stats_tick)

    def update_loop(self):
        self.frame += 1

        if not self.dragging and self.state not in ("HAPPY", "SLEEP"):
            if random.random() < 0.04:
                # Less likely to walk when tired
                choices = ["IDLE", "IDLE", "WALK"] if self.stats.energy < 30 else ["IDLE", "WALK", "WALK"]
                self.state = random.choice(choices)
                self.direction = random.choice([-1, 1])

            if self.state == "WALK":
                self.x += 5 * self.direction
                if self.x <= 10:
                    self.direction = 1
                elif self.x >= self.screen_w - self.width - 10:
                    self.direction = -1

        self.draw_pet()
        self.root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")
        self.root.after(100, self.update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    pet = DesktopPet(root)
    root.mainloop()