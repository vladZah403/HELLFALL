class_name Dispatcher
extends Node3D
## The body of the Dispatcher in the last scene. Its model has one frame for each part of him (tools/things/dispatcher.py),
## here they are turned round his joints. He looks along +z and stands on y = 0; angles in radians.

enum {TRUNK, HEAD, THIGH_L, SHIN_L, THIGH_R, SHIN_R, UPPER_L, FORE_L, UPPER_R, FORE_R, HAND, GRIP, HEART}
const HIPS := Vector3(0, 0.95, 0)
const NECK := Vector3(0, 1.6, 0)
const LEGS := {THIGH_L: [Vector3(0.095, 0.93, 0.0), Vector3(0.125, 0.5, 0.025)], THIGH_R: [Vector3(-0.095, 0.93, 0.0), Vector3(-0.125, 0.5, 0.045)]}
const LEFT := [Vector3(0.215, 1.45, 0.0), Vector3(0.292, 1.17, -0.03), Vector3(0.305, 0.915, 0.045)]
const RIGHT := [Vector3(-0.215, 1.45, 0.0), Vector3(-0.285, 1.17, -0.035), Vector3(-0.29, 0.915, 0.04)]
const HOLDS := [Vector3(-0.215, 1.45, 0.0), Vector3(-0.27, 1.19, 0.08), Vector3(-0.15, 1.2, 0.33)]  # as the hand that holds was modelled
const IN_HAND := Vector3(0.035, 0.165, 0.07)  # the middle of the heart from the wrist
const STRIDE := 1.32  # metres of two steps

var gone := 0.0  # metres he has walked
var walks := 0.0  # 0 he stands, 1 he walks
var lean := 0.0
var nod := 0.0
var elbow: Vector3 = RIGHT[1]  # where the right one points to, and the wrist
var wrist: Vector3 = RIGHT[2]
var takes := false  # the heart is in his hand
var beat := 0.0  # of the heart, 0..1
var _parts: Array[Solid] = []
var _shine := OmniLight3D.new()
var _back := OmniLight3D.new()


static func make() -> Dispatcher:
	var d := Dispatcher.new()
	for i in HEART + 1:
		var one := Solid.make("dispatcher")
		one.show_frame(i)
		one.visibility_range_end = 0.0
		one.mat.set_shader_parameter("glow", 0.9)
		one.mat.set_shader_parameter("faint", Vector3(0.035, 0.045, 0.07))
		d.add_child(one)
		d._parts.append(one)
	d._parts[HEAD].mat.set_shader_parameter("faint", Vector3(0.008, 0.012, 0.025))  # under the peak it is dark
	d._parts[HEAD].mat.set_shader_parameter("glow", 1.6)
	d._shine.light_color = Color(0.25, 0.65, 1.0)
	d._shine.omni_range = 1.1
	d.add_child(d._shine)
	d._back.light_color = Color(0.45, 0.7, 1.0)  # an edge of light behind him: the face stays dark
	d._back.light_energy = 3.0
	d._back.omni_range = 3.2
	d._back.position = Vector3(0.7, 2.3, -1.3)
	d.add_child(d._back)
	d.stand()
	return d


func _put(i: int, turn: Basis, rest: Vector3, at: Vector3, all: Transform3D) -> void:
	_parts[i].transform = all * Transform3D(turn, at - turn * rest)


## All parts as the numbers above say.
func stand() -> void:
	var phase := gone / STRIDE * TAU
	var bob := -absf(sin(phase)) * 0.045 * walks
	var low := Transform3D(Basis.IDENTITY, Vector3(0, bob, 0))
	for i: int in LEGS:
		var a := phase + (0.0 if i == THIGH_L else PI)
		var hip: Vector3 = LEGS[i][0]
		var knee: Vector3 = LEGS[i][1]
		var thigh := Basis(Vector3.RIGHT, -0.4 * sin(a) * walks)
		var shin := thigh * Basis(Vector3.RIGHT, (0.12 + 0.75 * maxf(0.0, cos(a))) * walks)
		_put(i, thigh, hip, hip, low)
		_put(i + 1, shin, knee, hip + thigh * (knee - hip), low)
	var bend := Basis(Vector3.RIGHT, lean)
	var up := low * Transform3D(bend, HIPS - bend * HIPS)
	_put(TRUNK, Basis.IDENTITY, Vector3.ZERO, Vector3.ZERO, up)
	_put(HEAD, Basis(Vector3.RIGHT, nod), NECK, NECK, up)
	var swing := Basis(Vector3.RIGHT, 0.22 * sin(phase) * walks)
	_put(UPPER_L, swing, LEFT[0], LEFT[0], up)
	_put(FORE_L, swing * Basis(Vector3.RIGHT, -0.12 * walks), LEFT[1], LEFT[0] + swing * (LEFT[1] - LEFT[0]), up)
	var over := Basis(Vector3.RIGHT, -0.22 * sin(phase) * walks) * _turned(RIGHT[1] - RIGHT[0], elbow - RIGHT[0])
	var at: Vector3 = RIGHT[0] + over * (RIGHT[1] - RIGHT[0])
	var aim := over if elbow.is_equal_approx(RIGHT[1]) and wrist.is_equal_approx(RIGHT[2]) else _turned(RIGHT[2] - RIGHT[1], wrist - at)
	_put(UPPER_R, over, RIGHT[0], RIGHT[0], up)
	_put(FORE_R, aim, RIGHT[1], at, up)
	var end: Vector3 = at + aim * (RIGHT[2] - RIGHT[1])
	_put(HAND, aim, RIGHT[2], end, up)
	var held := _turned(HOLDS[2] - HOLDS[1], end - at)
	_put(GRIP, held, HOLDS[2], end, up)
	var size := held.scaled(Vector3.ONE * (1.0 + 0.09 * beat))
	_parts[HEART].transform = up * Transform3D(size, end + held * IN_HAND)
	_parts[HEART].mat.set_shader_parameter("faint", Vector3(0.16, 0.2, 0.26) * (0.5 + 1.2 * beat))
	_parts[HAND].visible = not takes
	_parts[GRIP].visible = takes
	_parts[HEART].visible = takes
	_shine.position = up * (end + held * IN_HAND + Vector3(0, 0.05, 0.16)) if takes else up * Vector3(0.14, 1.36, 0.42)
	_shine.light_energy = 0.35 + 0.9 * beat if takes else 0.18


## The shortest turn from one way to the other.
static func _turned(from: Vector3, to: Vector3) -> Basis:
	return Basis(Quaternion(from.normalized(), to.normalized()))
