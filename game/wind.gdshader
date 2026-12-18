shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform bool banner = false;

void vertex() {
	// The blades and the creases in the banners are meshes from Blender.
	// Anchor blade roots and banner crossbars while the tips follow a gust.
	vec3 p = VERTEX;
	float phase = p.x*2.7+p.z*1.4;
	float gust = sin(TIME*1.65+phase) + .36*sin(TIME*3.1+phase*2.);
	if (banner) {
		float tip = clamp((1.30-p.y)*1.6,0.,1.);
		VERTEX.z += tip*(.057*gust+.026*sin(p.x*19.+TIME*3.));
		VERTEX.x += tip*.018*gust;
	} else {
		float bank = clamp((max(abs(p.x),abs(p.z))-4.14)*.41,0.,1.);
		float base = bank*(.26*sin(1.5*p.x-.9*p.z)+.17*cos(-2.4*p.z-.4*p.x)+.14*sin(-1.6*p.z+1.3*p.x));
		float tip = clamp(p.y-base,0.,.16);
		VERTEX.x += .154*tip*gust;
		VERTEX.z += .064*tip*sin(phase+TIME*2.1);
	}
}

void fragment() {
	ALBEDO = texture(atlas,UV).rgb;
	ROUGHNESS = .88;
	if (!banner) {
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(0.,1.55,0.,0.)).xyz);
	}
}

