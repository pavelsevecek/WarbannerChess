shader_type spatial;
// Mark the uneven earth itself so troops and grass always occlude the move hints.
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int cells[64];
uniform int hover = -1;
uniform float hint_glow[64];
uniform int hint_destination = -1;
varying vec2 field_pos;

void vertex() {
	vec3 pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
	field_pos = vec2(pos.x,-pos.z) + vec2(4.);
}

void fragment() {
	// The green channel encodes roughness. Water settles in the two cart ruts.
	// Sample in world space so distant slopes retain their texel density
	// even where the terrain mesh drops to a coarser level of detail.
	vec2 xy = field_pos-vec2(4.);
	vec2 verge = 6.+abs(mod(abs(xy),4.)-2.);
	vec2 uv = .5+vec2(1.,-1.)*sign(xy)*mix(abs(xy),verge,step(vec2(8.),abs(xy)))/16.;
	vec3 surface = texture(wear,uv).rgb;
	vec3 micro = texture(grain,xy*vec2(.93,-.93)).rgb;
	vec3 base = texture(soil,uv).rgb;
	ALBEDO = base*(1.+(micro.b-.5)*mix(.78,.4,surface.r));
	vec3 large = texture(relief,uv).rgb;
	vec2 slopes = (large.xy-.5)+(micro.xy-.5)*.57*surface.g;
	NORMAL_MAP = vec3(.5+slopes*.5/max(.5,length(slopes)),large.z);
	NORMAL_MAP_DEPTH = mix(.83,1.12,surface.r);
	ROUGHNESS = clamp(surface.g,.29,.99);
	SPECULAR = mix(.23,.48,surface.b);
	ivec2 tile = ivec2(floor(field_pos));
	vec2 p = abs(fract(field_pos)-.5);
	float r = length(p);
	float edge = max(p.x,p.y);
	float aa = clamp(fwidth(edge),.002,.04);
	if (all(greaterThanEqual(tile,ivec2(0))) && all(lessThan(tile,ivec2(8)))) {
		int sq = tile.y*8 + tile.x;
		int code = cells[sq];
		// Broad contact shadow beneath resting figures.
		if (code>=8) {
			ALBEDO *= 1.-.46*exp(-26.*dot(p,p));
			code-=8;
		}
		bool hot = hover==sq;
		vec3 gold = vec3(1.,.59,.105);
		vec3 teal = vec3(.17,1.,.63);
		vec3 warn = vec3(1.,.105,.025);
		vec3 queued = vec3(.14,.52,1.);
		vec3 color = code>=6 ? queued : code>=4 ? warn : code==3 ? teal : code>0 ? gold : vec3(.87,.8,.58);
		float glow = 0.;
		if (code==3) {
			float disk = 1.-smoothstep(.093-aa,.093+aa,r);
			ALBEDO *= .09+.91*smoothstep(.129-aa,.129+aa,r);
			glow += disk*1.1;
		}
		if ((code!=0 && code!=3) || hot) {
			float thick = code>=2 && code!=6 ? .016 : .009;
			float border = 1.-smoothstep(thick-aa,thick+aa,abs(edge-.462));
			float corners = smoothstep(.25,.35,min(p.x,p.y));
			float solid = (code==1 || code==6 ? .42 : .76) + (hot ? .24 : 0.);
			glow += solid*(.105 + (hot ? .04 : 0.) + border*(.46+corners*.94));
		}
		EMISSION = glow*color;
		float pulse = hint_glow[sq];
		if (pulse>0.) {
			// Keep the outer border and legal-move disk readable during the sweep.
			vec3 tint = sq==hint_destination ? teal : gold;
			float inset = 1.-smoothstep(.42-aa,.46+aa,edge);
			float rim = 1.-smoothstep(.015-aa,.015+aa,abs(edge-.404));
			float fill = inset*(.33+.32*smoothstep(.16,.42,edge));
			if (code==3) {
				fill *= smoothstep(.13,.20,r);
			}
			EMISSION += tint*pulse*(fill+1.25*rim);
		}
	}
}

