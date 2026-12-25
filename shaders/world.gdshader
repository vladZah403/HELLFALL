shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx, ambient_light_disabled;
// Walls, floors and ceilings: the surfaces of tools/make_walls.py in the light of the lamps.

uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D matter : filter_linear_mipmap, repeat_enable; // red: open to the light, green: rough, blue: metal
uniform float power = 1.0;  // less while the light has failed, see Ambushes
uniform sampler2D shine : source_color, hint_default_black, filter_nearest_mipmap, repeat_enable;
uniform sampler2D faint : filter_nearest, repeat_disable; // the light that is everywhere in a region
uniform float size = 1.0; // 2 metres by the metres that the picture is wide
uniform float glow = 2.4;
uniform float flow = 0.0; // a liquid
uniform float screens = 0.0; // its lights and screens go on and off, a hand wide each

varying flat vec3 around;
varying float shade;
varying float above; // how much of the light from everywhere falls here: most of it comes from above

void vertex() {
	around = texelFetch(faint, ivec2(int(UV2.x + 0.5), 0), 0).rgb;
	shade = UV2.y;
	above = 0.85 + 0.3 * NORMAL.y;
	UV *= size;
}

float blink(vec2 cell) {
	float own = fract(sin(dot(cell, vec2(12.99, 78.23))) * 43758.5);
	float t = floor(TIME * (1.0 + own * 5.0) + own * 40.0);
	return own < 0.45 ? 1.0 : 0.25 + 1.0 * step(0.35, fract(sin(t * 91.7 + own * 57.0) * 4375.8));
}

void fragment() {
	vec2 uv = UV;
	if (flow > 0.0) {
		uv += size * (0.04 * vec2(sin(TIME * 1.1 + UV.y * 9.0), cos(TIME * 0.9 + UV.x * 9.0)) + TIME * vec2(0.02, 0.013));
	}
	vec3 c = texture(tex, uv).rgb;
	vec3 m = texture(matter, uv).rgb;
	float open = m.r * shade;
	ALBEDO = c * mix(0.45, 1.0, open);
	NORMAL_MAP = texture(relief, uv).rgb;
	ROUGHNESS = m.g;
	METALLIC = m.b * 0.8;
	EMISSION = c * around * open * above + texture(shine, uv).rgb * glow * power * mix(1.0, blink(floor(uv / size * 12.0)), screens);
}
