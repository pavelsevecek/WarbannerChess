shader_type spatial;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 position;

void vertex() {
	position = VERTEX;
}

void fragment() {
	// Project the grain across the rock faces, including the sloping sides.
	vec2 p = position.xz + position.y*vec2(.42,-.72);
	vec3 silica = texture(grain,2.36*p).rgb;
	vec3 grit = texture(grain,6.4*p.yx).rgb;
	float bands = sin(position.y*127. + position.x*31. + silica.b*5.);
	ALBEDO = COLOR.rgb*vec3(.191,.176,.151)*(.28+.86*silica.b+.60*grit.b+.084*bands);
	NORMAL_MAP = vec3(mix(silica.xy,grit.xy,.58),1.);
	NORMAL_MAP_DEPTH = .81;
	ROUGHNESS = .79+.18*silica.b;
}
