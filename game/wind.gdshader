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
		float bank = smoothstep(4.2,4.82,max(abs(p.x),abs(p.z)));
		float tip = UV.y*UV.y*mix(.004,.025,bank);
		VERTEX.x += tip*gust;
		VERTEX.z += .37*tip*sin(phase+TIME*2.1);
	}
}

void fragment() {
	ROUGHNESS = .88;
	if (banner) {
		ALBEDO = texture(atlas,UV).rgb;
		if (!FRONT_FACING) NORMAL = -NORMAL;
		EMISSION = ALBEDO*.13;
	} else {
		ALBEDO = COLOR.rgb*(.91+.09*sin(UV.x*3.14159));
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(0.,1.98,0.,0.)).xyz);
		BACKLIGHT = ALBEDO*.39;
	}
}

