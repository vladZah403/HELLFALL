# HELLFALL

A fast first-person shooter in the spirit of the nineties, made with Godot 4.6.
All levels, art and sounds are original.

**Status:** early prototype, stage 1: one level to walk around in, a pistol,
stairs, an acid pit, doors, lifts and exploding canisters. No enemies yet.

## Controls

| | Keyboard and mouse | Phone |
|---|---|---|
| Walk | WASD | left half of the screen |
| Turn | mouse, left and right arrows | right half of the screen |
| Fire | left button, Ctrl | red button (drag it to turn while firing) |
| Open a door, call a lift | E, Space | door button |
| Walk slowly | Shift | a light push of the stick |
| Pause | Esc, P | top right corner |
| Full screen | F11 | |

There is no looking up and down: shots find the height of the target.

## Development

- Level: `python tools/make_dock.py` writes `data/levels/dock.json`
- Art and sounds: `python tools/make_art.py`, `python tools/make_sounds.py`
- Checks: `godot --headless --path . -s res://tools/check/level_check.gd`
  and `game_check.gd`
- Pictures of the views: `godot --path . -- --shots=DIR` (add `--touch` for the
  phone controls)

The font is Press Start 2P (SIL Open Font License, see `assets/fonts`).
