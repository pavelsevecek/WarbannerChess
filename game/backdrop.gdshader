shader_type spatial;
render_mode cull_disabled;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform bool foliage = false;
uniform bool palms = false;
uniform bool cutaway = true;
varying float foreground;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	foreground = cutaway ? foreground_mask(p,MAIN_CAM_INV_VIEW_MATRIX[2].xyz,3.6) : -1.;
	if (foliage || palms) {
		float breeze = sin(1.48*TIME+.9*p.x-.62*p.z);
		VERTEX.x += .026*breeze*(palms ? UV.y*UV.y : smoothstep(.25,2.8,p.y));
	}
}

void fragment() {
	// The camp canvas has a separate lining. Only leaves need both sides.
	if (!foliage && !palms && !FRONT_FACING) discard;
	if (cutaway_pixel(FRAGCOORD.xy,max(cutaway_fade,smoothstep(-.68,0.,foreground)))) discard;
	vec4 base = palms ? vec4(1.) : texture(atlas,UV);
	ALBEDO = base.rgb;
	if (foliage || palms) {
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
