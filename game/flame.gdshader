shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, fog_disabled;

varying vec3 entry;
varying vec3 ray;
instance uniform float phase = 0.;
instance uniform bool wrap_weapon = false;
instance uniform vec2 trail = vec2(0.);
varying float t;
varying vec3 drift;
const int STEPS = 16;

void vertex() {
	// Anchor the base to the wick. Heat rises even when a wrist or arrow turns.
	float size = length(MODEL_MATRIX[0].xyz);
	// Wrap the base of the fire around the weapon's edge or crest.
	// Stretch along the path of a flying projectile without narrowing the flame.
	vec3 axis = vec3(trail.x,1.,trail.y);
	vec3 right = normalize(vec3(1.,-trail.x,0.));
	mat3 basis = mat3(right,axis,normalize(cross(right,axis)));
	vec3 center = MODEL_MATRIX[3].xyz + axis*(wrap_weapon ? .29 : .43)*size;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(center+size*(basis*VERTEX),1.);
	entry = VERTEX;
	vec3 eye = transpose(basis)*(CAMERA_POSITION_WORLD-center)/size;
	eye.y /= dot(axis,axis);
	ray = VERTEX-eye;
	t = TIME+phase+float(INSTANCE_ID)*.317;
	drift = vec3(.06*sin(5.*t)+.02*sin(12.3*t),.05*sin(9.7*t),.05*sin(6.7*t));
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
	vec3 fire = vec3(0.);
	for (int i=0; i<STEPS; i++) {
		float lean = smoothstep(.1,.65,p.y);
		float h = p.y-lean*drift.y;
		vec2 sway = vec2(.04*sin(7.*h-5.*t)+.03,.035*sin(9.*h-6.*t));
		vec2 xz = p.xz-h*sway-lean*drift.xz;
		vec3 flow = vec3(xz*8.,h*4.2-5.*t);
		float eddy = noise3(flow)+.38*noise3(flow*2.4)-.69;
		float heat = 1.-length(xz)*4.85-h*h*1.46 + (.7+h)*eddy;
		if (wrap_weapon) heat -= 1.-smoothstep(.02,.25,h);
		float flame = smoothstep(.0,.35,heat)*smoothstep(.04,.16,h)*(1.-smoothstep(.8,1.,p.y));
		vec3 tint = mix(vec3(2.,.04,.003),vec3(9.,1.2,.03),smoothstep(.08,.48,heat));
		tint += vec3(7.,5.,1.3)*smoothstep(.49,.84,heat);
		fire += tint*flame;
		p += dir*step_size;
	}
	ALBEDO = fire*step_size*(wrap_weapon ? vec3(1.42,1.,.68) : vec3(2.5));
	ALPHA = 1.;
}
