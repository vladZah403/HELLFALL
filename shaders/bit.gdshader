shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled;
// Small things that fly about: cartridge cases, drops, embers. One mesh for all of them, too large for
// the lamps, so the light comes with each: COLOR; besides the frame of the atlas and its own glow.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform vec2 cells = vec2(8.0, 2.0);

varying flat vec2 own;
varying flat vec3 light;

void vertex() {
	own = INSTANCE_CUSTOM.xy;
	light = COLOR.rgb;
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
	ALBEDO = c.rgb * max(light, vec3(own.y * 2.0));
}
