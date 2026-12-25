shader_type spatial;
// Cracks that glow in a plate of the floor before it sinks (Battle.crumble): `power` 0..1, they grow from its middle.
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;

uniform float power = 0.0;
uniform float cells = 5.0;
uniform float pixels = 128.0;

vec2 spot(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

void fragment() {
	vec2 uv = (floor(UV * pixels) + 0.5) / pixels;
	vec2 p = uv * cells;
	vec2 base = floor(p);
	float near = 9.0;
	float next = 9.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 c = base + vec2(float(x), float(y));
			float d = distance(p, c + 0.15 + 0.7 * spot(c));
			if (d < near) {
				next = near;
				near = d;
			} else if (d < next) {
				next = d;
			}
		}
	}
	float out_there = length(uv - 0.5) * 1.42;
	float wide = 0.05 + 0.17 * power;
	float line = 1.0 - smoothstep(wide * 0.35, wide, next - near);
	float grown = step(out_there, power * 1.7);
	float edge = max(abs(uv.x - 0.5), abs(uv.y - 0.5));
	line = max(line, step(0.484, edge) * step(0.25, power));
	float beat = 0.75 + 0.25 * sin(TIME * 21.0);
	ALBEDO = mix(vec3(1.5, 0.32, 0.03), vec3(2.6, 1.5, 0.4), line * power) * line * grown * beat + vec3(0.35, 0.05, 0.0) * power * grown;
}
