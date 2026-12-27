shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// What he sees while he lies there (scripts/world/vision.gd): flat faces in five steps of light, and blue that spreads over them.

uniform vec3 deep : source_color = vec3(0.10, 0.004, 0.006);
uniform vec3 full : source_color = vec3(0.72, 0.045, 0.03);
uniform vec3 deep_blue : source_color = vec3(0.004, 0.02, 0.16);
uniform vec3 full_blue : source_color = vec3(0.05, 0.36, 1.0);
uniform vec3 from = vec3(0.0); // where the blue begins
uniform float spread = -1.0; // how far it has come, metres
uniform float along = 0.0; // 1: it comes down the vessel, not out from a point
uniform float ragged = 0.35;
uniform float far = 24.0; // metres until all is dark
uniform float seams = 0.0; // 1: the wall of a vessel, UV its cells
uniform float grown = 1000.0; // threads: UV.x says how far each bit is from the root
uniform float shine = 0.0; // light from everywhere
uniform float wave = 0.0; // where the pulse is in the vessel, metres
uniform float swell = 0.0;

varying vec3 at;

float dice(vec3 p) {
	return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
}

void vertex() {
	at = along > 0.5 ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX; // the heart beats: its stains go with it
	if (along > 0.5) {
		float off = (from.z - at.z - wave) * 0.45;
		VERTEX += NORMAL * swell * exp(-off * off); // the normals look inward: the pulse narrows it
	}
}

void fragment() {
	if (UV.x > grown) {
		discard;
	}
	vec3 face = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	face *= sign(dot(face, VIEW) + 0.0001);
	float d = along > 0.5 ? from.z - at.z : distance(at, from);
	float bit = dice(floor(at * 7.0 + 0.01)) * 0.6 + dice(floor(at * 2.6 + 0.01)) * 0.4;
	float over = spread - d - (bit - 0.5) * 2.0 * ragged;
	float blue = step(0.0, over);
	float light = clamp(dot(face, normalize(vec3(-0.35, 0.6, 0.7))), 0.0, 1.0) * 0.75 + clamp(dot(face, VIEW), 0.0, 1.0) * 0.3 + shine;
	light *= 1.0 - 0.14 * step(0.62, dice(floor(at * 4.0 + 0.01)));
	light *= clamp(1.0 - length(VERTEX) / far, 0.0, 1.0);
	if (seams > 0.5) {
		vec2 cell = UV;
		cell.x += 0.5 * mod(floor(cell.y), 2.0);
		vec2 e = abs(fract(cell) - 0.5);
		vec2 wide = fwidth(UV) * 1.2 + 0.018;
		light *= 1.0 - 0.8 * max(step(0.5 - wide.x, e.x), step(0.5 - wide.y, e.y));
		light *= 0.72 + 0.28 * dice(vec3(floor(cell), 1.0));
	}
	light = floor(light * 5.0 + 0.35) / 5.0;
	vec3 c = mix(mix(deep, full, light), mix(deep_blue, full_blue, light), blue);
	c *= 0.25 + 0.75 * step(0.1, light);
	c += vec3(0.25, 0.75, 1.0) * blue * (1.0 - smoothstep(0.0, 0.22, over)) * 0.9 * step(0.0, spread); // its edge burns
	ALBEDO = c * clamp(1.6 - length(VERTEX) / far * 1.6, 0.0, 1.0);
}
