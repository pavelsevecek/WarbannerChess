extends SceneTree
## Inspect the imported king, his regalia and the four clips on the battlefield.
const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
const PORTRAIT_YAW := -.51
const IMPACT := 22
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


func place(model: Node3D, x: float, depth: float, turn: float, frame: float) -> void:
	model.position = Vector3(x,0,depth).rotated(Vector3.UP,PORTRAIT_YAW)
	model.rotation.y = PI+PORTRAIT_YAW+turn
	pose(model,"idle",frame)


func shot(label: String) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://.preview/king_"+label+".png")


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
		if k not in [2,3,4,60]:
			stage.pieces[k].queue_free()
			stage.pieces.erase(k)
	first = stage.pieces[4]
	second = stage.pieces[60]
	var queen: Node3D = stage.pieces[3]
	var bishop: Node3D = stage.pieces[2]
	var movie := "--frames" in OS.get_cmdline_user_args()
	if not movie:
		place(queen,-.77,-.033,.32,12)
		place(first,0,.046,.04,5)
		place(bishop,.79,-.033,-.34,30)
		second.visible = false
		look(Vector3.UP*.706,PORTRAIT_YAW,.136,1.706)
		await shot("compare")
		second.visible = true
	queen.queue_free()
	bishop.queue_free()
	if movie:
		await sequence()
	else:
		await portraits()
		await strike()
	quit()


func portraits() -> void:
	place(first,-.44,-.018,.295,4)
	place(second,.44,.018,-.32,76)
	look(Vector3.UP*.583,PORTRAIT_YAW,.141,1.394)
	await shot("pair")
	place(first,-.286,0,.20,7)
	place(second,.322,0,-.23,58)
	look(Vector3.UP*.869,PORTRAIT_YAW,.093,.792)
	await shot("detail")
	place(first,-.395,0,.22,8)
	place(second,.395,0,PI-.24,6)
	look(Vector3.UP*.586,PORTRAIT_YAW,.127,1.347)
	await shot("turnaround")
	second.visible = false
	place(first,0,0,-.018,4)
	look(Vector3.UP*1.012,PORTRAIT_YAW,.036,.403)
	await shot("face")
	look(Vector3.UP*.585,PORTRAIT_YAW+PI+.18,.184,1.385)
	await shot("back")
	look(Vector3.UP*.585,PORTRAIT_YAW,.139,1.377)
	await shot("front")
	pose(first,"walk",12)
	look(Vector3.UP*.58,PORTRAIT_YAW-.61,.165,1.413)
	await shot("walk")


func strike() -> void:
	var reach := Stage.SCEPTER_REACH*first.scale.x
	first.position = Vector3.LEFT*reach*.5
	first.rotation.y = -PI*.5
	second.visible = true
	second.position = Vector3.RIGHT*reach*.5
	second.rotation.y = PI*.5
	look(Vector3.UP*.64,.124,.17,1.576)
	for frame in [6,12,17,20,IMPACT,25,31,38,48]:
		pose(first,"attack",frame)
		pose(second,"die",maxi(0,frame-IMPACT))
		await shot("contact" if frame==IMPACT else "attack"+str(frame))
	for frame in [12,24,33,42,50]:
		pose(first,"attack",mini(48,frame+IMPACT))
		pose(second,"die",frame)
		look(Vector3(.244,.498,0),-.25,.536,1.744)
		await shot("fall" if frame==50 else "fall"+str(frame))


# Three complete walking cycles lead into the swing. The two clips play at
# half speed from the same point of impact, then the fallen king lies still.
func sequence() -> void:
	var out := "res://.preview/king_frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	var yaw := -1.79
	var axis := Vector3.RIGHT.rotated(Vector3.UP,yaw)
	var reach := Stage.SCEPTER_REACH*first.scale.x
	var stride := .8*first.scale.x
	const ATTACK_START := 192
	const CONTACT := ATTACK_START+2*IMPACT
	const RECOVERY := ATTACK_START+2*48
	first.rotation.y = yaw-PI*.5
	second.rotation.y = yaw+PI*.5
	second.position = axis*reach*.5
	for frame in 360:
		var walk := clampf((frame-90.)/90.,0.,1.)
		first.position = -axis*(reach*.5+stride*3.*(1.-walk))
		second.visible = frame>=90
		if frame<90:
			pose(first,"idle",frame)
		elif frame<180:
			pose(first,"walk",(frame-90)%30)
		elif frame<ATTACK_START:
			pose(first,"idle",frame-180)
		elif frame<RECOVERY:
			pose(first,"attack",(frame-ATTACK_START)*.5)
		else:
			pose(first,"idle",frame-RECOVERY)
		if frame<CONTACT:
			pose(second,"idle",frame%120)
		else:
			pose(second,"die",minf(50.,(frame-CONTACT)*.5))
		if frame<90:
			var reveal := smoothstep(26.,86.,frame)
			var at := first.position+Vector3.UP*(.976-.396*reveal)
			look(at,yaw+1.83-.94*frame/90.,.051+.096*reveal,.5+.898*reveal)
		elif frame<180:
			var approach := smoothstep(124.,179.,frame)
			var at := first.position+axis*lerpf(.065,reach*.5,approach)+Vector3.UP*.581
			look(at,yaw+.88-.70*walk,.147+.072*walk,1.398+.11*approach)
		elif frame<226:
			var lift := smoothstep(193.,223.,frame)
			var at := first.position+axis*(.042+.084*lift)+Vector3.UP*(.852+.052*lift)
			look(at,yaw+.98-.58*(frame-180.)/46.,.128+.055*lift,.829+.36*lift)
		else:
			var fall := smoothstep(CONTACT+5.,336.,frame)
			var swing := smoothstep(226.,255.,frame)
			var at := axis*(.038+.25*fall)+Vector3.UP*(.656-.075*swing-.096*fall)
			look(at,yaw+.348-.25*swing-.442*fall,.165+.42*fall,1.606+.193*fall)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%frame,.976)
		await process_frame
