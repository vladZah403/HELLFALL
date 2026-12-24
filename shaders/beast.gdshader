shader_type spatial;
render_mode cull_back, shadows_disabled, ambient_light_disabled, specular_disabled;
// A monster with a body (see beast.gd), lit in steps like the pictures of the others (sprite.gdshader).
// `relief`: which way a texel faces, blue: it glows.

uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_disable;
uniform sampler2D relief : filter_nearest_mipmap, repeat_disable;
uniform vec3 faint = vec3(0.1);
uniform float glow = 0.0;
uniform float fire = 1.0; // its eyes: 0 when it is dead
uniform float white = 0.0;
uniform vec3 aura = vec3(0.0);
uniform float dazed = 0.0;
uniform float char = 0.0;

varying float edge;

void fragment() {
	vec3 c = texture(tex, UV).rgb;
	vec4 m = texture(relief, UV);
	vec2 way = m.xy * 2.0 - 1.0;
	vec3 n = normalize(TANGENT * way.x + BINORMAL * way.y + NORMAL * sqrt(max(0.0, 1.0 - dot(way, way))));
	float bright = step(0.5, m.b);
	float side = 1.0 - max(0.0, dot(normalize(NORMAL), VIEW));
	edge = step(0.72, side) * (1.0 - bright);
	NORMAL = n;
	c *= mix(1.0, 0.12 + 0.88 * fire, bright);
	c *= 1.0 - char * (1.0 - bright) * 0.8;
	vec3 burns = glow * fire * 1.9 * mix(vec3(1.0), c * c, 0.9);
	ALBEDO = c * (1.0 - white);
	EMISSION = c * (faint + bright * burns) * (1.0 - white);
	EMISSION += mix(vec3(1.0), c / max(0.04, max(c.r, max(c.g, c.b))), 0.35) * (OUTPUT_IS_SRGB ? white : pow(white, 2.2)) * 0.8;
	float special = step(0.01, aura.r + aura.g + aura.b) * (1.0 - dazed);
	EMISSION += aura * special * 0.035 * (1.0 - bright);
	EMISSION += vec3(0.10, 0.04, 0.0) * dazed;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float k = floor(clamp((facing + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI * mix(k, k + 0.6 * smoothstep(0.2, 0.7, facing), edge);
}
