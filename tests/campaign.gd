extends SceneTree
## Follow a campaign through the real menus, saved matches and move animations.

const Campaign = preload("res://game/campaign.gd")
const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const Stage = preload("res://game/stage.gd")
const Stockfish = preload("res://game/stockfish.gd")
var save_path := "user://campaign-regular-%d.json" % OS.get_process_id()
var settings_path := "user://campaign-settings-%d.json" % OS.get_process_id()
var campaign_path := "user://campaign-test-%d.json" % OS.get_process_id()
var table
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
	table.save_path = save_path
	table.settings_path = settings_path
	table.campaign_path = campaign_path
	table.sound = false
	root.add_child(table)
	await process_frame
	await process_frame


func click(key: String) -> void:
	await process_frame
	await process_frame
	if not table.hud.hits.has(key):
		verify(false,"missing button "+key)
		return
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = table.hud.hits[key].get_center()
	event.pressed = true
	table._input(event)
	event.pressed = false
	table._input(event)
	if key=="panel":
		await create_timer(table.hud.SLIDE_SECONDS).timeout
	var deadline := Time.get_ticks_msec()+15000
	while table.preparing.is_started() and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(not table.preparing.is_started(),"engine ready after "+key)


func wait_for_opponent(plies: int) -> void:
	var level := Stockfish.campaign_level(Campaign.step(table.campaign_index).elo)
	var deadline := Time.get_ticks_msec()+15000
	var used_level := false
	while (table.busy or table.computer_turn()) and Time.get_ticks_msec()<deadline:
		used_level = used_level or table.engine._level==level
		await process_frame
	verify(used_level and table.game.history.size()==plies and not table.busy,
		"Stockfish played at campaign strength on game %d" % (table.campaign_index+1))


func press_hint_key() -> void:
	var key := InputEventKey.new()
	key.keycode = KEY_H
	key.pressed = true
	table._input(key)


func check_hidden_review() -> void:
	verify(not table.can_show_eval_bar() and table.review_score()==null and not table.history_hint.searching
		and not table.hud.hits.has("eval_bar") and not table.hud._show_breakdown and not table.analyzing,
		"hide the evaluation, breakdown and analysis progress until Review game")
	for i in table.game.history.size():
		verify(table.move_grade(i)=="" and not table.game.history[i].has("grade"),
			"hide the grade of campaign ply %d" % (i+1))


func wait_for_background() -> void:
	var deadline := Time.get_ticks_msec()+15000
	while table._next_review<table.game.history.size() and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(table._next_review==table.game.history.size() and table._review_position==null
		and table.game.history.all(func(entry): return entry.get("review_grade") in Stockfish.GRADES),
		"campaign background grading catches up with the committed moves")
	check_hidden_review()


func check_no_assistance() -> void:
	await process_frame
	await process_frame
	verify(not table.hud.hits.has("hint") and not table.hud.hits.has("evaluate")
		and not table.hud.hits.has("play_from_here"),"campaign hides assistance controls")
	press_hint_key()
	table._action("evaluate")
	verify(not table.can_hint() and not table.hint_pending and table.hint_move.is_empty()
		and table._hint_position==null and not table.history_hint.shown and not table.evaluate_moves,
		"no hints during play or at the final position")
	if table.game.result.is_empty() or table._campaign_review_pending:
		check_hidden_review()


func check_no_undo() -> void:
	await click("panel")
	await process_frame
	await process_frame
	var moves: PackedStringArray = table.game.uci_history()
	var position: String = table.game.position_key()
	verify(moves.size()==2 and table.live_turn() and not table.can_undo()
		and table.hud.hits.has("flip") and not table.hud.hits.has("undo"),"no undo on the live campaign sidebar")
	var key := InputEventKey.new()
	key.keycode = KEY_Z
	key.pressed = true
	key.command_or_control_autoremap = true
	table._input(key)
	table._action("undo")
	verify(table.game.uci_history()==moves and table.game.position_key()==position,
		"Ctrl+Z and the undo action preserve campaign moves and position")


func check_challenge_buttons(wins: int, active := false) -> void:
	var screen := Rect2(Vector2.ZERO,table.hud.size)
	for section in 21:
		var index := section*10
		var key := "challenge_"+str(index)
		var enabled := index>wins and not active
		verify(table.hud.hits.has(key)==enabled,"challenge availability for game %d" % (index+1))
		if table.hud.hits.has(key):
			var box: Rect2 = table.hud.hits[key]
			verify(screen.encloses(box) and table.hud.action_at(box.get_center())==key,
				"visible and clickable "+key)


func test_setup_and_resume() -> void:
	await open_table()
	verify(table.hud.hits.has("campaign"),"new game offers campaign")
	await click("choose_opening")
	await click("opening_sicilian")
	for key in ["evaluate","local","time_5+3","white_japanese","black_egyptians",
			"environment_desert","night","confirm"]:
		table._action(key)
	await table.execute(table.game.find_uci("d2d4"))
	await open_table()
	await click("visuals")
	await click("random_visuals")
	await click("cancel")
	await click("campaign")
	await process_frame
	await process_frame
	verify(table.hud.modal=="campaign_setup","saved game offers campaign setup")
	verify(not table.hud.hits.has("choose_opening"),"campaign setup has no opening picker")
	verify(table.hud.ARMY_LABELS.knights=="English","castle army uses the English label")
	verify(Campaign.TIERS==["Easy","Medium","Hard"] and Campaign.TOTAL==210,"three tiers of 70 games")
	var opponents := ["celts","egyptians","vikings","romans","knights","eastern","japanese"]
	for section in 21:
		var target := Campaign.step(section*10)
		verify(target.elo==400+100*section and target.army==opponents[section%7] and target.tier==section/7,
			"tier, army and Elo at the start of section %d" % (section+1))
	check_challenge_buttons(0)
	for army: String in Stage.ARMIES:
		verify(table.hud.hits.has("army_"+army),"player can choose "+army)
	for preset: String in MatchClock.PRESETS:
		verify(table.hud.hits.has("time_"+preset),"campaign clock "+preset)
	await click("army_eastern")
	await click("time_3+2")
	await click("campaign_play")
	verify(table.campaign_index==0 and table.computer_side==-1 and table.clock.preset=="3+2"
		and table.clock.is_running() and table.campaign_level.elo==400,"start at 400 Elo on the chosen clock")
	var saved := Campaign.read(campaign_path)
	verify(saved and saved.army=="eastern","army saved before the first move")
	verify(table.menu_opponent_opening=="sicilian" and table.opponent_opening.is_empty(),
		"campaign leaves the single-game preference inactive")
	# Even a stale opening on the board must not bypass the campaign engine after 1. e4.
	table.opponent_opening = table.menu_opponent_opening
	await table.execute(table.game.find_uci("e2e4"))
	await wait_for_opponent(2)
	await check_no_undo()
	await check_no_assistance()
	table._view_history(1)
	verify(table.in_history() and not table._can_select(),"live campaign history is read-only")
	await check_no_assistance()
	table._action("play_from_here")
	verify(table.hud.modal=="" and table.clock.is_running(),"live campaign positions cannot start practice games")
	table._action("latest")
	verify(not table.hud.hits.has("visuals"),"no campaign visuals menu")
	for key in ["visuals","random_visuals","black_japanese","white_knights","environment_desert","night","continue_local","time_1+1"]:
		table._action(key)
	verify(table.random_visuals and not table.hud.visuals_open and table.stage.environment=="forest" and not table.stage.night
		and table.computer_side==-1 and table.clock.preset=="3+2" and table.menu_time=="5+3"
		and table.stage.piece_set(1)=="eastern" and table.stage.piece_set(-1)=="celts",
		"campaign keeps its battlefield and armies even with random visuals enabled")
	verify(table.show_opening and table.hud.hits.has("opening"),"campaign shows openings by default")
	await click("campaign")
	await process_frame
	await process_frame
	verify(table.hud.modal=="campaign" and not table.clock.is_running()
		and not table.hud.hits.has("army_eastern") and not table.hud.hits.has("time_3+2"),
		"progress pauses the game without reopening setup")
	check_challenge_buttons(0)
	await click("cancel")
	verify(table.clock.is_running(),"return to the current game restarts the clock")
	var board: PackedInt32Array = table.game.board
	var spent: int = table.clock.spent[-1]
	await click("main_menu")
	verify(table.menu_opponent_opening=="sicilian","leaving campaign preserves the single-game opening")
	verify(table.campaign_index==-1 and table.menu_time=="5+3" and not table.menu_computer and table.menu_evaluate,
		"regular setup survives campaign play")
	await open_table()
	verify(table.hud.modal=="resume" and table.game.uci_history()==PackedStringArray(["d2d4"])
		and table.stage.environment=="desert" and table.stage.night and table.stage.piece_set(1)=="japanese"
		and table.stage.piece_set(-1)=="egyptians" and table.random_visuals,"regular match and visuals survive a restart")
	await click("campaign")
	await click("new_campaign")
	await click("army_romans")
	await click("time_1+1")
	var original_path := OS.get_environment("STOCKFISH_PATH")
	OS.set_environment("STOCKFISH_PATH","res://.preview/no-such-engine")
	await click("campaign_play")
	OS.set_environment("STOCKFISH_PATH",original_path)
	verify(table.engine_missing and table.hud.modal=="campaign_setup" and Campaign.read(campaign_path).army=="eastern",
		"missing Stockfish leaves the existing run intact")
	await click("cancel")
	await click("campaign_play")
	verify(table.opponent_opening.is_empty() and table.menu_opponent_opening=="sicilian",
		"resuming campaign ignores the saved opening preference")
	verify(table.game.board==board and table.clock.preset=="3+2" and table.clock.spent[-1]>=spent
		and table.campaign.army=="eastern","cancel replacement and resume the same position, clock and army")


func check_result(wins: int, resumed := false, challenge := -1) -> void:
	verify(not table.clock.is_running() and not table.can_undo(),"finished game stays finished")
	var deadline := Time.get_ticks_msec()+5000
	while table.hud.modal=="" and Time.get_ticks_msec()<deadline:
		await process_frame
	await process_frame
	verify(table.hud.modal=="campaign" and table.hud.hits.has("campaign_play")==(wins<Campaign.TOTAL),
		"result opens progress with the appropriate next action")
	check_challenge_buttons(wins,challenge>=0)
	verify(table.hud.hits.has("campaign_review"),"offer Review game from campaign results")
	check_hidden_review()
	var saved := Campaign.read(campaign_path)
	verify(saved and saved.wins==wins and table.campaign.wins==wins and saved.challenge==challenge
		and saved.match_data.is_empty()!=resumed,
		"save exactly %d wins between games" % wins)


func wait_for_review() -> void:
	var deadline := Time.get_ticks_msec()+15000
	while (table.hint_pending or not table._ungraded.is_empty()) and Time.get_ticks_msec()<deadline:
		await process_frame


func check_archive(index: int, reason := "Checkmate", analyze := false) -> void:
	var board: PackedInt32Array = table.game.board
	var remaining: Dictionary = table.clock.remaining.duplicate()
	var original: int = table.campaign_index
	var wins: int = table.campaign.wins
	var challenge: int = table.campaign.challenge
	await click("review_"+str(index))
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	verify(table.in_archive and table.campaign_index==index and table.hud.modal=="" and table.hud.panel_open
		and not table.clock.is_running() and not table.can_undo(),"review of archived game %d" % (index+1))
	verify(table.can_show_eval_bar() and table.hud.hits.has("eval_bar"),"archived games have an evaluation toggle")
	if reason=="Checkmate":
		verify(table.review_score()==table.game.winner*Stockfish.MATE_SCORE,"archived checkmate shows the winning side")
	table._action("undo")
	verify(table.game.reason==reason and table.game.winner==-table.computer_side
		and table.stage.environment==Campaign.step(index).environment,"restore archived result and battlefield")
	if analyze:
		await click("history_4")
		await click("hint")
		await wait_for_review()
		verify(table.view_ply==4 and table.move_grade(3) in Stockfish.GRADES and not table.hint_move.is_empty()
			and Chess.uci(table.hint_move)=="d1h5","archived history supports grades and Qh5 mate hint")
		table.select(3)
		table.destination(39)
		while table.busy:
			await process_frame
		verify(table.exploring and table.view_position.reason=="Checkmate" and table.hint_move.is_empty()
			and table.review_score()==Stockfish.MATE_SCORE and not table._can_select(),"try the mating move in the archive")
		await click("continue_review")
		verify(table.in_archive and table.view_ply==4 and table.view_board[3]==Chess.QUEEN
			and table._can_select(),"return to the archived position before mate")
	await click("campaign")
	verify(not table.in_archive and table.hud.modal=="campaign" and table.campaign_index==original
		and table.game.board==board and table.clock.remaining==remaining and not table.clock.is_running()
		and table.campaign.wins==wins and table.campaign.challenge==challenge,"restore progress after review")


func test_results() -> void:
	table._action("resign")
	table._action("confirm_resign")
	await check_result(0)
	await click("campaign_play")
	verify(table.game.history.is_empty() and table.computer_side==-1,"retry as White after defeat")
	# Submit both sides consecutively so the result does not depend on Stockfish's choices.
	for move in "g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8".split(" "):
		await table.execute(table.game.find_uci(move))
	verify(table.game.result=="Draw","threefold repetition")
	await check_result(0)
	await click("campaign_review")
	verify(table.can_show_eval_bar() and table.review_score()==0,"the drawn position has a level bar")
	table._action("campaign")
	await click("campaign_play")
	for move in "e2e4 f7f6 d2d4 g7g5".split(" "):
		await table.execute(table.game.find_uci(move))
	await wait_for_background()
	var grade: String = table.game.history[1].get("review_grade","")
	var score: Variant = table.game.history[1].get("eval_cp")
	verify(table.clock.is_running() and table.live_turn() and table._review_engine._level==Stockfish.REVIEW
		and score is int,"grade at full strength while the campaign player thinks")
	table._view_history(2)
	await check_no_assistance()
	table._action("latest")
	table.execute(table.game.find_uci("d1h5"))
	var saved := Campaign.read(campaign_path)
	verify(table.busy and saved and saved.wins==1,"save the win during the mating animation")
	while table.busy:
		await process_frame
	await check_result(1)
	await wait_for_background()
	# Dismissing the progress screen with Esc must not reveal the review.
	table._action("cancel")
	table._view_history(2)
	await check_no_assistance()
	table._action("campaign")
	await click("campaign_review")
	verify(table.move_grade(0)=="Book" and table.move_grade(1)==grade and table.review_score()==score
		and not table.analyzing and not table.can_undo(),"Review game reveals the cached grades and score immediately")
	table._action("latest")
	table._action("undo")
	await check_no_assistance()
	table._view_history(1)
	press_hint_key()
	verify(table.hint_pending and table.view_turn==table.computer_side,"H reviews the opponent's turn")
	table._view_history(4)
	verify(not table.hint_pending and table.hint_move.is_empty(),"navigation cancels the previous hint")
	await click("hint")
	await wait_for_review()
	verify(table.hint_move==table.game.history[4].move and table.view_ply==4 and not table.can_undo(),
		"Stockfish finds Qh5 mate without changing the reviewed position")
	verify(table.hud.panel_open and table.hud._show_breakdown and table.move_counts().Best.x>=1,
		"campaign review opens with the breakdown including White's mating move")
	await click("play_from_here")
	await click("cancel")
	verify(table.hud.modal=="" and table.in_campaign and table.view_ply==4 and not table.clock.is_running(),
		"cancel returns to campaign review")
	for i in table.game.history.size():
		verify(table.move_grade(i) in Stockfish.GRADES,"Stockfish grades campaign ply %d" % (i+1))
	verify(table.hud._grade_index()==3,"analysis keeps the selected Black move")
	table._view_history(1)
	verify(table.hud._grade_index()==0 and table.hint_move.is_empty(),"selecting White's move clears Qh5")
	verify(table.game.result=="White wins" and table.campaign.wins==1,"review cannot undo or replay a win")
	table._action("campaign")
	await click("campaign_play")
	await wait_for_opponent(1)
	await check_no_assistance()
	verify(table.campaign_index==1 and table.computer_side==1 and table.stage.flipped
		and table.stage.piece_set(-1)=="eastern" and table.stage.piece_set(1)=="celts"
		and table.clock.preset=="3+2","swap colors and keep the chosen army and clock")


func win_first_challenge_game() -> void:
	await click("challenge_90")
	await click("campaign_play")
	verify(table.campaign_index==90 and table.computer_side==-1 and table.game.history.is_empty(),
		"each challenge attempt starts with game 91 as White")
	for move in "e2e4 f7f6 d2d4 g7g5 d1h5".split(" "):
		await table.execute(table.game.find_uci(move))
	await check_result(1,false,90)
	verify(table.campaign.challenge==90 and table.campaign.current==91
		and not table.campaign.can_review(90) and not table.hud.hits.has("review_90"),
		"the first win advances the challenge without unlocking or archiving game 91")


func test_challenge() -> void:
	await click("panel")
	await click("campaign")
	var original: PackedInt32Array = table.game.board
	var remaining: Dictionary = table.clock.remaining.duplicate()
	await click("challenge_90")
	verify(table.hud.modal=="challenge" and table.campaign.challenge==-1,"confirm before skipping ahead")
	await click("cancel")
	verify(table.hud.modal=="campaign" and table.game.board==original,"cancel keeps the current match")
	await click("challenge_90")
	await click("campaign_play")
	verify(table.campaign_index==90 and table.campaign.challenge==90 and table.campaign.wins==1
		and table.clock.preset=="3+2" and table.stage.environment=="tundra" and table.campaign_level.elo==1300
		and table.stage.piece_set(1)=="eastern" and table.stage.piece_set(-1)=="vikings",
		"challenge the Medium Vikings in game 91 without awarding progress")
	# Go out of book so this saved game will need analysis regardless of the reply.
	await table.execute(table.game.find_uci("f2f3"))
	await wait_for_opponent(2)
	await check_no_undo()
	table._view_history(1)
	await check_no_assistance()
	table._action("latest")
	var challenge: PackedInt32Array = table.game.board
	await click("campaign")
	await check_archive(0)
	await click("cancel")
	verify(table.clock.is_running() and table.stage.environment=="tundra","return to the live challenge")
	await open_table()
	await click("campaign")
	await process_frame
	await process_frame
	check_challenge_buttons(1,true)
	await check_archive(0,"Checkmate",true)
	await click("review_0")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await click("history_4")
	await click("play_from_here")
	await click("level2")
	await click("confirm")
	verify(not table.in_campaign and not table.in_archive and table.can_hint() and table.difficulty==2
		and table.game.uci_history()=="e2e4 f7f6 d2d4 g7g5".split(" ") and table.game.result.is_empty(),
		"start an ordinary Stockfish game from an archived win")
	await open_table()
	verify(table.hud.modal=="resume" and table.clock.start_ply==4 and table.campaign.can_review(0)
		and table.campaign.match_data.game.board==challenge,"save practice separately from the paused challenge")
	await click("campaign")
	await click("campaign_play")
	verify(table.campaign_index==90 and table.game.board==challenge,"resume the challenge after restarting")
	table._action("resign")
	table._action("confirm_resign")
	await check_result(1,true)
	verify(table.campaign.match_data.clock.remaining==remaining,"restore the exact paused clocks after defeat")
	await click("campaign_review")
	table._view_history(1)
	await click("hint")
	verify(table.hint_pending and table.allows_analysis(),"challenge review supports history hints")
	table._action("campaign")
	await click("campaign_play")
	verify(table._ungraded.is_empty() and table.review_score()==null and table.move_grade(0)==""
		and table.history_hint._position==null and table.hint_move.is_empty() and not table.can_hint(),
		"resuming the interrupted game clears challenge review grades and hints")
	verify(table.campaign_index==1 and table.game.board==original and table.clock.is_running()
		and table.computer_side==1 and table.stage.environment=="forest","return to the interrupted game")
	table._action("campaign")
	remaining = table.clock.remaining.duplicate()
	await win_first_challenge_game()
	await click("campaign_review")
	await wait_for_review()
	verify(table.campaign_index==90 and table.move_grade(0)=="Book" and table.move_grade(1) in Stockfish.GRADES and not table.can_undo(),
		"review game 91 immediately without unlocking its tile")
	await open_table()
	await click("campaign")
	verify(table.campaign.current==91 and table.campaign.wins==1 and not table.campaign.can_review(90),
		"restart between challenge games preserves the first win without awarding progress")
	await click("campaign_play")
	await wait_for_opponent(1)
	verify(table.campaign_index==91 and table.campaign.challenge==90 and table.computer_side==1
		and table.stage.piece_set(1)=="vikings","play game 92 as Black in the same challenge")
	table._action("resign")
	table._action("confirm_resign")
	await check_result(1,true)
	verify(not table.campaign.match_data.is_empty() and table.campaign.match_data.game.board==original
		and table.campaign.match_data.clock.remaining==remaining
		and not table.campaign.can_review(90),"losing game 92 restores the interrupted game and discards game 91")
	await win_first_challenge_game()
	await click("campaign_play")
	# Submit the scripted White opening before the engine's first reply is polled.
	for move in "f2f3 e7e5 g2g4 d8h4".split(" "):
		await table.execute(table.game.find_uci(move))
	await check_result(92)
	verify(table.hud.hits.has("review_90") and table.hud.hits.has("review_91")
		and not table.hud.hits.has("review_1") and not table.hud.hits.has("review_89"),
		"both challenge wins become reviewable while skipped games stay unavailable")
	await check_archive(90)
	await check_archive(91)
	check_hidden_review()
	await click("campaign_review")
	await wait_for_review()
	verify(table.campaign_index==91 and table.stage.environment=="tundra" and table.move_grade(0) in Stockfish.GRADES,
		"Review game still analyzes the latest victory after opening an earlier win")
	table._action("campaign")
	await click("campaign_play")
	verify(table.campaign_index==92 and table.campaign.challenge==-1 and table.computer_side==-1
		and table.stage.piece_set(-1)=="vikings","continue with game 93 as White after both wins")


func test_tier_change() -> void:
	table.free()
	table = null
	var campaign := Campaign.new("knights","5+3")
	campaign.wins = 69
	verify(campaign.save(campaign_path),"save before the last Easy game")
	await open_table()
	await click("campaign")
	await click("campaign_play")
	await wait_for_opponent(1)
	verify(table.stage.piece_set(1)=="japanese" and not table.stage.night,"finish Easy as Black by day")
	await table.execute(table.game.moves[0])
	table.clock.remaining[1] = 0
	verify(table._tick_clock() and table.game.winner==-1,"Stockfish flags in game 70")
	await check_result(70)
	await open_table()
	await click("campaign")
	await check_archive(69,"Time expired")
	await click("campaign_play")
	verify(table.campaign_index==70 and table.computer_side==-1 and table.clock.preset=="5+3"
		and table.stage.environment=="forest" and table.stage.night and table.campaign_level.elo==1100
		and table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="celts",
		"game 71 starts Medium against the Celts as White at night")


func open_endgame(wins: int, moves: Array) -> void:
	table.free()
	table = null
	var campaign := Campaign.new("romans",MatchClock.UNLIMITED)
	campaign.wins = wins
	var position := Chess.new()
	for move in moves:
		position.play(position.find_uci(move))
	verify(campaign.save(campaign_path,position,MatchClock.new()),"save one move from mate")
	await open_table()
	await click("campaign")
	await click("campaign_play")


func test_final_games() -> void:
	await open_endgame(199,["f2f3","e7e5","g2g4"])
	verify(table.stage.environment=="garden" and table.stage.night and table.stage.piece_set(1)=="eastern"
		and table.stage.piece_set(-1)=="romans" and table.computer_side==1,"game 200 in the garden at night")
	await table.execute(table.game.find_uci("d8h4"))
	await check_result(200)
	await click("campaign_play")
	verify(table.campaign_index==200 and table.stage.environment=="volcanic" and not table.stage.night
		and table.stage.piece_set(-1)=="japanese" and table.computer_side==-1
		and table.campaign_level.elo==2400,"start the last area as White at 2400 Elo")
	await open_endgame(209,["f2f3","e7e5","g2g4"])
	verify(table.stage.environment=="volcanic" and not table.stage.night and table.stage.piece_set(1)=="japanese"
		and table.stage.piece_set(-1)=="romans" and table.campaign_level.elo==2500,"final game targets 2500 Elo")
	await table.execute(table.game.find_uci("d8h4"))
	await check_result(Campaign.TOTAL)
	await open_table()
	await click("campaign")
	await process_frame
	await process_frame
	verify(table.campaign.wins==Campaign.TOTAL and not table.hud.hits.has("campaign_play"),
		"completed campaign has no game 211 after reopening")
	await check_archive(Campaign.TOTAL-1)


func test_challenge_from_setup() -> void:
	await click("new_campaign")
	await click("army_japanese")
	await click("time_1+1")
	await click("challenge_140")
	await click("campaign_play")
	verify(table.campaign_index==140 and table.campaign.wins==0 and table.campaign.challenge==140
		and table.stage.piece_set(-1)=="celts" and table.campaign_level.elo==1800
		and table.stage.piece_set(1)=="japanese" and table.clock.preset=="1+1",
		"start a fresh campaign by challenging the Hard Celts")
	table._action("resign")
	table._action("confirm_resign")
	await check_result(0)
	await click("campaign_play")
	verify(table.campaign_index==0 and table.campaign_level.elo==400 and table.game.history.is_empty()
		and table.clock.preset=="1+1" and table.stage.piece_set(1)=="japanese" and table.stage.piece_set(-1)=="celts",
		"losing the opening challenge leads to game 1 with the chosen settings")


func check_opening(expected: String) -> void:
	await process_frame
	await process_frame
	verify(table.hud._opening_text==expected and table.hud._opening_fade==0.,
		"campaign shows %s at ply %d" % [expected,table.view_ply])


func test_openings() -> void:
	# Play both sides so the opening doesn't depend on the opponent's random replies.
	for move in ["d2d4","h7h6","g1f3","g8f6"]:
		await table.execute(table.game.find_uci(move))
	await check_opening("Queen's Pawn Game")
	await table.execute(table.game.find_uci("c1f4"))
	await table.execute(table.game.find_uci("c7c6"))
	await create_timer(table.hud.OPENING_FADE_SECONDS+.1).timeout
	verify(table.hud._opening_fade==table.hud.OPENING_FADE_SECONDS,"off-book campaign line fades out")
	table._action("resign")
	table._action("confirm_resign")
	await check_result(0)
	await click("campaign_play")
	await table.execute(table.game.find_uci("d2d4"))
	await table.execute(table.game.find_uci("d7d5"))
	await check_opening("Queen's Pawn Game")
	await table.execute(table.game.find_uci("c2c4"))
	await table.execute(table.game.find_uci("c7c6"))
	await check_opening("Slav Defense")
	table._view_history(3)
	await check_opening("Queen's Gambit")
	table._action("latest")
	await check_opening("Slav Defense")


func run() -> void:
	if Stockfish.executable().is_empty():
		printerr("Stockfish is required for this test. See README.md.")
		quit(1)
		return
	Engine.time_scale = 6
	Engine.max_fps = 90
	await test_setup_and_resume()
	await test_results()
	await test_challenge()
	await test_tier_change()
	await test_final_games()
	await test_challenge_from_setup()
	await test_openings()
	table.free()
	for path in [save_path,settings_path,campaign_path,save_path+".personal"]:
		DirAccess.remove_absolute(path)
	print("Campaign: ",failures," failures")
	quit(failures)
