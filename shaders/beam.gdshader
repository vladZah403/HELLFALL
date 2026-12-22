shader_type spatial;
render_mode unshaded, blend_add, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
// Light that is seen in the dust: a cone from the top of the mesh down, walked through step by step.
// A fan before the lamp cuts it into pieces that turn.

uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec3 color = vec3(1.0);
uniform float strength = 0.3;
uniform float near_r = 0.4;
uniform float far_r = 2.0;
uniform float reach = 5.0;
uniform float blades = 0.0;
uniform float turn = 0.0;

varying vec3 eye;
varying vec3 at;

void vertex() {
	eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	at = VERTEX;
}

void fragment() {
	vec3 way = at - eye;
	float to = length(way);
	way /= to;
	float z = textureLod(depth, SCREEN_UV, 0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	z = z * 2.0 - 1.0;
#endif
	vec4 seen = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
	to = min(to, length(seen.xyz / seen.w));
	// where the ray comes into the box round the cone
	vec3 box = vec3(far_r, reach * 0.5, far_r);
	vec3 inv = 1.0 / (way + vec3(1e-5));
	vec3 a = (-box - eye) * inv;
	vec3 b = (box - eye) * inv;
	vec3 low = min(a, b);
	float from = max(0.0, max(low.x, max(low.y, low.z)));
	float part = max(0.0, to - from) / 16.0;
	float s = from + part * fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	float sum = 0.0;
	for (int i = 0; i < 16; i++) {
		vec3 q = eye + way * s;
		float down = 0.5 - q.y / reach;
		float r = length(q.xz) / mix(near_r, far_r, down);
		float k = (1.0 - smoothstep(0.35, 1.0, r)) * step(0.0, down) * (1.0 - smoothstep(0.1, 1.0, down));
		if (blades > 0.0) {
			float f = abs(fract((atan(q.z, q.x) / 6.2831853 - turn) * blades) - 0.5) * 2.0;
			k *= smoothstep(0.3, 0.55, f) * smoothstep(0.08, 0.25, r);
		}
		sum += k;
		s += part;
	}
	ALBEDO = color * strength * sum * part;
}
