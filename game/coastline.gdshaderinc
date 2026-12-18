// Signed distance from the old quay. The field slope and the breakers
// share this contour so the foam follows the rocks at every camera angle.
float coastline(vec2 p) {
	vec2 q = max(abs(p)-vec2(4.85),vec2(0.));
	float shore = length(q)-1.16;
	return shore+.123*sin(2.6*p.x+3.7*p.y)+.092*cos(5.3*p.x-2.2*p.y)
		+.048*sin(11.*p.x+8.*p.y);
}
