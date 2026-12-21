shader_type spatial;
// Mark the uneven earth itself so troops and grass always occlude the move hints.
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D drifts : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool desert = false;
uniform bool tundra = false;
uniform bool coast = false;
uniform bool castle = false;
uniform bool volcanic = false;
uniform bool garden = false;
uniform int cells[64];
// Bit flags from ThreatMap. Keep move and check highlights independent.
uniform int threats[64];
uniform int hover = -1;
uniform float hint_glow[64];
uniform int hint_destination = -1;
varying vec2 field_pos;

void vertex() {
	vec3 pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
	field_pos = vec2(pos.x,-pos.z) + vec2(4.);
	if (coast || castle || garden || volcanic) {
		VERTEX.y = 0.;
		// Keep the terrace below the roofline in the distance, with enough
		// paving to fill the near corners when the front gallery is hidden.
		if (garden) VERTEX.xz = clamp(VERTEX.xz,vec2(-18.),vec2(18.));
		NORMAL = vec3(0.,1.,0.);
		TANGENT = vec3(1.,0.,0.);
		BINORMAL = vec3(0.,0.,1.);
	}
}

#include "res://game/paving.gdshaderinc"
#include "res://game/temple.gdshaderinc"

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
	vec3 large = texture(relief,uv).rgb;
	if (volcanic) {
		vec2 slope;
		ALBEDO = temple_garden(xy,micro,slope);
		NORMAL_MAP = vec3(.5+slope,1.);
		ROUGHNESS = (max(abs(xy.x),abs(xy.y))<4.42 ? .37 : .72)+.17*micro.b;
		SPECULAR = .32;
	} else if (coast || castle || garden) {
		vec2 slope;
		ALBEDO = paving(xy,micro,slope);
		NORMAL_MAP = vec3(.5+slope,1.);
		ROUGHNESS = (garden ? .28 : (coast ? .51 : .69))+.17*micro.b;
		SPECULAR = .32;
	} else if (desert || tundra) {
		// Use the same worn square edges, cart tracks and footprints. The
		// coverage map only defines checks inside the boundary of the board.
		float distance_out = max(abs(xy.x),abs(xy.y));
		float verge_fade = smoothstep(3.98,4.055,distance_out);
		float dark = smoothstep(.18,.82,surface.r)*(1.-verge_fade);
		vec3 wind = texture(drifts,vec2(xy.x,-xy.y)*.265).rgb;
		float bank = texture(grain,xy*.108).b;
		float wear_tone = clamp(.46+base.g*3.4,.5,1.36);
		float tracks = surface.b*verge_fade*(1.-smoothstep(6.5,8.,distance_out));
		float grit = micro.b-.5;
		vec2 slope = (micro.xy-.5)*.39+(large.xy-.5)*(.21+.55*tracks);
		if (desert) {
			// Red clay shows through the sand on dark squares.
			vec3 sand = mix(vec3(.48,.227,.077),vec3(.83,.59,.29),bank);
			vec3 clay = mix(vec3(.106,.024,.012),vec3(.31,.103,.033),surface.g*bank);
			ALBEDO = mix(sand,clay,dark)*(.48+.52*wear_tone+.59*grit);
			ALBEDO *= 1.-tracks*(.82-.36*surface.g);
			slope += (large.xy-.5)*.34;
			slope += (wind.xy-.5)*(.6+.34*verge_fade)*(1.-.57*dark)*(1.-tracks);
			ROUGHNESS = .89;
			SPECULAR = .21;
		} else {
			// Snow packs down to blue ice on the trails and dark squares.
			float exposed = max(dark,tracks*(.98-.6*surface.g));
			vec3 snow = vec3(.62,.739,.84)*(.89+.16*bank+.16*grit);
			vec3 ice = mix(vec3(.036,.087,.148),vec3(.153,.283,.355),bank);
			ice += (wind.b*.228+grit*.11)*vec3(.75,.89,1.);
			ALBEDO = mix(snow,ice,exposed)*(.72+.28*wear_tone);
			slope += (wind.xy-.5)*.5*verge_fade*(1.-tracks);
			ROUGHNESS = mix(.91,.37+.2*grit,exposed);
			SPECULAR = mix(.27,.54,exposed);
		}
		NORMAL_MAP = vec3(.5+slope,1.);
	} else {
		ALBEDO = base*(1.+(micro.b-.5)*mix(.78,.4,surface.r));
		vec2 slopes = (large.xy-.5)+(micro.xy-.5)*.57*surface.g;
		NORMAL_MAP = vec3(.5+slopes*.5/max(.5,length(slopes)),large.z);
		NORMAL_MAP_DEPTH = mix(.83,1.12,surface.r);
		ROUGHNESS = clamp(surface.g,.29,.99);
		SPECULAR = mix(.23,.48,surface.b);
	}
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
			if (desert || tundra || coast || castle || garden || volcanic) {
				// Outline highlights against pale terrain and sunlit stone.
				float ink = 1.-smoothstep(thick+.005,thick+.016+aa,abs(edge-.462));
				ALBEDO *= 1.-.78*ink;
			}
			glow += solid*(.105 + (hot ? .04 : 0.) + border*(.46+corners*.94));
		}
		EMISSION = glow*color;
		int threat = threats[sq];
		if (threat!=0) {
			vec3 red = vec3(1.,.065,.045);
			if ((threat & 1)!=0) {
				float wash = 1.-smoothstep(.40,.46,edge);
				ALBEDO *= mix(vec3(1.),vec3(.94,.51,.52),wash);
				EMISSION += red*.082*wash;
			}
			if ((threat & 2)!=0) {
				// Pulse when the opponent's last move introduced an attacker.
				float fresh = (threat & 16)!=0 ? .5+.5*sin(TIME*4.) : 0.;
				float ring = abs(r-.35-.04*fresh);
				ALBEDO *= .15+.85*smoothstep(.033-aa,.033+aa,ring);
				EMISSION += red*(.97+fresh)*(1.-smoothstep(.019-aa,.019+aa,ring));
			}
			if ((threat & 8)!=0) {
				float bracket = max(abs(edge-.385)-.018,.24-min(p.x,p.y));
				ALBEDO *= .12+.88*smoothstep(.01-aa,.01+aa,bracket);
				EMISSION += vec3(.63,.21,1.4)*(1.-smoothstep(-aa,aa,bracket));
			}
			if ((threat & 4)!=0) {
				float diamond = abs(p.x-.36)+p.y;
				float ink = 1.-smoothstep(.103-aa,.103+aa,diamond);
				ALBEDO *= 1.-.94*ink;
				EMISSION *= 1.-ink;
				EMISSION += gold*1.35*(1.-smoothstep(.076-aa,.076+aa,diamond));
			}
		}
		float pulse = hint_glow[sq];
		if (pulse>0.) {
			// Keep the outer border and legal-move disk readable during the sweep.
			vec3 tint = sq==hint_destination ? teal : gold;
			float inset = 1.-smoothstep(.42-aa,.46+aa,edge);
			float dist = abs(edge-.404);
			float rim = 1.-smoothstep(.015-aa,.015+aa,dist);
			// Let the shading fade more slowly than the glow so faint pulses still read on pale stone.
			float pale = smoothstep(.15,.52,dot(ALBEDO,vec3(.2126,.7152,.0722)));
			float ink = 1.-smoothstep(.037-aa,.043+aa,dist);
			ALBEDO *= 1.-sqrt(pulse)*pale*max(.9*inset,ink);
			float fill = inset*(.33+.32*smoothstep(.16,.42,edge))*(1.-pale*ink);
			if (code==3) {
				fill *= smoothstep(.13,.20,r);
			}
			EMISSION += tint*pulse*(fill+1.25*rim);
		}
	}
}

