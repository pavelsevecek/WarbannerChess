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
	while table.preparing.is_started():
		await process_frame


func wait_for_opponent(plies: int) -> void:
	var level := Stockfish.campaign_level(Campaign.step(table.campaign_index).elo)
	var deadline := Time.get_ticks_msec()+15000
	var used_level := false
	while (table.busy or table.computer_turn()) and Time.get_ticks_msec()<deadline:
		used_level = used_level or table.engine._level==level
		await process_frame
	verify(used_level and table.game.history.size()==plies and not table.busy,
		"Stockfish played at campaign strength on game %d" % (table.campaign_index+1))


func check_no_assistance() -> void:
	await process_frame
	await process_frame
	verify(not table.hud.hits.has("hint") and not table.hud.hits.has("evaluate"),
		"campaign hides both assistance controls")
	var key := InputEventKey.new()
	key.keycode = KEY_H
	key.pressed = true
	table._input(key)
	table._action("evaluate")
	verify(not table.can_hint() and not table.hint_pending and table.hint_move.is_empty()
		and table._hint_position==null and not table.history_hint.shown and not table.evaluate_moves,
		"no hint searches or evaluation in campaign play or history")


func test_setup_and_resume() -> void:
	await open_table()
	verify(table.hud.hits.has("campaign"),"new game offers campaign")
	for key in ["evaluate","local","time_5+3","white_japanese","black_egyptians",
			"environment_desert","night","confirm"]:
		table._action(key)
	await table.execute(table.game.find_uci("d2d4"))
	await open_table()
	await click("campaign")
	await process_frame
	await process_frame
	verify(table.hud.modal=="campaign_setup","saved game offers campaign setup")
	for army: String in Stage.ARMIES:
		verify(table.hud.hits.has("army_"+army),"player can choose "+army)
	for preset: String in MatchClock.PRESETS:
		verify(table.hud.hits.has("time_"+preset),"campaign clock "+preset)
	await click("army_eastern")
	await click("time_3+2")
	await click("campaign_play")
	verify(table.campaign_index==0 and table.computer_side==-1 and table.clock.preset=="3+2"
		and table.clock.is_running(),"campaign starts as White on the chosen clock")
	var saved := Campaign.read(campaign_path)
	verify(saved and saved.army=="eastern","army saved before the first move")
	await table.execute(table.game.find_uci("e2e4"))
	await wait_for_opponent(2)
	await click("panel")
	await check_no_assistance()
	table._view_history(1)
	verify(table.in_history(),"campaign allows history")
	await check_no_assistance()
	table._action("latest")
	verify(not table.hud.hits.has("visuals"),"no campaign visuals menu")
	for key in ["visuals","black_japanese","white_knights","environment_desert","night"]:
		table._action(key)
	verify(not table.hud.visuals_open and table.stage.environment=="forest" and not table.stage.night
		and table.stage.piece_set(1)=="eastern" and table.stage.piece_set(-1)=="celts",
		"campaign locks the battlefield and both armies")
	await click("opening")
	await click("campaign")
	await process_frame
	await process_frame
	verify(table.hud.modal=="campaign" and not table.clock.is_running()
		and not table.hud.hits.has("army_eastern") and not table.hud.hits.has("time_3+2"),
		"progress pauses the game without reopening setup")
	await click("cancel")
	verify(table.clock.is_running(),"return to the current game restarts the clock")
	var board: PackedInt32Array = table.game.board
	var spent: int = table.clock.spent[-1]
	await click("main_menu")
	verify(table.campaign_index==-1 and table.menu_time=="5+3" and not table.menu_computer and table.menu_evaluate,
		"regular setup survives campaign play")
	await open_table()
	verify(table.hud.modal=="resume" and table.game.uci_history()==PackedStringArray(["d2d4"])
		and table.stage.environment=="desert" and table.stage.night and table.stage.piece_set(1)=="japanese"
		and table.stage.piece_set(-1)=="egyptians","regular match and visuals survive a restart")
	await click("campaign")
	await click("new_campaign")
	await click("army_romans")
	await click("time_1+1")
	await click("cancel")
	await click("campaign_play")
	verify(table.game.board==board and table.clock.preset=="3+2" and table.clock.spent[-1]>=spent
		and table.campaign.army=="eastern","cancel replacement and resume the same position, clock and army")


func check_result(wins: int) -> void:
	verify(not table.clock.is_running() and not table.can_undo(),"finished game stays finished")
	verify(table._ungraded.is_empty() and table.move_grade(0)=="","no campaign postgame analysis")
	var deadline := Time.get_ticks_msec()+5000
	while table.hud.modal=="" and Time.get_ticks_msec()<deadline:
		await process_frame
	await process_frame
	verify(table.hud.modal=="campaign" and table.hud.hits.has("campaign_play")==(wins<Campaign.TOTAL),
		"result opens progress with the appropriate next action")
	var saved := Campaign.read(campaign_path)
	verify(saved and saved.wins==wins and table.campaign.wins==wins and saved.match_data.is_empty(),
		"save exactly %d wins between games" % wins)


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
	await click("campaign_play")
	for move in "e2e4 f7f6 d2d4 g7g5".split(" "):
		await table.execute(table.game.find_uci(move))
	table.execute(table.game.find_uci("d1h5"))
	var saved := Campaign.read(campaign_path)
	verify(table.busy and saved and saved.wins==1,"save the win during the mating animation")
	while table.busy:
		await process_frame
	await check_result(1)
	await click("campaign_play")
	await wait_for_opponent(1)
	verify(table.campaign_index==1 and table.computer_side==1 and table.stage.flipped
		and table.stage.piece_set(-1)=="eastern" and table.stage.piece_set(1)=="celts"
		and table.clock.preset=="3+2","swap colors and keep the chosen army and clock")


func test_final_game() -> void:
	table.free()
	table = null
	var campaign := Campaign.new("romans",MatchClock.UNLIMITED)
	campaign.wins = Campaign.TOTAL-1
	var position := Chess.new()
	for move in ["f2f3","e7e5","g2g4"]:
		position.play(position.find_uci(move))
	verify(campaign.save(campaign_path,position,MatchClock.new()),"save the final game one move from mate")
	await open_table()
	await click("campaign")
	await click("campaign_play")
	verify(table.stage.environment=="volcanic" and table.stage.night and table.stage.piece_set(1)=="japanese"
		and table.stage.piece_set(-1)=="romans" and table.computer_side==1,"last battle at night as Black")
	await table.execute(table.game.find_uci("d8h4"))
	await check_result(Campaign.TOTAL)
	await open_table()
	await click("campaign")
	await process_frame
	await process_frame
	verify(table.campaign.wins==Campaign.TOTAL and not table.hud.hits.has("campaign_play"),
		"completed campaign has no game 151 after reopening")


func run() -> void:
	if Stockfish.executable().is_empty():
		printerr("Stockfish is required for this test. See README.md.")
		quit(1)
		return
	Engine.time_scale = 6
	Engine.max_fps = 90
	await test_setup_and_resume()
	await test_results()
	await test_final_game()
	table.free()
	for path in [save_path,settings_path,campaign_path]:
		DirAccess.remove_absolute(path)
	print("Campaign: ",failures," failures")
	quit(failures)
