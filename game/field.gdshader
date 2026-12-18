shader_type spatial;
// Mark the uneven earth itself so troops and grass always occlude the move hints.
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic;
uniform int cells[64];
uniform int hover = -1;
varying vec2 field_pos;

void vertex() {
	vec3 pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
	field_pos = vec2(pos.x,-pos.z) + vec2(4.);
}

void fragment() {
	ALBEDO = texture(soil, UV).rgb;
	NORMAL_MAP = texture(relief, UV).rgb;
	NORMAL_MAP_DEPTH = .85;
	ROUGHNESS = .94;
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
		vec3 color = code>=4 ? warn : code==3 ? teal : code>0 ? gold : vec3(.87,.8,.58);
		float glow = 0.;
		if (code==3) {
			float disk = 1.-smoothstep(.093-aa,.093+aa,r);
			ALBEDO *= .09+.91*smoothstep(.129-aa,.129+aa,r);
			glow += disk*1.1;
		}
		if ((code!=0 && code!=3) || hot) {
			float thick = code>=2 ? .016 : .009;
			float border = 1.-smoothstep(thick-aa,thick+aa,abs(edge-.462));
			float corners = smoothstep(.25,.35,min(p.x,p.y));
			float solid = (code==1 ? .42 : .76) + (hot ? .24 : 0.);
			glow += solid*(.105 + (hot ? .04 : 0.) + border*(.46+corners*.94));
		}
		EMISSION = glow*color;
	}
}

