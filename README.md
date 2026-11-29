# Virtual Desktop Pet 🐾

A lightweight, transparent, always-on-top desktop pet built with Python and `Tkinter`. Your companion wanders along your Windows taskbar, communicates through speech bubbles, tracks real-time Tamagotchi needs, and levels up through interactions and a built-in arcade mini-game.

## ✨ Features
* **Transparent & Always-On-Top Window:** Uses `Tkinter` chroma-key transparency (`-transparentcolor`) and frameless window attributes to sit naturally above your taskbar without blocking your workflow.
* **Tamagotchi Needs & Speech Bubbles:** Real-time **Hunger** and **Energy** meters slowly drain while awake, recharge during sleep, and trigger speech bubbles when your pet gets hungry or tired.
* **Persistent Save System:** Automatically saves your pet's level, XP, hunger, and energy to `save_data.json` so progress carries over between sessions.
* **Snack Catch Mini-Game:** Launch a 20-second popup arcade game from the right-click menu—use `Left`/`Right` arrow keys (or `A`/`D`) to catch falling snacks (`🍙`, `🍓`, `🍰`) while dodging spicy peppers (`🌶️`) for bonus XP and hunger recovery.
* **One-Click Windows Launcher:** Includes `Launch_Pet.bat` using `pythonw` so you can launch your pet silently without keeping a terminal window open.

## 🗂️ Project Structure
```text
Virtual-Pet/
├── assets/            # Optional folder for custom sprite art
├── src/
│   ├── main.py        # Transparent window setup, state machine, and UI loop
│   ├── pet.py         # Tamagotchi stats, decay timers, and JSON persistence
│   └── minigames.py   # "Snack Catch" popup mini-game
├── Launch_Pet.bat     # Silent Windows launcher script
├── requirements.txt   # Project dependencies
└── README.md