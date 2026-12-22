shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, ambient_light_disabled, fog_disabled;
// A shot on its way: a line of light that turns its broad side to the eye. MODEL_MATRIX[0] is its whole
// length, the length of MODEL_MATRIX[1] its width; COLOR its light, the head is the brightest.

varying flat vec3 light;

void vertex() {
	light = COLOR.rgb;
	vec3 along = MODEL_MATRIX[0].xyz;
	vec3 at = MODEL_MATRIX[3].xyz + along * VERTEX.x;
	vec3 side = normalize(cross(along, INV_VIEW_MATRIX[3].xyz - at));
	float far = distance(INV_VIEW_MATRIX[3].xyz, at);
	at += side * VERTEX.y * length(MODEL_MATRIX[1].xyz) * max(1.0, far / 9.0);  // never thinner than a pixel
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(VERTEX, 1.0);
}

void fragment() {
	float k = 1.0 - abs(UV.y - 0.5) * 2.0;
	ALBEDO = light * k * UV.x * UV.x;
}
