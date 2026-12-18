extends SceneTree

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
	mouse(table.stage.project(Stage.center(sq)),down)


func mouse(at: Vector2, down: bool) -> void:
	var event := InputEventMouseButton.new()
	event.position = at
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = down
	table._input(event)


func button(key: String) -> void:
	await process_frame
	await process_frame
	if not table.hud.hits.has(key):
		verify(false,"missing button "+key)
		return
	var at: Vector2 = table.hud.hits[key].get_center()
	mouse(at,true)
	mouse(at,false)


func move(src: int, dst: int, drag := false) -> void:
	click(src,true)
	if not drag:
		click(src,false)
		click(dst,true)
	click(dst,false)


func expect_line(line: String) -> void:
	for i in 500:
		await process_frame
		if not table.busy:
			break
	verify(not table.busy and table.game.uci_history()==line.split(" "),"completed "+line)


func test_local() -> void:
	table._action("local")
	table._action("confirm")
	await table.stage.rotating.finished
	move(12,28)
	move(52,36,true)
	move(6,21)
	move(57,42)
	move(21,31,true)
	move(42,25)
	move(1,18) # Sixth premove should be ignored.
	verify(table.busy and table.premoves.size()==5 and table.game.history.is_empty(),
		"five moves queued without advancing the game")
	await expect_line("e2e4 e7e5 g1f3 b8c6 f3h4 c6b4")
	verify(table.premoves.is_empty() and table.stage.pieces.has(31) and table.stage.pieces.has(25),
		"both knights moved twice from projected squares")

	move(11,27)
	move(51,35)
	await button("cancel")
	verify(table.busy and table.premoves.is_empty(),"Clear removes only premoves")
	await expect_line("e2e4 e7e5 g1f3 b8c6 f3h4 c6b4 d2d4")


func test_promotion() -> void:
	table._action("confirm")
	table.game.board.fill(0)
	var pieces := {4:6,60:-6,8:1,15:-1}
	for sq in pieces:
		table.game.board[sq] = pieces[sq]
	table.game.refresh()
	table._refresh()
	move(8,24)
	move(15,7,true)
	verify(table.busy and table.hud.modal=="promote","choose a queued promotion during animation")
	await button("2")
	verify(table.premoves.size()==1,"underpromotion accepted")
	await expect_line("a2a4 h2h1n")
	verify(table.game.board[7]==-2,"promotion choice preserved")


func test_computer() -> void:
	table._action("new")
	table._action("confirm")
	# Supply deterministic replies in place of polling Stockfish.
	table.set_process(false)
	table.computer_side = -1
	move(12,28,true)
	move(28,36)
	await expect_line("e2e4")
	verify(table.computer_turn() and table.premoves.size()==1,"own animation queues a later turn")
	table.select(52)
	verify(table.selected==-1,"cannot premove a computer piece")
	table.execute(table.game.find_uci("a7a5"))
	move(36,43,true)
	verify(table.premoves.size()==2,"queue a conditional capture during the computer animation")
	await expect_line("e2e4 a7a5 e4e5")
	table.execute(table.game.find_uci("d7d5"))
	await expect_line("e2e4 a7a5 e4e5 d7d5 e5d6")
	verify(not table.stage.pieces.has(35) and table.stage.pieces.has(43),"resolve en passant at play time")

	move(43,51)
	move(6,21)
	verify(table.premoves.size()==2,"queue while the computer thinks")
	table.execute(table.game.find_uci("e7d6"))
	await expect_line("e2e4 a7a5 e4e5 d7d5 e5d6 e7d6")
	verify(table.premoves.is_empty() and not table.computer_turn(),"captured source drops the entire queue")

	move(6,21)
	move(21,38)
	verify(table.premoves.size()==1,"can queue again after an illegal premove")
	var cancel := InputEventKey.new()
	cancel.keycode = KEY_ESCAPE
	cancel.pressed = true
	table._input(cancel)
	verify(table.busy and table.premoves.is_empty(),"Esc cancels only the queued moves")
	await expect_line("e2e4 a7a5 e4e5 d7d5 e5d6 e7d6 g1f3")

	table._action("confirm")
	table.computer_side = -1
	for opening in ["e2e4","d7d5"]:
		table.game.play(table.game.find_uci(opening))
	table._refresh()
	move(1,18)
	move(18,28)
	await expect_line("e2e4 d7d5 b1c3")
	verify(table.premoves.size()==1,"anticipate a capture on a defended square")
	table.execute(table.game.find_uci("d5e4"))
	await expect_line("e2e4 d7d5 b1c3 d5e4 c3e4")
	verify(table.game.board[28]==2,"recapture uses the actual victim")

	table._action("confirm")
	table.computer_side = 1
	table._refresh()
	click(52,true)
	table.execute(table.game.find_uci("e2e4"))
	await expect_line("e2e4")
	click(36,false)
	await expect_line("e2e4 e7e5")
	move(62,45)
	table._view_history(1)
	verify(table.in_history() and table.premoves.is_empty(),"review cancels Black's premoves")


func run() -> void:
	Engine.time_scale = 6
	Engine.max_fps = 90
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = ""
	table.sound = false
	root.add_child(table)
	await test_local()
	await test_promotion()
	await test_computer()
	print("Premoves: ",failures," failures")
	quit(failures)
