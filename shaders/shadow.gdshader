shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled, depth_draw_never;
// The dark spot under everything that stands. One mesh for all of them; per spot: the frame of the atlas, how dark.

uniform sampler2D tex : filter_nearest, repeat_disable;
uniform vec2 cells = vec2(8.0, 3.0);

varying flat vec2 own;

void vertex() {
	own = INSTANCE_CUSTOM.xy;
	UV = (UV * 0.998 + 0.001 + vec2(mod(own.x, cells.x), floor(own.x / cells.x))) / cells;
}

void fragment() {
	ALBEDO = vec3(0.0);
	ALPHA = texture(tex, UV).a * own.y;
}
