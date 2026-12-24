shader_type spatial;
render_mode cull_front, unshaded, shadows_disabled;
// The line round a body: its inside, a little larger. It shines round an elite one and round one that reels.

uniform vec3 aura = vec3(0.0);
uniform float dazed = 0.0;
uniform float part = 0.0;
uniform float veil = 0.0; // see beast_veil.gdshader

void vertex() {
	float far = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	VERTEX += NORMAL * clamp(far * 0.0016, 0.006, 0.03);
}

void fragment() {
	if (part * UV2.x < 0.0 || fract(sin(dot(floor(FRAGCOORD.xy / 3.0), vec2(12.9898, 78.233))) * 43758.5453) < veil) {
		discard;
	}
	float special = step(0.01, aura.r + aura.g + aura.b) * (1.0 - dazed);
	ALBEDO = vec3(0.004) + aura * special * (0.8 + 0.2 * sin(TIME * 4.0)) + vec3(2.4, 1.0, 0.12) * dazed;
}
