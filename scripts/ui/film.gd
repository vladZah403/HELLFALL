class_name Film
extends RefCounted
## Painted pictures one after the other, made by tools/scenes/pack.py. Only the one that is shown is unpacked.

var long := 0.0  # seconds
var _file: FileAccess
var _eyes := PackedFloat32Array()  # for each picture: from where it is seen, and where the injector is
var _numbers := 0
var _starts := PackedInt32Array()
var _fps := 24
var _shown := -1
var _look: ImageTexture


static func of(path: String) -> Film:
	var file := FileAccess.open(path, FileAccess.READ)
	if not file or file.get_buffer(4).get_string_from_ascii() != "FILM":
		push_error("no film: " + path)
		return null
	var f := Film.new()
	f._file = file
	var count := file.get_32()
	file.get_32()
	file.get_32()
	f._fps = file.get_32()
	f._numbers = file.get_32()
	for i in count + 1:
		f._starts.append(file.get_32())
	f._eyes = file.get_buffer(4 * f._numbers * count).to_float32_array()
	f.long = float(count) / f._fps
	return f


func at(seconds: float) -> Texture2D:
	var i := clampi(int(seconds * _fps), 0, _starts.size() - 2)
	if i != _shown:
		_shown = i
		_file.seek(_starts[i])
		var img := Image.new()
		img.load_webp_from_buffer(_file.get_buffer(_starts[i + 1] - _starts[i]))
		if _look:
			_look.update(img)
		else:
			_look = ImageTexture.create_from_image(img)
	return _look


## Six numbers of the eye: ahead, up, to the right of what it is measured from, in metres; degrees to the right, up, leaning.
## Then nine of the injector, just as in the picture that is shown: its middle, which way its button and its side look.
func eye(seconds: float) -> PackedFloat32Array:
	var last := _eyes.size() / _numbers - 1
	var t := clampf(seconds * _fps, 0.0, last)
	var i := mini(int(t), last)
	var out := _eyes.slice(i * _numbers, (i + 1) * _numbers)
	var then := mini(i + 1, last) * _numbers
	for n in 6:
		out[n] = lerpf(out[n], _eyes[then + n], t - i)
	return out
