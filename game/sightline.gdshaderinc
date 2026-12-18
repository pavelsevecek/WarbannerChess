// Whole meshes fade in time. Large meshes containing more than one wall
// or tree also feather the camera-facing edge of their cutaway in space.
instance uniform float cutaway_fade = 0.;

bool cutaway_pixel(vec2 pixel, float amount) {
	if (amount<=0.) return false;
	if (amount>=1.) return true;
	// Interleaved gradient noise. The same pixel in every layer of an arch
	// or canopy opens at once, retaining depth writes and fading shadows too.
	float threshold = fract(52.9829189*fract(dot(floor(pixel),vec2(.06711056,.00583715))));
	return amount>threshold;
}

// Keep the board clear at low elevations. Use the player's view for both
// the color pass and the shadow maps, even when looking across the field.
float foreground_mask(vec3 p, vec3 back, float near_edge) {
	vec2 facing = back.xz/max(length(back.xz),.001);
	float depth = dot(p.xz,facing);
	float side = abs(dot(p.xz,vec2(-facing.y,facing.x)));
	return min(depth-near_edge,7.6-side) - 24.*smoothstep(.83,.97,back.y);
}

vec2 fountain_center(vec2 p) {
	return 5.62*sign(p)*(abs(p.x)>abs(p.y) ? vec2(1.,0.) : vec2(0.,1.));
}

// Project the highest jet onto the paving and fade its stonework and water
// together over the last fraction of a square.
float fountain_fade(vec2 p, vec3 eye) {
	vec2 center = fountain_center(p);
	vec2 ground = center+(center-eye.xz)*(.81/max(eye.y-.81,.01));
	return 1.-smoothstep(4.65,4.98,max(abs(ground.x),abs(ground.y)));
}
