shader_type spatial;
render_mode cull_back, unshaded, shadows_disabled;
// A body nobody sees (see Stalker), as veil.gdshader does it for pictures: what is behind it is bent by its muscles.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_disable;
uniform float veil = 1.0; // how much of it is hidden
uniform vec3 faint = vec3(0.1);
uniform float white = 0.0;

void fragment() {
	float far = max(1.0, -VERTEX.z);
	float swim = sin(TIME * 5.0 + UV.y * 26.0) * 0.12;
	vec2 by = vec2(NORMAL.x + swim, -NORMAL.y) * 0.17 / far; // the nearer, the more of the screen
	vec3 behind = textureLod(screen, SCREEN_UV + by * vec2(VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, 1.0), 0.0).rgb;
	float side = 1.0 - max(0.0, dot(NORMAL, VIEW));
	vec3 seen = behind * (0.9 + 0.12 * NORMAL.y) + vec3(0.02, 0.05, 0.06) * pow(side, 3.0);
	seen = mix(seen, behind * 1.25 + vec3(0.01, 0.02, 0.025), step(0.72, side) * 0.6);
	vec3 self = texture(tex, UV).rgb * (faint * 2.0 + 0.12);
	float dot_ = fract(sin(dot(floor(FRAGCOORD.xy / 3.0), vec2(12.9898, 78.233))) * 43758.5453);
	ALBEDO = mix(self, seen, step(dot_, veil)) + white * 0.5;
}
