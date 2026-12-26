shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled, shadows_disabled;
// A thing modelled in Blender (tools/make_models.py): its paint, and in `relief` where a texel faces; blue: it glows.
// The lamps light it in the same steps as the monsters.

uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_disable;
uniform sampler2D relief : filter_nearest_mipmap, repeat_disable;
uniform vec3 faint = vec3(0.1);
uniform float glow = 0.0;
uniform float white = 0.0;

void fragment() {
	vec3 c = texture(tex, UV).rgb;
	vec3 m = texture(relief, UV).rgb;
	vec2 way = m.xy * 2.0 - 1.0;
	NORMAL = normalize(TANGENT * way.x + BINORMAL * way.y + NORMAL * sqrt(max(0.0, 1.0 - dot(way, way))));
	float bright = step(0.5, m.b);
	ALBEDO = c * (1.0 - white);
	EMISSION = c * (faint + bright * glow * 1.9 * mix(vec3(1.0), c * c, 0.9)) * (1.0 - white);
	EMISSION += mix(vec3(1.0), c / max(0.04, max(c.r, max(c.g, c.b))), 0.35) * (OUTPUT_IS_SRGB ? white : pow(white, 2.2)) * 0.8;
}

void light() {
	float k = floor(clamp((dot(NORMAL, LIGHT) + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	vec3 l = LIGHT_COLOR * ATTENUATION / PI * k;
	DIFFUSE_LIGHT += l * min(1.0, 1.1 / max(0.001, max(l.r, max(l.g, l.b))));  // no lamp burns a white thing out
}
