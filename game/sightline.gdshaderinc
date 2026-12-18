// Keep the board clear at low elevations. Use the player's view for both
// the color pass and the shadow maps, even when looking across the field.
float foreground_mask(vec3 p, vec3 back, float near_edge) {
	vec2 facing = back.xz/max(length(back.xz),.001);
	float depth = dot(p.xz,facing);
	float side = abs(dot(p.xz,vec2(-facing.y,facing.x)));
	return min(depth-near_edge,7.6-side) - 24.*smoothstep(.83,.97,back.y);
}
