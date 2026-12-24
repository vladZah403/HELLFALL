shader_type spatial;
render_mode cull_disabled, depth_test_disabled, depth_draw_never, ambient_light_disabled, fog_disabled, shadows_disabled;
// The cutter: what of it is deeper than the skin of a body is hidden by it.
#define SAW
#include "res://shaders/arms.gdshaderinc"
