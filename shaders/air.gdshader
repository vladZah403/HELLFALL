shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled;
// What hangs in the air of a level: dust, embers, flakes. The specks fill a box
// that goes along with the eye; the walls hide those behind them.

uniform vec3 color = vec3(0.6);
uniform vec3 drift = vec3(0.1, -0.08, 0.05);
uniform float size = 0.03;
uniform float wind = 0.3;
uniform float glimmer = 0.0;

const float BOX = 15.0;
uniform float speck = 0.0042; // of the distance: some four pixels on a screen of 1080 rows
varying flat float shine;

void vertex() {
	vec3 own = INSTANCE_CUSTOM.xyz;
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	vec3 p = own * BOX + drift * TIME * (0.6 + own.y * 0.8)
			+ wind * vec3(sin(TIME * 0.7 + own.x * 40.0), sin(TIME * 0.9 + own.z * 50.0) * 0.4, cos(TIME * 0.6 + own.y * 45.0));
	p = mod(p - eye, BOX) - BOX * 0.5 + eye;
	shine = mix(1.0, 0.5 + 0.5 * sin(TIME * 9.0 + own.x * 90.0), glimmer);
	float near = smoothstep(0.5, 1.4, distance(p, eye));
	float s = min(size * (0.6 + own.z * 0.8), distance(p, eye) * speck) * near;  // close to the eye it stays a speck
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, vec4(p, 1.0));
}

void fragment() {
	vec3 c = color * shine * clamp(1.15 - length(VERTEX) * 0.09, 0.25, 1.0);
	ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
}
