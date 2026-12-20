# HELLFALL

A fast first-person shooter in the spirit of the nineties, made with Godot 4.6.
All levels, art and sounds are original.

**Status:** prototype, stage 2: one level from start to exit with four
monsters, four weapons, red and blue key cards, three secrets, lifts, an acid
pit and exploding canisters. No main menu or music yet.

## Controls

| | Keyboard and mouse | Phone |
|---|---|---|
| Walk | WASD | left half of the screen |
| Turn | mouse, left and right arrows | right half of the screen |
| Fire | left button, Ctrl | red button (drag it to turn while firing) |
| Choose a weapon | 1 to 4, wheel, Q | button with two arrows |
| Open a door, call a lift | E, Space | door button |
| Walk slowly | Shift | a light push of the stick |
| Pause | Esc, P | top right corner |
| Full screen | F11 | |

There is no looking up and down: shots find the height of the target.

## Development

- Level: `python tools/make_dock.py` writes `data/levels/dock.json`
- Walls and floors: `python tools/make_art.py`
- Monsters, weapons and items are sculpted in code and rendered to pixel
  sheets: `python tools/make_monsters.py`, `python tools/make_weapons.py`
- Sounds: `python tools/make_sounds.py`
- Balance: `data/enemies.json`, `data/weapons.json`, `data/items.json`
- Checks: `godot --headless --path . -s res://tools/check/level_check.gd`
  and `game_check.gd`
- Pictures of the views: `godot --path . -- --shots=DIR` (add `--touch` for the
  phone controls)

The font is Press Start 2P (SIL Open Font License, see `assets/fonts`).
