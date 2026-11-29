import json
import os

SAVE_FILE = "save_data.json"

class PetStats:
    def __init__(self):
        self.name = "Mochi"
        self.level = 1
        self.xp = 0
        self.hunger = 85.0   # 100 = full, 0 = starving
        self.energy = 90.0   # 100 = fully rested, 0 = exhausted
        self.load()

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.name = data.get("name", self.name)
                self.level = data.get("level", self.level)
                self.xp = data.get("xp", self.xp)
                self.hunger = float(data.get("hunger", self.hunger))
                self.energy = float(data.get("energy", self.energy))
            except (json.JSONDecodeError, IOError):
                pass  # Fallback to defaults if file is corrupted

    def save(self):
        data = {
            "name": self.name,
            "level": self.level,
            "xp": self.xp,
            "hunger": round(self.hunger, 2),
            "energy": round(self.energy, 2),
        }
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def add_xp(self, amount):
        self.xp += amount
        leveled_up = False
        while self.xp >= self.level * 50:
            self.xp -= self.level * 50
            self.level += 1
            leveled_up = True
        self.save()
        return leveled_up

    def feed(self):
        self.hunger = min(100.0, self.hunger + 25.0)
        self.energy = min(100.0, self.energy + 5.0)
        return self.add_xp(15)

    def tick(self, state):
        """Called once per second to update real-time needs."""
        if state == "SLEEP":
            self.energy = min(100.0, self.energy + 2.5)
            self.hunger = max(0.0, self.hunger - 0.15)
        else:
            energy_drain = 0.6 if state == "WALK" else 0.25
            self.energy = max(0.0, self.energy - energy_drain)
            self.hunger = max(0.0, self.hunger - 0.35)

    def get_speech_bubble(self, state):
        if state == "SLEEP":
            return None
        if self.hunger <= 30:
            return "I'm hungry! 🍙"
        if self.energy <= 25:
            return "So sleepy... 💤"
        return None