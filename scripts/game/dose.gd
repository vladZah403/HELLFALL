class_name Dose
extends Entry
## In the cage at the end of the laboratories: he takes the syringe, and hears the echo for the first time. The game stands still
## meanwhile. A first version: the flask, the syringe and the veins on his hand have no models yet, only words, sounds and light.

const LONG := 20.0
const TURN := 1.5  # seconds until he looks at the table
const TABLE := -90.0  # degrees
const PRICK := 8.0
const KNOCKS := [11.5, 12.6, 13.7]
const FIRST := 15.0  # the echo
const DARK := 19.0
const SAYS := [  # [from, to, who, what, colour]
	[4.2, 7.6, "ДИСПЕТЧЕР", "Цирит безопасен. Мы проверяли.", "8fdcff"],
	[19.0, 20.0, "", "", "8ea4ff"],  # the key, see words()
]
const DOSE := 15.0  # of cyrite; the echo adds its own
const FIGURES := ["shooter", "hunter", "crawler", "shooter", "brute", "hunter", "shooter", "crawler", "hunter"]

var blue := 0.0  # the edges of the view, 0 to 1
var _b: Battle
var _from: Array
var _said := {}


static func begin(b: Battle) -> Dose:
	var d := Dose.new()
	d._b = b
	d._p = b.player
	d._from = [b.player.pos, b.player.angle, b.player.pitch]
	return d


func tick(dt: float) -> void:
	_t += dt
	var k := smoothstep(0.0, TURN, _t)
	var breath := sin(_t * 1.7) * 0.012
	_p.angle = lerp_angle(_from[1], deg_to_rad(TABLE), k)
	var up := -0.42 if _t < 14.6 else 0.0  # at his hand, then ahead
	_p.pitch = lerpf(_p.pitch, up + breath, 1.0 - exp(-3.0 * dt)) if _t > 0.2 else _from[2]
	if _once("prick", PRICK):
		_b.sounds.play("click", 0.0, 1.5)
		_b.sounds.play("heart", 0.0, 0.8)
	if _once("heart", PRICK + 1.4):
		_b.sounds.play("heart", 0.0, 0.65)
	for at: float in KNOCKS:
		if _once("knock%.1f" % at, at):
			_b.sounds.play("far_clank", 1.0, 0.7)
	var knock := 0.0
	for at: float in KNOCKS:
		knock = maxf(knock, 1.0 - absf(_t - at - 0.1) * 4.0)
	blue = 0.0 if _t < PRICK else smoothstep(PRICK, PRICK + 2.0, _t) * (0.55 + 0.45 * maxf(0.0, knock)) * (1.0 - smoothstep(DARK, LONG, _t))
	if _once("echo", FIRST):
		_b.echo.figures(FIGURES, _p.pos)
		_b.sounds.play("heart", 0.0, 0.5)
	if _said.has("echo"):
		_b.echo.fade(minf(_t - FIRST, DARK - _t))
	if _t >= LONG:
		stop()


## Also when the player does not want to see it: he has taken it all the same.
func stop() -> void:
	if over:
		return
	over = true
	blue = 0.0
	_b.echo.hide_all()
	_p.pitch = 0.0
	_p.cyrite.open = true
	_p.cyrite.add(DOSE)
	_b.dose_due = false


func words() -> Array:
	for s: Array in SAYS:
		if _t >= s[0] and _t < s[1]:
			return [s[2], s[3] if s[3] != "" else "%s: ЭХО" % Keys.title("echo"), Color(s[4])]
	return []


func _once(what: String, at: float) -> bool:
	if _t < at or _said.has(what):
		return false
	_said[what] = true
	return true
