shader_type spatial;
render_mode cull_disabled, shadows_disabled, ambient_light_disabled, specular_disabled;
// A body cut in two: one sees into it.
#define CUT
#include "res://shaders/beast.gdshaderinc"
