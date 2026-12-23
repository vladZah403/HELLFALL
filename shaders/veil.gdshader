shader_type spatial;
render_mode cull_disabled, shadows_disabled, ambient_light_disabled, specular_disabled, unshaded, depth_draw_never;
// A body nobody sees (see Stalker): what is behind it is seen through it, bent by its muscles. The same figure as in
// sprite.gdshader, whose words it knows, too; `veil` tells how much of it is hidden.

uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform float veil = 1.0;
uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_disable;
uniform sampler2D relief : filter_nearest_mipmap, repeat_disable;
uniform float solid = 0.0; // it has a relief
uniform float frames = 1.0;
uniform float frame = 0.0;
uniform float rows = 1.0;
uniform float row = 0.0;
uniform vec3 faint = vec3(0.1); // the light that is everywhere
uniform float glow = 0.0; // bright pixels shine by themselves
uniform float orbs = 0.0; // what shines is round and full of fire: hot in the middle, dark at its rim
uniform float white = 0.0; // a hit: so far on the way to white, as the eye sees it; the outline stays dark

uniform float mirror = 0.0; // 1: the left side is seen on the right
uniform vec3 shift = vec3(0.0); // it is seen beside its place
uniform float tall = 1.0; // drawn up, and slimmer by as much
uniform float slim = 1.0; // a flat thing seen from its side is only so wide
uniform float char = 0.0; // so far has fire blackened it
uniform float sunk = 0.0; // so much of it has gone down into the blood it lies in
uniform float body = 0.0; // it lies on the floor, so far around its place, and leans away from who looks down on it

varying float edge; // this pixel belongs to the outline

void vertex() {
	vec3 right = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	vec4 place = MODEL_MATRIX[3] + vec4(shift, 0.0);
	vec3 front = cross(right, vec3(0.0, 1.0, 0.0));
	vec3 up = vec3(0.0, 1.0, 0.0);
	if (body > 0.0) { // bodies are drawn as seen from 24 degrees (0.42) above; their lowest pixels are their near edge
		vec3 to = INV_VIEW_MATRIX[3].xyz - place.xyz;
		float far = length(to.xz);
		float lean = clamp(atan(to.y - 0.3, far) - 0.42, 0.0, 1.0) * min(body * 3.0, 1.0);
		place.xz += to.xz * min(body / max(far, 0.01), 0.4);
		up = up * cos(lean) - front * sin(lean);
	}
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(right * slim / tall, 0.0), vec4(up * tall, 0.0), vec4(front, 0.0), place);
	UV = vec2((mix(UV.x, 1.0 - UV.x, mirror) + frame) / frames, (UV.y + row) / rows);
}

void fragment() {
	vec2 at = UV - vec2(0.0, sunk / rows);
	vec4 c = texture(tex, at);
	if (c.a < 0.4 || at.y * rows < floor(UV.y * rows)) {
		discard;
	}
	vec4 m = texture(relief, at);
	m.b = min(m.b, m.a);
	vec2 n = (m.xy * 2.0 - 1.0) * vec2(1.0 - 2.0 * mirror, 1.0);
	float bright = step(0.75, m.b);
	edge = step(0.25, m.b) - bright;
	float far = max(1.0, -VERTEX.z);
	float swim = sin(TIME * 5.0 + UV.y * rows * 26.0) * 0.12;
	vec2 by = vec2(n.x + swim, -n.y) * 0.17 / far; // the nearer, the more of the screen
	vec3 behind = textureLod(screen, SCREEN_UV + by * vec2(VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, 1.0), 0.0).rgb;
	vec3 seen = behind * (0.9 + 0.12 * n.y) + vec3(0.02, 0.05, 0.06) * pow(length(n), 3.0);
	seen = mix(seen, behind * 1.25 + vec3(0.01, 0.02, 0.025), edge * 0.6);
	vec3 self = c.rgb * (faint * 2.0 + 0.12 + bright * glow);
	ALBEDO = mix(self, seen, step(fract(sin(dot(floor(at * vec2(textureSize(tex, 0)) / 2.0), vec2(12.9898, 78.233))) * 43758.5453), veil)) + white * 0.5;
}
