shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled, shadows_disabled;
// A thing made of small cubes (tools/make_solids.py): CUSTOM0 its colour and what glows, CUSTOM1 where it faces.
// The lamps light it in the same steps as the pictures of the monsters.

uniform vec3 faint = vec3(0.1);
uniform float glow = 0.0;
uniform float white = 0.0;

varying vec4 paint;

void vertex() {
	vec3 c = CUSTOM0.rgb;
	paint = vec4(OUTPUT_IS_SRGB ? c : mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045))), CUSTOM0.a);
	NORMAL = normalize(CUSTOM1.xyz * 2.0 - 1.0);
}

void fragment() {
	vec3 c = paint.rgb;
	float bright = step(0.5, paint.a);
	ALBEDO = c * (1.0 - white);
	EMISSION = c * (faint + bright * glow * 1.9 * mix(vec3(1.0), c * c, 0.9)) * (1.0 - white);
	EMISSION += mix(vec3(1.0), c / max(0.04, max(c.r, max(c.g, c.b))), 0.35) * (OUTPUT_IS_SRGB ? white : pow(white, 2.2)) * 0.8;
}

void light() {
	float k = floor(clamp((dot(NORMAL, LIGHT) + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI * k;
}
