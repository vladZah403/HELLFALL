shader_type spatial;
render_mode cull_disabled, shadows_disabled, ambient_light_disabled, specular_disabled;
// A flat picture that always faces the player and stays upright. `relief` (see tools/make_monsters.py)
// tells where its pixels face, which of them glow and which are the outline: the light of the lamps
// falls on them in steps and draws a thin rim on the lit side.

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
uniform vec3 aura = vec3(0.0); // an elite one: its outline shines in the colour of its kind
uniform float dazed = 0.0; // it reels: its outline glows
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

float same(vec4 a, vec4 b) {
	vec4 d = abs(a - b);
	return step(d.r + d.g + d.b + d.a, 0.16);
}

// From close by one pixel of the picture covers many of the screen: its corners take the colour of the two neighbours
// that agree with each other, so slanting edges have steps half as large.
vec2 finer(vec2 at, vec2 size) {
	vec2 p = at * size;
	vec2 to = sign(fract(p) - 0.5) / size;
	vec2 mid = (floor(p) + 0.5) / size;
	vec4 a = textureLod(tex, mid + vec2(to.x, 0.0), 0.0);
	vec4 b = textureLod(tex, mid + vec2(0.0, to.y), 0.0);
	vec4 c = textureLod(tex, mid - vec2(to.x, 0.0), 0.0);
	vec4 d = textureLod(tex, mid - vec2(0.0, to.y), 0.0);
	return same(a, b) * (1.0 - same(a, d)) * (1.0 - same(b, c)) > 0.5 ? mid + vec2(to.x, 0.0) : mid;
}

float grain(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 at = UV - vec2(0.0, sunk / rows); // it goes down where it lies: its lowest pixels first
	vec2 size = vec2(textureSize(tex, 0));
	vec2 wide = fwidth(UV * size);
	float near = solid > 0.5 ? smoothstep(0.5, 0.25, max(wide.x, wide.y)) : 0.0; // 1: more than four pixels of the screen to one of its own
	vec2 fine = at * size * 3.0;
	if (near > 0.0) {
		at = finer(at, size);
	}
	vec4 c = near > 0.0 ? textureLod(tex, at, 0.0) : texture(tex, at);
	if (c.a < 0.4 || at.y * rows < floor(UV.y * rows)) {
		discard;
	}
	vec3 right = normalize(mat3(VIEW_MATRIX) * vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	vec3 up = mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0);
	vec3 n = vec3(0.0, 0.3, 0.95);
	float bright = smoothstep(0.1, 0.6, max(c.r, max(c.g, c.b)));
	edge = 0.0;
	if (solid > 0.5) {
		vec4 m = near > 0.0 ? textureLod(relief, at, 0.0) : texture(relief, at);
		m.b = min(m.b, m.a); // the packed ones carry the mark of rim and glow in alpha, where packing hurts it least
		n.xy = (m.xy * 2.0 - 1.0) * vec2(1.0 - 2.0 * mirror, 1.0);
		n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
		bright = step(0.75, m.b);
		edge = step(0.25, m.b) - bright;
		if (near > 0.0 && edge + bright < 0.5) { // pores and scratches, three to a pixel
			float g = grain(floor(fine));
			vec2 slope = vec2(grain(floor(fine) + vec2(1.0, 0.0)), grain(floor(fine) + vec2(0.0, 1.0))) - g;
			n.xy += slope * 0.32 * near;
			n = normalize(n);
			c.rgb *= 1.0 + (g - 0.5) * 0.2 * near;
		}
	}
	float wet = sunk > 0.0 ? smoothstep(0.35, 0.0, 1.0 - fract(UV.y * rows)) * min(sunk * 6.0, 1.0) : 0.0;
	c.rgb = mix(c.rgb, vec3(0.24, 0.012, 0.012), wet * 0.8);
	NORMAL = normalize(right * n.x + up * n.y + cross(right, up) * n.z);
	float w = white * (1.0 - edge);
	vec3 fire = glow * 1.9 * mix(vec3(1.0), c.rgb * c.rgb, 0.9);
	if (orbs > 0.5 && bright > 0.5) {
		float deep = n.z * n.z;
		fire = glow * mix(vec3(0.34, 0.09, 0.02), mix(vec3(0.95, 0.42, 0.08), vec3(2.1, 1.7, 0.9), smoothstep(0.72, 1.0, deep)), smoothstep(0.15, 0.75, deep));
		c.rgb *= 0.55 + 0.45 * deep;
	}
	c.rgb *= 1.0 - char * (1.0 - bright) * 0.8;
	ALBEDO = mix(c.rgb, vec3(0.5), edge) * (1.0 - w) * (1.0 - 0.6 * orbs * bright);
	EMISSION = c.rgb * (faint + bright * fire) * (1.0 - w);
	EMISSION += mix(vec3(1.0), c.rgb / max(0.04, max(c.r, max(c.g, c.b))), 0.35) * (OUTPUT_IS_SRGB ? w : pow(w, 2.2)) * 0.8;
	float special = step(0.01, aura.r + aura.g + aura.b) * (1.0 - dazed);
	ALBEDO *= 1.0 - edge * special; // no lamp may wash its colour out
	EMISSION *= 1.0 - edge * special;
	EMISSION += aura * special * (edge * (0.8 + 0.2 * sin(TIME * 4.0)) + 0.035 * (1.0 - bright));
	EMISSION += (edge * vec3(2.4, 1.0, 0.12) + vec3(0.10, 0.04, 0.0)) * dazed;
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float k = floor(clamp((facing + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI * mix(k, smoothstep(0.3, 0.9, facing), edge);
}
