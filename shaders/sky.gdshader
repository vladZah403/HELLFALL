shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// The open sky: a panorama seen through every surface that has it, however far
// that surface is. Its lower half is the horizon.

uniform sampler2D tex : filter_nearest, repeat_enable;
uniform sampler2D ridge : filter_nearest, repeat_enable;
uniform float cold = 0.0; // a grey sky full of snow
uniform float hell = 0.0; // black clouds with fire behind them, no city
uniform float bolt = 0.0; // lightning

void fragment() {
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(VERTEX, 0.0)).xyz);
	float up = asin(clamp(dir.y, -1.0, 1.0)) / 1.2;
	float around = atan(dir.z, dir.x) / 6.2831853;
	vec2 uv = vec2(around * 2.0, clamp(0.94 - up * 0.92, 0.01, 0.99));
	vec3 c = textureLod(tex, uv + vec2(floor(TIME * 1.6) / 512.0, 0.0), 0.0).rgb;
	c = c * (1.0 + bolt * 1.6) + bolt * vec3(0.10, 0.10, 0.14);
	vec4 far = textureLod(ridge, uv, 0.0); // stands still before the clouds
	c = min(mix(c, far.rgb, step(0.5, far.a) * (1.0 - hell)), vec3(1.0));
	float burns = dot(c, vec3(0.5, 0.35, 0.15));
	c = mix(c, vec3(1.0, 0.16, 0.05) * burns * burns * 1.5 + vec3(0.05, 0.006, 0.012) + vec3(0.42, 0.07, 0.01) * exp(-max(up, 0.0) * 5.0), hell);
	c = mix(c, vec3(0.30, 0.36, 0.45) * (0.55 + 0.9 * dot(c, vec3(0.4, 0.4, 0.2))), cold);
	ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
}
