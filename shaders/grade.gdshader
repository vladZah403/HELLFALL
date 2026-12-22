shader_type canvas_item;
// The tone of the whole picture of the room: deep shadows, rich colours, darker corners.

uniform float contrast = 0.35;
uniform float colour = 1.12;
uniform float vignette = 0.4;

void fragment() {
	vec3 c = COLOR.rgb;
	c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, colour);
	c = clamp(c, 0.0, 1.0);
	c = mix(c, c * c * (3.0 - 2.0 * c), contrast);
	vec2 d = (UV - 0.5) * vec2(1.0, 0.9);
	COLOR.rgb = c * (1.0 - vignette * smoothstep(0.32, 0.75, length(d)));
}
