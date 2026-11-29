import tkinter as tk
import random

class SnackCatchGame:
    def __init__(self, parent, pet_stats, on_finish_callback):
        self.stats = pet_stats
        self.on_finish = on_finish_callback

        # Create a modal popup window
        self.win = tk.Toplevel(parent)
        self.win.title(f"{self.stats.name}'s Snack Catch!")
        self.win.resizable(False, False)
        self.win.attributes("-topmost", True)
        self.win.protocol("WM_DELETE_WINDOW", self.close_game)

        self.width = 320
        self.height = 380
        self.canvas = tk.Canvas(self.win, width=self.width, height=self.height, bg="#fff8f0", highlightthickness=0)
        self.canvas.pack()

        # Game state
        self.player_x = self.width // 2
        self.player_y = self.height - 42
        self.player_r = 22
        self.keys_pressed = set()
        self.items = []  # List of dicts: {x, y, speed, kind, icon, points}
        self.score = 0
        self.time_left = 20
        self.running = True
        self.spawn_counter = 0

        # Keyboard controls
        self.win.bind("<KeyPress>", self.key_down)
        self.win.bind("<KeyRelease>", self.key_up)
        self.win.focus_force()

        self.game_loop()
        self.countdown_timer()

    def key_down(self, event):
        self.keys_pressed.add(event.keysym.lower())

    def key_up(self, event):
        self.keys_pressed.discard(event.keysym.lower())

    def spawn_item(self):
        pool = [
            ("snack", "🍙", 10, 4.5),
            ("snack", "🍓", 15, 5.5),
            ("cake",  "🍰", 25, 6.8),
            ("spicy", "🌶️", -15, 6.0),
        ]
        kind, icon, points, speed = random.choices(pool, weights=[40, 30, 12, 18])[0]
        self.items.append({
            "x": random.randint(24, self.width - 24),
            "y": 36,
            "speed": speed,
            "kind": kind,
            "icon": icon,
            "points": points
        })

    def countdown_timer(self):
        if not self.running:
            return
        if self.time_left > 0:
            self.time_left -= 1
            self.win.after(1000, self.countdown_timer)
        else:
            self.end_game()

    def game_loop(self):
        if not self.running:
            return

        # Move player smoothly
        move_speed = 9
        if "left" in self.keys_pressed or "a" in self.keys_pressed:
            self.player_x = max(self.player_r + 6, self.player_x - move_speed)
        if "right" in self.keys_pressed or "d" in self.keys_pressed:
            self.player_x = min(self.width - self.player_r - 6, self.player_x + move_speed)

        # Spawn falling items periodically
        self.spawn_counter += 1
        if self.spawn_counter % 16 == 0:
            self.spawn_item()

        # Update falling items & check collisions
        remaining = []
        for item in self.items:
            item["y"] += item["speed"]
            dx = abs(item["x"] - self.player_x)
            dy = abs(item["y"] - self.player_y)

            if dx < (self.player_r + 12) and dy < (self.player_r + 12):
                self.score = max(0, self.score + item["points"])
            elif item["y"] < self.height + 20:
                remaining.append(item)
        self.items = remaining

        self.draw()
        self.win.after(30, self.game_loop)

    def draw(self):
        self.canvas.delete("all")

        # Header HUD
        self.canvas.create_rectangle(0, 0, self.width, 34, fill="#ffe4e1", outline="")
        self.canvas.create_text(14, 17, anchor="w", text=f"Score: {self.score}", font=("Segoe UI", 10, "bold"), fill="#333")
        self.canvas.create_text(self.width - 14, 17, anchor="e", text=f"Time: {self.time_left}s", font=("Segoe UI", 10, "bold"), fill="#d63384")

        # Floor line
        self.canvas.create_line(0, self.height - 18, self.width, self.height - 18, fill="#e0cfc1", width=3)

        # Player pet
        x, y, r = self.player_x, self.player_y, self.player_r
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="#ffb7c5", outline="#333", width=3)
        self.canvas.create_oval(x - 9, y - 5, x - 4, y + 1, fill="#333")
        self.canvas.create_oval(x + 4, y - 5, x + 9, y + 1, fill="#333")

        # Falling snacks
        for item in self.items:
            self.canvas.create_text(item["x"], item["y"], text=item["icon"], font=("Segoe UI Emoji", 18))

    def end_game(self):
        self.running = False
        earned_xp = max(5, self.score // 3)
        hunger_gain = min(30.0, self.score * 0.2)

        self.stats.hunger = min(100.0, self.stats.hunger + hunger_gain)
        leveled = self.stats.add_xp(earned_xp)

        # Show results screen inside the popup
        self.canvas.delete("all")
        self.canvas.create_text(self.width // 2, 110, text="TIME'S UP!", font=("Segoe UI", 18, "bold"), fill="#ff1493")
        self.canvas.create_text(self.width // 2, 155, text=f"Final Score: {self.score}", font=("Segoe UI", 13, "bold"), fill="#333")
        self.canvas.create_text(self.width // 2, 190, text=f"+{earned_xp} XP   |   +{int(hunger_gain)}% Hunger", font=("Segoe UI", 11), fill="#2e7d32")
        if leveled:
            self.canvas.create_text(self.width // 2, 222, text="★ LEVEL UP! ★", font=("Segoe UI", 12, "bold"), fill="#ff8c00")

        btn = tk.Button(self.win, text="Awesome!", font=("Segoe UI", 10, "bold"), bg="#ffb7c5", command=self.close_game)
        self.canvas.create_window(self.width // 2, 275, window=btn)

    def close_game(self):
        self.running = False
        self.win.destroy()
        self.on_finish()