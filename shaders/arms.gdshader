shader_type spatial;
render_mode cull_disabled, depth_test_disabled, depth_draw_never, ambient_light_disabled, fog_disabled, shadows_disabled;
// What is in the player's hand (tools/make_arms.py): a flat picture before the eye, but every pixel knows where it
// faces, how far it is and what it is made of, so the lamps of the room light it from where they hang, with
// their shadows, and the flash of a shot from the front. The outermost pixels are a thin rim: they shine on the lit side.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D facing : filter_nearest, repeat_disable;
uniform sampler2D made : filter_nearest, repeat_disable; // red: rough, green: metal 1/3 + rim 2/3, blue: open to the light
uniform float frames = 1.0;
uniform float frame = 0.0;
uniform vec4 place = vec4(0.0, 0.0, 1.0, 1.0); // middle and half of its size, in parts of half the view
uniform vec3 faint = vec3(0.02);
uniform vec3 fire = vec3(0.0); // the flash of the shot
uniform vec3 fire_at = vec3(0.1, -0.1, -0.9);
uniform float rim = 0.5;
uniform float shine = 1.0;
uniform vec3 outline = vec3(0.0); // the rim of the hands where no lamp reaches them
uniform float power = 1.0; // of the lamps: dark things in the hand would drown otherwise
uniform vec3 around = vec3(0.0); // all the light of the place, bare metal mirrors it from above

varying float rough;
varying float metal;
varying float edge;
varying float open;

void vertex() {
	POSITION = vec4(place.xy + VERTEX.xy * 2.0 * place.zw, 0.5, 1.0);
	POSITION.y *= -1.0; // this renderer counts downwards
	UV.x = (UV.x + frame) / frames;
}

float gloss(vec3 n, vec3 l, float r) {
	float a = r * r * r * r;
	float nh = clamp(dot(n, normalize(l + vec3(0.0, 0.0, 1.0))), 0.0, 1.0);
	float d = nh * nh * (a - 1.0) + 1.0;
	return floor(min(a / (PI * d * d) * 0.25, 7.0) * 3.0 + 0.4) / 3.0; // in steps, as everything in the room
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
	vec2 at = SCREEN_UV * 2.0 - 1.0;
	vec4 far = INV_PROJECTION_MATRIX * vec4(at, 0.5, 1.0);
	vec3 ray = far.xyz / far.w;
	vec3 here = ray / -ray.z * max(f.b, 0.1);
	LIGHT_VERTEX = here;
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
	float above = dot(n, normalize(vec3(-0.25, 0.8, 0.55)));
	float band = 1.8 * smoothstep(0.95, 0.98, above) + 0.08 * smoothstep(0.35, 0.8, above);
	vec3 mirror = around * f0 * metal * band * (1.0 - rough) * open;
	EMISSION = c.rgb * faint * open * power + glow + burn + mirror * shine * 0.5 + outline * edge * (1.0 - metal);
}

void light() {
	float nl = dot(NORMAL, LIGHT);
	float k = floor(clamp((nl + 0.12) / 1.12, 0.0, 1.0) * 5.0 + 0.5) / 5.0;
	vec3 come = min(LIGHT_COLOR * ATTENUATION, vec3(9.0)) * open * power;
	DIFFUSE_LIGHT += come / PI * k * mix(1.0, 0.22, metal);
	vec3 f0 = mix(vec3(0.04), ALBEDO * 1.6 + 0.12, metal);
	float bare = SPECULAR_AMOUNT > 0.01 ? 1.0 : 0.0; // the light round the player gives no highlights
	SPECULAR_LIGHT += come * bare * (f0 * gloss(NORMAL, LIGHT, rough) * clamp(nl, 0.0, 1.0) * shine
			+ edge * rim * mix(0.4, 1.0, metal) * smoothstep(0.55, 0.95, nl) * 0.3) / PI; // only where it looks at a lamp
}
