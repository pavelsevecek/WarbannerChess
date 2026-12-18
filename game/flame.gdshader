shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled;

instance uniform vec3 drift = vec3(0.);
varying vec3 entry;
varying vec3 ray;
varying float phase;
const int STEPS = 16;

void vertex() {
	entry = VERTEX;
	ray = VERTEX - (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD,1.)).xyz;
	phase = dot(NODE_POSITION_WORLD.xz,vec2(1.7,3.1));
}

float hash(vec3 p) {
	p = fract(p*.1031);
	p += dot(p,p.yzx+33.33);
	return fract((p.x+p.y)*p.z);
}

float noise3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = smoothstep(vec3(0.),vec3(1.),fract(p));
	vec3 x = vec3(1.,0.,0.), y = x.yxz, z = x.yzx;
	return mix(mix(mix(hash(i),hash(i+x),f.x),mix(hash(i+y),hash(i+x+y),f.x),f.y),
		mix(mix(hash(i+z),hash(i+x+z),f.x),mix(hash(i+y+z),hash(i+1.),f.x),f.y),f.z);
}

void fragment() {
	// Integrate through the fire in local space so it also reads from overhead.
	vec3 dir = normalize(ray);
	vec3 exit_dist = (.5 - sign(dir)*entry)/max(abs(dir),vec3(.0001));
	float step_size = min(exit_dist.x,min(exit_dist.y,exit_dist.z))/float(STEPS);
	vec3 p = entry + dir*step_size*.5 + vec3(0.,.5,0.);
	float t = TIME+phase;
	vec3 fire = vec3(0.);
	for (int i=0; i<STEPS; i++) {
		float lean = smoothstep(.1,.65,p.y);
		float h = p.y-lean*drift.y;
		vec2 sway = vec2(.04*sin(7.*h-5.*t)+.03,.035*sin(9.*h-6.*t));
		vec2 xz = p.xz-h*sway-lean*drift.xz;
		vec3 flow = vec3(xz*8.,h*4.2-5.*t);
		float eddy = noise3(flow)+.38*noise3(flow*2.4)-.69;
		float heat = 1.-length(xz)*4.85-h*h*1.46 + (.7+h)*eddy;
		float flame = smoothstep(.0,.35,heat)*smoothstep(.04,.16,h)*(1.-smoothstep(.8,1.,p.y));
		vec3 tint = mix(vec3(2.,.04,.003),vec3(9.,1.2,.03),smoothstep(.08,.48,heat));
		tint += vec3(7.,5.,1.3)*smoothstep(.49,.84,heat);
		fire += tint*flame;
		p += dir*step_size;
	}
	ALBEDO = fire*step_size*2.5;
	ALPHA = 1.;
}
