shader_type spatial;

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 pos;
varying vec3 rock_normal;

void vertex() {
	pos = VERTEX;
	rock_normal = NORMAL;
}

// Blend the three projections so mineral streaks don't stretch into long
// stripes where a rock face turns away from one of the texture planes.
vec4 sample_rock(vec3 q, vec3 weights) {
	vec3 x = texture(grain,q.yz).rgb;
	vec3 y = texture(grain,q.zx).rgb;
	vec3 z = texture(grain,q.xy).rgb;
	return weights.x*vec4(0.,x.xy-.5,x.b)
		+ weights.y*vec4(y.y-.5,0.,y.x-.5,y.b)
		+ weights.z*vec4(z.xy-.5,0.,z.b);
}

void fragment() {
	float up = max(0.,rock_normal.y);
	vec3 weights = rock_normal*rock_normal;
	weights /= max(dot(weights,vec3(1.)),.001);
	float weather = sample_rock(pos*.31,weights).w;
	vec4 relief = sample_rock(pos*1.41,weights);
	vec4 grit = sample_rock(pos*4.7,weights);
	float seam = pos.y*86.+dot(pos.xz,vec2(14.,-23.))+4.*weather+1.3*relief.w;
	float vein = smoothstep(.91,1.,cos(seam)) * smoothstep(.42,.72,weather);
	vec3 granite = COLOR.rgb*(.11+.57*weather+.76*relief.w+.54*grit.w+.42*vein);

	// UV.x varies from stone to stone. Moss favors sheltered ledges and
	// breaks into flecks of pale lichen along the edges of each patch.
	float growth = .53*weather+.31*relief.w+.16*grit.w+.31*UV.x+.25*up;
	float moss = smoothstep(.86,.95,growth);
	float lichen = smoothstep(.73,.83,growth)*smoothstep(.62,.81,grit.w);
	granite = mix(granite,vec3(.31,.33,.18),lichen*.64);
	vec3 green = mix(vec3(.025,.044,.009),vec3(.19,.25,.044),smoothstep(.28,.83,relief.w));
	green *= (.39+1.13*grit.w)*(.58+.42*up);
	float wet = UV.y*(1.-smoothstep(.039,.084,pos.y+.043*(weather-.5)));
	ALBEDO = mix(granite,green,moss)*(1.-.49*wet);
	ROUGHNESS = mix(.79+.16*moss,.33,wet);
	// Transform the grain slope into view space without a UV seam at the crown.
	vec3 bump = mix(relief.xyz,grit.xyz,.43);
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX)*bump*(.97+.44*moss));
}
