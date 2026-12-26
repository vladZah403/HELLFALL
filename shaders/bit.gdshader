shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, ambient_light_disabled;
// Small things that fly about: cartridge cases, drops, embers, models from tools/things/effects.py. One mesh for all of a
// kind, too large for the lamps, so the light comes with each: COLOR; INSTANCE_CUSTOM.y is its own glow.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;

varying flat float own;
varying flat vec3 light;
varying float side;

void vertex() {
	own = INSTANCE_CUSTOM.y;
	light = COLOR.rgb;
	float far = length((VIEW_MATRIX * MODEL_MATRIX[3]).xyz);
	VERTEX *= smoothstep(0.25, 0.6, far);  // right before the eye it would be a big lump of colour
	side = normalize(mat3(MODEL_MATRIX) * NORMAL).y;
}

void fragment() {
	float k = 0.7 + 0.15 * (step(-0.35, side) + step(0.35, side));
	ALBEDO = texture(tex, UV).rgb * max(light * k, vec3(own * 2.0));
}
