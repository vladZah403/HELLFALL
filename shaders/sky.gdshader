shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled;
// The open sky: a panorama seen through every surface that has it, however far
// that surface is. Its lower half is the horizon.

uniform sampler2D tex : filter_nearest, repeat_enable;
uniform float bolt = 0.0; // lightning

void fragment() {
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(VERTEX, 0.0)).xyz);
	float up = asin(clamp(dir.y, -1.0, 1.0)) / 1.2;
	float around = atan(dir.z, dir.x) / 6.2831853;
	vec2 uv = vec2(around * 2.0, clamp(0.94 - up * 0.92, 0.01, 0.99));
	vec3 c = textureLod(tex, uv, 0.0).rgb;
	ALBEDO = min(floor(c * (1.0 + bolt * 1.6) * 24.0 + 0.5) / 24.0 + bolt * vec3(0.10, 0.10, 0.14), vec3(1.0));
}
