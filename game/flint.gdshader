shader_type spatial;
#include "res://game/sightline.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool outcrop = false;
uniform bool snow = false;
uniform bool sandstone = false;
uniform bool basalt = false;
varying vec3 position;
varying float foreground;
varying float up;

void vertex() {
	position = VERTEX;
	foreground = foreground_mask(position,MAIN_CAM_INV_VIEW_MATRIX[2].xyz,9.);
	up = NORMAL.y;
}

void fragment() {
	if (outcrop && foreground>0.) discard;
	// Project the grain across the rock faces, including the sloping sides.
	vec2 p = position.xz + position.y*vec2(.42,-.72);
	vec3 silica = texture(grain,2.36*p).rgb;
	vec3 grit = texture(grain,6.4*p.yx).rgb;
	float bands = sin(position.y*127. + position.x*31. + silica.b*5.);
	vec3 tint = sandstone ? vec3(.39,.16,.078) : vec3(.191,.176,.151);
	if (basalt) tint = vec3(.075,.078,.088);
	if (outcrop) {
		// Sedimentary bands follow the same strata across broken slabs.
		float erosion = texture(grain,p*.21).b;
		float seam = position.y*17.+position.x*.84+position.z*1.42+erosion*2.1+.31*silica.b;
		float strata = sin(seam)+.61*sin(seam*2.3)+.24*sin(seam*6.7);
		tint = vec3(.64+.71*erosion);
		tint *= mix(vec3(.64,.59,.49),vec3(1.35,1.29,1.24),smoothstep(-.86,1.,strata));
		bands = strata;
	}
	ALBEDO = COLOR.rgb*tint*(.28+.86*silica.b+.60*grit.b+.084*bands);
	NORMAL_MAP = vec3(mix(silica.xy,grit.xy,.58),1.);
	NORMAL_MAP_DEPTH = .81;
	ROUGHNESS = .79+.18*silica.b;
	if (snow) {
		// Broken snow line along the ledges, bare stone on the steep faces.
		float cover = smoothstep(.38,.67,up+.53*(silica.b-.5)+.12*bands);
		ALBEDO = mix(ALBEDO,vec3(.61,.74,.84)*(.88+.24*grit.b),cover);
		NORMAL_MAP_DEPTH *= 1.-.78*cover;
	}
}
