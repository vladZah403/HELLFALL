shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// The ray of a sniper: MODEL_MATRIX[0] is its whole length, the length of MODEL_MATRIX[1] its width. Dust drifts through it.

uniform vec3 light = vec3(1.0, 0.05, 0.03);

varying float metres;

void vertex() {
	vec3 along = MODEL_MATRIX[0].xyz;
	vec3 at = MODEL_MATRIX[3].xyz + along * VERTEX.x;
	vec3 side = normalize(cross(along, INV_VIEW_MATRIX[3].xyz - at));
	float far = distance(INV_VIEW_MATRIX[3].xyz, at);
	at += side * VERTEX.y * length(MODEL_MATRIX[1].xyz) * max(1.0, far / 7.0); // never thinner than a pixel
	metres = VERTEX.x * length(along);
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(VERTEX, 1.0);
}

void fragment() {
	float k = 1.0 - abs(UV.y - 0.5) * 2.0;
	float dust = 0.75 + 0.25 * sin(metres * 5.0 - TIME * 7.0) * sin(metres * 1.7 + TIME * 3.0);
	ALBEDO = light * dust; // it covers what is behind it: on white snow light alone would not be seen
	ALPHA = smoothstep(0.0, 0.7, k) * 0.9;
}
