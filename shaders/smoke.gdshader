shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled;
// Smoke, dust and steam: one mesh for all of it. COLOR is the light it stands in, INSTANCE_CUSTOM: which
// cloud, how thick, how far it has turned. It goes softly behind what it touches and away before the eye.

uniform sampler2D tex : filter_nearest, repeat_disable;
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;

varying flat vec3 own;
varying flat vec3 light;

void vertex() {
	own = INSTANCE_CUSTOM.xyz;
	light = COLOR.rgb;
	float size = length(MODEL_MATRIX[0].xyz);
	float c = cos(own.z);
	float s = sin(own.z);
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4((right * c + up * s) * size, 0.0), vec4((up * c - right * s) * size, 0.0), INV_VIEW_MATRIX[2] * size, MODEL_MATRIX[3]);
	UV = vec2((UV.x * 0.998 + 0.001 + own.x) / 4.0, UV.y);
}

void fragment() {
	vec4 c = texture(tex, UV);
	float z = textureLod(depth, SCREEN_UV, 0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	z = z * 2.0 - 1.0;
#endif
	vec4 seen = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
	float behind = -seen.z / seen.w + VERTEX.z;
	ALBEDO = c.rgb * light;
	ALPHA = c.a * own.y * smoothstep(0.0, 0.3, behind) * smoothstep(0.35, 1.1, -VERTEX.z);
}
