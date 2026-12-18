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

// Project the highest jet onto the paving. Hide the whole fountain if it
// crosses the board, using one decision for its stonework and water.
float fountain_mask(vec2 p, vec3 eye) {
	vec2 center = fountain_center(p);
	vec2 ground = center+(center-eye.xz)*(.81/max(eye.y-.81,.01));
	return 4.65-max(abs(ground.x),abs(ground.y));
}
