shader_type spatial;
render_mode cull_disabled, shadows_disabled, ambient_light_disabled, specular_disabled;
// The inside of a monster (see tools/bodies/gore.gd): wet, lit in the same steps as its skin. COLOR: what it is.

uniform vec3 faint = vec3(0.1);
uniform float char = 0.0;
uniform float white = 0.0;

varying vec3 at;

void vertex() {
	at = VERTEX;
}

float grain(vec3 p) {
	return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
}

void fragment() {
	vec3 c = COLOR.rgb;
	float fine = grain(floor(at * 85.0));
	float broad = grain(floor(at * 34.0));
	c = mix(c * c * 1.25, c * vec3(0.95, 0.72, 0.7), 0.45); // everything is wet with blood
	c *= 0.72 + 0.28 * floor(fine * 3.0) / 2.0 + 0.22 * step(0.6, broad);
	c = mix(c, vec3(0.3, 0.0, 0.004), step(0.78, broad) * 0.85); // blood in its folds
	c *= 1.0 - char * 0.8;
	ALBEDO = c * (1.0 - white);
	EMISSION = c * faint * 1.25 * (1.0 - white) + vec3(white) * 0.8;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float k = floor(clamp((facing + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	float wet = step(0.93, dot(NORMAL, normalize(LIGHT + VIEW))) * step(0.0, facing);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI * (k + wet * 0.55);
}
