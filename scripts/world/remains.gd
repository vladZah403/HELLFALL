class_name Remains
extends Resource
## What is inside a monster, made by tools/bodies/gore.gd from its body: the flesh on both sides of the cut, which moves with
## its bones, and the pieces it flies into. Every piece has two surfaces: its skin and its flesh.

@export var upper: ArrayMesh  # what one sees of the part above the cut
@export var lower: ArrayMesh
@export var pieces: Array[ArrayMesh] = []
@export var places := PackedVector3Array()  # where in the body the middle of each piece is
@export var sizes := PackedFloat32Array()  # how high it lies on the floor
