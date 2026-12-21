extends SceneTree
## Exercise the real menu, board, animations and save boundaries.

const Chess = preload("res://game/chess.gd")
const PuzzleBook = preload("res://game/puzzle_book.gd")
var table
var path := "user://puzzle-mode-%d.json" % OS.get_process_id()
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = path
	table.settings_path = path+".settings"
	table.sound = false
	root.add_child(table)
	await process_frame


func click(action: String) -> void:
	# The sidebar clears its hit targets while it slides back into view.
	if table.hud.modal in ["new","resume"] and table.stage.panel_width<table.hud.WIDTH:
		await create_timer(table.hud.SLIDE_SECONDS).timeout
	await process_frame
	await process_frame
	if not table.hud.hits.has(action):
		verify(false,"Missing "+action)
		return
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = table.hud.hits[action].get_center()
	verify(table.hud.action_at(event.position)==action,"Hit target for "+action)
	event.pressed = true
	table._input(event)
	event.pressed = false
	table._input(event)


func move(text: String) -> void:
	var choice: Dictionary = table.game.find_uci(text)
	if choice.is_empty():
		verify(false,"Expected legal move "+text)
		return
	table.select(choice.src)
	table.destination(choice.to)
	if choice.promote:
		verify(table.hud.modal=="promote","Choose promotion piece")
		await click(str(choice.promote))
	if table.busy:
		if table.puzzle:
			verify(not table._can_select() and not table.can_hint(),"No premoves during automatic replies")
		while table.busy:
			await process_frame


func test_match() -> void:
	await click("local")
	await click("time_5+3")
	await click("confirm")
	await move("e2e4")
	var match_game: Chess = table.game
	var match_visuals: Dictionary = table._visuals()
	var clock = table.clock
	table._action("new")
	await click("puzzles")
	verify(not table.puzzle_auto_advance,"Auto-advance defaults to off")
	await click("puzzle_level_1")
	await click("puzzle_theme_fork")
	await click("puzzle_play")
	var puzzle = table.puzzle
	verify(puzzle and puzzle.row[3]<1000 and "fork" in puzzle.row[4].split(" "),"Start filtered puzzle")
	verify(table.stage.flipped==(puzzle.side<0) and table.game.history.size()==1 and table.view_ply==1,
		"Solver at bottom after automatic first move")
	verify(not clock.is_running() and not table.clock.is_running() and not table.can_undo(),
		"Paused timed game and untimed puzzle")
	var index := 1
	while index<puzzle.line.size():
		await move(puzzle.line[index])
		index += 2
		verify(table.view_ply==mini(index,puzzle.line.size()),"Automatic opponent reply")
	verify(puzzle.solved and not table._can_select() and puzzle.change>0 and table.puzzles.streak==1,
		"First try awards points and ends puzzle")
	await create_timer(table.PUZZLE_ADVANCE_SECONDS+.2).timeout
	verify(table.puzzle==puzzle,"Solved board stays put by default")
	var rating: int = table.puzzles.rating
	await click("puzzle_replay")
	verify(table.game.history.size()==1 and table.puzzle.practice,"Replay starts from same position")
	await click("hint")
	verify(table.puzzles.rating==rating and table.puzzles.streak==1,"Practice preserves result")
	await click("puzzle_next")
	verify(table.puzzle.row!=puzzle.row and not table.puzzle.practice,"Next matching puzzle")
	verify(table._visuals()==match_visuals,"Puzzles keep the selected visuals by default")
	await click("puzzle_menu")
	verify(not table.puzzle and table.hud.modal=="puzzles" and table.game==match_game,
		"Leaving restores the suspended game")
	await click("cancel")
	verify(table.hud.modal=="new","Back to new game")
	await click("cancel")
	verify(table.clock==clock and clock.is_running() and table.game.uci_history()==PackedStringArray(["e2e4"]),
		"Return to timed match")


func test_resume() -> void:
	await open_table()
	verify(table.hud.modal=="resume","Unfinished match still saved")
	var original := FileAccess.get_file_as_string(path)
	await click("visuals")
	await click("random_visuals")
	await click("night")
	await click("cancel")
	var match_visuals: Dictionary = table._visuals()
	await click("puzzles")
	verify(table.puzzles.streak==1 and table.puzzles.solved==1,"Puzzle progress survives restart")
	seed(42)
	await click("puzzle_daily")
	verify(table.puzzle.daily and table.puzzle.row==table.puzzles.daily(),"Daily matches local date")
	verify(table._visuals()!=match_visuals,"Daily puzzle randomizes the board")
	var draws: Array[Dictionary] = [table._visuals()]
	for i in 4:
		seed(100+i)
		await click("puzzle_next")
		draws.append(table._visuals())
	for key in ["white_piece_set","black_piece_set","environment","night"]:
		verify(draws.any(func(draw): return draw[key]!=draws[0][key]),key+" varies between puzzles")
	verify(table.stage.night!=match_visuals.night,"Save an army change with different puzzle lighting")
	await click("visuals")
	await click("white_eastern")
	await click("cancel")
	match_visuals.white_piece_set = "eastern"
	await click("puzzle_menu")
	verify(table._visuals()==match_visuals,"Only manual visual choices carry back to the match")
	await click("cancel")
	verify(table.hud.modal=="resume" and not table.started,"Back to saved game")
	await open_table()
	verify(table._visuals()==match_visuals,"Saving settings in a puzzle keeps random picks out of the saved match")
	await click("puzzles")
	# Real Lichess position with a knight promotion on the last move.
	table._start_puzzle(["11fTg","8/1pr1pk2/p2P3R/P1p5/4KP2/8/8/8 b - - 0 49",
		"c7d7 h6h7 f7f6 d6e7 d7d1 e7e8n",2411,"promotion"])
	var start: String = table.game.position_key()
	var rating: int = table.puzzles.rating
	table.sound = true
	await move("h6h5")
	verify(table.audio.stream==preload("res://assets/puzzle_mistake.ogg")
		and table.audio.playing and table.audio.stream.get_length()<1.,"Short wrong-move cue")
	verify(table.game.position_key()==start and not table.puzzle.mistake.is_empty()
		and table.puzzles.rating<rating and table.puzzles.streak==0,"Wrong move costs one attempt and stays put")
	rating = table.puzzles.rating
	table.sound = false
	table.audio.stream = null
	await move("h6h5")
	verify(table.audio.stream==null,"Muted puzzle mistakes stay silent")
	await click("hint")
	verify(Chess.uci(table.hint_move)=="h6h7" and not table.hint_pending and not table.preparing.is_started(),
		"Local hint follows solution without Stockfish")
	await move("h6h7")
	table._action("undo")
	table._view_history(1)
	verify(table.view_ply==3 and table.hint_move.is_empty(),"No history, undo or stale hint")
	verify(table._review_position==null and table._next_review==0,"No background grading in puzzles")
	await move("d6e7")
	table.sound = true
	await move("e7e8q")
	verify(table.audio.stream==preload("res://assets/puzzle_mistake.ogg"),"Wrong promotion cues in practice")
	table.sound = false
	verify(not table.puzzle.solved and table.view_ply==5,"Wrong promotion can be corrected")
	await move("e7e8n")
	verify(table.puzzle.solved and table.puzzles.rating==rating and table.puzzles.streak==0,
		"Underpromotion completes the puzzle without rating a retry")
	# The recorded solution is Qxh8#, but Qf7# traps the king between its rook and pawn.
	table._start_puzzle(["mates","4Q1kr/8/5Bpp/8/8/8/8/2K5 b - - 1 20","g8h7 e8h8",1000,"mateIn1"])
	await click("hint")
	verify(table.puzzles.rating<rating,"Revealing the first hint ends the rated attempt")
	var hud = table.hud
	verify(table.show_opening and hud._opening_text.is_empty(),"No named position before solving the puzzle")
	await move("e8f7")
	verify(table.puzzle.solved and table.game.reason=="Checkmate","Alternative mate accepted")
	await process_frame
	verify(hud._opening_text=="Epaulette Mate" and not hud.banner.visible,"Name the mate actually played without a banner")
	await click("opening")
	await process_frame
	verify(hud._opening_text.is_empty(),"Hide named positions in puzzles")
	await click("opening")
	await process_frame
	verify(hud._opening_text=="Epaulette Mate","Show the solved position again")
	var solved_visuals: Dictionary = table._visuals()
	await click("puzzle_replay")
	await process_frame
	verify(hud._opening_text.is_empty(),"Replay clears the mate name")
	verify(table._visuals()==solved_visuals,"Replaying the same puzzle keeps its visuals")
	table._action("cancel")
	verify(table.hud.modal=="puzzles" and FileAccess.get_file_as_string(path)==original,
		"Escape leaves the saved match unchanged")


func test_auto_advance() -> void:
	await click("puzzle_auto_advance")
	await open_table()
	verify(table.puzzle_auto_advance,"Auto-advance survives restart")
	await click("puzzles")
	await click("puzzle_level_"+str(PuzzleBook.ADAPTIVE))
	await click("puzzle_theme_mateIn1")
	seed(42)
	await click("puzzle_play")
	var first = table.puzzle
	var first_visuals: Dictionary = table._visuals()
	verify(absi(int(first.row[3])-table.puzzles.rating)<=100 and "mateIn1" in first.row[4].split(" "),
		"Adaptive level and theme selected from the menu")
	var wait_time: float = table.PUZZLE_ADVANCE_SECONDS+.2
	Engine.time_scale = 4
	await click("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await process_frame
	var hits: Dictionary = table.hud.hits
	verify(table.stage.panel_width==0. and not hits.has("puzzle_menu"),"Hide the puzzle sidebar")
	verify(hits.has("hint") and not hits.has("puzzle_next") and hits.has("panel") and not hits.hint.intersects(hits.panel),
		"Hint and the sidebar toggle stay accessible with the sidebar hidden")
	var hint: Rect2 = hits.hint
	table.sound = true
	await move(first.line[1])
	verify(table.audio.stream==preload("res://assets/puzzle_success.ogg")
		and table.audio.stream.get_length()<1.,"Short puzzle success cue")
	table.sound = false
	verify(first.solved and table.puzzle==first,"Show result before advancing")
	await process_frame
	verify(not hits.has("hint") and hits.has("puzzle_next") and hits.puzzle_next.end==hint.end
		and table.hud.over_panel(hits.puzzle_next.get_center()),"Next puzzle replaces Hint during auto-advance")
	table._action("help")
	await create_timer(wait_time).timeout
	verify(table.puzzle==first,"Open dialog pauses advance")
	table._action("cancel")
	seed(1234)
	await create_timer(wait_time).timeout
	var second = table.puzzle
	verify(table._visuals()!=first_visuals,"Auto-advance randomizes the next board")
	verify(second.row!=first.row and absi(int(second.row[3])-table.puzzles.rating)<=100
		and "mateIn1" in second.row[4].split(" ") and table.view_ply==1,"Advance once at the updated rating")
	verify(not table.hud.panel_open,"Auto-advance keeps the sidebar hidden")
	await click("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await process_frame
	verify(table.stage.panel_width==table.hud.WIDTH and table.hud.hits.has("puzzle_menu"),
		"Show the puzzle sidebar again")
	await move(second.line[1])
	await click("puzzle_auto_advance")
	await create_timer(wait_time).timeout
	verify(not table.puzzle_auto_advance and table.puzzle==second,"Sidebar toggle cancels pending advance")
	await click("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await click("puzzle_next")
	await process_frame
	await process_frame
	var manual = table.puzzle
	verify(manual!=second and not table.hud.panel_open and hits.has("hint") and not hits.has("puzzle_next"),
		"Manual next keeps the sidebar hidden and restores Hint")
	await click("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await move(manual.line[1])
	await click("puzzle_auto_advance")
	await click("puzzle_next")
	var third = table.puzzle
	await create_timer(wait_time).timeout
	verify(third!=manual and table.puzzle==third and absi(int(third.row[3])-table.puzzles.rating)<=100,
		"Manual next uses the current rating and cancels the old countdown")
	await move(third.line[1])
	await click("puzzle_menu")
	await create_timer(wait_time).timeout
	verify(not table.puzzle and table.hud.modal=="puzzles","Leaving cancels auto-advance")


func run() -> void:
	Engine.time_scale = 20
	await open_table()
	await test_match()
	await test_resume()
	await test_auto_advance()
	table.free()
	DirAccess.remove_absolute(path)
	DirAccess.remove_absolute(path+".puzzles")
	DirAccess.remove_absolute(path+".settings")
	print("Puzzle mode: ",failures," failures")
	quit(failures)
