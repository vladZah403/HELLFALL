shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, depth_test_disabled, cull_back, shadows_disabled, fog_disabled;
// Who is behind the walls, as the echo shows him: a blue outline, brighter at the edge.

uniform float power = 1.0;

void fragment() {
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.6);
	float line = 0.75 + 0.25 * step(0.5, fract(FRAGCOORD.y / 6.0 - TIME * 3.0));
	ALBEDO = vec3(0.03, 0.12, 1.0) * (0.22 + 1.5 * edge) * line * power;
}
