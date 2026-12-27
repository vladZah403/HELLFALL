shader_type canvas_item;
// The tone of the whole picture of the room: deep shadows, rich colours, darker corners. With the effects on every kind of
// level has its own: `lift` goes into what is dark, `gain` over what is bright, see "tones" in data/config.json.

uniform float contrast = 0.35;
uniform float colour = 1.12;
uniform float vignette = 0.4;
uniform float tones = 0.0;
uniform vec3 lift = vec3(0.0);
uniform vec3 gain = vec3(1.0);
uniform float rich = 1.0;

void fragment() {
	vec3 c = COLOR.rgb;
	c = mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, colour * mix(1.0, rich, tones));
	c = clamp(c, 0.0, 1.0);
	c = mix(c, c * c * (3.0 - 2.0 * c), contrast);
	float bright = dot(c, vec3(0.3, 0.55, 0.15));
	c = mix(c, c * mix(vec3(1.0), gain, smoothstep(0.12, 0.7, bright)) + lift * smoothstep(0.0, 0.06, bright) * (1.0 - smoothstep(0.04, 0.4, bright)), tones);
	vec2 d = (UV - 0.5) * vec2(1.0, 0.9);
	COLOR.rgb = c * (1.0 - vignette * smoothstep(0.32, 0.75, length(d)));
}
