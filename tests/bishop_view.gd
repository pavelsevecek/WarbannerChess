extends SceneTree
## Render the actual in-game bishops and materials with a close inspection camera.
const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
var stage := Stage.new()
var first: Node3D
var second: Node3D
var lens := CameraAttributesPractical.new()


func _initialize() -> void:
	call_deferred("run")


func look(at: Vector3, yaw: float, pitch: float, height: float) -> void:
	var cam := stage.camera
	var dir := Vector3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch))
	cam.set_perspective(rad_to_deg(2.*atan(height/8.4)),.035,28.)
	cam.position = at+dir*4.2
	cam.look_at(at)
	lens.dof_blur_far_enabled = true
	lens.dof_blur_far_distance = 4.79
	lens.dof_blur_far_transition = 1.8
	lens.dof_blur_amount = .095
	cam.attributes = lens


func pose(model: Node3D, clip: String, frame: float) -> void:
	var player := model.get_node("AnimationPlayer") as AnimationPlayer
	player.play(clip,0.)
	player.seek(frame/30.,true)
	player.pause()


func shot(label: String) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://.preview/bishop_"+label+".png")


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	root.add_child(stage)
	await process_frame
	stage.populate(Chess.new().board)
	await shot("opening")
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA)
	for light in stage.find_children("*","DirectionalLight3D",true,false):
		light.light_angular_distance = minf(light.light_angular_distance,1.25)
	for k in stage.pieces.keys():
		if k not in [2,61,10]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[2]
	second = stage.pieces[61]
	if "--frames" in OS.get_cmdline_user_args():
		await sequence()
		quit()
		return
	var pawn: Node3D = stage.pieces[10]
	pawn.position = Vector3(0,0,.03)
	pawn.rotation.y = PI-.08
	pose(pawn,"idle",14)
	first.position = Vector3(-.83,0,-.035)
	second.position = Vector3(.83,0,.035)
	first.rotation.y = PI+.39
	second.rotation.y = PI-.51
	pose(first,"idle",9)
	pose(second,"idle",63)
	look(Vector3(0,.714,0),-.06,.143,1.68)
	await shot("compare")
	pawn.queue_free()
	first.position = Vector3(-.5,0,-.04)
	second.position = Vector3(.5,0,.04)
	look(Vector3(-.04,.705,0),-.06,.165,1.61)
	await shot("pair")
	first.position = Vector3(-.224,0,-.01)
	second.position = Vector3(.218,0,.01)
	first.rotation.y = PI+.19
	second.rotation.y = PI-.26
	look(Vector3(-.025,.878,0),-.06,.079,.596)
	await shot("mitres")
	first.position = Vector3(-.5,0,-.04)
	second.position.x = 8.
	first.rotation.y = PI
	look(first.position+Vector3(0,.922,0),.36,.043,.439)
	await shot("portrait")
	look(first.position+Vector3(0,.923,0),-1.56,.062,.444)
	await shot("profile")
	look(first.position+Vector3(0,.914,0),2.72,.115,.468)
	await shot("nape")
	look(first.position+Vector3(-.063,.963,0),-.41,.11,1.11)
	await shot("armor")
	look(first.position+Vector3(0,.7,0),2.91,.23,1.62)
	await shot("back")
	for frame in [1,11,18,25]:
		pose(first,"walk",frame)
		look(first.position+Vector3(0,.7,0),-1.14 if frame%2 else .25,.19,1.66)
		await shot("walk"+str(frame))
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5+Stage.STAFF_GUARD
	second.position = first.position+Vector3(Stage.STAFF_REACH,0,0)
	look(Vector3(.08,.682,0),2.81,.292,1.79)
	for frame in [11,15,18,21,27,31]:
		pose(first,"attack",frame)
		pose(second,"die",maxi(0,frame-18))
		await shot("contact" if frame==18 else "swing"+str(frame))
	pose(first,"attack",37)
	pose(second,"die",41)
	look(Vector3(.14,.60,0),.35,.56,1.98)
	await shot("fall")
	quit()


# Fixed-step recording of the four imported clips. The overhead swing and
# release are slowed equally on both sides of the impact for inspection.
func sequence() -> void:
	stage.pieces[10].queue_free()
	var out := "res://.preview/bishop_frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5+Stage.STAFF_GUARD
	first.position = Vector3(-2.85,0,.32)
	second.position = first.position+Vector3.RIGHT*(2.4+Stage.STAFF_REACH)
	for model in [first,second]:
		var player := model.get_node("AnimationPlayer") as AnimationPlayer
		player.play("idle",0.,1.)
		player.seek(.12 if model==first else .76,true)
	for frame in 282:
		match frame:
			81:
				stage.animate(first,"walk")
			171:
				stage.animate(first,"idle")
			184:
				stage.animate(first,"attack",.75)
			208:
				stage.animate(second,"die",.75)
			239:
				stage.animate(first,"idle")
		var step := clampf((frame-81.)/90.,0.,1.)
		first.position.x = -2.85+2.4*step
		if frame<81:
			var u := frame/81.
			var widen := smoothstep(.18,1.,u)
			look(first.position+Vector3(.03,.923-.225*widen,0),
					1.20+.65*u,.072+.136*u,.526+1.127*widen)
		elif frame<116:
			var u := (frame-81.)/35.
			look(first.position+Vector3(0,.69,0),-1.067+.56*u,.225-.05*u,1.69)
		else:
			var approach := smoothstep(134.,175.,frame)
			var swing := smoothstep(182.,201.,frame)-smoothstep(203.,226.,frame)
			var fall := smoothstep(206.,265.,frame)
			var center := first.position+Vector3(.095+.485*approach+.18*fall,
					.702+.029*swing-.102*fall,0)
			look(center,2.46+.34*approach+.64*fall,.134+.151*approach+.33*fall,
					1.68+.091*approach+.09*swing+.27*fall)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%frame,.976)
		await process_frame
