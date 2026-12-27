shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, depth_draw_opaque;
// A spark is a short bright line along its way, grit a small dark square. INSTANCE_CUSTOM as in sparks.gdshader.

varying flat vec3 light;

void vertex() {
	float kind = floor(INSTANCE_CUSTOM.x);
	float size = fract(INSTANCE_CUSTOM.x) * 2.0;
	vec3 at = MODEL_MATRIX[3].xyz;
	vec3 eye = INV_VIEW_MATRIX[3].xyz;
	float far = distance(eye, at);
	float left = clamp(COLOR.a, 0.0, 1.0);
	float wide = max(0.009 * size, far * 0.0023); // never thinner than a pixel
	wide *= smoothstep(0.3, 0.8, far) * step(0.001, left);
	vec3 along = INV_VIEW_MATRIX[1].xyz * wide;
	vec3 side = INV_VIEW_MATRIX[0].xyz * wide;
	if (kind < 0.5) {
		// hot, then orange, then dark red
		light = mix(vec3(0.7, 0.05, 0.01), mix(vec3(2.6, 0.7, 0.1), vec3(3.6, 1.9, 0.6), smoothstep(0.55, 1.0, left)), smoothstep(0.0, 0.5, left)) * COLOR.rgb;
		vec3 way = MODEL_MATRIX[1].xyz + vec3(0.0, 1.0e-4, 0.0); // sparks.gdshader lays it along the way
		along = normalize(way) * clamp(length(way) * 0.12 * left, wide * 1.5, 0.3);
		side = normalize(cross(along, eye - at) + vec3(1.0e-5)) * wide;
	} else {
		light = COLOR.rgb * 0.8;
		along *= 1.6;
		side *= 1.6;
	}
	vec3 p = at + side * VERTEX.x * 2.0 + along * VERTEX.y * 2.0;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
}

void fragment() {
	ALBEDO = light;
}
