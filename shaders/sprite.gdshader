shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, ambient_light_disabled;
// A flat picture that always faces the player and stays upright.

uniform sampler2D tex : filter_nearest, repeat_disable;
uniform float frames = 1.0;
uniform float frame = 0.0;
uniform float rows = 1.0;
uniform float row = 0.0;
uniform vec3 light = vec3(1.0);
uniform float glow = 0.0;
uniform float white = 0.0; // a hit
uniform float muzzle = 0.0;

void vertex() {
	vec3 right = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(right, 0.0), vec4(0.0, 1.0, 0.0, 0.0),
			vec4(cross(right, vec3(0.0, 1.0, 0.0)), 0.0), MODEL_MATRIX[3]);
	UV = vec2((UV.x + frame) / frames, (UV.y + row) / rows);
}

void fragment() {
	vec4 c = texture(tex, UV);
	if (c.a < 0.5) {
		discard;
	}
	float far = length(VERTEX);
	vec3 l = light * clamp(1.12 - far * 0.026, 0.28, 1.12);
	l += vec3(1.0, 0.82, 0.5) * muzzle * max(0.0, 1.0 - far / 11.0);
	l = floor(l * 1.2 * 20.0 + 0.5) / 20.0;
	float shine = glow * smoothstep(0.35, 0.8, max(c.r, max(c.g, c.b)));
	ALBEDO = mix(min(c.rgb * max(l, vec3(shine)), vec3(1.0)), vec3(1.0), white); // the Compatibility renderer shows it as it is
}
