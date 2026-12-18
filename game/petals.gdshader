shader_type spatial;
render_mode cull_disabled;

void vertex() {
	if (UV.y>.001) {
		float phase = fract(UV.y+TIME*(.087+.048*UV.y));
		float turn = phase*18.85+UV.y*49.;
		VERTEX.y *= 1.-phase;
		VERTEX.xz += vec2(.33*sin(turn*.63),.16*cos(turn));
		VERTEX.y += .035*sin(turn*2.);
	}
}

void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	ALBEDO = COLOR.rgb;
	EMISSION = ALBEDO*.19;
	ROUGHNESS = .83;
}
