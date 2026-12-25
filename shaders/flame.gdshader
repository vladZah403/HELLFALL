shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// Burning gas: one mesh for all of it. INSTANCE_CUSTOM: which cloud, how old (0..1), how far it has turned, how
// strongly it burns. The cloud is hottest in the middle and cools with its age: white, yellow, orange, red, soot.

uniform sampler2D tex : filter_nearest, repeat_disable;

varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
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
	float heat = c.a * (0.55 + 0.75 * c.g) * (own.w > 2.0 ? own.w - 2.0 : own.w) - own.y * 0.95;
	if (heat < 0.04) {
		discard;
	}
	vec3 tone = vec3(0.16, 0.02, 0.005);
	tone = mix(tone, vec3(0.75, 0.09, 0.01), step(0.1, heat));
	tone = mix(tone, vec3(1.5, 0.34, 0.03), step(0.2, heat));
	tone = mix(tone, vec3(1.9, 0.8, 0.12), step(0.36, heat));
	tone = mix(tone, vec3(2.2, 1.5, 0.5), step(0.54, heat));
	tone = mix(tone, vec3(2.4, 2.2, 1.5), step(0.74, heat));
	ALBEDO = own.w > 2.0 ? tone.bgr * vec3(0.55, 0.85, 1.15) + tone.r * vec3(0.0, 0.22, 0.25) : tone; // 2 more: a blue flame
	ALPHA = (heat < 0.1 ? 0.5 : 0.92) * smoothstep(0.25, 0.8, -VERTEX.z);
}
