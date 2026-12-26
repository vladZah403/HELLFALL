class_name Film
extends RefCounted
## Painted pictures one after the other, made by tools/scenes/pack.py. Only the one that is shown is unpacked.

var long := 0.0  # seconds
var _file: FileAccess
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
	file.get_32()
	for i in count + 1:
		f._starts.append(file.get_32())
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
