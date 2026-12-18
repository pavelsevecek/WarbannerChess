shader_type spatial;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float cutaway = 0.;
uniform bool basalt = false;
uniform bool fountain = false;
varying vec3 position;
varying float foreground;
varying float up;

void vertex() {
	position = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	foreground = 0.;
	if (fountain) {
		foreground = fountain_mask(position.xz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	} else if (cutaway>0.) {
		foreground = foreground_mask(position,MAIN_CAM_INV_VIEW_MATRIX[2].xyz,cutaway);
	}
	up = (MODEL_NORMAL_MATRIX * NORMAL).y;
}

void fragment() {
	if (foreground>0.) discard;
	vec2 p = position.xz+position.y*vec2(.62,-.77);
	float weather = texture(grain,p*.26).b;
	vec3 stone = texture(grain,p*1.65).rgb;
	vec3 grit = texture(grain,p.yx*4.1).rgb;
	ALBEDO = COLOR.rgb*(.34+.5*weather+.53*stone.b+.29*grit.b);
	if (basalt) {
		// Rust collects along splits between the dark faces of the basalt.
		float iron = smoothstep(.63,.85,weather+.32*(stone.b-.5));
		ALBEDO *= mix(vec3(.92,1.,1.09),vec3(1.8,.95,.66),iron);
		ALBEDO *= .84+.36*max(up,0.);
	}
	NORMAL_MAP = vec3(mix(stone.xy,grit.xy,.3),1.);
	NORMAL_MAP_DEPTH = basalt ? .88 : .48;
	ROUGHNESS = (basalt ? .56 : .71)+.21*grit.b;
}
