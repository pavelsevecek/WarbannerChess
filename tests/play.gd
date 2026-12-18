extends SceneTree

const Chess = preload("res://game/chess.gd")
const Stage = preload("res://game/stage.gd")
var table
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func click(sq: int, down: bool) -> void:
	click_at(table.stage.project(Stage.center(sq)),down)


func click_at(at: Vector2, down: bool) -> void:
	var mouse := InputEventMouseButton.new()
	mouse.position = at
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.pressed = down
	table._input(mouse)


func test_panel() -> void:
	var hud = table.hud
	var edge := Vector2(hud.size.x-50,hud.size.y*.5)
	verify(not hud.hits.has("new") and not hud.over_panel(edge),"match starts with panel hidden")
	verify(is_equal_approx(table.stage.project(Vector3.ZERO).x,hud.size.x*.5),"board centered")
	table.select(12)
	for opening in [true,false]:
		if not hud.hits.has("panel"):
			verify(false,"missing panel toggle")
			break
		var button: Vector2 = hud.hits.panel.get_center()
		click_at(button,true)
		click_at(button,false)
		await create_timer(hud.SLIDE_SECONDS*.5).timeout
		var width: float = table.stage.panel_width
		verify(width>0. and width<hud.WIDTH,"panel slides in both directions")
		verify(is_equal_approx(table.stage.project(Vector3.ZERO).x,(hud.size.x-width)*.5),"board follows moving panel")
		verify(not hud.hits.has("new") and hud.hits.has("panel"),"only the chevron is active during the slide")
		await create_timer(hud.SLIDE_SECONDS*.5).timeout
		await process_frame
		verify(hud.hits.has("new")==opening and hud.over_panel(edge)==opening,"panel controls and input area")
		verify(table.selected==12,"panel click preserves selection")
		var center: float = (hud.size.x-(hud.WIDTH if opening else 0.))*.5
		verify(is_equal_approx(table.stage.project(Vector3.ZERO).x,center),"board follows panel")
		verify(table.stage.pick(table.stage.project(Stage.center(12)),[])==12,"picking follows panel")
	table._action("panel")
	await create_timer(hud.SLIDE_SECONDS*.3).timeout
	await process_frame
	var moving_button: Vector2 = hud.hits.panel.get_center()
	click_at(moving_button,true)
	await create_timer(hud.SLIDE_SECONDS*.2).timeout
	await process_frame
	verify(not hud.hits.panel.has_point(moving_button),"chevron moved during click")
	var before: float = table.stage.panel_width
	click_at(moving_button,false)
	await create_timer(hud.SLIDE_SECONDS*.2).timeout
	verify(table.stage.panel_width>0. and table.stage.panel_width<before,"chevron reverses a moving panel")
	await create_timer(hud.SLIDE_SECONDS).timeout
	verify(table.stage.panel_width==0.,"reversed slide finishes closed")
	table.select(-1)


func until_idle() -> void:
	for i in 500:
		await process_frame
		if not table.busy:
			return
	verify(false,"animation timeout")


func play(a: int, b: int, drag := false) -> void:
	click(a,true)
	if not drag:
		click(a,false)
		click(b,true)
	click(b,false)
	verify(table.busy,"move %s to %s" % [Chess.square_name(a),Chess.square_name(b)])
	await until_idle()
	for sq in 64:
		verify(table.stage.pieces.has(sq)==(table.game.board[sq]!=0),"occupancy %d" % sq)
		if table.stage.pieces.has(sq):
			verify(table.stage.pieces[sq].position.is_equal_approx(Stage.center(sq)),"position %d" % sq)


func setup(position: Dictionary) -> void:
	table._action("confirm")
	table.game.board.fill(0)
	for sq in position:
		table.game.board[sq]=position[sq]
	table.game.refresh()
	table._refresh()
	await process_frame


func test_motion() -> void:
	for sq in [0,1,2,3,4,8]:
		var model: Node3D = table.stage.pieces[sq]
		var player: AnimationPlayer = model.get_node("AnimationPlayer")
		if sq==2:
			var cloth := model.find_child("Vestments",true,false) as MeshInstance3D
			verify(cloth!=null and cloth.material_override==table.stage.vestments[1],"bishop embroidery")
			verify(model.find_child("*Mantle*",true,false)==null,"bishop has no cape")
		for clip in ["idle","walk","attack","die"]:
			verify(player.has_animation(clip),"missing "+clip)
			var a := player.get_animation(clip)
			if sq==1:
				var frames: int = {"idle":120,"walk":24,"attack":48,"die":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"mounted timing "+clip)
				var deforms := false
				for track in a.get_track_count():
					if "Flex_" in str(a.track_get_path(track)):
						deforms = true
				verify(deforms,"missing horse deformation "+clip)
			if sq==2:
				var frames: int = {"idle":120,"walk":30,"attack":42,"die":44}[clip]
				verify(is_equal_approx(a.length,frames/30.),"bishop timing "+clip)
				var robe := false
				for track in a.get_track_count():
					if "LeftFold" in str(a.track_get_path(track)) and a.track_get_key_count(track)>1:
						robe = true
				verify(robe,"missing robe motion "+clip)
			var moved := false
			for track in a.get_track_count():
				for key in a.track_get_key_count(track):
					if a.track_get_key_value(track,key)!=a.track_get_key_value(track,0):
						moved=true
			verify(moved,"static %s %s" % [sq,clip])


func run() -> void:
	Engine.time_scale=6
	Engine.max_fps=90
	table=preload("res://game/table.tscn").instantiate()
	table.save_path=""
	table.sound=false
	root.add_child(table)
	await process_frame
	verify(table.hud.modal=="new","opens on match setup")
	table._action("local")
	table._action("confirm")
	await table.stage.rotating.finished
	Engine.time_scale=1
	await test_panel()
	Engine.time_scale=6
	test_motion()
	for angle in [0.,1.,PI,4.3]:
		table.stage.yaw=angle
		table.stage.frame()
		for i in 64:
			var at: Vector2 = table.stage.project(Stage.center(i))
			verify(table.stage.pick(at,[])==i,"square click %d at angle %s" % [i,angle])
	table.stage.yaw=0.
	table.stage.frame()
	# A click on a soldier's head must not also move it to the square behind it.
	var head_click := InputEventMouseButton.new()
	head_click.position=table.stage.project(Stage.center(12)+Vector3.UP*.85)
	head_click.button_index=MOUSE_BUTTON_LEFT
	head_click.pressed=true
	table._mouse(head_click)
	head_click.pressed=false
	table._mouse(head_click)
	verify(table.selected==12 and not table.busy,"single-click body selection")
	table.select(-1)
	await play(12,28,true)
	await play(51,35)
	await play(28,35)
	verify(table.game.history.back().san=="exd5","capture notation")
	table._action("undo")
	verify(table.stage.pieces.size()==32 and table.game.turn==1,"undo capture")
	# Ride between both front-rank blockers, then verify the reverse capture.
	await setup({4:6,60:-6,1:2,9:1,10:1,18:-2,27:-1})
	var rider := Stage.center(1)+Vector3.UP*1.28
	verify(table.stage.pick(table.stage.project(rider),[])==1,"select mounted rider")
	await play(1,18)
	verify(table.game.board[18]==2 and table.stage.pieces[18].has_meta("mounted"),"mounted capture")
	await play(27,18)
	verify(table.game.board[18]==-1,"foot soldier takes rider")
	await setup({4:6,60:-6,2:3,29:-3,38:-1})
	var mitre := Stage.center(2)+Vector3.UP*1.06
	verify(table.stage.pick(table.stage.project(mitre),[])==2,"select bishop by mitre")
	await play(2,29)
	verify(table.game.board[29]==3 and table.stage.pieces[29].has_meta("bishop"),"bishop captures")
	await play(38,29)
	verify(table.game.board[29]==-1,"foot soldier takes bishop")
	await setup({4:6,60:-6,7:4})
	await play(4,6)
	verify(table.stage.pieces.has(5),"rook castled")
	await setup({4:6,60:-6,36:1,51:-1})
	table.game.turn=-1
	table.game.refresh()
	await play(51,35)
	await play(36,43)
	verify(not table.stage.pieces.has(35),"en passant victim")
	await setup({4:6,60:-6,48:1})
	click(48,true)
	click(56,false)
	verify(table.hud.modal=="promote","promotion dialog")
	table._action("2")
	await until_idle()
	verify(table.game.board[56]==2,"underpromotion")
	table._action("confirm")
	await play(13,21)
	await play(52,36)
	await play(14,30)
	await play(59,31)
	verify(table.game.result=="Black wins","finished match")
	table._action("undo")
	verify(table.game.result.is_empty(),"resume after undo")
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	table._action("new")
	verify(table.hud.modal=="new","restart requires confirmation")
	table._action("cancel")
	verify(table.game.history.size()==3 and table.hud.panel_open,"cancel preserves match and panel")
	table._action("new")
	table._action("confirm")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	verify(not table.hud.panel_open and table.stage.panel_width==0.,"new match hides panel again")
	verify(table.stage.pieces.size()==32 and table.game.history.is_empty(),"new match")
	table.stage.reset_view(true)
	await table.stage.rotating.finished
	verify(table.stage.flipped and cos(table.stage.yaw)<-.99,"flip board")
	await play(6,21)
	print("Chess scene: ",failures," failures")
	quit(failures)

