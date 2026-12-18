shader_type canvas_item;
render_mode unshaded;

// Coordinates are shared with the crown and lettering in result_banner.gd.
uniform vec2 extent;
uniform float elapsed;
uniform int outcome;

float hash(vec2 p) {
	vec3 v = fract(p.xyx * vec3(.1031, .1030, .0973));
	v += dot(v, v.yzx + 33.33);
	return fract((v.x + v.y) * v.z);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = smoothstep(vec2(0.), vec2(1.), fract(p));
	return mix(mix(hash(cell), hash(cell + vec2(1,0)), f.x),
		mix(hash(cell + vec2(0,1)), hash(cell + vec2(1)), f.x), f.y);
}

void fragment() {
	vec2 p = (UV - .5) * extent;
	float t = elapsed;
	if (outcome == 0) {
		float band = 1. - smoothstep(94., 150., abs(p.y));
		COLOR = vec4(.095, .108, .12, COLOR.a * (.16 + .72 * band));
	} else {
		bool win = outcome > 0;
		float open = smoothstep(0., win ? .42 : .95, t);
		float edge = abs(p.y - 8.) - 136. * open;
		float band = 1. - smoothstep(-12., 16., edge);
		float rim = exp(-abs(edge) * .027);
		float shade = 1. - smoothstep(0., .7, length(UV - .5));
		vec2 mist = p * vec2(.004, .014) + vec2(.14, -.07) * t;
		float cloud = noise(mist) * .6 + noise(mist * 2.6 + t * .13) * .3 + noise(mist * 6.) * .1;
		vec3 col;
		float opacity;
		if (win) {
			// Rays radiate from the crest as the two edges fly apart.
			vec2 d = p + vec2(0., 128. * open);
			float angle = atan(d.y, d.x + .001);
			float rays = noise(vec2(cos(angle), sin(angle)) * 22. + .27 * t);
			float halo = exp(-length(d * vec2(.63, 1.)) * .009);
			float burst = exp(-max(0., t - .16) * 6.5);
			float streak = exp(-abs(edge) * .37) * (.42 + burst);
			col = mix(vec3(.055, .055, .08), vec3(.34, .16, .035), cloud * (.42 + rim));
			col += vec3(1., .57, .12) * (rim * (.13 + .29 * cloud) + halo * (.29 + rays*rays));
			col += vec3(1., .8, .36) * (streak + burst * (shade + .1));
			opacity = mix(.5 - .23 * shade, .95, band) + rim * .4 + halo * .6;
		} else {
			col = vec3(.013, .018, .033) + vec3(.043, .072, .095) * cloud;
			col += vec3(.57, .046, .039) * (rim * cloud * cloud + .12 * band * shade);
			opacity = mix(.83 - .21 * shade, .98, band);
		}
		COLOR = vec4(col, min(1., opacity) * COLOR.a);
	}
}
