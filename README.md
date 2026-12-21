# HELLFALL

A fast first-person shooter in the spirit of the nineties, made with Godot 4.6.
All levels, art and sounds are original, except the shotgun model (see below).

**Status:** prototype, stage 6: a short campaign for the PC. Four levels (the
loading dock, the laboratories, the plateau under a storm sky, the foundry) with
their own look and music, a boss with three attacks, six monsters that also fight
each other (one flies, one blows up), five weapons and a blow with the gun, head
shots, key cards, switches, traps, 16 secrets, three skills, a mark and a best
time for every level and a map of what you have seen. The arena sends wave after
wave and remembers how far you got. Weapons carry over, and progress is saved between
levels and at checkpoints.

## Controls

| | Keyboard and mouse | Phone |
|---|---|---|
| Walk | WASD | left half of the screen |
| Look and aim | mouse (also up and down), left and right arrows | right half of the screen |
| Fire | left button, Ctrl | red button (drag it to turn while firing) |
| Hit with the gun | right button, F | |
| Choose a weapon | 1 to 5, wheel, Q | button with two arrows |
| Open a door, call a lift, pull a switch | E, Space | door button |
| Map | Tab, M | button with a folded sheet |
| Walk slowly | Shift | a light push of the stick |
| Pause | Esc, P | top right corner |
| Full screen | F11 | |

With the mouse a shot goes exactly where the crosshair is. With the arrow keys
or on a phone there is no looking up and down: a shot finds the height of the
target by itself.

## Development

- Levels: `python tools/make_dock.py`, `make_lab.py`, `make_plateau.py`,
  `make_forge.py`, `make_arena.py` write
  `data/levels/*.json`; their order is `LEVELS` in `scripts/game/main.gd`
- Walls and floors: `python tools/make_art.py`
- Monsters, weapons and items are sculpted in code and rendered to pixel
  sheets: `python tools/make_monsters.py`, `python tools/make_weapons.py`
- Sounds and music: `python tools/make_sounds.py`, `python tools/make_music.py`
- Weapons in hand: `python tools/make_guns.py rifle` renders one from its 3D
  model with the camera of `data/config.json`; `look rifle FILE.png` is a quick
  preview with guides, `icons` updates the panel, `fire` the flashes and cases
- Balance: `data/enemies.json`, `data/weapons.json`, `data/items.json`; sizes
  and times of the screen: `data/config.json`
- Checks: `godot --headless --path . -s res://tools/check/level_check.gd`
  and `game_check.gd` (`-- --part=1` to `4` run side by side)
- What a step of the game costs: `tools/check/speed_check.gd`
- A bot that plays a level from start to exit:
  `godot --headless --path . -s res://tools/check/play_check.gd -- --level=1 --skill=1`
  It dies like a player does; `--level=3 --duels=5` fights only the boss and
  prints how often it wins
- A film of the bot at play with a weapon: `python tools/film.py GODOT OUT.mp4
  --gun=rifle --level=2 --from=11 --seconds=10` (needs `pip install av`)
- Pictures of a level: `godot --path . -- --shots=DIR --level=1` or
  `--arena` (add `--touch` for the phone controls); `--gun=rifle` takes only
  that weapon through a shot, `--size=1920x1080` is exact on any desktop

The font is Press Start 2P (SIL Open Font License, see `assets/fonts`).
The shotgun, the lance and the launcher in hand are still the older pictures:
`godot --path . -s res://tools/render_guns.gd` renders them, then
`python tools/make_weapons.py` adds the outline and the muzzle flash. The
shotgun model is "LowPoly Shotguns Pixel Texture" by Juan Villegas
(https://juan-villegas.itch.io/lowpoly-shotguns-pixel-texture, see
`assets/models/CREDITS.md`); the other guns are built in that script from
simple shapes. Everything else is original.
