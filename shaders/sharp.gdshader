shader_type canvas_item;
// Pixel art at any size: every pixel of the picture stays a clean square, only the line between
// two of them is blended when it falls inside a pixel of the screen. Wants a linear filter.

varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec2 at = UV / TEXTURE_PIXEL_SIZE;
	vec2 wide = max(fwidth(at), vec2(0.0001));
	vec2 part = fract(at);
	vec2 near = floor(at) + clamp(part / wide * 0.5, 0.0, 0.5) + clamp((part - 1.0) / wide * 0.5 + 0.5, 0.0, 0.5);
	COLOR = texture(TEXTURE, near * TEXTURE_PIXEL_SIZE) * tint;
}
