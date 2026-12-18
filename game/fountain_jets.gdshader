shader_type spatial;
render_mode blend_mix, depth_draw_never;
#include "res://game/sightline.gdshaderinc"

uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
varying float visibility;
varying vec2 flow;

// Normalized time of flight along the parabola in art/garden.py.
const float FLIGHT = .72;

void vertex() {
	vec2 center = fountain_center(VERTEX.xz);
	visibility = 1.-fountain_fade(VERTEX.xz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	if (COLOR.r<.25) {
		// Transport the same irregularities from the nozzle to the pool.
		// The falling water progressively separates into beads.
		float t = UV.x;
		float phase = t-TIME/FLIGHT;
		float loose = smoothstep(.22,.99,t);
		float swell = sin(63.*phase+29.*UV.y)+.58*sin(108.*phase+43.*UV.y);
		VERTEX += NORMAL*swell*(.0009+.0016*loose);
		VERTEX.xz += (.001+.003*loose)*sin(phase*vec2(34.,42.)+UV.y*vec2(75.,36.));
		flow = vec2(.55*phase,UV.y*14.)+.062*vec2(NORMAL.x+.4*NORMAL.y,NORMAL.z);
	} else {
		// Each quad starts on the radius of its own jet. Green and blue
		// store independent phase and trajectory seeds for the droplets.
		vec2 dir = normalize(VERTEX.xz-center);
		float seed = COLOR.b;
		float spin = 53.*seed+12.*COLOR.g;
		vec2 scatter = vec2(cos(spin),sin(spin));
		vec3 velocity;
		float age;
		float radius = .0012+.0025*fract(8.*seed);
		if (COLOR.r<.75) {
			// Drops leave the core with slightly different launch velocities.
			age = fract(TIME/(FLIGHT*.76)+COLOR.g);
			float t = .24+.76*age;
			VERTEX.xz = center+dir*(.032+.45*t)+scatter*(.016+.032*age*seed);
			VERTEX.y = .628+.99*t-1.547*t*t+.023*sin(spin*3.)*t;
			velocity = vec3(.45*dir.x,.99-3.094*t,.45*dir.y);
		} else {
			// A shorter ballistic flight from the splash at the foot of the jet.
			float lift = .036+.10*seed*seed;
			age = fract(TIME/(.57*sqrt(lift))+COLOR.g);
			vec2 travel = scatter*(.052+.055*fract(14.*seed));
			VERTEX.xz = center+.482*dir+travel*age;
			VERTEX.y = .071+4.*lift*age*(1.-age);
			velocity = vec3(travel.x,4.*lift*(1.-2.*age),travel.y);
			radius *= 1.65;
		}
		// Align the elongated glint with the direction of travel on screen.
		vec2 motion = (mat3(VIEW_MATRIX)*velocity).xy;
		vec2 up = normalize(motion+vec2(0.,.0001));
		vec2 corner = UV*2.-1.;
		vec2 offset = vec2(up.y,-up.x)*corner.x+up*corner.y*(1.+min(1.6,length(motion)));
		VERTEX += mat3(INV_VIEW_MATRIX)*vec3(offset,0.)*radius;
		visibility *= smoothstep(0.,.12,age)*(1.-smoothstep(.91,1.,age));
		flow = corner;
	}
}

void fragment() {
	if (visibility<=0.) discard;
	if (COLOR.r<.25) {
		vec3 swirl = texture(grain,flow).rgb;
		vec3 bubbles = texture(grain,flow.yx*2.4).rgb;
		float foam = smoothstep(.34,.83,.58*swirl.b+.42*bubbles.b+.12*UV.x);
		float edge = pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),1.7);
		NORMAL = normalize(NORMAL+vec3(swirl.xy-.5,bubbles.x-.5)*1.3);
		ALBEDO = mix(vec3(.54,.78,.85),vec3(.97,1.,1.),foam);
		EMISSION = ALBEDO*(.09+.37*foam+.43*edge);
		ROUGHNESS = .12+.27*foam;
		SPECULAR = .88;
		ALPHA = visibility*min(.94,.24+.53*foam+.36*edge);
	} else {
		float r = dot(flow,flow);
		if (r>1.) discard;
		NORMAL = vec3(flow,sqrt(1.-r));
		ALBEDO = vec3(.86,.97,1.);
		EMISSION = ALBEDO*(.57+.41*COLOR.b);
		ROUGHNESS = .16;
		ALPHA = visibility*.84*(1.-smoothstep(.32,1.,r));
	}
}
