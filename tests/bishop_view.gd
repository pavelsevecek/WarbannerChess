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
	for k in stage.pieces.keys():
		if k not in [2,61]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[2]
	second = stage.pieces[61]
	if "--frames" in OS.get_cmdline_user_args():
		await sequence()
		quit()
		return
	first.position = Vector3(-.5,0,-.04)
	second.position = Vector3(.5,0,.04)
	first.rotation.y = PI+.39
	second.rotation.y = PI-.51
	pose(first,"idle",9)
	pose(second,"idle",63)
	look(Vector3(0,.57,0),-.06,.165,1.37)
	await shot("pair")
	second.position.x = 8.
	first.rotation.y = PI
	look(first.position+Vector3(0,.84,0),-.41,.11,.71)
	await shot("armor")
	look(first.position+Vector3(0,.56,0),2.91,.23,1.34)
	await shot("back")
	for frame in [1,11,18,25]:
		pose(first,"walk",frame)
		look(first.position+Vector3(0,.56,0),-1.14 if frame%2 else .25,.19,1.3)
		await shot("walk"+str(frame))
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5
	second.position = first.position+Vector3(Stage.MACE_REACH,0,0)
	look(Vector3(-.05,.61,0),-.03,.235,1.46)
	pose(first,"attack",Stage.MACE_IMPACT)
	pose(second,"die",0)
	await shot("contact")
	pose(first,"attack",37)
	pose(second,"die",41)
	look(Vector3(.14,.46,0),.35,.56,1.55)
	await shot("fall")
	quit()


# Fixed-step recording of the four imported clips. The overhead swing and
# release are slowed equally on both sides of the impact for inspection.
func sequence() -> void:
	var out := "res://.preview/bishop_frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5
	first.position = Vector3(-2.85,0,.32)
	second.position = first.position+Vector3.RIGHT*(2.4+Stage.MACE_REACH)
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
			look(first.position+Vector3(.03,.833-.253*widen,0),
					1.20+.65*u,.12+.088*u,.70+.656*widen)
		elif frame<116:
			var u := (frame-81.)/35.
			look(first.position+Vector3(0,.577,0),-1.067+.56*u,.225-.05*u,1.36)
		else:
			var approach := smoothstep(134.,175.,frame)
			var swing := smoothstep(182.,201.,frame)-smoothstep(203.,226.,frame)
			var fall := smoothstep(206.,265.,frame)
			var center := first.position+Vector3(.095+.355*approach+.18*fall,
					.58+.061*swing-.122*fall,0)
			look(center,.42-.22*approach+.15*fall,.134+.108*approach+.38*fall,
					1.36+.096*approach+.114*swing+.35*fall)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%frame,.976)
		await process_frame
