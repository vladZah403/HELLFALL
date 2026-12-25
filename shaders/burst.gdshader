shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled, shadows_disabled;
// The flash before the barrel, in the pixels of the room's picture.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform vec4 place = vec4(0.0, 0.0, 1.0, 1.0);
uniform float frame = 0.0;
uniform vec2 turn = vec2(1.0);
uniform float blue = 0.0;

void vertex() {
	POSITION = vec4(place.xy + VERTEX.xy * 2.0 * place.zw * turn, 0.5, 1.0);
	POSITION.y *= -1.0;
	UV.x = (UV.x + frame) / 4.0;
}

void fragment() {
	vec4 c = texture(tex, UV);
	if (c.a < 0.1) {
		discard;
	}
	ALBEDO = (blue > 0.5 ? c.bgr * vec3(0.6, 0.9, 1.1) + c.g * vec3(0.0, 0.12, 0.2) : c.rgb) * 1.7;
	ALPHA = c.a;
}
