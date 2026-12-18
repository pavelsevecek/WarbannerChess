extends SceneTree
## Render the actual in-game rooks and materials with a close inspection camera.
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
	root.get_texture().get_image().save_png("res://.preview/rook_"+label+".png")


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
		if k not in [0,63]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[0]
	second = stage.pieces[63]
	if "--frames" in OS.get_cmdline_user_args():
		await sequence()
		quit()
		return
	first.position = Vector3(-.63,0,.02).rotated(Vector3.UP,-.49)
	second.position = Vector3(.63,0,-.02).rotated(Vector3.UP,-.49)
	first.rotation.y = PI+.11
	second.rotation.y = PI-1.18
	pose(first,"idle",9)
	pose(second,"idle",63)
	look(Vector3(0,.76,0),-.49,.199,1.87)
	await shot("pair")
	second.position.x = 8.
	first.rotation.y = PI
	look(first.position+Vector3(0,.417,.446),-.76,.194,.44)
	await shot("ram")
	look(first.position+Vector3(0,.74,0),2.84,.313,1.88)
	await shot("back")
	look(first.position+Vector3(0,.74,0),-.04,.142,1.85)
	await shot("front")
	look(first.position+Vector3(0,.74,0),1.54,.148,1.85)
	pose(first,"walk",7)
	await shot("side")
	first.rotation.y = -PI*.5
	second.rotation.y = PI
	second.position = first.position+Vector3(Stage.RAM_REACH+Stage.TOWER_CLEARANCE,0,0)
	look(Vector3(-.05,.72,0),-.3,.24,1.93)
	pose(first,"attack",Stage.RAM_IMPACT)
	pose(second,"die",0)
	await shot("contact")
	for frame in [12,21,29,44]:
		pose(first,"attack",minf(48,frame+Stage.RAM_IMPACT))
		pose(second,"die",frame)
		look(first.position+Vector3(.72,.67,0),.55,.51,2.33)
		await shot("fall"+str(frame))
	quit()


# A 30 fps study of the imported clips, with the same slow motion on
# both sides of the impact. Three wheel revolutions bring the ram to range.
func sequence() -> void:
	var out := "res://.preview/rook_frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var yaw := -.94
	var axis := Vector3.RIGHT.rotated(Vector3.UP,yaw)
	var reach := Stage.RAM_REACH+Stage.TOWER_CLEARANCE
	first.rotation.y = yaw-PI*.5
	second.rotation.y = yaw+PI
	second.position = axis*reach*.5
	for frame in 306:
		var walk := clampf((frame-84.)/90.,0.,1.)
		var travel := walk-sin(TAU*walk)*.105
		first.position = -axis*(reach*.5+3.*TAU*Stage.WHEEL_RADIUS*(1.-travel))
		if frame<84:
			pose(first,"idle",frame)
		elif frame<174:
			pose(first,"walk",fposmod(travel*90.,30.))
		elif frame<186:
			pose(first,"idle",frame-174.)
		elif frame<266:
			pose(first,"attack",(frame-186.)*.6)
		else:
			pose(first,"idle",frame-266.)
		if frame<221:
			pose(second,"idle",fposmod(frame+49.,90.))
		else:
			pose(second,"die",minf(48.,(frame-221.)*.6))
		if frame<84:
			var reveal := smoothstep(22.,81.,frame)
			var target := first.position+axis*(.44-.412*reveal)+Vector3.UP*(.438+.31*reveal)
			look(target,yaw+.87-.39*frame/84.,.16+.064*reveal,.50+1.40*reveal)
		elif frame<186:
			var close := smoothstep(126.,177.,frame)
			var target := first.position+axis*(.038+.505*close)+Vector3.UP*.738
			look(target,yaw-.68+.49*walk,.206+.077*walk,1.886+.183*close)
		elif frame<226:
			var draw := smoothstep(186.,207.,frame)-smoothstep(209.,221.,frame)
			look(Vector3(.0,.496,.0)-axis*(.04+.09*draw),yaw-.075+.23*draw,.136,1.017)
		else:
			var fall := smoothstep(226.,301.,frame)
			look(axis*(.084+.12*fall)+Vector3.UP*(.76-.138*fall),yaw+.13+.48*fall,
					.266+.39*fall,2.03+.49*fall)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%frame,.976)
		await process_frame
