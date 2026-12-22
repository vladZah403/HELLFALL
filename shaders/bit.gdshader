shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled;
// Small things that fly about: cartridge cases, drops, embers. Per bit: the
// frame of the atlas, the region of its light, its own glow.

uniform sampler2D tex : filter_nearest, repeat_disable;
uniform sampler2D lights : filter_nearest, repeat_disable;
uniform vec2 cells = vec2(8.0, 2.0);
uniform float muzzle = 0.0;

varying flat vec3 own;

void vertex() {
	own = INSTANCE_CUSTOM.xyz;
	vec3 at = (VIEW_MATRIX * MODEL_MATRIX[3]).xyz;
	float size = min(length(MODEL_MATRIX[0].xyz), -at.z * 0.6);  // nearer than that it would be a big square of colour
	size *= smoothstep(0.25, 0.6, length(at));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2] * size, MODEL_MATRIX[3]);
	UV = (UV * 0.998 + 0.001 + vec2(mod(own.x, cells.x), floor(own.x / cells.x))) / cells;
}

void fragment() {
	vec4 c = texture(tex, UV);
	if (c.a < 0.5) {
		discard;
	}
	vec3 light = texelFetch(lights, ivec2(int(own.y + 0.5), 0), 0).rgb * 2.0;
	float far = length(VERTEX);
	light *= clamp(1.12 - far * 0.026, 0.28, 1.12);
	light += vec3(1.0, 0.82, 0.5) * muzzle * max(0.0, 1.0 - far / 11.0);
	ALBEDO = min(c.rgb * max(light, vec3(own.z)), vec3(1.0));
}
