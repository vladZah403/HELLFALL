class_name AirFlow
extends Flow
## The way to the player for whatever flies: over ledges, pits and slag, through
## any opening that is high enough.

const ROOM := 1.1


func _init(l: Level) -> void:
	super(l)
	_wet.fill(0)


func _hurts(_c: int) -> bool:
	return false


func passes(a: int, b: int) -> bool:
	if level.region[a] < 0 or level.region[b] < 0:
		return false
	for c: int in [a, b]:
		var m := level.regions[level.region[c]].mover
		if m and m.door:
			if (m.key != "" or m.secret or m.trap != "") and m.pos < m.far - 0.5:
				return false
			return true  # an ordinary door opens for it
	return minf(level.ceil_h[a], level.ceil_h[b]) - maxf(level.floor_h[a], level.floor_h[b]) > ROOM
