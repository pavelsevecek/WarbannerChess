extends Node3D
## The camera, light rig and all imported Blender models.

const Chess = preload("res://game/chess.gd")
const MODEL = [null, preload("res://assets/pawn.glb"), preload("res://assets/knight.glb"),
	preload("res://assets/bishop.glb"), preload("res://assets/rook.glb"),
	preload("res://assets/queen.glb"), preload("res://assets/king.glb")]
const SIZE = [0., 1., .95, 1., 1., 1.145, 1.21]
const REST_ELEVATION := 49.0
const SWORD_REACH := .965
const GUARD_TURN := -.57
const IMPACT_FRAME := 17.
const MACE_IMPACT := 18.
const MACE_REACH := .9
# Mount distances are authored in the local space of the Blender rig.
const TROT_STRIDE := 1.28
const MOUNTED_REACH := .94
const MOUNTED_TURN := .29
const MOUNTED_IMPACT := 24.
const DIST := 27.
var panel_width := 0.
var pieces := {}
var camera := Camera3D.new()
var elevation := REST_ELEVATION
var yaw := 0.
var zoom := 1.
var focus := Vector3.ZERO
var flipped := false
var materials := {}
var soldier_materials := {}
var vestments := {}
var earth := ShaderMaterial.new()
var view_height: float
var rotating: Tween


func _ready() -> void:
	for color in [1,-1]:
		var m := StandardMaterial3D.new()
		m.albedo_texture = preload("res://assets/ivory.png") if color==1 else preload("res://assets/obsidian.png")
		m.metallic_texture = preload("res://assets/finish.png")
		m.roughness_texture = m.metallic_texture
		m.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.metallic = 1.
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		materials[color]=m
		var steel: StandardMaterial3D = m.duplicate()
		steel.albedo_texture = preload("res://assets/soldier_light.png") if color==1 else preload("res://assets/soldier_dark.png")
		steel.roughness_texture = preload("res://assets/soldier_finish.png")
		steel.metallic_texture = steel.roughness_texture
		steel.normal_enabled = true
		steel.normal_texture = preload("res://assets/soldier_normal.png")
		steel.vertex_color_use_as_albedo = true
		soldier_materials[color] = steel
		var robe: StandardMaterial3D = steel.duplicate()
		robe.albedo_texture = preload("res://assets/brocade_light.png") if color==1 else preload("res://assets/brocade_dark.png")
		robe.roughness_texture = preload("res://assets/brocade_finish.png")
		robe.metallic_texture = robe.roughness_texture
		robe.normal_texture = preload("res://assets/brocade_normal.png")
		vestments[color] = robe
	var board := preload("res://assets/board.glb").instantiate()
	add_child(board)
	_paint(board,1)
	earth.shader = preload("res://game/field.gdshader")
	earth.set_shader_parameter("soil",preload("res://assets/field.png"))
	earth.set_shader_parameter("relief",preload("res://assets/field_normal.png"))
	for mesh in board.find_children("*","MeshInstance3D",true,false):
		if mesh.name == "Field":
			mesh.material_override = earth
		elif mesh.name.begins_with("Standard") or mesh.name == "Grasses":
			var mat := ShaderMaterial.new()
			mat.shader = preload("res://game/wind.gdshader")
			var team := -1 if mesh.name.begins_with("Standard_N") else 1
			mat.set_shader_parameter("atlas",materials[team].albedo_texture)
			mat.set_shader_parameter("banner",mesh.name.begins_with("Standard"))
			mesh.material_override = mat
	add_child(camera)
	camera.current=true
	camera.near=.2
	camera.far=85.
	_lights()
	get_viewport().size_changed.connect(frame)
	frame()


func _lights() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("7c99ba")
	sky.sky_horizon_color = Color("ffe7bf")
	sky.ground_horizon_color = Color("ceb495")
	sky.ground_bottom_color = Color("36303a")
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = .38
	env.background_energy_multiplier = .65
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = .87
	env.tonemap_white = 4.
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_light_color = Color("b4b4a4")
	env.fog_depth_begin = 32.
	env.fog_depth_end = 47.
	env.fog_density = .92
	env.fog_sky_affect = .05
	env.ssao_enabled = true
	env.ssao_radius = .38
	env.ssao_intensity = 3.5
	env.ssao_power = 1.55
	env.ssao_light_affect = .8
	env.ssao_detail = .9
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	var key := DirectionalLight3D.new()
	add_child(key)
	key.rotation_degrees = Vector3(-38,-56,0)
	key.light_color = Color("ffdfaf")
	key.light_energy = 2.35
	key.shadow_enabled = true
	key.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	key.directional_shadow_max_distance = 39.
	key.light_angular_distance = 3.0
	key.shadow_bias = .022
	key.shadow_normal_bias = .43
	var rim := DirectionalLight3D.new()
	add_child(rim)
	rim.rotation_degrees = Vector3(-33,145,0)
	rim.light_color = Color("b2d9ff")
	rim.light_energy = .71


func frame() -> void:
	var size := get_viewport().get_visible_rect().size
	var rad := deg_to_rad(elevation)
	var back := Vector3(sin(yaw),0,cos(yaw))
	var span := absf(sin(yaw)) + absf(cos(yaw))
	view_height = maxf(9.55*span*sin(rad)+1.18,10.4*span*size.y/(size.x-panel_width)) / zoom
	var target := focus + Vector3.UP*.06 + back*(.36*sin(rad))
	camera.position = target + (back*cos(rad)+Vector3.UP*sin(rad))*DIST
	camera.look_at(target)
	var near_h := view_height*camera.near/DIST
	camera.set_frustum(near_h,Vector2(near_h*.5*panel_width/size.y,0),camera.near,camera.far)


static func _armored(model: Node) -> bool:
	return model.has_meta("foot_soldier") or model.has_meta("mounted") or model.has_meta("bishop")


func _paint(model: Node, team: int) -> void:
	var surface_material: Material = soldier_materials[team] if _armored(model) else materials[team]
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		mesh.material_override = vestments[team] if mesh.name == "Vestments" else surface_material


static func center(sq: int) -> Vector3:
	return Vector3(sq%8-3.5,0,3.5-(sq>>3))


static func facing(sq: int, color: int, mounted := false) -> float:
	var angle := .64 if mounted else .34
	return (0. if color==1 else PI) + signf(sq%8-3.5)*angle*color


func spawn(sq: int, piece: int) -> Node3D:
	var model: Node3D = MODEL[absi(piece)].instantiate()
	add_child(model)
	if absi(piece)==Chess.PAWN:
		model.set_meta("foot_soldier",true)
	elif absi(piece)==Chess.BISHOP:
		model.set_meta("bishop",true)
	elif absi(piece)==Chess.KNIGHT:
		model.set_meta("mounted",true)
	var team := signi(piece)
	_paint(model,team)
	model.scale = Vector3.ONE*SIZE[absi(piece)]
	model.position = center(sq)
	model.rotation.y = facing(sq,team,model.has_meta("mounted"))
	pieces[sq] = model
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	for clip in ["walk","idle"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	animate(model,"idle",randf_range(.76,1.18))
	player.seek(randf()*player.current_animation_length,true)
	return model


func animate(model: Node3D, clip: String, speed := 1.) -> void:
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	# The infantry and cavalry clips key every joint, allowing direct blends.
	if _armored(model):
		if clip=="idle" and player.current_animation=="idle":
			return
		var blend := .12 if clip!="die" else .055
		player.play(clip,blend if player.is_playing() else 0.,speed)
		player.advance(0)
		return
	player.play("RESET")
	player.advance(0)
	player.play(clip,-1,speed)
	player.advance(0)


func populate(board: PackedInt32Array) -> void:
	for p in pieces.values():
		p.queue_free()
	pieces.clear()
	for sq in 64:
		if board[sq]:
			spawn(sq,board[sq])


# Keep picking and the 2D move markers aligned with the off-centre frustum,
# including on high-DPI displays and during orbit / flip.
func _screen_center() -> Vector2:
	return (get_viewport().get_visible_rect().size - Vector2(panel_width,0))*.5


func project(point: Vector3) -> Vector2:
	var rel := camera.to_local(point)
	var scale_factor := get_viewport().get_visible_rect().size.y*DIST/view_height
	return _screen_center() + Vector2(rel.x,-rel.y)*scale_factor / maxf(.01,-rel.z)


func surface(mouse: Vector2, height := 0.) -> Vector3:
	var dp := (mouse - _screen_center())*view_height/get_viewport().get_visible_rect().size.y
	var ray := camera.basis * Vector3(dp.x,-dp.y,-DIST)
	return camera.position + ray*((height-camera.position.y)/ray.y)


func square_at(mouse: Vector2) -> int:
	var pt := surface(mouse)
	return Chess.square(Vector2i(floori(pt.x+4),floori(4-pt.z)))


func pick(mouse: Vector2, targets: Array) -> int:
	var tile := square_at(mouse)
	# A rider's helmet can project almost a full square behind his mount.
	# Keep exact square centers usable even on a crowded back rank.
	if tile in targets or (tile >= 0 and surface(mouse).distance_to(center(tile)) < .055):
		return tile
	for h in [1.28,1.06,0.,.82,.57,.32,.13]:
		var p := surface(mouse,h)
		var sq := Chess.square(Vector2i(floori(p.x+4),floori(4-p.z)))
		if not pieces.has(sq):
			continue
		if h > 1. and not pieces[sq].has_meta("mounted") and not (h < 1.1 and pieces[sq].has_meta("bishop")):
			continue
		var radius := .19 if h > 1. else (.38 if h == 0. else .30)
		if Vector2(p.x-center(sq).x,p.z-center(sq).z).length() < radius:
			return sq
	return tile


func orbit(delta: Vector2) -> void:
	if rotating and rotating.is_running():
		rotating.kill()
	yaw -= delta.x*.006
	elevation = clampf(elevation+delta.y*.25,14.,87.)
	frame()


func magnify(mouse: Vector2, factor: float) -> void:
	if rotating and rotating.is_running():
		rotating.kill()
	var before := surface(mouse,.35)
	zoom = clampf(zoom*factor,1.,5.)
	frame()
	focus += before-surface(mouse,.35)
	_constrain()


func pan(mouse: Vector2, delta: Vector2) -> void:
	if rotating and rotating.is_running():
		rotating.kill()
	focus += surface(mouse-delta)-surface(mouse)
	_constrain()


func _constrain() -> void:
	var limit := minf((zoom-1.)*4.25,4.)
	focus = Vector3(clampf(focus.x,-limit,limit),0,clampf(focus.z,-limit,limit))
	frame()


func reset_view(flip := false) -> void:
	if rotating:
		rotating.kill()
	if flip:
		flipped = not flipped
	var angle := PI if flipped else 0.
	rotating = create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	rotating.tween_property(self,"yaw",yaw+wrapf(angle-yaw,-PI,PI),.55)
	rotating.tween_property(self,"elevation",REST_ELEVATION,.55)
	rotating.tween_property(self,"zoom",1.,.55)
	rotating.tween_property(self,"focus",Vector3.ZERO,.55)
	rotating.tween_method(func(_t: float): frame(),0.,1.,.55)


func _face(model: Node3D, angle: float, seconds: float) -> void:
	var dest := model.rotation.y + wrapf(angle-model.rotation.y,-PI,PI)
	if model.has_meta("mounted"):
		seconds = maxf(seconds,.09+.13*absf(dest-model.rotation.y))
	await create_tween().tween_property(model,"rotation:y",dest,seconds).set_trans(Tween.TRANS_SINE).finished


func _knight_path(src: int, dst: int) -> Curve3D:
	# The two closest squares flank a knight's diagonal on opposite sides.
	# Bend away from each occupied one and thread the gap if both are busy.
	var chord := center(dst)-center(src)
	var step := -8*roundi(chord.z*.5) if absf(chord.z)>1. else roundi(chord.x*.5)
	var side := Vector3(-chord.z,0,chord.x).normalized()
	var away := side*signf(side.dot(center(src)-center(src+step)))
	var early := pieces.has(src+step)
	var late := pieces.has(dst-step)
	var bend := Vector3.ZERO
	var counter := Vector3.ZERO
	if early and late:
		bend = away*.36
		counter = -bend
	elif early or late:
		bend = away*(.18 if early else -.18)
		counter = bend
	var path := Curve3D.new()
	path.bake_interval = .03
	path.add_point(center(src),Vector3.ZERO,chord/3.0+bend)
	path.add_point(center(dst),-chord/3.0+counter)
	return path


static func _bearing(path: Curve3D, offset: float) -> float:
	var forward := path.sample_baked(minf(path.get_baked_length(),offset+.06))
	forward -= path.sample_baked(maxf(0.,offset-.06))
	return atan2(-forward.x,-forward.z)


func _ride(model: Node3D, path: Curve3D, dst: Vector3) -> void:
	var start := path.get_closest_offset(model.position)
	var end := path.get_closest_offset(dst)
	await _face(model,_bearing(path,start),.12)
	# Travel in units of arc length so planted hooves hold through the bends.
	var seconds := .10+.46*(end-start)
	var stride := TROT_STRIDE*model.scale.x
	animate(model,"walk",.8*(end-start)/(stride*seconds))
	var travel := create_tween()
	travel.tween_method(func(offset: float):
		model.position = path.sample_baked(offset)
		model.rotation.y = _bearing(path,offset)
	,start,end,seconds)
	await travel.finished
	model.position = dst
	animate(model,"idle")


func _march(model: Node3D, dst: Vector3, seconds: float, path: Curve3D = null, arc := Vector3.ZERO) -> void:
	if path:
		await _ride(model,path,dst)
		return
	var src := model.position
	var stride_rate := clampf(.8*src.distance_to(dst)/seconds,1.5,3.6)
	if model.has_meta("foot_soldier") or model.has_meta("bishop"):
		# The baked walk plants each foot over a 0.40-square step.
		var distance := src.distance_to(dst)
		seconds = .12+distance*.71
		if model.has_meta("bishop"):
			seconds -= maxf(0.,distance-2.)*.24
		stride_rate = distance / (.80*seconds)
	animate(model,"walk",stride_rate)
	var track := create_tween()
	track.tween_method(func(t: float):
		model.position = src.lerp(dst,t) + arc*sin(PI*t)
	,0.,1.,seconds)
	await track.finished
	model.position = dst
	animate(model,"idle")


func _castle(move: Dictionary) -> void:
	var tower: Node3D = pieces[move.rook]
	var dst: int = (move.src+move.to)>>1
	var color := signi(move.piece)
	pieces.erase(move.rook)
	pieces[dst] = tower
	await _face(tower,signf(move.rook-dst)*PI*.5,.12)
	await _march(tower,center(dst),.65,null,Vector3.BACK*.85*color)
	await _face(tower,facing(dst,color),.15)


func perform(move: Dictionary, impact: Callable) -> void:
	var model: Node3D = pieces[move.src]
	var dx := center(move.to)-model.position
	var distance := dx.length()
	var heading := atan2(-dx.x,-dx.z)
	var color := signi(move.piece)
	var mounted := model.has_meta("mounted")
	var path := _knight_path(move.src,move.to) if mounted else null
	var duration := .24 + .166*distance
	if move.rook >= 0:
		_castle(move)
		duration = .66
	pieces.erase(move.src)
	if not mounted:
		await _face(model,heading,.13)
	if move.captured:
		var victim: Node3D = pieces[move.capture]
		var dest := center(move.capture)
		var swordsman := model.has_meta("foot_soldier")
		var reach := SWORD_REACH if swordsman else .86
		var contact := IMPACT_FRAME/30. if swordsman else .41
		if mounted:
			reach = MOUNTED_REACH*model.scale.x
			contact = MOUNTED_IMPACT/30.
		elif model.has_meta("bishop"):
			reach = MACE_REACH
			contact = MACE_IMPACT/30.
		if victim.has_meta("mounted"):
			reach += .085
		var stop := dest - model.position.direction_to(dest)*reach
		if mounted:
			stop = path.sample_baked(path.get_baked_length()-reach)
		elif move.capture != move.to:
			stop = center(move.to)
		var falling_soldier := _armored(victim)
		if falling_soldier:
			# Turn a horse broadside so its head clears the attacking blade.
			var guard := GUARD_TURN if swordsman else 0.
			if victim.has_meta("mounted"):
				guard = PI*.5
			_face(victim,atan2(dest.x-stop.x,dest.z-stop.z)+guard,.29)
		if model.position.distance_to(stop) > .2:
			await _march(model,stop,duration,path)
		var strike := dest-model.position
		var aim := atan2(-strike.x,-strike.z) + (MOUNTED_TURN if mounted else 0.)
		await _face(model,aim,.08)
		animate(model,"attack",1. if _armored(model) else 1.32)
		await get_tree().create_timer(contact).timeout
		impact.call()
		animate(victim,"die",1. if falling_soldier else 1.65)
		var fall := create_tween()
		if falling_soldier:
			# Let the shoulders and helmet settle before removing the casualty.
			fall.tween_interval(1.12 if victim.has_meta("foot_soldier") else 1.4)
			var meshes := victim.find_children("*","MeshInstance3D",true,false)
			fall.tween_method(func(fade: float):
				for mesh in meshes:
					mesh.transparency = fade
			,0.,1.,.23)
		else:
			fall.tween_interval(.52 if mounted or model.has_meta("bishop") else .4)
			fall.tween_property(victim,"position:y",-.5,.28).set_trans(Tween.TRANS_QUAD)
		await fall.finished
		victim.queue_free()
		pieces.erase(move.capture)
		if model.position.distance_to(center(move.to)) > .02:
			await _march(model,center(move.to),.29,path)
	else:
		await _march(model,center(move.to),duration,path)
		impact.call()
	pieces[move.to] = model
	animate(model,"idle",randf_range(.76,1.18))
	await _face(model,facing(move.to,color,mounted),.14)
	if move.promote:
		model.queue_free()
		var promoted := spawn(move.to,move.promote*color)
		var full := promoted.scale
		promoted.scale = full*.05
		await create_tween().tween_property(promoted,"scale",full,.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).finished


