shader_type spatial;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float cutaway = 0.;
uniform bool lit = false;
uniform bool fountain = false;
varying vec3 position;
varying float foreground;

void vertex() {
	position = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	foreground = 0.;
	if (fountain) {
		foreground = fountain_fade(position.xz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	} else if (cutaway>0.) {
		foreground = foreground_mask(position,MAIN_CAM_INV_VIEW_MATRIX[2].xyz,cutaway);
	}
}

void fragment() {
	float fade = cutaway>0. ? smoothstep(-.68,0.,foreground) : foreground;
	if (cutaway_pixel(FRAGCOORD.xy,max(cutaway_fade,fade))) discard;
	vec2 p = position.xz+position.y*vec2(.62,-.77);
	float weather = texture(grain,p*.26).b;
	vec3 stone = texture(grain,p*1.65).rgb;
	vec3 grit = texture(grain,p.yx*4.1).rgb;
	ALBEDO = COLOR.rgb*(.34+.5*weather+.53*stone.b+.29*grit.b);
	// Low vertex alpha marks the temple's paper screens and hanging lights.
	if (lit && COLOR.a<.5) EMISSION = COLOR.rgb*vec3(2.6,1.09,.37);
	NORMAL_MAP = vec3(mix(stone.xy,grit.xy,.3),1.);
	NORMAL_MAP_DEPTH = .48;
	ROUGHNESS = .71+.21*grit.b;
}
