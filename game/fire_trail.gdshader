shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, fog_disabled;

instance uniform float elapsed = 0.;
varying float age;
varying vec2 seed;

float hash(vec2 p) {
	vec3 q = fract(p.xyx*vec3(.1031,.1030,.0973));
	q += dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
		mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}

void vertex() {
	age = clamp(elapsed-INSTANCE_CUSTOM.x,0.,1.);
	float id = float(INSTANCE_ID);
	seed = vec2(hash(vec2(id,3.)),hash(vec2(id,7.)));
	float width = length(MODEL_MATRIX[0].xyz);
	vec3 center = MODEL_MATRIX[3].xyz;
	// Hot gas rises and billows outward as it cools.
	center.y += width*age*(.24+.19*seed.x+.08*sin(.49*id+age*3.));
	center.xz += width*age*(.17*(seed-.5)+vec2(.11*sin(.39*id+age*3.),.08));
	float size = width*(.117+.245*age)*(.76+.47*seed.y);
	vec3 view = (VIEW_MATRIX*vec4(center,1.)).xyz;
	POSITION = PROJECTION_MATRIX*vec4(view+size*VERTEX,1.);
}

void fragment() {
	vec2 p = 2.*UV-1.;
	vec2 flow = p*1.9+seed*38.+vec2(0.,age*3.);
	float billow = noise(flow)+.48*noise(flow*2.43)+.21*noise(flow*5.13)-.84;
	float radius = length(p);
	float density = smoothstep(.0,.85,1.-radius+.65*billow)*(1.-smoothstep(.75,1.,radius));
	float heat = 1.-smoothstep(.0,.16,age-.06*billow);
	vec3 smoke = mix(vec3(.045,.041,.04),vec3(.34,.34,.36),.5+.65*billow);
	vec3 fire = mix(vec3(2.,.065,.006),vec3(8.,1.9,.12),heat*density);
	// A few flecks of hot ash remain visible as the plume breaks up.
	float ember = step(.73,seed.x)*(1.-smoothstep(.025,.105,length(p-(seed-.5)*1.45)));
	ember *= 1.-smoothstep(.12,.48,age);
	ALBEDO = mix(smoke,fire,heat)+vec3(6.,1.1,.04)*ember;
	ALPHA = min(1.,density*(.14+.22*heat)+.8*ember)*(1.-smoothstep(.1,.94,age));
}
