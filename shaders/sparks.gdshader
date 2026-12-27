shader_type particles;
render_mode disable_force;
// How sparks and grit fly, see scripts/world/sparks.gd.
// CUSTOM: kind and half its size, height of the floor, how much of the lifetime it has, chance.

uniform float pull = 11.0;

void start() {
	if (RESTART_CUSTOM) {
		CUSTOM = vec4(0.5, -1000.0, 0.0, 0.0);
	}
	if (RESTART_COLOR) {
		COLOR = vec4(1.0);
	}
}

void process() {
	float dt = DELTA / max(LIFETIME * 1.0, 0.001);
	COLOR.a -= dt / max(CUSTOM.z, 0.02);
	if (COLOR.a <= 0.0) {
		ACTIVE = false;
	}
	VELOCITY.y -= pull * DELTA;
	VELOCITY *= exp(-(CUSTOM.x < 1.0 ? 1.1 : 2.2) * DELTA);
	TRANSFORM[1].xyz = VELOCITY * 0.12; // its length on the screen
	if (TRANSFORM[3].y < CUSTOM.y + 0.02 && VELOCITY.y < 0.0) {
		TRANSFORM[3].y = CUSTOM.y + 0.02;
		VELOCITY *= vec3(0.6, -0.38, 0.6);
	}
}
