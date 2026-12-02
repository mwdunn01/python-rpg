# python-rpg

A 2D turn-based RPG built from scratch using Python and Pygame. Battle your way through 10 unique bosses, earn coins in endless arena fights, and upgrade your character's stats in the shop.

## Features
* **Boss Campaign:** Progress through 10 escalating boss battles with scaling health, damage, and healing.
* **Arena Mode:** Fight randomized opponents with dynamically loaded names and sprites to farm currency.
* **Turn-Based Combat System:** Manage health and stamina across four tactical actions (Attack, Dodge, Heal, and Recharge Stamina) against AI opponents.
* **Upgrade Shop:** Spend earned coins to level up your Armor, Healing Power, and Weapon damage up to Level 10.
* **Persistent Save Data:** Automatically saves and loads your level, currency, and upgrade stats locally using `gamesave.json`.

## Controls
* **Menus & Shop:** Mouse click to select modes, purchase upgrades, and navigate screens.
* **In-Battle Actions:**
  * `1` – Attack (costs 20 stamina)
  * `2` – Attempt Dodge (costs 10 stamina)
  * `3` – Heal
  * `4` – Recharge Stamina (+30 stamina)

## How to Run
1. Make sure you have Python 3 installed on your machine.
2. Install the Pygame library:
   ```bash
   pip install pygame
   ```
3. Clone or download this repository, ensuring all `.png`, `.ttf`, and `.txt` asset files remain in the same directory as `main.py`.
4. Run the game:
   ```bash
   python main.py
   ```
*(Note: Progress saves automatically when you close the game from the Main Menu.)*
