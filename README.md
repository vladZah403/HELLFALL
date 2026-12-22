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
- Walls, floors and pipes are height maps turned into colour, relief, roughness
  and glow: `python tools/make_walls.py` (`look FILE.png name ...` for a preview);
  the older flat pictures some of them start from: `python tools/make_art.py`
- Monsters, items and effects are sculpted in code and rendered to pixel sheets:
  `python tools/make_monsters.py`, `python tools/make_things.py`; `NAME_n.png`
  beside a sheet tells the lamps which way every pixel faces
- Arches, pillars, beams, pipes, lamps and the fan are built by the game round the
  plain grid of a level: `scripts/world/dressing.gd`; a level adds its own under
  `props` and `lights`
- Sounds and music: `python tools/make_sounds.py`, `python tools/make_music.py`;
  recordings of your own can take their place: `python tools/cut_sounds.py`
  (they stay in `assets/own`, outside the repository)
- Weapons in hand: `python tools/make_guns.py shotgun` renders one from its
  sculpture with the camera of `data/config.json`; `look shotgun FILE.png` is a quick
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
  that weapon through a shot, `--size=1920x1080` is exact on any desktop,
  `--view=hall,gallery` takes only these places and measures the frame rate,
  `--fight` puts a fight there, `--line=hunter,warden` monsters side by side
- To compare the parts of the look: `-- --look=light` (lamps only), `shapes` (and
  the built geometry), `all`; `--rows=540` is the height of the room's picture

The font is Press Start 2P (SIL Open Font License, see `assets/fonts`).
Everything else is original.
