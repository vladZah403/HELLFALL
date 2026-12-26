// What is in the player's hand (tools/make_arms.py): a flat picture before the eye, but every pixel knows where it
// faces, how far it is and what it is made of, so the lamps of the room light it from where they hang, with
// their shadows, and the flash of a shot from the front. The outermost pixels are a thin rim: they shine on the lit side.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D facing : filter_nearest, repeat_disable;
uniform sampler2D made : filter_nearest, repeat_disable; // red: rough, green: metal 1/3 + rim 2/3, blue: open to the light
uniform float frames = 1.0;
uniform float frame = 0.0;
uniform vec4 place = vec4(0.0, 0.0, 1.0, 1.0); // middle and half of its size, in parts of half the view
uniform float roll = 0.0; // radians, round the middle
uniform float aspect = 1.78; // of the screen
uniform vec3 faint = vec3(0.02);
uniform vec3 fire = vec3(0.0); // the flash of the shot
uniform vec3 fire_at = vec3(0.1, -0.1, -0.9);
uniform float rim = 0.5;
uniform float shine = 1.0;
uniform vec3 outline = vec3(0.0); // the rim of the hands where no lamp reaches them
uniform float power = 1.0; // of the lamps: dark things in the hand would drown otherwise
uniform vec3 around = vec3(0.0); // all the light of the place, bare metal mirrors it
uniform float mirror_power = 1.0; // how strongly
uniform float bare_light = 0.4; // so much of the lamps' plain light steel gives back
uniform float worn = 0.7; // the paint is gone at the edges

#ifdef SAW
uniform sampler2D room : hint_depth_texture, filter_nearest, repeat_disable;
uniform float skin = 9.0; // what of the disc is farther from the eye than this is in the body (metres on its own picture)
uniform float behind = 0.0; // where the body ends: past its outline the disc is seen again
uniform float bloody = 0.0; // so much of the disc is wet
#endif

varying float rough;
varying float metal;
varying float edge;
varying float open;
varying float toon; // the hands: flat paint, broad steps of light

void vertex() {
	vec2 at = VERTEX.xy * 2.0 * place.zw * vec2(aspect, 1.0);
	at = mat2(vec2(cos(roll), sin(roll)), vec2(-sin(roll), cos(roll))) * at / vec2(aspect, 1.0);
	POSITION = vec4(place.xy + at, 0.5, 1.0);
	POSITION.y *= -1.0; // this renderer counts downwards
	UV.x = (UV.x + frame) / frames;
}

float gloss(vec3 n, vec3 l, float r) {
	float a = r * r * r * r;
	float nh = clamp(dot(n, normalize(l + vec3(0.0, 0.0, 1.0))), 0.0, 1.0);
	float d = nh * nh * (a - 1.0) + 1.0;
	return floor(min(a / (PI * d * d) * 0.25, 7.0) * 10.0 + 0.4) / 10.0; // in fine steps
}

float grain(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

// What polished steel sees in this direction of the world: a pale ceiling with rows of lamps, a dark floor.
// It stands still while the player turns, so the light slides over the weapon.
float room_seen(vec3 w, float r) {
	float soft = mix(0.05, 0.4, r);
	float turn = atan(w.z, w.x);
	float rows = smoothstep(0.86 - soft, 0.96, sin(turn * 4.0) * 0.5 + 0.5) * smoothstep(-0.05, 0.25, w.y) * smoothstep(0.98, 0.7, w.y);
	float above = smoothstep(0.1 - soft, 0.75 + soft, w.y);
	float line = smoothstep(0.1 + soft, 0.0, abs(w.y - 0.03)); // where wall and floor meet
	return rows * 1.5 * (1.0 - r * 0.6) + above * 0.42 + line * 0.18 + 0.05;
}

void fragment() {
	vec4 c = texture(tex, UV);
	if (c.a < 0.4) {
		discard;
	}
	vec3 f = texture(facing, UV).rgb;
	vec3 m = texture(made, UV).rgb;
	vec3 n = vec3(f.xy * 2.0 - 1.0, 0.0);
	n.z = sqrt(max(0.0, 1.0 - dot(n.xy, n.xy)));
	n = normalize(n);
	rough = m.r;
	edge = step(0.5, m.g);
	metal = step(0.2, m.g - edge * 0.6667);
	open = m.b;
	toon = step(0.92, c.a) * step(c.a, 0.97);
	c.rgb *= mix(1.0, 0.41 / max(power, 0.1), toon); // the hands are equally bright with every weapon
	vec2 px = 1.0 / vec2(textureSize(tex, 0));
	vec2 spot = floor(UV / px);
	if (rough < 0.6 && edge < 0.5 && toon < 0.5 && c.a > 0.9) { // steel and what is painted on it, not cloth, leather or skin
		float top = max(c.r, max(c.g, c.b));
		float grey = step((top - min(c.r, min(c.g, c.b))) / max(top, 0.001), 0.45) * step(0.44, m.r); // plain steel, the white paint is smoother
		float brass = step(c.b, c.r * 0.14) * step(c.r * 0.3, c.g) * step(c.g, c.r * 0.8);
		metal = max(metal, max(grey, brass));
		rough -= grey * 0.16;
		vec2 a = texture(facing, UV + vec2(px.x * 2.0, 0.0)).xy - texture(facing, UV - vec2(px.x * 2.0, 0.0)).xy;
		vec2 b = texture(facing, UV + vec2(0.0, px.y * 2.0)).xy - texture(facing, UV - vec2(0.0, px.y * 2.0)).xy;
		float bulge = a.x - b.y; // more than nothing on an edge that sticks out
		float n0 = grain(floor(spot / 3.0));
		float gone = smoothstep(0.42, 0.8, bulge + n0 * 0.35 - 0.2) * worn;
		c.rgb = mix(c.rgb, vec3(0.42, 0.43, 0.45), gone * 0.7);
		metal = max(metal, step(0.45, gone));
		float scratch = step(0.985, grain(vec2(floor((spot.x + spot.y * 0.6) / 2.0), floor(spot.y / 26.0))));
		c.rgb *= 1.0 + (grain(spot) - 0.5) * 0.1 + scratch * 0.35;
		rough = clamp(rough + (n0 - 0.5) * 0.16 - gone * 0.1, 0.12, 1.0);
	}
	vec2 at = SCREEN_UV * 2.0 - 1.0;
	vec4 far = INV_PROJECTION_MATRIX * vec4(at, 0.5, 1.0);
	vec3 ray = far.xyz / far.w;
	vec3 here = ray / -ray.z * max(f.b, 0.1);
	LIGHT_VERTEX = here;
	float wet = 0.0;
#ifdef SAW
	vec2 own = vec2(UV.x * frames - frame, UV.y); // the same on all its pictures, or the blood would flicker as it turns
	vec2 texel = floor(own * vec2(textureSize(tex, 0)) / vec2(frames, 1.0));
	float disc = 1.0 - smoothstep(0.30, 0.31, length((own - vec2(0.306, 0.45)) * vec2(1.77, 1.12)));
	if (skin < 5.0 && disc > 0.5) {
		// one smooth line across the disc, not the shape of all that moves behind it: an arm that swings past does not cut it
		vec4 there = INV_PROJECTION_MATRIX * vec4(at, texture(room, SCREEN_UV).r, 1.0);
		float gone = f.b - skin - 0.008 * sin(own.y * 60.0) - 0.006 * sin(own.y * 137.0 + 1.0);
		if (-there.z / there.w < behind) {
			if (gone > 0.0) {
				discard;
			}
			wet = smoothstep(-0.022, -0.012, gone);
		}
	}
	float spots = grain(floor(texel / 9.0)) * 0.45 + grain(floor(texel / 30.0) + 3.0) * 0.55;
	wet = max(wet, step(1.0 - bloody * 0.6, spots) * disc);
	c.rgb = mix(c.rgb, mix(vec3(0.16, 0.0, 0.004), vec3(0.5, 0.012, 0.01), step(0.5, grain(floor(texel / 4.0)))), wet);
	metal *= 1.0 - wet;
	rough = mix(rough, 0.3, wet);
#endif
	NORMAL = n;
	ALBEDO = c.rgb;
	ALPHA = 1.0;
	vec3 glow = c.a < 0.9 ? c.rgb * 4.5 : vec3(0.0);
	vec3 to = fire_at - here;
	float gap = length(to);
	vec3 l = to / max(gap, 0.01);
	float k = 0.05 / (0.025 + gap * gap); // strong at the muzzle, faint at the receiver
	float lit = clamp(dot(n, l) * 0.7 + 0.3, 0.0, 1.0);
	vec3 f0 = mix(vec3(0.04), c.rgb * 1.6 + 0.12, metal);
	vec3 burn = fire * k * open * (c.rgb * mix(1.0, 0.25, metal) * lit + f0 * gloss(n, l, rough) * lit * shine + edge * 0.14 * lit);
	vec3 back = mat3(INV_VIEW_MATRIX) * reflect(normalize(ray), n);
	float seen = floor(room_seen(back, rough) * 12.0 + 0.5) / 12.0;
	float slant = pow(1.0 - clamp(n.z, 0.0, 1.0), 3.0); // paint shines where one looks along it
	vec3 mirror = around * seen * open * (1.0 - rough) * mix(vec3(0.02 + 0.1 * slant), f0 * (0.7 + 0.8 * slant), metal) * step(rough, 0.6) * mirror_power;
	EMISSION = c.rgb * faint * open * power + glow + burn + mirror * shine * 0.5 + outline * edge * (1.0 - metal);
}

void light() {
	float nl = dot(NORMAL, LIGHT);
	float k = floor(clamp((nl + 0.12) / 1.12, 0.0, 1.0) * 14.0 + 0.5) / 14.0;
	k = mix(k, 0.35 + 0.22 * floor(clamp((nl + 0.25) / 1.25, 0.0, 0.99) * 4.0), toon);
	vec3 come = min(LIGHT_COLOR * ATTENUATION, vec3(9.0)) * open * power;
	DIFFUSE_LIGHT += come / PI * k * mix(1.0, bare_light, metal);
	vec3 f0 = mix(vec3(0.04), ALBEDO * 1.6 + 0.12, metal);
	float bare = SPECULAR_AMOUNT > 0.01 ? 1.0 - toon : 0.0; // the light round the player gives no highlights
	SPECULAR_LIGHT += come * bare * (f0 * gloss(NORMAL, LIGHT, rough) * clamp(nl, 0.0, 1.0) * shine
			+ edge * rim * mix(0.4, 1.0, metal) * smoothstep(0.55, 0.95, nl) * 0.3) / PI; // only where it looks at a lamp
}
