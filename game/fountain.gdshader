shader_type spatial;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 pos;
varying float foreground;

void vertex() {
	vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	pos = p.xz;
	foreground = fountain_fade(pos,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	vec2 p = pos-fountain_center(pos);
	float r = length(p);
	vec2 a = texture(grain,pos*.43+TIME*vec2(.03,-.04)).xy-.5;
	vec2 b = texture(grain,pos*.87+TIME*vec2(-.046,.028)).xy-.5;
	float wave = sin(58.*r-8.*TIME+1.8*a.x)*exp(-2.*abs(r-.48))*(1.-foreground);
	vec2 slope = .09*a+.061*b+.027*wave*normalize(p+vec2(.0001));
	float foam = 0.;
	if (r<.89 && foreground<1.) {
		// The eight streams land at odd multiples of 22.5 degrees.
		// Reflect one impact into each octant of the pool.
		vec2 hit = .482*vec2(cos(PI/8.),sin(PI/8.));
		vec2 delta = p-sign(p)*(abs(p.x)>abs(p.y) ? hit : hit.yx);
		float d = length(delta);
		vec2 dir = delta/max(d,.001);
		float eddy = texture(grain,pos*.76+TIME*vec2(.049,-.06)).b-.5;
		vec3 churn = texture(grain,2.7*pos+TIME*vec2(.075,-.123)).rgb;
		float bubbles = texture(grain,6.3*pos+TIME*vec2(-.19,.1)).b;
		float ripple = cos(144.*d-14.*TIME+1.5*churn.b);
		// A small core of churned water and broken rafts of bubbles
		// trailing away from the impact with each ripple.
		float froth = 1.-smoothstep(.005,.084,d+.105*eddy+.048*(churn.b-.5));
		float lace = smoothstep(.34,.68,.52*churn.b+.48*bubbles+.06*ripple);
		foam = (.09+.91*lace)*froth*(1.-foreground);
		slope += (1.-foreground)*(.16*dir*ripple*exp(-11.*d)+froth*.94*(churn.xy-.5));
	}
	NORMAL = normalize(mat3(VIEW_MATRIX)*vec3(slope.x,1.,slope.y));
	vec2 cell = abs(fract((pos+slope*.44)*6.)-.5);
	float grout = smoothstep(.44,.5,max(cell.x,cell.y));
	vec3 pool = vec3(.008,.265,.29)*(.82+.17*wave+.39*b.y+.22*grout);
	ALBEDO = mix(pool,vec3(.68,.92,.98),foam);
	ROUGHNESS = .105+.43*foam;
	SPECULAR = .85;
}
