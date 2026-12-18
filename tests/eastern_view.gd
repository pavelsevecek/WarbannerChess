extends SceneTree
## Inspect a variant set under both lighting presets.
const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
var table
var stage: Stage
var army := "eastern"


func _initialize() -> void:
	for variant: String in Stage.ARMIES:
		if "--"+variant in OS.get_cmdline_user_args():
			army = variant
	call_deferred("run")


func shot(label: String) -> void:
	# Let the temporal upscaler settle after switching armies or camera angles.
	for i in 12:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://.preview/"+army+"_"+label+".png")


func look(at: Vector3, yaw: float, pitch: float, height: float) -> void:
	var cam := stage.camera
	var dir := Vector3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch))
	cam.set_perspective(rad_to_deg(2.*atan(height/10.)),.035,28.)
	cam.position = at+dir*5.
	cam.look_at(at)
	var lens := CameraAttributesPractical.new()
	lens.dof_blur_far_enabled = true
	lens.dof_blur_far_distance = 5.8
	lens.dof_blur_far_transition = 1.9
	lens.dof_blur_amount = .095
	cam.attributes = lens


func pose(model: Node3D, clip: String, frame: float) -> void:
	var player := model.get_node("AnimationPlayer") as AnimationPlayer
	player.play(clip,0.)
	player.seek(frame/30.,true)
	player.pause()


func lineup(team: int, label: String) -> void:
	var board := PackedInt32Array()
	board.resize(64)
	var roles := [Chess.ROOK,Chess.PAWN,Chess.QUEEN,Chess.KING,Chess.BISHOP,Chess.KNIGHT]
	var norse := stage.piece_set(team)=="vikings"
	var rook_yaw := .35 if stage.piece_set(team)=="romans" else .74
	for i in roles.size():
		board[24+i] = team*roles[i]
	stage.populate(board)
	for i in roles.size():
		var piece: Node3D = stage.pieces[24+i]
		piece.position = Vector3([-1.78,-.88,-.29,.32,.94,1.74][i],0,[-.36,.15,.05,.04,-.11,-.29][i])
		if norse and roles[i]==Chess.PAWN:
			piece.position.x += .13
		var pawn_yaw := -.27 if norse else .32
		piece.rotation.y = PI+[rook_yaw,pawn_yaw,.31,-.24,-.45,-.74][i]
		pose(piece,"idle",8)
	look(Vector3(0,.64,0),0.,.18,4.55*root.size.y/root.size.x)
	await shot(label)


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = ""
	table.sound = false
	root.add_child(table)
	stage = table.stage
	if army=="egyptians":
		table._action("environment_desert")
	table._action("black_"+army)
	await shot("mixed_menu")
	table._action("visuals")
	await shot("visuals")
	table._action("cancel")
	table._action("white_"+army)
	await shot("menu")
	table._action("local")
	table._action("confirm")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await shot("opening")
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await shot("sidebar")
	var opponent: String = {"japanese":"eastern","vikings":"japanese","romans":"vikings",
		"egyptians":"romans","celts":"romans"}.get(army,"knights")
	table._action("black_"+opponent)
	await shot("mixed_sidebar")
	table._action("black_"+army)
	table._action("night")
	await shot("night")
	table._action("day")
	table.hud.hide()
	await lineup(1,"ivory")
	await lineup(-1,"blue")
	stage.set_piece_set(1,"knights")
	await lineup(1,"knights_ivory")
	stage.set_piece_set(1,army)
	var board := PackedInt32Array()
	board.resize(64)
	for role in range(1,7):
		board[27] = role
		board[28] = -role
		stage.populate(board)
		var a: Node3D = stage.pieces[27]
		var b: Node3D = stage.pieces[28]
		var height: float = [0.,1.35,1.79,1.65,1.45 if army=="eastern" else 1.98,1.41,1.56][role]
		if role==Chess.QUEEN and army in ["vikings","egyptians","celts"]:
			height = 1.65
		if role==Chess.ROOK and army=="romans":
			height = 1.68
		if role==Chess.KNIGHT and army=="egyptians":
			height = 2.1
		a.position = Vector3(-height*.37,0,0)
		b.position = Vector3(height*.37,0,0)
		a.rotation.y = PI+.35
		b.rotation.y = PI-.74
		pose(a,"idle",8)
		pose(b,"idle",33)
		look(Vector3(0,height*.44,0),0.,.21,height)
		await shot(Chess.NAMES[role].to_lower())
		if army=="egyptians" and role==Chess.KNIGHT:
			b.hide()
			a.position = Vector3.ZERO
			a.rotation.y = PI-.97
			look(Vector3(0,.782,0),0.,.15,1.88)
			await shot("camel")
			pose(a,"walk",6)
			look(Vector3(0,.782,0),1.15,.29,1.93)
			await shot("camel_pace")
			pose(a,"attack",16)
			look(Vector3(0,.782,0),.36,.19,1.89)
			await shot("camel_draw")
			pose(a,"die",42)
			look(Vector3(0,.38,0),.18,.47,1.38)
			await shot("camel_fall")
			b.show()
			b.position = Vector3(.62,0,0)
			b.rotation.y = PI
			a.rotation.y = -PI*.5+Stage.BOW_TURN
			a.position = b.position-Vector3.RIGHT*(Stage.BOW_REACH*a.scale.x+.085)
			pose(a,"attack",Stage.MOUNTED_IMPACT)
			look(Vector3(0,.78,0),.1,.19,1.95)
			await shot("camel_hit")
			stage.set_piece_set(-1,"knights")
			b = stage.pieces[28]
			a.position = Vector3(-.66,0,0)
			b.position = Vector3(.66,0,0)
			a.rotation.y = PI+.94
			b.rotation.y = PI-.94
			pose(a,"idle",8)
			pose(b,"idle",8)
			await shot("camel_comparison")
			stage.set_piece_set(-1,army)
			board[28] = -Chess.PAWN
			stage.populate(board)
			b = stage.pieces[28]
			b.position = Vector3(.66,0,0)
			b.rotation.y = PI*.5+Stage.OPEN_GUARD
			a.position = b.position-Vector3.RIGHT*Stage.BOW_REACH*a.scale.x
			a.rotation.y = -PI*.5+Stage.BOW_TURN
			pose(a,"attack",Stage.MOUNTED_IMPACT)
			pose(b,"idle",0)
			await shot("camel_pawn")
		if role in [Chess.PAWN,Chess.ROOK]:
			a.rotation.y = -PI*.5
			var guard := Stage.OPEN_GUARD if army in ["vikings","romans","egyptians","celts"] else Stage.SHIELD_TURN
			b.rotation.y = PI*.5+guard if role==Chess.PAWN else PI
			var distance := Stage.SWORD_REACH if role==Chess.PAWN else Stage.RAM_REACH+Stage.TOWER_CLEARANCE
			a.position.x = -distance*.5
			b.position.x = distance*.5
			pose(a,"attack",Stage.IMPACT_FRAME if role==Chess.PAWN else Stage.RAM_IMPACT)
			pose(b,"die",0)
			if role==Chess.ROOK and army=="romans":
				look(Vector3(0,.654,0),.1,.23,1.68)
			else:
				look(Vector3(0,.55,0),.1,.26,1.41)
			await shot(Chess.NAMES[role].to_lower()+"_hit")
	quit()
