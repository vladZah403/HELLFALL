shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled;
// Walls, floors and ceilings. The light belongs to the region (a texel of
// `lights`), fades with the distance and comes in steps, like a small palette.

uniform sampler2D tex : filter_nearest, repeat_enable;
uniform sampler2D lights : filter_nearest, repeat_disable;
uniform float muzzle = 0.0;
uniform float glow = 0.0; // bright pixels shine by themselves
uniform float flow = 0.0; // a liquid
uniform vec4 flash_at[4];
uniform vec3 flash_color[4];

varying flat float region;
varying flat float shade;
varying vec3 at;

void vertex() {
	region = UV2.x;
	shade = UV2.y;
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = UV;
	if (flow > 0.0) {
		uv += 0.05 * vec2(sin(TIME * 1.1 + at.z * 2.2), cos(TIME * 0.9 + at.x * 2.2)) + TIME * vec2(0.02, 0.013);
		uv = floor(uv * 64.0) / 64.0;
	}
	vec3 c = texture(tex, uv).rgb;
	vec3 light = texelFetch(lights, ivec2(int(region + 0.5), 0), 0).rgb * 2.0 * shade;
	float far = length(VERTEX);
	light *= clamp(1.12 - far * 0.026, 0.28, 1.12);
	light += vec3(1.0, 0.82, 0.5) * muzzle * max(0.0, 1.0 - far / 11.0);
	for (int i = 0; i < 4; i++) {
		light += flash_color[i] * max(0.0, 1.0 - distance(at, flash_at[i].xyz) / flash_at[i].w);
	}
	light = floor(light * 1.2 * 20.0 + 0.5) / 20.0;
	float shine = glow * smoothstep(0.35, 0.85, max(c.r, max(c.g, c.b)));
	ALBEDO = min(c * max(light, vec3(shine)), vec3(1.0)); // the Compatibility renderer shows it as it is
}
