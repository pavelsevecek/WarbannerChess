extends SceneTree
## Render the actual in-game soldier and materials with a close inspection camera.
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
	lens.dof_blur_far_distance = 4.61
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
	root.get_texture().get_image().save_png("res://.preview/pawn_"+label+".png")


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	root.add_child(stage)
	await process_frame
	stage.populate(Chess.new().board)
	await shot("opening")
	for k in stage.pieces.keys():
		if k not in [11,52]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[11]
	second = stage.pieces[52]
	if "--frames" in OS.get_cmdline_user_args():
		await sequence()
		quit()
		return
	first.position = Vector3(-.45,0,-.05)
	second.position = Vector3(.52,0,.04)
	first.rotation.y = PI+.16
	second.rotation.y = PI-.64
	pose(first,"idle",14)
	pose(second,"idle",39)
	look(Vector3(0,.51,0),-.06,.235,1.29)
	await shot("pair")
	look(Vector3(-.45,.70,-.05),-.7,.15,.72)
	await shot("armor")
	look(Vector3(-.45,.52,-.05),2.8,.27,1.2)
	await shot("back")
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5+Stage.GUARD_TURN
	second.position.x=first.position.x+Stage.SWORD_REACH
	second.position.z=-.05
	look(Vector3(0,.55,0),.38,.22,1.40)
	pose(first,"attack",Stage.IMPACT_FRAME)
	pose(second,"die",1)
	await shot("contact")
	pose(first,"attack",38)
	pose(second,"die",31)
	look(Vector3(.1,.46,0),.31,.43,1.4)
	await shot("fall")
	quit()


# Record a silent 30 fps study of the imported clips with --fixed-fps 30.
func sequence() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview/motion"))
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5+Stage.GUARD_TURN
	var stride := .8*first.scale.x
	first.position = Vector3(-.45-2.*stride,0,.45)
	second.position = Vector3(Stage.SWORD_REACH-.45,0,.45)
	stage.animate(first,"idle")
	stage.animate(second,"idle")
	for frame in 255:
		var t := frame / 30.
		match frame:
			0:
				first.get_node("AnimationPlayer").seek(.1,true)
				second.get_node("AnimationPlayer").seek(1.4,true)
			81:
				stage.animate(first,"walk")
			141:
				stage.animate(first,"idle")
			153:
				stage.animate(first,"attack",.75)
			176:
				stage.animate(second,"die",.85)
			204:
				stage.animate(first,"idle")
		if frame<81:
			var u := t/2.7
			look(first.position+Vector3(0,.72-.18*u,.025),1.27+.32*u,.15+.095*u,.70+.52*u)
		else:
			first.position.x = -.45+clampf(t-4.7,-2.,0.)*stride
			var u := smoothstep(2.7,4.95,t)
			var fall := smoothstep(5.9,7.6,t)
			var center := first.position+Vector3(.23+.25*u+.17*fall,.56-.12*fall,0)
			look(center,.56-.33*u-.18*fall,.17+.12*u+.14*fall,1.31+.19*u+.04*fall)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("res://.preview/motion/%04d.jpg"%frame,.974)
		await process_frame

