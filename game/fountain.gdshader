shader_type spatial;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 pos;
varying float foreground;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	pos = p.xz;
	foreground = fountain_mask(pos,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	if (COLOR.r<.5) {
		// The streams and the fountain stem share the same foreground cutaway.
		if (foreground>0.) discard;
		float glint = sin(UV.x*43.-TIME*17.+UV.y*6.28);
		ALBEDO = vec3(.27,.72,.84)*(.84+.32*glint);
		ROUGHNESS = .17;
		SPECULAR = .85;
	} else {
		// Small waves spread from the jets in the nearest basin, dissipating
		// in the channels connecting the four pools.
		vec2 p = pos-fountain_center(pos);
		float r = length(p);
		vec2 grain_a = texture(grain,pos*.43+TIME*vec2(.03,-.04)).xy-.5;
		vec2 grain_b = texture(grain,pos*.87+TIME*vec2(-.046,.028)).xy-.5;
		float wave = sin(58.*r-8.*TIME+1.8*grain_a.x)*exp(-2.*abs(r-.48));
		if (foreground>0.) wave = 0.;
		vec2 slope = .09*grain_a+.061*grain_b+.027*wave*normalize(p+vec2(.0001));
		NORMAL = normalize(mat3(VIEW_MATRIX)*vec3(slope.x,1.,slope.y));
		vec2 cell = abs(fract((pos+slope*.44)*6.)-.5);
		float grout = smoothstep(.44,.5,max(cell.x,cell.y));
		ALBEDO = vec3(.008,.265,.29)*(.82+.17*wave+.39*grain_b.y+.22*grout);
		ROUGHNESS = .105;
		SPECULAR = .85;
	}
}
