shader_type canvas_item;
// Hard pixels that may lie anywhere: only the seam between two of them is smoothed, one pixel of the screen wide.
// So a slow movement does not tremble.

void fragment() {
	vec2 p = UV / TEXTURE_PIXEL_SIZE;
	vec2 seam = floor(p + 0.5);
	vec2 wide = max(fwidth(p), vec2(0.0001));
	COLOR = texture(TEXTURE, (seam + clamp((p - seam) / wide, -0.5, 0.5)) * TEXTURE_PIXEL_SIZE);
}
