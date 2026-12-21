extends SceneTree
## Exercise ranking, real Stockfish retries and returning to the original game.

const Chess = preload("res://game/chess.gd")
const Stockfish = preload("res://game/stockfish.gd")
const MistakeReview = preload("res://game/mistake_review.gd")
const Campaign = preload("res://game/campaign.gd")
const Autosave = preload("res://game/autosave.gd")
const MatchClock = preload("res://game/match_clock.gd")
var path := "user://personal-play-%d.json" % OS.get_process_id()
var table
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
		var grades := []
		for entry in table.game.history:
			grades.append([entry.san,entry.get("grade"),entry.get("loss_cp")])
		verify(false,"Missing button %s after %s" % [action,grades])
		return
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = table.hud.hits[action].get_center()
	verify(table.hud.action_at(event.position)==action,"Hit target for "+action)
	event.pressed = true
	table._input(event)
	event.pressed = false
	table._input(event)


func wait_for_engine() -> void:
	var deadline := Time.get_ticks_msec()+15000
	while table.analyzing or table.eval_pending() or table.hint_pending or table.busy or table.preparing.is_started():
		if Time.get_ticks_msec()>deadline:
			verify(false,"Stockfish timeout")
			return
		await process_frame


func retry_move(uci: String) -> void:
	var move: Dictionary = table.game.find_uci(uci)
	if move.is_empty():
		verify(false,"Expected legal move "+uci)
		return
	table.select(move.src)
	table.destination(move.to)
	if table.busy:
		verify(not table._can_select() and not table.can_hint(),"Input locked while checking the move")
	await wait_for_engine()


func test_ranking() -> void:
	var game := Chess.new()
	var losses := [500,600,150,400,300,400,120,99]
	for uci in "e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d3 f8c5".split(" "):
		var loss: int = losses[game.history.size()]
		verify(game.play(game.find_uci(uci)),uci)
		game.history.back().grade = Stockfish.grade(loss,0)
		game.history.back().loss_cp = loss
	verify(MistakeReview.new(game,0,0).plies==[1,0,3],"Three largest losses, earlier move breaks a tie")
	verify(MistakeReview.new(game,-1,0).plies==[0,4,2],"White's mistakes only")
	verify(MistakeReview.new(game,1,2).plies==[3,5],"Black's own moves after Play from here")
	verify(MistakeReview.new(game,0,7).plies.is_empty(),"Good moves are never exercises")


func test_local() -> void:
	table._action("local")
	table._action("time_3+2")
	table._action("confirm")
	table.stage.skip_animations = true
	for uci in "f2f3 e7e5 g2g4".split(" "):
		await table.execute(table.game.find_uci(uci))
	var finished: Chess = table.game
	var clock = table.clock
	# Include the opening position regardless of how the engine grades 1. f3 today.
	finished.history[0].grade = Stockfish.MISTAKE
	finished.history[0].loss_cp = 120
	finished.history[1].grade = Stockfish.GOOD
	# An older live grade has no recorded loss. Reconstruct it at game end.
	finished.history[2].grade = Stockfish.BLUNDER
	table._action("learn")
	verify(not table.lesson,"No practice during play")
	await table.execute(finished.find_uci("d8h4"))
	verify(table.analyzing and not table.can_learn(),"Wait for the entire game to be graded")
	await wait_for_engine()
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	verify(table.can_learn() and finished.history[2].get("loss_cp",0)>50000,"Allowing mate ranks first")
	verify(table.personal.entries.is_empty(),"Several ways to avoid mate, so keep this in postgame review only")
	await click("history_1")
	await wait_for_engine()
	var hits: Dictionary = table.hud.hits
	verify(hits.has_all(["learn","eval_bar","flip","new"]) and hits.learn.end.y<=hits.eval_bar.position.y
		and hits.learn.size.y==hits.flip.size.y and hits.learn.size.y==hits["new"].size.y,
		"Learn sits above Show eval bar and matches the main button heights")
	var line := finished.history.duplicate(true)
	var remaining: Dictionary = clock.remaining.duplicate()
	await click("learn")
	if not table.lesson:
		return
	verify(table.lesson.plies==[2,0] and table.view_ply==2 and table.game.board==line[2].board,
		"Rewind to the position before the biggest mistake")
	verify(table.lesson.original_reply=="Qh4#","Show the engine's mating reply to 2. g4")
	verify(not table.can_undo() and not table.can_play_from_here() and not table.can_show_eval_bar()
		and not table.clock.is_running() and not table.hud.banner.visible,"Isolated untimed practice board")
	table._view_history(0)
	table._action("undo")
	await retry_move("g2g4")
	verify(not table.lesson.solved and table.lesson.grade==Stockfish.BLUNDER and table.view_ply==2
		and table.game.board==line[2].board,"Repeating the mistake leaves the position playable")
	await click("hint")
	await wait_for_engine()
	if not table.hint_move.is_empty():
		await retry_move(Chess.uci(table.hint_move))
	verify(table.lesson.solved and not table._can_select() and table.lesson.completed==1,
		"Accept the hinted move and prevent further play")
	await click("lesson_next")
	verify(table.view_ply==0 and not table.lesson.solved and table.lesson.grade.is_empty(),
		"Second exercise clears feedback and can start on move one")
	await click("hint")
	await wait_for_engine()
	# Choose a sound opening other than the engine's first choice.
	var other := "d2d4" if table.hint_move==table.game.find_uci("e2e4") else "e2e4"
	await retry_move(other)
	verify(table.lesson.grade==Stockfish.GOOD and table.lesson.completed==2 and table.view_ply==1,
		"Stockfish accepts a good alternative")
	await click("lesson_exit")
	verify(not table.lesson and table.game==finished and table.hud.game==finished and table.view_ply==1,
		"Original review position restored")
	verify(finished.history==line and finished.reason=="Checkmate","Completed game and grades unchanged")
	verify(table.clock==clock and clock.remaining==remaining and not clock.is_running(),"Clocks untouched")
	await click("learn")
	await click("hint")
	await click("lesson_next")
	verify(table.view_ply==0 and not table.hint_pending and table.hint_move.is_empty()
		and table.lesson.completed==0,"Skip cancels an outstanding hint without credit")
	table.select(12)
	table._action("cancel")
	verify(table.lesson!=null and table.selected<0,"Esc first clears the selection")
	table._action("cancel")
	verify(not table.lesson and table.game==finished,"Esc returns to review")


func test_archive() -> void:
	# White resigned instead of taking the mate offered by Black's last move.
	var won := Chess.new()
	for uci in "e2e4 e7e5 d1h5 b8c6 f1c4 g8f6".split(" "):
		verify(won.play(won.find_uci(uci)),uci)
	won.resign(1)
	table.campaign = Campaign.new("knights","Unlimited")
	table.campaign.wins = 1
	table.campaign.finish(1,true,won)
	table._open_archive(1)
	await wait_for_engine()
	var archived: Chess = table.game
	await click("learn")
	if not table.lesson:
		return
	verify(table.lesson.plies[0]==5 and table.stage.flipped and table.view_turn==-1,
		"Practice the human side of an archived win as Black")
	await retry_move("a7a6")
	verify(not table.lesson.solved and table.lesson.grade==Stockfish.BLUNDER and table.view_ply==5,
		"Another move allowing Qxf7 mate is rejected, got "+table.lesson.grade)
	verify(table.lesson.reply=="Qxf7#","Show the reply to an unsuccessful alternative")
	await retry_move("g7g6")
	verify(table.lesson.solved and table.view_ply==6,"Block Scholar's Mate")
	await click("lesson_exit")
	verify(table.in_archive and table.game==archived and table.campaign.wins==2 and table.can_learn(),
		"Practice preserves the archive and campaign progress")
	await click("campaign")
	verify(not table.in_archive and table.game.reason=="Checkmate","Restore the game behind the archive")


func open_table(save_path: String) -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = save_path
	table.settings_path = ""
	table.sound = false
	root.add_child(table)
	table.stage.skip_animations = true


func wait_for_background() -> void:
	var deadline := Time.get_ticks_msec()+15000
	while table._next_review<table.game.history.size() and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(table._next_review==table.game.history.size(),"Background review completed")


func test_personal() -> void:
	# Black played a6 instead of the only mate. The first three plies were inherited.
	verify(Autosave.write(path,"f2f3 e7e5 g2g4 a7a6".split(" "),0,0,MatchClock.new("Unlimited",3)),
		"Save an unfinished local game")
	open_table(path)
	await click("resume")
	await wait_for_background()
	verify(table.personal.entries.size()==1 and table.game.history[3].get("gap_cp",0)>50000,
		"Save the missed mate when the runner-up is much worse")
	if table.personal.entries.is_empty():
		return
	var original: Chess = table.game
	var saved := FileAccess.get_file_as_string(path)
	table._action("new")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await click("puzzles")
	await click("puzzle_personal")
	await click("personal_play_0")
	await wait_for_engine()
	if not table.lesson:
		verify(false,"Start personal training")
		return
	verify(table.game.uci_history()=="f2f3 e7e5 g2g4".split(" ") and table.stage.flipped,
		"Restore the position and put Black at the bottom")
	await retry_move("a7a6")
	verify(table.personal_entry.solves==0,"A miss earns no credit")
	await retry_move("d8h4")
	verify(table.personal_entry.solves==1 and table.lesson.solved,"One solve after correcting a mistake")
	await click("personal_replay")
	await click("hint")
	await wait_for_engine()
	verify(table.personal_hinted and table.hint_move==table.game.find_uci("d8h4"),"Hint shows the only mate")
	await retry_move("d8h4")
	verify(table.personal_entry.solves==1,"Hints allow practice without progress")
	await click("personal_replay")
	await retry_move("d8h4")
	verify(table.personal_entry.solves==2 and table.puzzles.rating==1200 and table.puzzles.streak==0,
		"Replay counts once and leaves rated puzzles alone")
	await click("lesson_exit")
	verify(table.hud.modal=="personal" and table.game==original and FileAccess.get_file_as_string(path)==saved,
		"Back to the list without changing the suspended game")

	open_table(path)
	await click("puzzles")
	await click("puzzle_personal")
	verify(table.personal.entries.size()==1 and table.personal.entries[0].solves==2,"Progress survives restart")
	await click("personal_play_0")
	await wait_for_engine()
	await retry_move("d8h4")
	await process_frame
	await process_frame
	verify(table.personal.entries.is_empty() and table.personal_entry.solves==3
		and not table.hud.hits.has("personal_replay"),"Third solve removes the puzzle")
	table._action("cancel")
	verify(table.hud.modal=="personal" and not table.started,"Esc restores the saved-game menu behind the list")
	open_table(path)
	await click("resume")
	await wait_for_background()
	verify(table.personal.entries.is_empty(),"Regrading the same saved game cannot recreate a retired puzzle")
	DirAccess.remove_absolute(path)
	DirAccess.remove_absolute(path+".personal")


func test_random_personal() -> void:
	open_table("")
	# All three positions have the same mating move, regardless of the shuffle.
	for line in ["f2f3 e7e5","f2f4 e7e5","f2f3 e7e6"]:
		var game := Chess.new()
		for uci in (line+" g2g4 a7a6").split(" "):
			verify(game.play(game.find_uci(uci)),uci)
		game.history.back().loss_cp = Stockfish.MATE_SCORE
		game.history.back().gap_cp = Stockfish.PUZZLE_GAP
		table.personal.add(game,3,Stockfish.BLUNDER)
	if table.personal.entries.size()!=3:
		verify(false,"Three distinct personal puzzles")
		return
	var first_row: String = table.personal.entries[0].key
	await click("puzzles")
	await click("puzzle_auto_advance")
	await click("puzzle_personal")
	await click("personal_random")
	await wait_for_engine()
	if not table.lesson:
		verify(false,"Play random starts a personal puzzle")
		return
	var first: String = table.game.position_key()
	await retry_move("d8h4")
	table._process(table.PUZZLE_ADVANCE_SECONDS)
	var second: String = table.game.position_key()
	verify(second!=first and second==table.personal_entry.key,"Auto-advance deals a different position")
	if table.stage.panel_width<table.hud.WIDTH:
		await create_timer(table.hud.SLIDE_SECONDS).timeout
	await click("lesson_next")
	var third: String = table.game.position_key()
	verify(third!=first and third!=second,"Skip finishes the same round without repeating")
	await click("lesson_next")
	verify(table.game.position_key()!=third,"A fresh round avoids the last position")
	await click("lesson_exit")
	await click("personal_play_0")
	await wait_for_engine()
	verify(table.game.position_key()==first_row,"Manual selection still opens the first listed puzzle")


func run() -> void:
	test_ranking()
	open_table("")
	await test_local()
	await test_archive()
	await test_personal()
	await test_random_personal()
	table.free()
	print("Mistake review: ",failures," failures")
	quit(failures)
