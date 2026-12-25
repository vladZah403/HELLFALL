shader_type spatial;
render_mode cull_back, unshaded, ambient_light_disabled;
// Slag that lives: dark plates drift and part, between them it glows, here and there a bubble bursts.

uniform sampler2D tex : source_color, filter_nearest_mipmap, repeat_enable;
uniform float glow = 1.0;

vec2 dice(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

float hill(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(dice(i).x, dice(i + vec2(1, 0)).x, f.x), mix(dice(i + vec2(0, 1)).x, dice(i + vec2(1, 1)).x, f.x), f.y);
}

// how far to the crack between two plates; which plate
vec2 plates(vec2 p, float t) {
	vec2 cell = floor(p);
	float a = 9.0;
	float b = 9.0;
	float own = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 n = cell + vec2(float(x), float(y));
			vec2 d = dice(n);
			float far = length(n + 0.5 + 0.38 * sin(t * (0.5 + d.yx) + d * 6.28) - p);
			if (far < a) {
				b = a;
				a = far;
				own = d.x;
			} else {
				b = min(b, far);
			}
		}
	}
	return vec2(b - a, own);
}

void fragment() {
	vec2 m = floor(UV * 2.0 * 32.0) / 32.0; // metres, in pixels three centimetres wide
	float t = TIME;
	vec2 bend = vec2(hill(m * 0.9 + t * 0.07), hill(m * 0.9 + 17.0 - t * 0.06)) - 0.5;
	vec2 p = m + bend * 0.9 + vec2(t * 0.05, t * 0.03);
	float hot = hill(m * 0.33 + vec2(t * 0.045, -t * 0.03)); // where the crust is thin
	vec2 big = plates(p * 0.85, t * 0.35);
	vec2 small = plates(p * 2.6 + 5.0, t * 0.5);
	float heat = 1.0 - smoothstep(0.0, 0.1 + 0.5 * hot * hot, big.x);
	heat = max(heat, (1.0 - smoothstep(0.0, 0.14, small.x)) * smoothstep(0.35, 0.75, hot) * 0.75);
	heat += (hill(m * 5.0 - t * 0.2) - 0.5) * 0.22 + 0.2 * smoothstep(0.55, 0.85, hot);
	// bubbles
	vec2 q = m / 1.7;
	vec2 cell = floor(q);
	vec2 d = dice(cell + 3.0);
	float life = fract(t * (0.16 + 0.16 * d.x) + d.y);
	float far = length((fract(q) - 0.3 - 0.4 * d) * 1.7);
	float r = 0.2 * smoothstep(0.0, 0.6, life) + 0.35 * smoothstep(0.6, 0.8, life);
	float ring = (1.0 - smoothstep(0.0, 0.07, abs(far - r))) * (1.0 - smoothstep(0.66, 0.85, life)) * smoothstep(0.05, 0.3, life);
	heat = clamp(max(heat, ring * 0.95), 0.0, 1.0);
	heat = floor(heat * 9.0 + 0.5) / 9.0;
	vec3 crust = texture(tex, UV).rgb * vec3(0.2, 0.1, 0.075) * (0.5 + 0.8 * big.y) + vec3(0.05, 0.007, 0.0);
	vec3 fire = mix(vec3(0.42, 0.03, 0.0), vec3(1.7, 0.34, 0.02), smoothstep(0.15, 0.6, heat));
	fire = mix(fire, vec3(2.7, 1.45, 0.32), smoothstep(0.6, 1.0, heat));
	ALBEDO = mix(crust, fire, smoothstep(0.08, 0.3, heat)) * glow;
}
