extends SceneTree

const Autosave = preload("res://game/autosave.gd")
const MatchClock = preload("res://game/match_clock.gd")
var save_path := "user://time-control-test-%d.json" % OS.get_process_id()
var table
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func test_clock() -> void:
	var clock := MatchClock.new()
	clock.start(0)
	verify(not clock.is_running() and not clock.tick(1,9999999),"unlimited by default")
	for preset in MatchClock.PRESETS:
		if preset==MatchClock.UNLIMITED:
			continue
		clock = MatchClock.new(preset)
		var settings: Vector2i = MatchClock.PRESETS[preset]
		var initial := settings.x*60000
		clock.start(100)
		clock.tick(1,125)
		clock.tick(1,8100)
		clock.finish_move(1)
		clock.tick(-1,20000)
		verify(clock.remaining=={1:initial-8000+settings.y*1000,-1:initial},"move and increment "+preset)
		clock.start(20000)
		verify(not clock.tick(-1,20000+initial-1) and clock.tick(-1,20000+initial),"deadline "+preset)
		clock.undo(1)
		verify(clock.remaining=={1:initial,-1:initial},"undo "+preset)
	verify(MatchClock.display(600000)=="10:00" and MatchClock.display(1)=="0:00.1","display")
	for invalid in [[100.],[-1.,0.],[0.,0.5],[0.,"0"],[60000.,0.],[0.,60000.]]:
		verify(not MatchClock.new("1+1").restore(invalid,1),"reject invalid clock "+str(invalid))


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = save_path
	table.settings_path = ""
	table.sound = false
	root.add_child(table)
	await process_frame
	await process_frame


func expire_turn() -> void:
	# Leave one millisecond, then let the next tick cross the deadline.
	var side: int = table.game.turn
	table.clock.pause()
	table.clock.start(0)
	table.clock.tick(side,table.clock.remaining[side]-1)
	table.clock.pause()
	table.clock.start(Time.get_ticks_msec()-2)


func run() -> void:
	Engine.time_scale = 6
	Engine.max_fps = 90
	test_clock()
	await open_table()
	verify(table.menu_time==MatchClock.UNLIMITED,"setup starts untimed")
	for mode in ["computer","local"]:
		table._action(mode)
		await process_frame
		for preset in MatchClock.PRESETS:
			var key: String = "time_"+preset
			verify(table.hud.hits.has(key) and table.hud.action_at(table.hud.hits[key].get_center())==key,
				"selectable "+mode+" "+preset)
	table._action("time_3+2")
	table._action("confirm")
	table._action("help")
	verify(not table.clock.is_running(),"help pauses both clocks")
	table._action("cancel")
	await process_frame
	await process_frame
	verify(table.clock.remaining[1]<180000 and table.clock.remaining[-1]==180000,"only White runs")
	table.execute(table.game.find_uci("e2e4"))
	var after_move: Dictionary = table.clock.remaining.duplicate()
	var saved := Autosave.read(save_path)
	verify(not saved.is_empty() and saved.clock.remaining==after_move,"clock saved during animation")
	verify(after_move[1]==182000-table.clock.spent[0],"increment on submission")
	while table.busy:
		verify(table.clock.remaining==after_move,"no charge for animation")
		await process_frame
	await process_frame
	await process_frame
	verify(table.clock.remaining[1]==after_move[1] and table.clock.remaining[-1]<180000,"Black runs")
	table._action("visuals")
	var before_visuals: Dictionary = table.clock.remaining.duplicate()
	await process_frame
	verify(not table.clock.is_running() and table.clock.remaining==before_visuals,"Visuals pauses both clocks")
	table._action("cancel")
	verify(table.clock.is_running() and table.game.turn==-1,"Back resumes Black's turn")
	table._action("new")
	table._action("time_1+1")
	var paused: Dictionary = table.clock.remaining.duplicate()
	table._action("visuals")
	table._action("cancel")
	verify(not table.clock.is_running() and table.hud.modal=="new","Back to setup keeps the game paused")
	await process_frame
	table._action("cancel")
	verify(table.clock.remaining==paused and table.clock.preset=="3+2","cancel retains paused game")
	await open_table()
	verify(table.hud.modal=="resume" and table.clock.preset=="3+2","restore timed game")
	var restored: Dictionary = table.clock.remaining.duplicate()
	await process_frame
	verify(table.clock.remaining==restored and restored[-1]<=paused[-1],"partial turn saved and paused")
	table._action("resume")
	table._view_history(0)
	table._action("resign")
	verify(table.hud.modal=="","cannot resign from a historical position")
	verify(table.in_history() and table.clock.is_running(),"review leaves the live clock running")
	var spent: PackedInt64Array = table.clock.spent.duplicate()
	table.select(11)
	table.destination(27)
	verify(table.view_board[27]==1 and table.game.board[28]==1 and table.clock.is_running()
		and table.clock.spent==spent,"a trial d4 leaves the live e4 and its clock intact")
	expire_turn()
	verify(table._tick_clock() and table.busy and table.game.reason=="Time expired" and not table.clock.is_running(),
		"a timeout ends the live game immediately during a variation animation")
	while table.busy:
		await process_frame
	verify(not table.in_history() and not table.exploring and table.stage.pieces.has(28)
		and not table.stage.pieces.has(27) and table.hud.banner.visible,"timeout restores the live board after the animation")
	table._action("undo")
	table.execute(table.game.find_uci("e2e4"))
	while table.busy:
		await process_frame
	# Simulate a late submission between frames without waiting three minutes.
	expire_turn()
	table.execute(table.game.find_uci("e7e5"))
	verify(table.game.result=="White wins" and table.game.history.size()==1,"deadline beats move")
	verify(table.hud.banner.visible and table.hud.banner.heading=="Time expired"
		and table.hud.banner.subtitle=="White wins","timeout announces the winner without claiming mate")
	verify(not table.audio.playing,"a muted timeout has no fanfare")
	verify(not table.clock.is_running(),"timeout stops the clock")
	verify(not FileAccess.file_exists(save_path),"no resume after timeout")
	table._action("undo")
	verify(table.game.result.is_empty() and table.clock.remaining=={1:180000,-1:180000},"undo after flag")
	await table.execute(table.game.find_uci("e2e4"))
	table._action("resign")
	verify(table.hud.modal=="resign" and not table.clock.is_running(),"pause for resignation confirmation")
	table._action("cancel")
	verify(table.clock.is_running() and table.game.result.is_empty() and FileAccess.file_exists(save_path),
		"cancel keeps the live game and save")
	table._action("resign")
	table._action("confirm_resign")
	verify(table.game.result=="White wins" and table.game.turn==-1 and table.hud.banner.heading=="Resignation",
		"Black resigns on the local turn")
	verify(not table.clock.is_running() and not FileAccess.file_exists(save_path),"resignation ends the timed game")
	table.execute(table.game.find_uci("e7e5"))
	verify(not table.busy and table.game.history.size()==1,"no reply after resignation")
	table._action("undo")
	verify(table.game.result.is_empty() and table.clock.is_running() and table.game.turn==1,"undo after resignation")
	table._action("new")
	table._action("time_1+1")
	table._action("confirm")
	table.game.board.fill(0)
	table.game.board[4] = 6
	table.game.board[60] = -6
	table.game.board[48] = 1
	table.game.refresh()
	table._refresh()
	table.select(48)
	table.destination(56)
	verify(table.hud.modal=="promote","promotion pending")
	expire_turn()
	await process_frame
	await process_frame
	verify(table.hud.modal=="" and table.game.result=="Draw","timeout during promotion against bare king")
	verify(table.hud.banner.visible and table.hud.banner.outcome==table.hud.banner.Outcome.DRAW,
		"neutral banner for a timeout draw")
	table._action("cancel")
	table.select(48)
	table.destination(56)
	table._action(str(table.Chess.KNIGHT))
	while table.busy:
		await process_frame
	verify(table.view_board[56]==table.Chess.KNIGHT and table.view_position.reason=="Insufficient material"
		and table.review_score()==0 and not table._can_select(),"underpromotion ends a variation in a draw")
	table._action("continue_review")
	verify(table.view_board[48]==table.Chess.PAWN and table.game.reason=="Time · No mating material"
		and not table.clock.is_running(),"return to the final position without restarting a timed-out game")
	print("Time control: ",failures," failures")
	quit(failures)
