shader_type spatial;

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 pos;

void vertex() {
	pos = VERTEX.xz;
}

vec3 koi(vec3 water, vec2 p, float t) {
	// Follow an ellipse, turning the fish with the tangent of its path.
	vec2 axis = vec2(.46,.81);
	vec2 dir = normalize(axis*vec2(-sin(t),cos(t)));
	vec2 delta = p-axis*vec2(cos(t),sin(t));
	float x = dot(delta,dir);
	float y = dot(delta,vec2(-dir.y,dir.x))+.035*sin(7.*TIME+21.*x)*smoothstep(0.,.2,-x);
	float body = length(vec2(x/.145,y/.056));
	float tail = max(abs(x+.163)*22.,abs(y)*20.+(x+.208)*11.);
	float mark = sin(40.*x+1.6*sin(51.*y));
	vec3 scales = mix(vec3(.63,.58,.41),vec3(.94,.158,.044),smoothstep(-.44,.1,mark));
	return mix(water,scales,.82*(1.-smoothstep(.77,1.,min(body,tail))));
}

void fragment() {
	vec2 a = texture(grain,.52*pos+TIME*vec2(.023,.036)).rg-.5;
	vec2 b = texture(grain,.94*pos.yx-TIME*vec2(.04,.014)).rg-.5;
	vec2 q = abs(pos)-vec2(6.71,1.99)+.041*(a+b);
	float t = TIME*.44+sign(pos.x)*1.71+sign(pos.y);
	vec3 water = mix(vec3(.009,.086,.102),vec3(.053,.302,.209),smoothstep(.31,1.,COLOR.r));
	water = koi(water,q,t);
	ALBEDO = koi(water,q*1.23,t+2.47);
	NORMAL_MAP = vec3(.5+.134*(a+b),1.);
	ROUGHNESS = .143;
	SPECULAR = .81;
}
