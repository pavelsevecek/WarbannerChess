shader_type canvas_item;
render_mode unshaded;

uniform float elapsed;
uniform bool victory;
varying vec2 pos;
varying float face;

void vertex() {
	pos = VERTEX;
	// Leave the shadow, outline and fine raised edge in their painted colors.
	face = step(.99, COLOR.r);
}

void fragment() {
	if (face > .5) {
		float depth = smoothstep(-40., 40., pos.y);
		if (victory) {
			vec3 gold = mix(vec3(1., 1., .92), vec3(1., .84, .44), depth);
			gold = mix(gold, vec3(.88, .49, .10), smoothstep(.45, .62, depth));
			gold += vec3(.14, .36, .36) * smoothstep(.55, 1., depth);
			float sweep = (elapsed - 1.2) * 1070. - pos.x - .42 * pos.y;
			COLOR.rgb = gold + vec3(.5, .55, .72) * exp(-abs(sweep) * .014);
		} else {
			COLOR.rgb = mix(vec3(.91, .93, .94), vec3(.43, .49, .56), depth);
			COLOR.rgb += vec3(.23, .045, .025) * smoothstep(.82, 1., depth);
		}
	}
}
