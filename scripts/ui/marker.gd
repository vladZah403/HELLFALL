class_name Marker
extends Control
## F9 in the test mode: "here is something wrong". The picture, the exact place and the thing under the crosshair go into
## a folder beside the game, a line for a note opens, Enter goes on. tools/marks.py reads them.

signal closed(text: String)

const NEAR := 2.5  # metres round the place looked at
const REACH := 80.0

var folder := ""
var _line := LineEdit.new()
var _what := ""
var _id := ""
var _found := {}


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false
	if folder == "":
		folder = beside("marks")
	_line.max_length = 200
	_line.context_menu_enabled = false
	_line.add_theme_font_override("font", Hud.FONT)
	for look: String in ["normal", "focus"]:
		var box := StyleBoxFlat.new()
		box.bg_color = Color("123a48")
		box.set_content_margin_all(6)
		_line.add_theme_stylebox_override(look, box)
	add_child(_line)
	_line.text_submitted.connect(func(text: String) -> void: finish(text))


## A folder beside the game.
static func beside(what: String) -> String:
	return OS.get_executable_path().get_base_dir().path_join(what) if OS.has_feature("template") else ProjectSettings.globalize_path("res://export/windows/" + what)


## `picture` as the player saw it. False: it could not be written.
func open(b: Battle, camera: Camera3D, where: String, picture: Image) -> bool:
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return false
	_id = "%03d" % _next()
	_found = look(b, camera)
	_found["mark"] = int(_id)
	_found["when"] = Time.get_datetime_string_from_system(false, true)
	_found["game"] = OS.get_executable_path().get_file()
	_found["level"] = where
	_found["skill"] = b.skill
	_found["note"] = ""
	if picture and picture.save_png(_path("png")) != OK:
		return false
	if not _write():
		return false
	var thing: Dictionary = _found.get("thing", {})
	_what = "%s  %.1f М" % [String(thing.get("id", _found["surface"])).to_upper(), _found["far"]]
	visible = true
	_line.text = ""
	_place()
	_line.grab_focus()
	queue_redraw()
	return true


## The note is done.
func finish(text: String) -> void:
	_found["note"] = text.strip_edges()
	var kept := _write()
	_shut("МЕТКА %d СОХРАНЕНА" % int(_id) if kept else "МЕТКА НЕ ЗАПИСАНА")


## It was a mistake: only what this mark has just written goes.
func drop() -> void:
	for kind: String in ["png", "json"]:
		if FileAccess.file_exists(_path(kind)):
			DirAccess.remove_absolute(_path(kind))
	_shut("МЕТКА УБРАНА")


func _shut(text: String) -> void:
	_line.release_focus()
	visible = false
	closed.emit(text)


func _path(kind: String) -> String:
	return folder.path_join("mark_%s.%s" % [_id, kind])


## No number comes twice, not even when the old ones have been put away.
func _next() -> int:
	var last := 0
	for dir: String in [folder, folder.path_join("done")]:
		if DirAccess.dir_exists_absolute(dir):
			for f in DirAccess.get_files_at(dir):
				if f.begins_with("mark_"):
					last = maxi(last, int(f.get_basename().trim_prefix("mark_")))
	return last + 1


func _write() -> bool:
	var f := FileAccess.open(_path("json"), FileAccess.WRITE)
	if not f:
		return false
	f.store_string(JSON.stringify(_found, "  ", false))
	return true


# ---------- what is there ----------

## What the crosshair is on: [how far, a thing or null, else which picture of the walls, all things].
static func under(b: Battle, camera: Camera3D) -> Array:
	var from := camera.global_position
	var dir := -camera.global_basis.z
	var far := REACH
	var surface := "nothing"
	var wall := b.level.ray(from, dir, REACH)
	if not wall.is_empty():
		far = wall["t"]
		surface = wall["what"]
	var thing: Billboard = null
	var all: Array[Billboard] = []
	all.append_array(b.canisters)
	all.append_array(b.scenery)
	all.append_array(b.enemies)
	all.append_array(b.pickups)
	for one in all:
		if one.is_visible_in_tree():
			var t := _touches(one, from, dir)
			if t < far:
				far = t
				thing = one
	return [far, thing, surface, all]


## Everything to find the place again: {view, player, at, surface, far, thing, things, props}.
static func look(b: Battle, camera: Camera3D) -> Dictionary:
	var from := camera.global_position
	var dir := -camera.global_basis.z
	var p := b.player
	var up := b.level.deck > 0 and b.level.cell_at(p.pos) >= b.level.deck
	var view := "%.2f;%.2f;%.1f;%.1f" % [p.pos.x, p.pos.z, rad_to_deg(p.angle), -rad_to_deg(p.pitch)]
	var out := {"view": view + (";1" if up else ""), "player": _v(p.pos)}  # as `run.sh shots "--view=..."` takes it
	var seen := under(b, camera)
	var far: float = seen[0]
	var thing: Billboard = seen[1]
	var surface: String = seen[2]
	var all: Array[Billboard] = seen[3]
	for tex: String in b.view._mats:  # the walls and all that is built onto them have one picture for each mesh
		b.view._mats[tex].set_meta("tex", tex)
	for node in b.view.get_children():
		if node is MeshInstance3D and node.mesh:
			var t := _meets(node, from, dir)
			if t < far + (-0.05 if thing else 0.02):
				far = minf(t, far)
				thing = null  # hidden behind what is built onto the walls
				var mat: Material = node.get_active_material(0)
				surface = String(mat.get_meta("tex")) if mat and mat.has_meta("tex") else surface
	var at := from + dir * far
	out["at"] = _v(at)
	out["far"] = snappedf(far, 0.01)
	out["surface"] = surface
	if thing:
		out["thing"] = _tell(thing)
	var close := all.filter(func(one: Billboard) -> bool: return one != thing and one.global_position.distance_to(at) < NEAR)
	close.sort_custom(func(m: Billboard, n: Billboard) -> bool: return m.global_position.distance_squared_to(at) < n.global_position.distance_squared_to(at))
	out["things"] = close.slice(0, 8).map(_tell)
	out["props"] = b.level.props.filter(func(d: Dictionary) -> bool:
		return d.get("at") is Array and d["at"].size() == 3 and Vector3(d["at"][0], d["at"][1], d["at"][2]).distance_to(at) < NEAR).slice(0, 8)
	return out


static func _tell(one: Billboard) -> Dictionary:
	var id: Variant = one.get("id")
	return {"id": id if id else "canister", "at": _v(one.global_position)}


static func _v(p: Vector3) -> Array:
	return [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)]


## How far away the ray meets a thing: its model if it has one, else the cylinder that shots meet.
static func _touches(one: Billboard, from: Vector3, dir: Vector3) -> float:
	if one.solid:
		return _meets(one.solid, from, dir)
	var wide := 0.35
	var tall := 1.0
	if one is Target:
		wide = maxf(one.radius, 0.2)
		tall = maxf(one.height, 0.3)
	var box := AABB(one.global_position - Vector3(wide, 0, wide), Vector3(wide * 2, tall, wide * 2))
	var hit: Variant = box.intersects_ray(from, dir)
	return from.distance_to(hit) if hit != null and not box.has_point(from) else INF


static func _meets(node: MeshInstance3D, from: Vector3, dir: Vector3) -> float:
	var back := node.global_transform.affine_inverse()
	var a := back * from
	var way := (back.basis * dir).normalized()
	var box := node.mesh.get_aabb().grow(0.01)
	if not box.has_point(a) and box.intersects_ray(a, way) == null:
		return INF
	var net := node.mesh.generate_triangle_mesh()
	var hit := net.intersect_ray(a, way) if net else {}
	return from.distance_to(node.global_transform * (hit["position"] as Vector3)) if not hit.is_empty() else INF


# ---------- the panel ----------

func _k() -> int:
	return clampi(int(size.x / Hud.WIDTH), 1, maxi(1, floori(size.y / 260.0)))


func _box() -> Rect2:
	var wide := Vector2(340, 62) * _k()
	return Rect2(Vector2((size.x - wide.x) / 2, size.y - wide.y - 24 * _k()).round(), wide)


func _place() -> void:
	var k := _k()
	_line.add_theme_font_size_override("font_size", 8 * k)
	_line.position = _box().position + Vector2(10, 22) * k
	_line.size = Vector2(320, 18) * k


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and is_node_ready():
		_place()


func _draw() -> void:
	var k := _k()
	var box := _box()
	draw_rect(box.grow(2 * k), Color("59646b"))
	draw_rect(box, Color("0a1216"))
	for line: Array in [["МЕТКА %d: %s" % [int(_id), _what], 15, "c8f2ff"], ["ENTER СОХРАНИТЬ, ESC УБРАТЬ", 55, "6a8791"]]:
		draw_string(Hud.FONT, box.position + Vector2(10, line[1]) * k, line[0], HORIZONTAL_ALIGNMENT_LEFT, 320 * k, 8 * k, Color(line[2]))
