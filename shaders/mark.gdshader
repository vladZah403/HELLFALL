shader_type spatial;
render_mode cull_disabled, depth_draw_never, ambient_light_disabled;
// A flat mark on a wall or a floor: a hole, blood, soot. Blood is wet, the lamps are mirrored in it.

uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D faint : filter_nearest, repeat_disable; // the light that is everywhere in a region
uniform vec2 cells = vec2(8.0, 3.0);
uniform float bloody = 0.0; // the whole picture is: words
instance uniform float frame = 0.0;
instance uniform float region = 0.0;
instance uniform float opaque = 1.0;

varying flat vec3 around;

void vertex() {
	around = texelFetch(faint, ivec2(int(region + 0.5), 0), 0).rgb;
	UV = (UV * 0.998 + 0.001 + vec2(mod(frame, cells.x), floor(frame / cells.x))) / cells;
}

void fragment() {
	vec4 c = texture(tex, UV);
	float wet = step(1.5, frame) * step(frame, 5.5) + step(15.5, frame) + bloody;
	ALBEDO = c.rgb * mix(1.0, 0.45, wet) * (1.0 + bloody);
	ROUGHNESS = mix(0.9, 0.36, wet);
	SPECULAR = mix(0.5, 0.07, wet);
	EMISSION = c.rgb * mix(1.0, 0.6, wet) * around + c.rgb * bloody * 0.16; // it must be read in blue light too
	ALPHA = c.a * opaque;
}
