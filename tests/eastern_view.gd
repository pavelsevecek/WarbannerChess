extends SceneTree
## Inspect the second set in the game lighting, using both team materials.
const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
var table
var stage: Stage


func _initialize() -> void:
	call_deferred("run")


func shot(label: String) -> void:
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://.preview/eastern_"+label+".png")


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


func lineup(team: int) -> void:
	var board := PackedInt32Array()
	board.resize(64)
	var roles := [Chess.ROOK,Chess.PAWN,Chess.QUEEN,Chess.KING,Chess.BISHOP,Chess.KNIGHT]
	for i in roles.size():
		board[24+i] = team*roles[i]
	stage.populate(board)
	for i in roles.size():
		var piece: Node3D = stage.pieces[24+i]
		piece.position = Vector3([-1.78,-.88,-.29,.32,.94,1.74][i],0,[-.36,.15,.05,.04,-.11,-.29][i])
		piece.rotation.y = PI+[.74,.32,.31,-.24,-.45,-.74][i]
		pose(piece,"idle",8)
	look(Vector3(0,.64,0),0.,.18,4.55*root.size.y/root.size.x)
	await shot("crimson" if team==1 else "blue")


func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = ""
	table.sound = false
	root.add_child(table)
	stage = table.stage
	table._action("eastern")
	await shot("menu")
	table._action("local")
	table._action("confirm")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await shot("opening")
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await shot("sidebar")
	table._action("night")
	await shot("night")
	table._action("day")
	table.hud.hide()
	await lineup(1)
	await lineup(-1)
	var board := PackedInt32Array()
	board.resize(64)
	for role in range(1,7):
		board[27] = role
		board[28] = -role
		stage.populate(board)
		var a: Node3D = stage.pieces[27]
		var b: Node3D = stage.pieces[28]
		var height: float = [0.,1.35,1.79,1.65,1.45,1.41,1.56][role]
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
			b.rotation.y = PI*.5+Stage.SHIELD_TURN if role==Chess.PAWN else PI
			var distance := Stage.SWORD_REACH if role==Chess.PAWN else Stage.RAM_REACH+Stage.TOWER_CLEARANCE
			a.position.x = -distance*.5
			b.position.x = distance*.5
			pose(a,"attack",Stage.IMPACT_FRAME if role==Chess.PAWN else Stage.RAM_IMPACT)
			pose(b,"die",0)
			look(Vector3(0,.55,0),.1,.26,1.41)
			await shot(Chess.NAMES[role].to_lower()+"_hit")
	quit()
