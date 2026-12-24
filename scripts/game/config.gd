class_name Config
extends RefCounted
## Sizes and times that are tuned by hand: data/config.json, a section for each part of the game.
##
## hud: the plate, in parts of the view's height; how long the numbers of the weapons stay.
## gun: the screen counted in `rows` pixels of a weapon's picture. tools/make_guns.py reads the camera
##   here: canvas (left, top from the crosshair, width, height), focal (the view of the level has 288:
##   the more, the flatter a weapon looks), the place of the muzzle in parts of a 16:9 screen, degrees
##   turned to the left, metres to the muzzle; `own` changes these for one weapon. The hud reads the rest:
##   recoil (for each weapon: pixels back along the barrel, seconds to return), the flash, the cartridge
##   case (pixels a second, right and up); change: seconds to lower a weapon, as long to raise the next.
##   How long the flash burns is the first of the weapon's `times` in data/weapons.json.
## arms: weapons that hang in the room and are lit by its lamps (scripts/game/arms.gd): `weapons` lists them. The camera as
##   under gun, in pixels of the room's picture; `own` also has a `pose` (degrees: yaw, pitch, roll). `power` of the lamps on it,
##   `rim` of light on its outline, `shine` of its metal, `mirror_power`: how much of the room steel mirrors, `bare_light`: how much plain light it gives back, `worn` edges, `fire`: the flash of the shot on it; flash, case, recoil as under gun.
## saw: the cutter. It is drawn for a wounded one within `reach` metres, held `hold` metres before the player; seconds in all,
##   until it `bites`, until the body `parts`; where it comes `from`, `start`s and `end`s its cut (pixels), how it `shake`s and
##   `spin`s; `skin`: what of the disc is farther off than this is in the body, as it bites and when it is in (metres; it is 0.73 to 0.56 off), so far down it `aims` (pixels, least and most); `walk`: how fast the player still is; `glow` of the sparks on it, `power` and `shine` as under arms.
## fight: what is hit is pale for so many seconds, so far on the way to white. `attackers`: so many monsters at a time
##   press the player, for each skill; `between` two blows at least so many seconds; who waits goes round the player at
##   `circle` of its speed, who has struck gets back at `back_off` of it, who finds no way to the player walks up and
##   down as near as it gets at `prowl` of it. Before a blow a monster draws back by so many metres, rises by a share
##   of its height and its fire burns up by `heat`; then it comes forward by `thrust`. A hit makes it `sway` by so many
##   metres for a point of damage, `sway_most` at most, and pushes it back by `shove` metres a second for a point, both
##   divided by its `mass` in data/enemies.json. One with `gore` there shows wounds from the share `wounded` of its health
##   down; a weapon that `cuts` (metres, data/weapons.json) and kills cuts it in two: the upper part flies off (`cut_throw`:
##   metres a second along the shot, up) and turns over, `cut_spin` pictures a second.
## look: `rows` of the room's picture, `shapes` built round the level, `extras` in the air; `exposure`; `fog` for each
##   metre, how much of the lamps' light hangs in it, how thick the `haze` (and the fog of a `blizzard` or a `squall`) under the open sky is; `bloom`; `contrast`,
##   `colour` and `vignette` of the finished picture; how strong the shine round a lamp (`halo`), a cone of light
##   (`beam`) and `smoke` are; the size of the weapon, how dark it can get at least and how much of the room's colour it
##   loses; how strong the light is: `lamps` for each kind of level, `flashes`, `near` the player, what is everywhere
##   (`faint`, and `night`, which is violet, for each kind of level; `sky_light` times as much under the sky), the low
##   `sun` there and the lightning (`storm`); how many lamps may throw shadows.
## music: which song of assets/own (tools/cut_sounds.py) plays in the fights of a level, by the level's music;
##   of a song: seconds of a phrase, it always starts with one; where it goes on after its end.
## air: how loud the hum of a place (`bed`), the `wind` under the sky and a `liquid` beside the player are; how much
##   of it is gone in a fight (`give_way`); every so many seconds a sound from so `far`; a room of `small` cubic metres
##   has the first `echo` and `room`, one of `huge` the last (see AudioEffectReverb: wet, room_size).
## crosshair: in pixels of the hud.

static var _all := {}


static func of(section: String) -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/config.json"))
	return _all[section]


static var _shop := {}


## data/workshop.json. `prices` of the three steps; what `scrap` a kill, an elite one (times), a boss and a secret bring;
## `kinds` of tuning: how much `each` step changes (a share, with `plus` it is added); which of them every weapon takes.
static func shop() -> Dictionary:
	if _shop.is_empty():
		_shop = JSON.parse_string(FileAccess.get_file_as_string("res://data/workshop.json"))
	return _shop
