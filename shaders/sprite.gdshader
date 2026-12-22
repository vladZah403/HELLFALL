shader_type spatial;
render_mode cull_disabled, shadows_disabled, ambient_light_disabled, specular_disabled;
// A flat picture that always faces the player and stays upright. `relief` tells where its pixels
// face; the light of the lamps falls on them in steps, the rim on the lit side is brighter.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D relief : filter_nearest, repeat_disable;
uniform float solid = 0.0; // it has a relief
uniform float frames = 1.0;
uniform float frame = 0.0;
uniform float rows = 1.0;
uniform float row = 0.0;
uniform vec3 faint = vec3(0.1); // the light that is everywhere
uniform float glow = 0.0; // bright pixels shine by themselves
uniform float white = 0.0; // a hit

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
	vec3 right = normalize(mat3(VIEW_MATRIX) * vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	vec3 up = mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0);
	vec3 n = mix(vec3(0.0, 0.3, 0.95), texture(relief, UV).rgb * 2.0 - 1.0, solid);
	NORMAL = normalize(right * n.x + up * n.y + cross(right, up) * n.z);
	float bright = glow * smoothstep(0.1, 0.6, max(c.r, max(c.g, c.b)));
	ALBEDO = c.rgb;
	EMISSION = mix(c.rgb * (faint + bright * 1.6), vec3(1.0), white);
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float k = floor(clamp((facing + 0.35) / 1.35, 0.0, 1.0) * 6.0 + 0.5) / 6.0;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5) * step(0.05, facing) * solid;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI * (k + rim * 1.6);
}
