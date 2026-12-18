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
	for i in 4:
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
	for i in roles.size():
		board[24+i] = team*roles[i]
	stage.populate(board)
	for i in roles.size():
		var piece: Node3D = stage.pieces[24+i]
		piece.position = Vector3([-1.78,-.88,-.29,.32,.94,1.74][i],0,[-.36,.15,.05,.04,-.11,-.29][i])
		if norse and roles[i]==Chess.PAWN:
			piece.position.x += .13
		var pawn_yaw := -.27 if norse else .32
		piece.rotation.y = PI+[.74,pawn_yaw,.31,-.24,-.45,-.74][i]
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
	var opponent: String = {"japanese":"eastern","vikings":"japanese"}.get(army,"knights")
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
		if role==Chess.QUEEN and army=="vikings":
			height = 1.65
		a.position = Vector3(-height*.37,0,0)
		b.position = Vector3(height*.37,0,0)
		a.rotation.y = PI+.35
		b.rotation.y = PI-.74
		pose(a,"idle",8)
		pose(b,"idle",33)
		look(Vector3(0,height*.44,0),0.,.21,height)
		await shot(Chess.NAMES[role].to_lower())
		if role in [Chess.PAWN,Chess.ROOK]:
			a.rotation.y = -PI*.5
			var guard := Stage.AXE_GUARD if army=="vikings" else Stage.SHIELD_TURN
			b.rotation.y = PI*.5+guard if role==Chess.PAWN else PI
			var distance := Stage.SWORD_REACH if role==Chess.PAWN else Stage.RAM_REACH+Stage.TOWER_CLEARANCE
			a.position.x = -distance*.5
			b.position.x = distance*.5
			pose(a,"attack",Stage.IMPACT_FRAME if role==Chess.PAWN else Stage.RAM_IMPACT)
			pose(b,"die",0)
			look(Vector3(0,.55,0),.1,.26,1.41)
			await shot(Chess.NAMES[role].to_lower()+"_hit")
	quit()
