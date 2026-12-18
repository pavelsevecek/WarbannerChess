// Gold overlapping waves on a vermilion lacquer frame.
float waves(vec2 p) {
	p *= vec2(2.5,5.);
	float wave = 1.;
	for (int i=0;i<2;i++) {
		vec2 q = fract(p+float(i)*.5)-.5;
		q.y *= .5;
		float r = length(q);
		if (q.y>0. && r<.285) {
			wave = min(wave,abs(fract(r*14.)-.5));
		}
	}
	return 1.-smoothstep(.07,.22,wave);
}

vec3 temple_garden(vec2 p, vec3 micro, out vec2 slope) {
	vec2 d = abs(p);
	float edge = max(d.x,d.y);
	float along = min(d.x,d.y);
	float broad = texture(grain,p*.16).b;
	float fine = texture(grain,p*3.1).b;
	slope = (micro.xy-.5)*.14;
	if (edge>5.) {
		// Comb pale gravel in concentric rings around the stones. Let
		// irregular patches of moss grow back between the beds.
		vec2 offset = d-vec2(2.96,6.45);
		float r = length(offset*vec2(.7,1.));
		float sand = 1.-smoothstep(.86,1.2,r+.41*(broad-.5)+.17*(micro.b-.5));
		float ripple = cos(56.*r+.8*micro.b);
		vec3 moss = mix(vec3(.031,.065,.015),vec3(.24,.32,.083),smoothstep(.21,.83,broad));
		slope = .48*(micro.xy-.5)+sand*.067*offset*ripple;
		return mix(moss,vec3(.46,.412,.336)*(.92+.081*ripple),sand)*(.28+.79*fine+.62*micro.b);
	}
	if (edge>4. && edge<4.42) {
		float line = abs(edge-4.21);
		float gold = 1.-smoothstep(.007,.015,abs(line-.174));
		if (line<.146) gold = max(gold,waves(vec2(along,edge-4.)));
		return mix(vec3(.245,.027,.016),vec3(.86,.53,.163),gold)*(.78+.43*broad);
	}
	bool deck = edge>4.;
	vec2 wood = deck ? vec2(along,edge) : p;
	float dark = 1.-mod(floor(p.x)+floor(p.y),2.);
	if (!deck && dark<.5) wood = wood.yx;
	float fibers = texture(grain,wood*vec2(.17,2.1)+broad*.11).b;
	float rings = sin(115.*wood.y+8.*broad+4.*fibers);
	vec3 tint = deck ? vec3(.282,.119,.058) : mix(vec3(.74,.51,.286),vec3(.074,.122,.123),dark);
	vec2 uv = deck ? vec2(along*.5,(edge-4.42)/.29) : p;
	vec2 inset = .5-abs(fract(uv)-.5);
	float seam = min(inset.x,inset.y);
	return tint*(.66+.33*fibers+.23*broad+.12*micro.b+.036*rings)*mix(.19,1.,smoothstep(0.,.015,seam));
}
