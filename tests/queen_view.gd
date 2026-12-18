extends SceneTree
## Render the actual in-game queens and materials with a close inspection camera.
const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
var stage := Stage.new()
var first: Node3D
var second: Node3D
var lens := CameraAttributesPractical.new()
var prefix := "queen_"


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
	root.get_texture().get_image().save_png("res://.preview/"+prefix+label+".png")


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	root.add_child(stage)
	await process_frame
	for army: String in Stage.ARMIES:
		if "--"+army in OS.get_cmdline_user_args():
			stage.set_piece_set(1,army)
			stage.set_piece_set(-1,army)
			prefix = army+"_queen_"
	var axe := stage.piece_set(1)=="vikings"
	stage.populate(Chess.new().board)
	await shot("opening")
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA)
	for light in stage.find_children("*","DirectionalLight3D",true,false):
		light.light_angular_distance = minf(light.light_angular_distance,1.25)
	for k in stage.pieces.keys():
		if k not in [3,59]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[3]
	second = stage.pieces[59]
	if "--frames" in OS.get_cmdline_user_args():
		await sequence()
		quit()
		return
	first.position = Vector3(-.37 if axe else -.432,0,-.018).rotated(Vector3.UP,-.55)
	second.position = Vector3(.61 if axe else .432,0,.018).rotated(Vector3.UP,-.55)
	first.rotation.y = PI-.22
	second.rotation.y = PI-.91
	pose(first,"idle",6)
	pose(second,"idle",84)
	look(Vector3(0,.692 if axe else .54,0),-.55,.142,1.62 if axe else 1.316)
	await shot("pair")
	second.rotation.y = -.77
	pose(second,"idle",6)
	await shot("turnaround")
	first.position = Vector3(-.268,0,0).rotated(Vector3.UP,-.55)
	second.position = Vector3(.268,0,0).rotated(Vector3.UP,-.55)
	look(Vector3(0,.79,0),-.55,.113,.712)
	await shot("detail")
	second.position.x = 8.
	first.position = Vector3.ZERO
	first.rotation.y = PI-.58
	pose(first,"idle",1)
	look(Vector3(0,.932,0),-.536,.034,.328)
	await shot("face")
	look(Vector3(0,.692 if axe else .554,0),2.62,.18,1.62 if axe else 1.29)
	await shot("back")
	look(Vector3(0,.692 if axe else .57,0),-.38,.16,1.62 if axe else 1.29)
	await shot("front")
	pose(first,"walk",12)
	look(Vector3(0,.692 if axe else .55,0),-.12,.15,1.62 if axe else 1.3)
	await shot("walk")
	first.rotation.y = -PI*.5
	second.rotation.y = PI*.5+(Stage.BATTLE_AXE_GUARD if axe else 0.)
	second.position = Vector3((Stage.BATTLE_AXE_REACH if axe else Stage.GREATSWORD_REACH)*first.scale.x,0,0)
	for frame in [10,16,21,25,30,34,36,38,43,54,64]:
		pose(first,"attack",frame)
		pose(second,"die",maxf(0,frame-38))
		if axe and (frame<23 or frame>=60):
			look(Vector3(0,.75,0),-1.02,.153,1.77)
		elif frame<23 or frame>=60:
			look(Vector3(0,.68,0),-1.02,.153,1.42)
		else:
			look(Vector3(.44,.802,0),.165,.153,1.978)
		await shot("cut"+str(frame))
	pose(first,"attack",84)
	pose(second,"die",45)
	look(Vector3(.914,.46,0),-.18,.58,1.6)
	await shot("fall")
	quit()


# Record the two imported rigs in sync at 30 fps. Slow the draw and fall
# equally to show the grip change and the sword's path around the crown.
func sequence() -> void:
	var out := "res://.preview/"+prefix+"frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var yaw := -1.79
	var axis := Vector3.RIGHT.rotated(Vector3.UP,yaw)
	var axe := first.has_meta("battle_axe")
	var reach := (Stage.BATTLE_AXE_REACH if axe else Stage.GREATSWORD_REACH)*first.scale.x
	first.rotation.y = yaw-PI*.5
	second.rotation.y = yaw+PI*.5+(Stage.BATTLE_AXE_GUARD if axe else 0.)
	second.position = axis*reach*.5
	for frame in 360:
		var walk := clampf((frame-81.)/90.,0.,1.)
		first.position = -axis*(reach*.5+2.4*first.scale.x*(1.-walk))
		second.visible = frame>=81
		if frame<81:
			pose(first,"idle",frame)
		elif frame<171:
			pose(first,"walk",fposmod(walk*90.,30.))
		elif frame<180:
			pose(first,"idle",frame-171.)
		elif frame<348:
			pose(first,"attack",(frame-180.)*.5)
		else:
			pose(first,"idle",frame-348.)
		if frame<256:
			pose(second,"idle",fposmod(frame+93.,120.))
		else:
			pose(second,"die",minf(46.,(frame-256.)*.5))
		if frame<81:
			var reveal := smoothstep(28.,78.,frame)
			var at := first.position+Vector3.UP*(.913-.366*reveal)
			look(at,yaw+1.89-.95*frame/81.,.067+.086*reveal,.436+.879*reveal)
		elif frame<171:
			var approach := smoothstep(129.,170.,frame)
			var at := first.position+axis*(.049+.525*approach)+Vector3.UP*.542
			look(at,yaw+.69-.54*walk,.182+.052*walk,1.316+.113*approach)
		elif frame<220:
			var lift := smoothstep(194.,219.,frame)
			var at := first.position-axis*.041+Vector3.UP*(.739+.098*lift)
			look(at,yaw-1.26+.58*(frame-171.)/49.,.146+.043*lift,.85+.382*lift)
		else:
			var rise := smoothstep(220.,239.,frame)-smoothstep(244.,257.,frame)
			var fall := smoothstep(259.,340.,frame)
			var recover := smoothstep(275.,302.,frame)-smoothstep(304.,325.,frame)
			var at := axis*(-.016-.065*rise+.139*fall)+Vector3.UP*(.598+.253*rise-.053*fall+.2*recover)
			look(at,yaw+.411-.444*smoothstep(220.,263.,frame)-.40*fall,
					.173+.275*fall,1.476+.62*rise+.32*fall+.353*recover)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%frame,.976)
		await process_frame
