extends Control
## A single, dismissible flourish over the field. The HUD and its buttons stay live.

const Chess = preload("res://game/chess.gd")
enum Outcome { DEFEAT = -1, DRAW = 0, VICTORY = 1 }
const GOLD = Color("ffdb80")
const RUBY = Color("b0473d")
const SILVER = Color("bec7d0")
const INK = Color("100f16")
const TITLE_SIZE := 112

var outcome := Outcome.DRAW
var elapsed := 0.
var heading := ""
var subtitle := ""
var _duration := 0.
var _serif: Font
var _display := FontVariation.new()
var _band := ColorRect.new()
var _letters := Node2D.new()
var _glow := GradientTexture2D.new()
var _motes := PackedVector4Array()
var _unit := 1.


func setup(font: Font) -> void:
	hide()
	mouse_filter = MOUSE_FILTER_IGNORE
	clip_contents = true
	_serif = font
	_display.base_font = font
	_display.spacing_glyph = 6
	_band.mouse_filter = MOUSE_FILTER_IGNORE
	_band.show_behind_parent = true
	_band.material = ShaderMaterial.new()
	_band.material.shader = preload("res://game/result_band.gdshader")
	add_child(_band)
	_band.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_letters.material = ShaderMaterial.new()
	_letters.material.shader = preload("res://game/result_title.gdshader")
	_letters.draw.connect(_draw_title)
	add_child(_letters)
	_glow.gradient = Gradient.new()
	_glow.gradient.colors = PackedColorArray([Color("fff5a2"),Color("ffaf1e00")])
	_glow.fill = GradientTexture2D.FILL_RADIAL
	_glow.fill_from = Vector2(.5,.5)
	_glow.fill_to = Vector2(1.,.5)
	var rng := RandomNumberGenerator.new()
	rng.seed = 51
	for i in 220:
		_motes.append(Vector4(rng.randf_range(-1.,1.),rng.randf_range(-1.,1.),
			rng.randf_range(.5,1.6),rng.randf_range(.5,2.2)))


func play(game: Chess, computer_side: int, wait_for_kneel: bool) -> void:
	if game.winner==0:
		outcome = Outcome.DRAW
	elif computer_side==game.winner:
		outcome = Outcome.DEFEAT
	else:
		outcome = Outcome.VICTORY
	heading = game.result if outcome==Outcome.DRAW else game.reason
	subtitle = game.reason if outcome==Outcome.DRAW else game.result
	# Leave the field clear for the kneel. The victory title then lands
	# on the second downbeat, with the same end time as the music.
	elapsed = -1.4 if wait_for_kneel else 0.
	_duration = (3.6 if outcome==Outcome.DRAW else 5.) + elapsed
	modulate.a = 0.
	_band.material.set_shader_parameter("outcome",outcome)
	_letters.material.set_shader_parameter("victory",outcome==Outcome.VICTORY)
	_letters.visible = outcome!=Outcome.DRAW
	_letters.queue_redraw()
	show()


func advance(delta: float, field: Vector2) -> void:
	elapsed += delta
	if elapsed<0.:
		return
	if elapsed>=_duration:
		hide()
		return
	size = field
	_unit = minf(field.x/1200.,field.y/900.)
	var win := outcome==Outcome.VICTORY
	modulate.a = smoothstep(0.,.14 if win else .7,elapsed)*(1.-smoothstep(_duration-.65,_duration,elapsed))
	_band.material.set_shader_parameter("extent",size/_unit)
	_band.material.set_shader_parameter("elapsed",elapsed)
	var enter := smoothstep(.18,.46 if win else 1.12,elapsed)
	var zoom := 1.+.33*(1.-enter)-.035*sin(PI*smoothstep(.35,.68,elapsed)) if win else 1.
	_letters.position = size*.5+Vector2.UP*_unit*(16.+(0. if win else 23.*(1.-enter)))
	_letters.scale = Vector2.ONE*_unit*zoom
	_letters.modulate.a = enter
	_letters.material.set_shader_parameter("elapsed",elapsed)
	queue_redraw()


func _draw_title() -> void:
	var text := heading.to_upper()
	var at := Vector2(-_display.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,TITLE_SIZE).x*.5,39.)
	var win := outcome==Outcome.VICTORY
	_letters.draw_string_outline(_display,at+Vector2.DOWN*5,text,HORIZONTAL_ALIGNMENT_LEFT,-1,TITLE_SIZE,8,Color("090508b0"))
	_letters.draw_string_outline(_display,at,text,HORIZONTAL_ALIGNMENT_LEFT,-1,TITLE_SIZE,4,Color("783609") if win else INK)
	_letters.draw_string(_display,at+Vector2.DOWN*2,text,HORIZONTAL_ALIGNMENT_LEFT,-1,TITLE_SIZE,Color("b26718") if win else Color("51222a"))
	_letters.draw_string(_display,at,text,HORIZONTAL_ALIGNMENT_LEFT,-1,TITLE_SIZE,Color.WHITE)


func _diamond(at: Vector2, r: float, tint: Color) -> void:
	draw_colored_polygon(PackedVector2Array([at+Vector2.UP*r,at+Vector2.RIGHT*r,
		at+Vector2.DOWN*r,at+Vector2.LEFT*r]),tint)


func _crest(win: bool) -> void:
	# Each half pivots away from the crack on defeat.
	var split := 0. if win else smoothstep(.57,1.45,elapsed)
	var light := GOLD if win else SILVER
	var dark := Color("ad5911") if win else Color("484354")
	var rise := smoothstep(.22,.63 if win else 1.,elapsed)
	if rise<=0.:
		return
	var center := size*.5+Vector2.UP*(107.+21.*rise-9.*split)*_unit
	if win:
		draw_set_transform(center,0.,Vector2.ONE*_unit*rise)
		draw_circle(Vector2.ZERO,48.,Color("341c0d"),true,-1.,true)
		draw_circle(Vector2.ZERO,48.,GOLD,false,2.,true)
		draw_circle(Vector2.ZERO,44.,Color("a87330"),false,1.,true)
	for side in [-1.,1.]:
		var scale_xy := Vector2(side,1.)*_unit*rise
		draw_set_transform(center,0.,scale_xy)
		if win:
			for i in 16:
				var ray := Vector2.UP.rotated(i*.093)
				draw_line(ray*53.,ray*(70. if i%3 else 84.),Color(GOLD,.68),1.,true)
			# Swept feathers echo the wings on the sidebar rook.
			for i in 6:
				var p := Vector2(55.+i*14.,0)
				draw_polygon(PackedVector2Array([p,p+Vector2(31,-30+i*4),p+Vector2(11,0)]),
					PackedColorArray([dark,Color("fffcd1"),light]))
		var at := center+Vector2(side*8.,side*3.)*split*_unit
		draw_set_transform(at,split*side*.32,scale_xy)
		var crown := PackedVector2Array([Vector2(0,-29),Vector2(17,1),Vector2(39,-17),
			Vector2(29,16),Vector2(0,16)])
		if not win:
			crown.append_array(PackedVector2Array([Vector2(-side*4,5),Vector2(side*4,-6)]))
		draw_colored_polygon(crown,light)
		draw_colored_polygon(PackedVector2Array([Vector2(17,1),Vector2(39,-17),Vector2(29,16)]),dark)
		draw_polyline(crown,Color("ffface") if win else SILVER,1.6,true)
		draw_line(Vector2(0,23),Vector2(30,23),light,5.,true)
		_diamond(Vector2(40,-21),4.,light)
	if win:
		_diamond(Vector2(0,-35),5.,light)
		_diamond(Vector2(0,3),8.,INK)
		_diamond(Vector2(0,3),4.,GOLD)


func _particles(win: bool, half_width: float) -> void:
	var t := elapsed
	var burst := 1.-exp(-t*3.4)
	for i in _motes.size():
		var mote := _motes[i]
		var speed := mote.z
		var r := mote.w
		if win:
			var flight := Vector2(half_width*mote.x,signf(mote.y)*118.+pow(mote.y,3.)*225.)
			var p := flight*burst+Vector2(22.*sin(t*speed+mote.y*8.),(1.-t)*speed*42.)
			var shine := (.62+.38*sin(mote.x*23.+t*speed*5.))*smoothstep(95.,145.,absf(p.y))
			var tint := Color(GOLD,shine)
			if t<.95:
				draw_line(p-flight*(1.-burst)*.12,p,tint,r,true)
			var radius := Vector2.ONE*5.*r
			draw_texture_rect(_glow,Rect2(p-radius,2.*radius),false,Color(1,1,1,.42*shine))
			_diamond(p,r*1.25,Color(Color("fff2b6"),shine))
			if i%9==0:
				draw_line(p-Vector2.UP*r*4.,p+Vector2.UP*r*4.,tint,1.,true)
				draw_line(p-Vector2.LEFT*r*3.,p+Vector2.LEFT*r*3.,tint,1.,true)
		else:
			var p := Vector2(half_width*mote.x+18.*sin(t*speed),wrapf(mote.y*500.+t*speed*65.,-500.,500.))
			var tint := RUBY if i%5==0 else SILVER
			draw_line(p,p+Vector2(-r,r*1.5),Color(tint,.35),r,true)


func _draw() -> void:
	if elapsed<0.:
		return
	var center := size*.5
	var half_width := center.x/_unit
	draw_set_transform(center,0.,Vector2.ONE*_unit)
	if outcome==Outcome.DRAW:
		draw_string(_serif,Vector2(-half_width,5),heading,HORIZONTAL_ALIGNMENT_CENTER,size.x/_unit,83,Color("e3e5e6"))
		draw_string(_serif,Vector2(-half_width,65),subtitle,HORIZONTAL_ALIGNMENT_CENTER,size.x/_unit,34,SILVER)
		return
	var win := outcome==Outcome.VICTORY
	var accent := GOLD if win else RUBY
	_particles(win,half_width)
	var reveal := smoothstep(.45,1. if win else 1.55,elapsed)
	var width := _serif.get_string_size(subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,44).x
	var baseline := 89.+16.*(1.-reveal)
	draw_string(_serif,Vector2(-width*.5,baseline),subtitle,HORIZONTAL_ALIGNMENT_LEFT,-1,44,
		Color(Color("fff5dc") if win else SILVER,reveal))
	for side in [-1.,1.]:
		draw_set_transform(center,0.,Vector2(side,1.)*_unit)
		var edge := smoothstep(0.,.42 if win else .95,elapsed)
		for y in [-128.,144.]:
			var start := (158. if win else 65.) if y<0. else 26.
			var end := lerpf(start,half_width,edge)
			draw_line(Vector2(start,y),Vector2(end,y),Color(accent,edge),2.,true)
			draw_line(Vector2(start,y+signf(y)*6.),Vector2(end,y+signf(y)*6.),Color(accent,edge*.5),1.,true)
			_diamond(Vector2(start,y),5.,Color(accent,edge))
		var p := Vector2(width*.5+28.,baseline-15.)
		_diamond(p,5.,Color(accent,reveal))
		draw_line(p+Vector2(12,0),p+Vector2(12.+116.*reveal,0),Color(accent,reveal*.8),1.5,true)
		_diamond(Vector2(0,144),10.,Color(accent,edge))
		_diamond(Vector2(0,144),6.,Color(INK,edge))
		_diamond(Vector2(0,144),3.,Color(accent,edge))
	_crest(win)
