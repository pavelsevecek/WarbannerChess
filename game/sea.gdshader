shader_type spatial;
#include "res://game/coastline.gdshaderinc"

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 coast_pos;

void vertex() {
	coast_pos = VERTEX.xz;
}

void fragment() {
	vec2 p = coast_pos;
	float shore = coastline(p);
	// Crossing swells bend the fine capillary ripples. They also move the
	// line of breaking surf in and out against the foot of the island.
	float tide = sin(2.8*p.x+.93*p.y+TIME*1.65);
	float roll = sin(4.2*p.y-.81*p.x+TIME*1.13+.53*tide);
	vec2 uv = p+.065*vec2(roll,tide);
	float swell = texture(grain,uv*vec2(.075,.14)+TIME*vec2(.014,.023)).b;
	vec3 ripple = texture(grain,uv*vec2(.21,.53)+TIME*vec2(-.034,.051)).rgb;
	float froth = texture(grain,uv.yx*.88+TIME*vec2(.06,.04)).b;
	float distance_out = shore+.073*roll+.047*tide+.27*(swell-.5);
	float edge = 1.-smoothstep(.015,.45,distance_out);
	float surf = smoothstep(.65,1.08,edge+.61*froth+.31*ripple.b);
	float shallows = 1.-smoothstep(.05,3.8,shore+1.63*(swell-.5));
	vec3 sea = mix(vec3(.008,.089,.164),vec3(.034,.497,.431),shallows);
	sea *= .68+.57*swell+.22*ripple.b+.064*roll;
	ALBEDO = mix(sea,vec3(.76,.9,.93),surf);
	vec2 slope = .39*(ripple.xy-.5)+vec2(.062*tide,.061*roll)+.16*(swell-.5);
	NORMAL_MAP = vec3(.5+slope,1.);
	ROUGHNESS = mix(.19,.58,surf);
	SPECULAR = .65;
}
