// A continuous inlaid border around the playing surface. The inner edge
// of the border always meets the seams of the 64 full-size stone slabs.
vec3 inlay(float along, float across) {
	vec3 bronze = vec3(.57,.323,.104);
	vec3 trim = coast ? vec3(.042,.136,.15) : vec3(.068,.039,.028);
	float line = abs(abs(across-.21)-.17);
	float pattern;
	if (garden) {
		// Overlapping squares form the eight-pointed stars on the portal.
		vec2 p = abs(vec2(fract(along*2.+.5)*.5-.25,across-.21));
		float star = min(max(p.x,p.y),.7071*(p.x+p.y));
		float link = abs(.25-p.x+p.y-.115);
		trim = mix(vec3(.012,.054,.17),vec3(.015,.38,.37),1.-smoothstep(.075,.102,star));
		float edge = min(min(abs(star-.099),abs(star-.041)),link);
		pattern = 1.-smoothstep(.005,.018,edge);
		// Clear the centers of alternate medallions for the ranks and files.
		if (abs(fract(along)-.5)<.25) {
			float octagon = max(max(p.x,p.y),.7071*(p.x+p.y));
			trim = vec3(.011,.039,.104);
			pattern = 1.-smoothstep(.005,.016,min(abs(octagon-.132),link));
		}
	} else if (coast) {
		// A repeated Greek key made from two interlocking angular spirals.
		vec2 p = vec2(fract(along*2.),(across-.21)*3.6+.5);
		vec2 a = abs(p-vec2(.4,.41))-vec2(.28,.26);
		vec2 b = abs(p-vec2(.9,.59))-vec2(.28,.26);
		b.x = min(b.x,abs(p.x+.1)-.28);
		float d = min(max(a.x,abs(a.y)),max(b.x,abs(b.y)));
		d = min(d,min(max(abs(p.x-.12),a.y),max(abs(p.x-.62),b.y)));
		pattern = 1.-smoothstep(.031,.063,d);
	} else {
		// The brass diamonds mirror the ornament used on the menu borders.
		vec2 p = abs(vec2(fract(along)-.5,across-.21));
		float d = min(abs(p.x+p.y-.108),abs(.086-p.y));
		pattern = 1.-smoothstep(.005,.019,d);
	}
	float rim = 1.-smoothstep(.009,.023,line);
	return mix(trim,bronze,max(rim,pattern));
}

vec3 paving(vec2 xy, vec3 micro, out vec2 slope) {
	vec2 size = vec2(1.);
	float edge = max(abs(xy.x),abs(xy.y));
	bool board = edge<=4.;
	float vein = texture(grain,xy*vec2(.172,.098)).b;
	float grit = micro.b-.5;
	vec2 chip = (micro.xy-.5)*.019;
	vec2 uv = xy+chip;
	if (!board) {
		// Stagger the courses of smaller paving blocks beyond the board.
		size = garden ? vec2(.59,.59) : (coast ? vec2(.78,.52) : vec2(.58,.32));
		if (coast && edge>6.46) {
			size = vec2(.47,.34);
			uv = mat2(vec2(.7071,.7071),vec2(-.7071,.7071))*uv;
		}
		uv /= size;
		uv.x += .5*mod(floor(uv.y),2.);
	}
	vec2 cell = floor(uv);
	vec2 local = fract(uv)-.5;
	vec2 inset = (.5-abs(local))*size;
	float gap = min(inset.x,inset.y)+.008*grit;
	float tone = fract(dot(cell,vec2(.7548777,.5698403)));
	vec3 base;
	float dark = 1.-mod(floor(xy.x)+floor(xy.y),2.);
	if (garden) {
		// A diagonal mineral grain runs through the lapis and ivory marble.
		float band = dot(xy,vec2(3.,-5.))+vein*10.+micro.b*1.3+tone*3.;
		float trace = smoothstep(.86,1.,sin(band));
		base = board ? mix(vec3(.8,.714,.544),vec3(.029,.081,.226),dark)
		             : mix(vec3(.45,.302,.179),vec3(.69,.533,.345),tone);
		base *= .85+.26*vein+.17*grit;
		base *= 1.+trace*(board ? mix(-.12,.37,dark) : -.09);
		slope = (micro.xy-.5)*.12;
	} else if (board) {
		vec3 light = coast ? vec3(.749,.676,.505) : vec3(.545,.399,.252);
		vec3 shade = coast ? vec3(.066,.212,.204) : vec3(.102,.111,.14);
		base = mix(light,shade,dark);
	} else {
		base = coast ? mix(vec3(.48,.384,.259),vec3(.67,.621,.506),tone)
		             : mix(vec3(.142,.123,.11),vec3(.32,.273,.217),tone);
		if (coast && edge>6.46) {
			// Dark volcanic paving with pale marble approaches to the porticoes.
			float along = min(abs(xy.x),abs(xy.y));
			base = mix(vec3(.118,.103,.09),vec3(.27,.25,.23),tone);
			if (along<1.33) base *= vec3(1.75,1.6,1.38);
			if (abs(along-1.33)<.087) base = vec3(.41,.205,.116);
			if (abs(abs(along-1.33)-.09)<.025) base = vec3(.65,.515,.336);
		}
	}
	if (!garden) {
		float fissure = texture(drifts,xy*.31+chip).b;
		base *= .65+.22*tone+.5*vein+.4*grit;
		base *= 1.-fissure*(coast ? .38 : .21);
		slope = (micro.xy-.5)*(coast ? .31 : .58);
	}
	vec2 bevel = 1.-smoothstep(vec2(.004),vec2(.032),inset);
	slope += sign(local)*bevel*.205;
	base *= mix(.18,1.,smoothstep(.002,.019,gap));
	if (edge>4. && edge<4.42) {
		float along = abs(xy.x)>abs(xy.y) ? xy.y : xy.x;
		base = inlay(along,edge-4.)*(.78+.46*vein+.52*grit);
		slope = (micro.xy-.5)*.36;
	}
	if (coast && abs(edge-6.34)<.12) {
		float band = abs(edge-6.34);
		base = (band<.075 ? vec3(.226,.093,.06) : vec3(.6,.481,.34))*(.7+.42*vein+.21*grit);
	}
	return base;
}
