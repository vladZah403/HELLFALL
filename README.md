# HELLFALL

A fast first-person shooter in the spirit of the nineties, made with Godot 4.6.
The levels, the monsters and the sounds in this repository are made for the game;
what comes from others (the hands, the lurker, the font) is named in [CREDITS.md](CREDITS.md).

**Status:** prototype, a short campaign for the PC. Seven levels (the
loading dock, the laboratories, the plateau under a storm sky, the foundry, the
cathedral of flesh, the ice mine, Hell) with their own look, three bosses with several attacks each, eleven
monsters that also fight each other (one flies, one blows up, one hides behind a
shield, one calls the dead back), five weapons that fire in two ways each, a dash,
a cutter that gives health back, rage, shield and double damage for a while, head
shots, key cards, switches, traps, 35 secrets, three skills, a mark and a best
time for every level and a map of what you have seen. The arena sends wave after
wave and remembers how far you got. Weapons carry over, and progress is saved between
levels and at checkpoints.

Every boss has a trick that can be turned against it: lead the warden into a pillar,
shoot the bishop to bring the light back, leave the floor that cracks. Who wins may
play again with all weapons (new game+, up to five rounds): enemies take more, more of
them are elite, and they stand in other places.

## Download

[HELLFALL.exe for Windows](https://github.com/vladZah403/HELLFALL/releases/latest/download/HELLFALL.exe), nothing to install.
The trailer and more about the game: [vladzah403.github.io/HELLFALL](https://vladzah403.github.io/HELLFALL/).

## Controls

| | Keyboard and mouse | Phone |
|---|---|---|
| Walk | WASD | left half of the screen |
| Look and aim | mouse (also up and down), left and right arrows | right half of the screen |
| Fire | left button, Ctrl | red button (drag it to turn while firing) |
| Second way to fire: burst, both barrels, sniper shot, chain lightning, cluster | right button | |
| Hit with the gun; a cutter for whoever is nearly dead (gives health back) | F | |
| Jump | Space | |
| Dash | Shift | |
| Choose a weapon | 1 to 6, wheel, Q | button with two arrows |
| Open a door, call a lift, pull a switch, use a station | E | door button |
| Map | Tab, M | button with a folded sheet |
| Walk slowly | C | a light push of the stick |
| Look at the weapon | R | |
| Pause | Esc, P | top right corner |
| Full screen | F11 | |

These are the keys to begin with; the options let you choose your own, and also the
crosshair and how much blood there is.

With the mouse a shot goes exactly where the crosshair is. With the arrow keys
or on a phone there is no looking up and down: a shot finds the height of the
target by itself.

## Development

- Levels: `python tools/make_dock.py`, `make_lab.py`, `make_plateau.py`,
  `make_forge.py`, `make_cathedral.py`, `make_arena.py` write
  `data/levels/*.json`; their order is `LEVELS` in `scripts/game/main.gd`
- Walls, floors and pipes are height maps turned into colour, relief, roughness
  and glow: `python tools/make_walls.py` (`look FILE.png name ...` for a preview);
  the older flat pictures some of them start from: `python tools/make_art.py`
- Monsters, items and effects are sculpted in code and rendered to pixel sheets:
  `python tools/make_monsters.py`, `python tools/make_things.py`; `NAME_n.png`
  beside a sheet tells the lamps which way every pixel faces
- Seven monsters have bones (`tools/bones.py`): a pose says where hips, feet, hands and
  head are, the joints between them follow; shapes and movements are in `tools/figures.py`.
  To look at a movement: `python tools/figures.py FILE.png hunter --only=walk,death
  --yaw=0,45,90` (`--fine=2 --sharp=2` as in the game); how long the steps are and how
  fast they fall: `stride` and `fall` in `data/enemies.json`
- Arches, pillars, beams, pipes, lamps and the fan are built by the game round the
  plain grid of a level: `scripts/world/dressing.gd`; a level adds its own under
  `props` and `lights`, `tools/level_kit.py` has the colours of the lamps and short
  ways to write traces of blood, torn cables and alarm lamps
- Light: `scripts/world/lamps.gd` hangs a lamp under every light of a ceiling, over
  doors, at slag, acid and furnaces, and a sun under the open sky; where a room stays
  dark, small lamps appear on its walls. Every room is a
  layer of its own, so no lamp shines through a wall. The game draws with Forward+;
  phones, browsers and a computer without Vulkan get the Compatibility renderer
- Sounds and music: `python tools/make_sounds.py`, `python tools/make_music.py`;
  free recordings (CC0, `assets/free/CREDITS.md`) stand before them: `python tools/free_sounds.py`;
  recordings of your own before both: `python tools/cut_sounds.py`.
  Halls hum and echo, wind blows under the open sky, acid boils beside you, steps
  sound like the floor; how loud: `data/config.json`, "air"
  (they stay in `assets/own`, outside the repository)
- Weapons in hand: `python tools/make_guns.py shotgun` renders one from its
  sculpture with the camera of `data/config.json`; `look shotgun FILE.png` is a quick
  preview with guides, `icons` updates the panel, `fire` the flashes and cases
- What stands about and breaks, burns, heals or hangs: `data/objects.json`, `scripts/game/thing.gd`;
  plates that throw one up are cells of a level with `throw`
- Things near the player are bodies of small cubes made from the same sculptures:
  `python tools/make_solids.py [name ...]` writes `data/solids`; further than 13 m their pictures are shown
- Weapons in the light of the room: `python tools/make_arms.py pistol` bakes one from
  `tools/heavy.py` with the hands of `tools/hands.py`; metal, wear and glints: `shaders/arms.gdshader`
- The panel and the buttons of the menu: `python tools/make_ui.py panel`; the picture behind it: `splash`
- The second way of a weapon: `alt` in `data/weapons.json`; how it is handled between shots, looked at (R) and
  hangs behind the player: "handling" in `data/config.json`
- A new monster: a figure and its moves in `tools/figures.py`, numbers in `data/enemies.json`: `shield` takes shots
  from the front, `calls` raises the dead (`scripts/game/caller.gd`), `attacks` and `odds` make a boss
- What is inside the monsters and the pieces they fly into: `tools/bodies/gore.gd` (Godot, see its head) after a new body
- Ambushes (the light fails, monsters come in behind the player): `data/ambushes.json`; three
  challenges for each level: `data/challenges.json`; what a new player is told:
  `scripts/game/lessons.gd`. `--shots=DIR --level=2 --view=hub --end` takes pictures of them all
- The workshop between the levels: prices, steps and what brings scrap in `data/workshop.json`
- Chains (`chain`) and lamps on rods (`shade`) swing, `swing` moves the light of a lamp, too
- Balance: `data/enemies.json`, `data/weapons.json`, `data/items.json`; sizes
  and times of the screen: `data/config.json`
- Checks, all by `bash tools/check/run.sh` (Git Bash; without a word it lists them):
  `checks` the levels and the rules; `bots 111 432` a bot plays from start to exit and
  dies like a player does (level, skill, seed; `all` makes 75 runs); `pace 1 --gun=rifle`
  how evenly the pictures of a real fight come at 1080p; `light 2` how bright the rooms of
  a level are; `shots`, `film` pictures and films as below; `exe NAME` a build from a
  clean copy of the last commit
- The scripts behind them are in `tools/check`; `speed_check.gd` tells what a step of the
  game costs, `play_check.gd -- --level=4 --duels=5` fights only the boss and prints how
  often it wins
- A film of the bot at play with a weapon: `python tools/film.py GODOT OUT.mp4
  --gun=rifle --level=2 --from=11 --seconds=10` (needs `pip install av`)
- Pictures of a level: `godot --path . -- --shots=DIR --level=1` or
  `--arena` (add `--touch` for the phone controls); `--gun=rifle` takes only
  that weapon through a shot, `--size=1920x1080` is exact on any desktop,
  `--view=hall,gallery` takes only these places (or `"x;z;degrees"`, a fourth number looks so many degrees down) and measures the
  frame rate,
  `--fight` puts a fight there, `--line=warden,hunter:wind,brute:dead` monsters side by
  side, resting or as told (`wind strike pain dead dead2`),
  `--blow=hunter --far=3` shows step by step how one of them strikes
- To compare the parts of the look: `-- --look=light` (lamps only), `shapes` (and
  the built geometry), `all`; `--rows=540` is the height of the room's picture

The hands in the pictures of the weapons are made from a model by DJMaesen, CC BY 4.0: see
[CREDITS.md](CREDITS.md). `tools/hands.py` lays them on a weapon, `python tools/make_arms.py
shotgun` renders it.

The font is Press Start 2P (SIL Open Font License, see `assets/fonts`).
