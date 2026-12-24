// A monster with a body (see beast.gd), lit in steps like the pictures of the others (sprite.gdshader).
// `relief`: which way a texel faces, blue: it glows. UV2.x: how far above the cut a corner is.

uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_disable;
uniform sampler2D relief : filter_nearest_mipmap, repeat_disable;
uniform vec3 faint = vec3(0.1);
uniform float glow = 0.0;
uniform float fire = 1.0; // its eyes: 0 when it is dead
uniform float white = 0.0;
uniform float orbs = 0.0; // what shines is round and full of fire: hot in the middle, dark at its rim
uniform vec3 aura = vec3(0.0);
uniform float dazed = 0.0;
uniform float char = 0.0;
uniform float part = 0.0; // cut in two: 1 the upper part is left, -1 the lower one

uniform float slit = 9.0; // the cutter is in it: right of this place of the screen (0..1) it is open along the cut

varying float edge;

void fragment() {
	if (part * UV2.x < 0.0) {
		discard;
	}
	vec4 skin = texture(tex, UV);
	vec3 c = skin.rgb;
	vec4 m = texture(relief, UV);
	vec2 way = m.xy * 2.0 - 1.0;
	vec3 n = normalize(TANGENT * way.x + BINORMAL * way.y + NORMAL * sqrt(max(0.0, 1.0 - dot(way, way))));
	float bright = step(0.5, m.b) * step(0.5, skin.a); // out of a wound nothing shines
	float side = 1.0 - max(0.0, dot(normalize(NORMAL), VIEW));
	edge = step(0.72, side) * (1.0 - bright);
	NORMAL = n;
#ifdef CUT
	if (!FRONT_FACING) { // one looks into it: flesh, in the middle of it bone
		vec2 at = floor(FRAGCOORD.xy / 3.0);
		float g = fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
		c = mix(vec3(0.16, 0.004, 0.006), vec3(0.42, 0.02, 0.018), step(0.5, g));
		bright = 0.0;
		edge = 0.0;
		NORMAL = VIEW;
	}
#endif
	c *= mix(1.0, 0.12 + 0.88 * fire, bright);
	c *= 1.0 - char * (1.0 - bright) * 0.8;
	vec3 burns = glow * fire * 1.9 * mix(vec3(1.0), c * c, 0.9);
	if (orbs * bright > 0.5) {
		float deep = (1.0 - side) * (1.0 - side);
		burns = glow * fire * mix(vec3(0.34, 0.09, 0.02), mix(vec3(0.95, 0.42, 0.08), vec3(2.1, 1.7, 0.9), smoothstep(0.72, 1.0, deep)), smoothstep(0.15, 0.75, deep)) * 2.0;
		c *= 0.55 + 0.45 * deep;
	}
	float gape = SCREEN_UV.x - slit;
	float hot = 0.0;
	if (gape > 0.0) {
		vec2 bit = floor(UV * 256.0); // it moves with the body
		float g = fract(sin(dot(bit, vec2(12.9898, 78.233))) * 43758.5453);
		float high = abs(UV2.x) - (g - 0.5) * 0.02;
		float wide = 0.02 + min(gape * 0.35, 0.035);
		if (high < wide + 0.03) { // its torn rim, and the dark of the inside
			c = high < wide ? mix(vec3(0.05, 0.0, 0.002), vec3(0.3, 0.008, 0.01), step(0.6, g)) : vec3(0.62, 0.03, 0.02);
			hot = (1.0 - smoothstep(0.0, 0.07, gape)) * step(high, wide) * step(0.45, g);
			bright = 0.0;
			edge = 0.0;
		}
	}
	ALBEDO = c * (1.0 - white) * (1.0 - 0.6 * orbs * bright);
	EMISSION = c * (faint + bright * burns) * (1.0 - white);
	EMISSION += mix(vec3(1.0), c / max(0.04, max(c.r, max(c.g, c.b))), 0.35) * (OUTPUT_IS_SRGB ? white : pow(white, 2.2)) * 0.8;
	EMISSION += vec3(2.2, 0.7, 0.12) * hot;
	float special = step(0.01, aura.r + aura.g + aura.b) * (1.0 - dazed);
	EMISSION += aura * special * 0.035 * (1.0 - bright);
	EMISSION += vec3(0.10, 0.04, 0.0) * dazed;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float k = floor(clamp((facing + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI * mix(k, k + 0.6 * smoothstep(0.2, 0.7, facing), edge);
}
