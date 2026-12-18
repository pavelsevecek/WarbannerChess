shader_type spatial;
render_mode cull_disabled;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform bool cherry = false;
varying vec3 pos;

void vertex() {
	pos = VERTEX;
	float phase = 1.65*TIME+.81*pos.x+.67*pos.z;
	VERTEX.x += .008*pos.y*sin(phase);
	if (COLOR.a<.5) {
		// Each tile in the 2x2 atlas is rooted along its bottom edge.
		float tip = 1.-fract(2.*UV.y);
		VERTEX.y += .009*tip*sin(2.17*phase+pos.x*3.);
	}
}

void fragment() {
	if (cutaway_pixel(FRAGCOORD.xy,cutaway_fade)) discard;
	// Only the leafy sprays use the cutout atlas. The trunks, fine branches
	// and individual azalea flowers share their mesh but stay opaque.
	ALPHA = 1.;
	ALPHA_SCISSOR_THRESHOLD = .31;
	if (COLOR.a<.5) {
		vec4 spray = texture(atlas,UV);
		ALPHA = spray.a;
		ALBEDO = COLOR.rgb*spray.rgb;
		vec3 up = VIEW_MATRIX[1].xyz;
		if (dot(NORMAL,up)<0.) NORMAL = -NORMAL;
		NORMAL = normalize(NORMAL+.3*up);
		BACKLIGHT = ALBEDO*(cherry ? .46 : .27);
		if (cherry) EMISSION = .063*ALBEDO;
	} else {
		if (!FRONT_FACING) NORMAL = -NORMAL;
		vec2 p = pos.xz*vec2(6.1,5.3)+pos.y*vec2(.79,-.87);
		float bark = texture(grain,p).b;
		float fleck = texture(grain,pos.xz+pos.y*vec2(.56,5.2)).b;
		ALBEDO = COLOR.rgb*(.26+.91*bark+.56*fleck);
		BACKLIGHT = ALBEDO*.14;
	}
	ROUGHNESS = .86;
}
