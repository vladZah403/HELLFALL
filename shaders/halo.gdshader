shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// The soft shine round a lamp. One mesh for all of them; per lamp: its colour now.
// It goes softly behind what stands before it instead of being cut off.

uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;

varying flat vec3 light;

void vertex() {
	light = INSTANCE_CUSTOM.rgb;
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 at = MODEL_MATRIX[3].xyz;
	at += normalize(INV_VIEW_MATRIX[3].xyz - at) * 0.35;  // before the lamp itself
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2] * size, vec4(at, 1.0));
}

void fragment() {
	float k = max(0.0, 1.0 - length(UV - 0.5) * 2.0);
	float z = textureLod(depth, SCREEN_UV, 0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	z = z * 2.0 - 1.0;
#endif
	vec4 seen = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
	float behind = length(seen.xyz / seen.w) - length(VERTEX);
	ALBEDO = light * k * k * k * smoothstep(-0.25, 0.35, behind);
}
