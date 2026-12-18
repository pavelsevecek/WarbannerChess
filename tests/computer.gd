extends SceneTree
## Exercise the actual menu, Stockfish process and animated turns together.

const Chess = preload("res://game/chess.gd")
const Stockfish = preload("res://game/stockfish.gd")
var table
var save_path := "user://computer-test-%d.json" % OS.get_process_id()
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func click(action: String) -> void:
	await process_frame
	await process_frame
	if not table.hud.hits.has(action):
		verify(false,"missing button "+action)
		return
	var event := InputEventMouseButton.new()
	event.position = table.hud.hits[action].get_center()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	table._input(event)
	event.pressed = false
	table._input(event)
	if action=="panel":
		await create_timer(table.hud.SLIDE_SECONDS).timeout
	while table.preparing.is_started():
		await process_frame


func wait_for_turn(plies: int) -> void:
	var deadline := Time.get_ticks_msec()+15000
	while table.busy or table.game.history.size()<plies:
		if not table.hud.modal.is_empty() or Time.get_ticks_msec()>deadline:
			verify(false,"waiting for ply %d: %s" % [plies,table.engine.error])
			return
		await process_frame
	verify(table.game.history.size()==plies,"exactly %d plies" % plies)
	for sq in 64:
		verify(table.stage.pieces.has(sq)==(table.game.board[sq]!=0),"board sync %d" % sq)


func request_hint() -> void:
	var position: String = table.game.position_key()
	var history: PackedStringArray = table.game.uci_history()
	var selection: int = table.selected
	await click("hint")
	verify(table.hint_pending and not table.busy,"player can still move during analysis")
	var deadline := Time.get_ticks_msec()+15000
	while table.hint_pending and table.hud.modal=="" and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(table.game.moves.has(table.hint_move),"legal hint for current player")
	verify(table.game.position_key()==position and table.game.uci_history()==history,"hint leaves game intact")
	verify(table.selected==selection,"hint preserves selection")


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = save_path
	table.sound = false
	root.add_child(table)


func run() -> void:
	if Stockfish.executable().is_empty():
		printerr("Stockfish is required for this test. See README.md.")
		quit(1)
		return
	Engine.time_scale = 6
	Engine.max_fps = 90
	open_table()
	table._action("cancel")
	table.select(12)
	verify(table.hud.modal=="new" and table.selected==-1,"setup blocks play")
	await click("computer")
	for i in 4:
		await click("level"+str(i))
		verify(Stockfish.LEVELS[table.menu_level].elo==800+i*400,"Elo for button %d" % i)
	await click("black")
	await click("level0")
	await click("confirm")
	verify(table.computer_turn() and table.difficulty==0,"computer opens on Easy")
	verify(not table.can_hint(),"no hint on computer turn")
	table.select(12)
	verify(table.selected==-1,"cannot control Stockfish")
	await wait_for_turn(1)
	verify(table.stage.flipped and cos(table.stage.yaw)<-.99,"Black faces the board")
	verify(table.game.turn==-1 and not table.can_undo(),"opening stays in place")
	var opening: PackedInt32Array = table.game.board
	open_table()
	verify(table.hud.modal=="resume" and table.game.board==opening,"restore Stockfish opening")
	verify(table.computer_side==1 and table.difficulty==0 and table.stage.flipped,"resume Black on Easy")
	await click("resume")
	table.select(52)
	await request_hint()
	table.destination(36)
	verify(table.hint_move.is_empty() and not table.can_hint(),"moving clears the hint")
	await wait_for_turn(3)
	verify(table.engine._level==Stockfish.LEVELS[0],"restore Easy after hint")
	await click("panel")
	await click("undo")
	verify(table.game.board==opening and table.game.turn==-1,"undo Black and reply")

	await click("new")
	await click("white")
	await click("level3")
	await click("cancel")
	verify(table.computer_side==1 and table.difficulty==0 and table.game.board==opening,"cancel preserves match")
	await click("new")
	await click("white")
	await click("level3")
	await click("time_3+2")
	await click("confirm")
	verify(table.difficulty==3 and table.computer_side==-1 and not table.stage.flipped,"White on Expert")
	table.select(12)
	table.destination(28)
	await wait_for_turn(1)
	open_table()
	await create_timer(.2,true,false,true).timeout
	verify(table.hud.modal=="resume" and table.computer_turn() and table.engine.path.is_empty(),"wait before searching")
	verify(table.difficulty==3 and table.game.history.size()==1,"restore White on Expert before reply")
	verify(table.clock.preset=="3+2","restore timed computer game")
	await click("resume")
	await wait_for_turn(2)
	verify(table.game.turn==1 and table.can_undo(),"Stockfish replies to White")
	verify(table.clock.spent[1]>0 and table.clock.remaining[-1]==182000-table.clock.spent[1],
		"charge Stockfish thinking time and add increment")
	await click("panel")
	await request_hint()
	await click("undo")
	verify(table.hint_move.is_empty(),"undo clears White's hint")
	verify(table.game.history.is_empty() and table.game.board==Chess.new().board,"undo White and reply")
	verify(table.clock.remaining=={1:180000,-1:180000},"undo restores both clocks")
	await click("hint")
	await create_timer(.15,true,false,true).timeout
	verify(table.hint_pending,"search in progress")
	table.select(11)
	table.destination(27)
	verify(not table.hint_pending,"moving cancels analysis")
	await wait_for_turn(1)
	await click("undo")
	verify(table.game.history.is_empty() and not table.computer_turn(),"undo during search")
	verify(not FileAccess.file_exists(save_path),"undo to opening clears save")

	for i in [1,2]:
		await click("new")
		await click("black")
		await click("level"+str(i))
		await click("confirm")
		await wait_for_turn(1)
		verify(table.difficulty==i and table.game.turn==-1,"legal opening on "+Stockfish.LEVELS[i].name)
		await click("panel")

	await click("new")
	await click("local")
	await click("confirm")
	await create_timer(1.5,true,false,true).timeout
	verify(table.computer_side==0 and table.game.history.is_empty(),"no late move in local game")
	verify(not table.hud.hits.has("hint") and not table.can_hint(),"no hints in local play")
	await click("panel")
	await click("new")
	await click("computer")
	var original_path := OS.get_environment("STOCKFISH_PATH")
	OS.set_environment("STOCKFISH_PATH","res://.preview/no-such-engine")
	await click("confirm")
	verify(table.hud.modal=="new" and table.engine_missing,"missing engine keeps setup open")
	await click("cancel")
	verify(table.computer_side==0,"missing engine preserves local play")
	OS.set_environment("STOCKFISH_PATH",original_path)

	# A full-strength hint must find mate even against the weakest opponent.
	table.Autosave.write(save_path,["f2f3","e7e5","g2g4"],1,0)
	open_table()
	await click("resume")
	await request_hint()
	verify(table.hint_move==table.game.find_uci("d8h4"),"Black mate in one on Easy")
	await click("hint")
	verify(table.hint_move.is_empty() and not table.hint_pending,"dismiss hint")
	table.execute(table.game.find_uci("d8h4"))
	await wait_for_turn(4)
	verify(table.game.reason=="Checkmate" and not table.can_hint(),"no hints after checkmate")

	OS.set_environment("STOCKFISH_PATH","res://.preview/no-such-engine")
	table.Autosave.write(save_path,["e2e4"],-1,2)
	open_table()
	await click("resume")
	verify(table.hud.modal=="resume" and table.engine_missing,"missing engine preserves saved game")
	await click("continue_local")
	open_table()
	verify(table.computer_side==0 and table.game.history.size()==1,"local fallback persists")
	OS.set_environment("STOCKFISH_PATH",original_path)
	DirAccess.remove_absolute(save_path)
	print("Stockfish integration: ",failures," failures")
	quit(failures)
