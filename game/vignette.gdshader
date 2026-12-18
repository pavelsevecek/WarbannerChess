shader_type canvas_item;
render_mode unshaded;

uniform float board_width = 0.78;

void fragment() {
	vec2 p = UV / vec2(board_width, 1.0) - vec2(.5);
	float edge = smoothstep(.26, .71, length(p));
	float falloff = smoothstep(.34, .55, max(abs(p.x), abs(p.y)));
	COLOR = vec4(.028,.032,.042, .42*edge+.24*falloff);
}

