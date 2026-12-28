shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx, ambient_light_disabled;
// Walls, floors and ceilings: the surfaces of tools/make_walls.py in the light of the lamps.

uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D matter : filter_linear_mipmap, repeat_enable; // red: open to the light, green: rough, blue: metal
uniform float power = 1.0;  // less while the light has failed, see Ambushes
uniform sampler2D shine : source_color, hint_default_black, filter_nearest_mipmap, repeat_enable;
uniform sampler2D faint : filter_nearest, repeat_disable; // the light that is everywhere in a region
uniform float size = 1.0; // 2 metres by the metres that the picture is wide
uniform float glow = 2.4;
uniform float flow = 0.0; // a liquid
uniform float wet = 0.0; // how much of a floor lies under puddles
global uniform float effects;
uniform float screens = 0.0; // its lights and screens go on and off, a hand wide each

varying flat vec3 around;
varying float shade;
varying vec3 place;
varying vec3 up;
varying float above; // how much of the light from everywhere falls here: most of it comes from above

void vertex() {
	around = texelFetch(faint, ivec2(int(UV2.x + 0.5), 0), 0).rgb;
	shade = UV2.y;
	above = 0.85 + 0.3 * NORMAL.y;
	UV *= size;
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = MODEL_NORMAL_MATRIX * NORMAL;
}

float blink(vec2 cell) {
	float own = fract(sin(dot(cell, vec2(12.99, 78.23))) * 43758.5);
	float t = floor(TIME * (1.0 + own * 5.0) + own * 40.0);
	return own < 0.45 ? 1.0 : 0.25 + 1.0 * step(0.35, fract(sin(t * 91.7 + own * 57.0) * 4375.8));
}

float chance(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

float clouds(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = p - cell;
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(chance(cell), chance(cell + vec2(1.0, 0.0)), f.x), mix(chance(cell + vec2(0.0, 1.0)), chance(cell + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 uv = UV;
	if (flow > 0.0) {
		uv += size * (0.04 * vec2(sin(TIME * 1.1 + UV.y * 9.0), cos(TIME * 0.9 + UV.x * 9.0)) + TIME * vec2(0.02, 0.013));
	}
	vec3 c = texture(tex, uv).rgb;
	vec3 m = texture(matter, uv).rgb;
	float open = m.r * shade;
	ALBEDO = c * mix(0.45, 1.0, open);
	NORMAL_MAP = texture(relief, uv).rgb;
	ROUGHNESS = m.g;
	METALLIC = m.b * 0.8;
	vec3 mirrored = vec3(0.0);
	if (effects > 0.5 && flow == 0.0) {
		float water = 0.0;
		if (wet > 0.0 && up.y > 0.95) { // it stands where the relief is low
			float lies = clouds(place.xz * 0.45) * 0.65 + clouds(place.xz * 1.7 + 9.0) * 0.35;
			water = smoothstep(1.0 - wet * 0.62, 1.14 - wet * 0.62, lies + (1.0 - m.r) * 0.12);
			ALBEDO = mix(ALBEDO, ALBEDO * 0.35 + 0.16, water);
			ROUGHNESS = mix(m.g, 0.06, water);
			METALLIC = mix(METALLIC, 0.65, water); // not what water is, but else one sees nothing in it from above
			NORMAL_MAP_DEPTH = mix(1.0, 0.06, water);
		}
		// there is no sky to be mirrored in here: smooth and metal surfaces take the light of the room instead
		float edge = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 4.0);
		float smoother = 1.0 - ROUGHNESS;
		mirrored = min(around, vec3(0.12)) * open * smoother * (mix(vec3(0.5), c, m.b) * (0.5 * m.b + 0.7 * edge));
	}
	EMISSION = mirrored + c * around * open * above + texture(shine, uv).rgb * glow * power * mix(1.0, blink(floor(uv / size * 12.0)), screens);
}

const float MOST = 0.85; // no lamp makes a wall lighter than this; what is above KNEE comes closer and closer to it
const float KNEE = 0.45;

// The same as Godot does by itself (Lambert, GGX), but a lamp close to a white wall does not burn it out.
void light() {
	float to = dot(NORMAL, LIGHT);
	if (to > 0.0) {
		vec3 lamp = LIGHT_COLOR * ATTENUATION;
		vec3 l = lamp * to / PI;
		float top = max(l.r, max(l.g, l.b));
		float less = top > KNEE ? (KNEE + (MOST - KNEE) * (1.0 - exp((KNEE - top) / (MOST - KNEE)))) / top : 1.0;
		DIFFUSE_LIGHT += l * less;
		vec3 h = normalize(LIGHT + VIEW);
		float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
		float lh = clamp(dot(LIGHT, h), 0.0, 1.0);
		float nv = max(dot(NORMAL, VIEW), 0.0001);
		float a = ROUGHNESS * ROUGHNESS;
		float d = nh * a;
		float k = a / (1.0 - nh * nh + d * d);
		vec3 f0 = mix(vec3(0.04), ALBEDO, METALLIC);
		vec3 f = f0 + (clamp(dot(f0, vec3(16.5)), METALLIC, 1.0) - f0) * pow(1.0 - lh, 5.0);
		SPECULAR_LIGHT += lamp * less * SPECULAR_AMOUNT * to * k * k / PI * f * 0.5 / mix(2.0 * to * nv, to + nv, a);
	}
}
