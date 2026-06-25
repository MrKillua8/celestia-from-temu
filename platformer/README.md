# 🔥 Flame Runner — 2D Platformer

A Celeste-inspired pixel-art platformer in **pure Python + Pygame**.

---

## 📁 Project Structure

```
platformer/
├── main.py                  ← Entry point
├── level_editor.py          ← Visual CSV map editor
├── requirements.txt
├── save.json                ← Auto-generated save file
│
├── assets/
│   ├── maps/
│   │   ├── level_01.csv     ← Level files (add as many as you want)
│   │   └── level_02.csv
│   └── sprites/
│       ├── player_normal.png   ← Blue flame/drop sprite  (your image-38.png)
│       ├── player_dash.png     ← Blue ball sprite         (your eyudQI.png)
│       ├── tile_solid.png      ← (optional) solid tile texture
│       └── tile_platform.png   ← (optional) one-way platform texture
│
└── scripts/
    ├── constants.py    ← All tunable values (speed, jump, dash…)
    ├── game.py         ← Main game loop & state machine
    ├── menu.py         ← Main menu / settings / credits screens
    ├── player.py       ← Player movement, dash, double jump, particles
    ├── tilemap.py      ← CSV loader & tile renderer
    ├── hud.py          ← Timer, level label, death/clear overlays
    ├── assets.py       ← Image loader
    └── save_system.py  ← JSON save/load, best times
```

---

## 🚀 Setup

```bash
# 1. Install Python 3.10+  and pip
# 2. Install Pygame
pip install -r requirements.txt

# 3. Copy your sprites into assets/sprites/
#    player_normal.png  ←  your drop/flame image
#    player_dash.png    ←  your ball/dash image

# 4. Run the game
python main.py
```

---

## 🎮 Controls

| Action        | Keys                          |
|---------------|-------------------------------|
| Move          | `A` / `D`  or  `← →`         |
| Jump          | `Space` / `W` / `Z` / `↑`    |
| Double Jump   | Press Jump again in mid-air   |
| Dash (8-dir)  | `Shift` or `X`                |
| Retry         | `R` (on death / timeout)      |
| Menu          | `M` or `Esc`                  |
| Next level    | `Enter` / `N` (on clear)      |

---

## 🗺️ Adding Your Maps (CSV)

Each level is a CSV file:  `assets/maps/level_XX.csv`

### Tile IDs

| ID | Meaning                         |
|----|---------------------------------|
| 0  | Air (empty)                     |
| 1  | **Solid** block (collides all)  |
| 2  | **Platform** (one-way, top only)|
| 3  | **Goal** (reach to finish)      |
| 4  | **Spike** (instant death)       |
| 9  | **Spawn** point (place once)    |

### Using the Level Editor

```bash
python level_editor.py 1     # edit level_01.csv
python level_editor.py 3     # edit level_03.csv (creates if missing)
```

**Editor controls:**
- Left-click → place tile
- Right-click → erase
- Keys `1 2 3 4 9 0` → select tile type
- `S` → save CSV
- Arrow keys / WASD → scroll view

### Using Your Background Screenshots as Reference

Your map screenshots (the cave / night tiles) are 5×4 and 4×4 grids of level screens.
To convert them into playable levels:

1. Open the editor: `python level_editor.py 1`
2. Recreate the platform shapes using tile type `1`
3. Add a `9` spawn and a `3` goal
4. Press `S` to save

---

## ⚙️ Tweaking the Game Feel

Edit `scripts/constants.py`:

```python
GRAVITY         = 0.6     # increase → heavier
JUMP_FORCE      = -13     # more negative → higher jump
DOUBLE_JUMP_FORCE = -11
WALK_SPEED      = 4
DASH_SPEED      = 12      # how fast the dash is
DASH_DURATION   = 12      # frames the dash lasts
DASH_COOLDOWN   = 40      # frames before next dash
LEVEL_TIME      = 60      # seconds per level
```

---

## 💾 Save System

`save.json` is auto-created and tracks:
- Current level
- Unlocked levels  
- Best time (seconds remaining) per level

---

## 🔧 VS Code Tips

1. Install the **Python** extension
2. Set interpreter to your Python 3.10+ env
3. Press **F5** → select "Python File" to run `main.py`
4. Or open a terminal and run `python main.py`

Recommended `.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Run Game",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/main.py",
      "console": "integratedTerminal"
    },
    {
      "name": "Level Editor",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/level_editor.py",
      "args": ["1"],
      "console": "integratedTerminal"
    }
  ]
}
```
