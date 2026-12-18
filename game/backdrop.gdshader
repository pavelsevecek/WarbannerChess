shader_type spatial;
render_mode cull_disabled;

uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform bool foliage = false;
varying float foreground;

void vertex() {
	// Only the far woods and encampments should enter a shallow sightline.
	// Use the main camera for the shadow pass as well as the color pass.
	vec3 back = MAIN_CAM_INV_VIEW_MATRIX[2].xyz;
	vec2 facing = back.xz/max(length(back.xz),.001);
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	float depth = dot(p.xz,facing);
	float side = abs(dot(p.xz,vec2(-facing.y,facing.x)));
	foreground = min(depth-3.6,7.6-side) - 24.*smoothstep(.83,.97,back.y);
	if (foliage) {
		float breeze = sin(1.48*TIME+.9*p.x-.62*p.z);
		VERTEX.x += .026*breeze*smoothstep(.25,2.8,p.y);
	}
}

void fragment() {
	// The camp canvas has a separate lining. Only leaves need both sides.
	if (foreground>0. || (!foliage && !FRONT_FACING)) discard;
	vec4 base = texture(atlas,UV);
	ALBEDO = base.rgb;
	if (foliage) {
		ALBEDO *= COLOR.rgb;
		ALPHA = base.a;
		ALPHA_SCISSOR_THRESHOLD = .36;
		if (!FRONT_FACING) NORMAL = -NORMAL;
		BACKLIGHT = ALBEDO*.36;
	} else {
		ALPHA = 1.;
	}
	ROUGHNESS = .9;
}
