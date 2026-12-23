shader_type spatial;
render_mode cull_disabled, depth_draw_never, ambient_light_disabled;
// Blood that runs down a wall: a thin crooked thread with a drop at its end. `grown`: so far it has come.

uniform sampler2D faint : filter_nearest, repeat_disable; // the light that is everywhere in a region
instance uniform float region = 0.0;
instance uniform float grown = 0.0;
instance uniform float size = 1.0; // metres it runs in the end
instance uniform float seed = 0.0;

const float PIXEL = 60.0; // to the metre
const float WIDE = 0.14; // metres of the whole strip

varying flat vec3 around;

void vertex() {
	around = texelFetch(faint, ivec2(int(region + 0.5), 0), 0).rgb;
}

float chance(float x) {
	return fract(sin(x * 91.7 + seed * 13.1) * 43758.5);
}

void fragment() {
	vec2 at = floor(vec2((UV.x - 0.5) * WIDE, UV.y * size) * PIXEL) + 0.5;
	float end = grown * size * PIXEL;
	float bit = floor(at.y / 9.0);
	float middle = floor((mix(chance(bit), chance(bit + 1.0), smoothstep(0.6, 1.0, fract(at.y / 9.0))) - 0.5) * 2.0);
	float left = end - at.y;
	float half_wide = left < 4.0 ? 1.6 : mix(1.6, 0.8, smoothstep(0.0, 0.5, UV.y)) * (0.8 + 0.4 * chance(bit + 40.0));
	if (left < 0.0 || abs(at.x - middle) > half_wide) {
		discard;
	}
	vec3 c = mix(vec3(0.17, 0.006, 0.008), vec3(0.32, 0.012, 0.012), left < 4.0 ? 1.0 : chance(at.x + bit) * 0.6);
	ALBEDO = c * 0.6;
	ROUGHNESS = 0.36;
	SPECULAR = 0.07;
	EMISSION = c * 0.6 * around;
}
