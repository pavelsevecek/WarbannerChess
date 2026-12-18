extends SceneTree
## Render the actual in-game cavalry and materials with a close inspection camera.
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
	lens.dof_blur_far_distance = 5.05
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
	root.get_texture().get_image().save_png("res://.preview/knight_"+label+".png")


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	root.add_child(stage)
	await process_frame
	stage.populate(Chess.new().board)
	await shot("opening")
	for k in stage.pieces.keys():
		if k not in [1,62]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[1]
	second = stage.pieces[62]
	if "--frames" in OS.get_cmdline_user_args():
		await sequence()
		quit()
		return
	first.position = Vector3(-.78,0,-.09)
	second.position = Vector3(.76,0,.07)
	first.rotation.y = PI+.58
	second.rotation.y = PI-.95
	pose(first,"idle",9)
	pose(second,"idle",38)
	look(Vector3(0,.74,0),-.05,.21,1.87)
	await shot("pair")
	second.position.x = 8.
	first.rotation.y = -.5*PI
	look(first.position+Vector3(0,.75,0),.02,.09,1.67)
	await shot("side")
	look(first.position+Vector3(0,1.03,0),.95,.12,1.)
	await shot("armor")
	look(first.position+Vector3(0,.74,0),-1.,.29,1.69)
	await shot("back")
	pose(first,"walk",6)
	look(first.position+Vector3(0,.73,0),.28,.18,1.74)
	await shot("walk")
	first.rotation.y += Stage.MOUNTED_TURN
	second.rotation.y = PI
	second.position = first.position+Vector3(Stage.MOUNTED_REACH*Stage.SIZE[Chess.KNIGHT]+.085,0,0)
	look(Vector3(-.28,.78,0),-.11,.32,1.82)
	pose(first,"attack",24)
	pose(second,"die",0)
	await shot("contact")
	pose(first,"attack",42)
	pose(second,"die",32)
	look(Vector3(-.23,.62,0),.53,.57,1.85)
	await shot("fall")
	quit()


# Record a 30 fps study of the actual game clips using --fixed-fps 30 -- --frames.
func sequence() -> void:
	var out := "res://.preview/knight_frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var stride := Stage.TROT_STRIDE*first.scale.x
	var reach := Stage.MOUNTED_REACH*first.scale.x+.085
	var start := Vector3(.27-3.*stride,0.,-.52)
	first.position = start
	second.position = Vector3(.27+reach,0.,start.z)
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5
	for model in [first,second]:
		var player := model.get_node("AnimationPlayer") as AnimationPlayer
		player.play("idle",0.,1.)
		player.seek(0. if model==first else .77,true)
	for frame in 279:
		match frame:
			90:
				stage.animate(first,"walk")
			162:
				stage.animate(first,"idle")
			174:
				stage.animate(first,"attack",.75)
			206:
				stage.animate(second,"die",.85)
			237:
				stage.animate(first,"idle")
		var step := clampf((frame-90.)/72.,0.,1.)
		var turn := smoothstep(162.,174.,frame)
		first.position = start+Vector3.RIGHT*(step*stride*3.)
		first.rotation.y = -PI*.5+Stage.MOUNTED_TURN*turn
		second.rotation.y = PI*.5*(1.+smoothstep(131.,171.,frame))
		if frame<90:
			var u := frame/90.
			var wide := smoothstep(.09,1.,u)
			look(first.position+Vector3(.096+.074*wide,1.06-.315*wide,0),
					1.1-.98*u,.138+.064*u,1.04+.75*wide)
		else:
			var approach := smoothstep(130.,174.,frame)
			var swing := smoothstep(169.,194.,frame)
			var fall := smoothstep(202.,262.,frame)
			var center := first.position+Vector3(.17+.29*approach+.17*fall,
					.745+.117*swing-.26*fall,0)
			look(center,.12-.23*step-.17*approach+.68*fall,.202+.136*approach+.197*fall,
					1.79+.18*approach+.16*swing-.015*fall)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%frame,.976)
		await process_frame

