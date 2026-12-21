extends SceneTree
## Exercise the real sidebar, keyboard and board redraws without a running opponent.

const ThreatMap = preload("res://game/threat_map.gd")
const MistakeReview = preload("res://game/mistake_review.gd")
const E4 := 28
var settings := "user://threats-%d-%d.json" % [OS.get_process_id(),Time.get_ticks_usec()]
var table
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func redraw() -> void:
	await process_frame
	await process_frame


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = settings
	table.sound = false
	root.add_child(table)
	# Keep the HUD processing but never poll Stockfish or the network.
	table.set_process(false)
	table.stage.skip_animations = true
	table.show_eval_bar = false
	await redraw()


func press_t() -> void:
	var event := InputEventKey.new()
	event.pressed = true
	event.keycode = KEY_T
	table._input(event)


func available(label: String) -> void:
	await redraw()
	verify(table.can_show_threats() and table.hud.hits.has("threats"),label+" offers the switch")
	verify(table.hud._threat_map!=null,label+" shows threats")


func restricted(label: String) -> void:
	await redraw()
	verify(not table.can_show_threats() and not table.hud.hits.has("threats"),label+" hides the switch")
	verify(table.hud._threat_map==null,label+" hides threats despite saved preference")
	var flags = table.stage.earth.get_shader_parameter("threats")
	verify(flags==null or flags.count(0)==64,label+" clears all terrain marks")
	press_t()
	verify(table.show_threats,label+" ignores T")
	table._action("threats")
	verify(table.show_threats,label+" ignores direct action")


func test_settings() -> void:
	await open_table()
	press_t()
	verify(not table.show_threats and not table.hud.hits.has("threats"),"Off by default and absent in setup")
	table._start_game("")
	table.hud.panel_open = true
	await redraw()
	verify(table.can_show_threats() and table.hud._threat_map==null,"Computer game starts without overlay")
	if not table.hud.hits.has("threats"):
		verify(false,"Missing threats switch")
		return
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.position = table.hud.hits.threats.get_center()
	click.pressed = true
	table._input(click)
	click.pressed = false
	table._input(click)
	await available("Sidebar click")
	press_t()
	await redraw()
	verify(not table.show_threats and table.hud._threat_map==null,"T clears an active map")
	press_t()
	await open_table()
	await restricted("Setup after restart")
	table._start_game("")
	table.hud.panel_open = true
	await available("Restored computer game preference")


func test_history() -> void:
	for uci in ["e2e4","d7d5"]:
		verify(table.game.play(table.game.find_uci(uci)),uci)
	table._refresh()
	await available("After 1. e4 d5")
	if not table.hud._threat_map:
		return
	var latest: PackedInt32Array = table.hud._threat_map.flags.duplicate()
	verify((latest[E4]&ThreatMap.NEW_ATTACK)!=0,"Black's pawn newly attacks e4")
	verify(table.stage.earth.get_shader_parameter("threats")==latest,"Terrain follows the threat map")
	var current: ThreatMap = table.hud._threat_map
	table.select(E4)
	await redraw()
	verify(table.hud._threat_focus()==E4 and table.hud._threat_map==current,
		"Selecting a piece inspects it without rebuilding the position")
	table.select(-1)
	table._view_history(1)
	await available("Computer game history")
	verify(table.hud._threat_map!=null and (table.hud._threat_map.flags[E4]&ThreatMap.ATTACKED)==0,
		"Rewinding before d5 removes the attack")
	var motion := InputEventMouseMotion.new()
	motion.position = table.stage.project(table.Stage.center(E4))
	table._input(motion)
	verify(table.hover==E4 and not table.live_turn(),"Hover inspects a square during review")
	table.select(52)
	table.destination(36)
	verify(not table.busy and table.stage.pieces.has(36),"Animations off also applies to variations")
	await redraw()
	verify(table.hud._threat_map!=null and (table.hud._threat_map.flags[E4]&ThreatMap.ATTACKED)==0
		and (table.hud._threat_map.flags[27]&ThreatMap.COVERED)!=0,"Trial e5 controls d4 and leaves e4 safe")
	table._action("continue_review")
	table.stage.skip_animations = false
	table.select(51)
	table.destination(35)
	await redraw()
	verify(table.busy and table.hud._threat_map==null,"No overlay during a review animation")
	while table.busy:
		await process_frame
	table.stage.skip_animations = true
	table._action("latest")
	await redraw()
	verify(table.hud._threat_map!=null and table.hud._threat_map.flags==latest,"Latest restores the live map")
	table._action("help")
	press_t()
	await redraw()
	verify(table.can_show_threats() and table.show_threats and table.hud._threat_map==null,
		"Help suppresses the map and shortcut without changing eligibility")
	table._action("cancel")
	await available("Dismissed help")
	table.game.resign(1)
	table.hud.banner.play(table.game,table.computer_side,false)
	await redraw()
	verify(table.hud._threat_map==null,"Result banner clears the overlay")
	table.hud.banner.hide()
	await available("Finished computer game")


func test_competitive_modes() -> void:
	# Reuse the same line and resignation to check the mode gates in isolation.
	for mode in ["Local","LAN","Campaign"]:
		table.game.refresh()
		table.computer_side = -1 if mode=="Campaign" else 0
		if mode=="LAN":
			table._before_lan = {"visuals":table._visuals()}
		elif mode=="Campaign":
			table.campaign_index = 0
			table.campaign_level = {"elo":400}
			table._regular_visuals = table._visuals()
		await restricted(mode+" live")
		table._view_history(1)
		await restricted(mode+" live history")
		table._action("latest")
		table.game.resign(1)
		if mode=="Campaign":
			table._campaign_review_pending = true
			await restricted("Campaign before Review game")
			table._campaign_review_pending = false
		await available(mode+" final position")
		table._view_history(1)
		await available(mode+" postgame history")
		verify(table.hud._threat_side==(-1 if mode=="Local" else 1),mode+" review perspective")
		press_t()
		verify(not table.show_threats,mode+" review accepts T")
		table._action("threats")
		verify(table.show_threats,mode+" review accepts direct action")
		table._action("latest")
		if mode=="Campaign":
			table._before_archive = {"game":table.game}
			await available("Archived campaign win")
			table._before_archive = {}
			table.campaign_index = -1
		table._before_lan = {}


func test_training() -> void:
	table.game.history[0].grade = "Mistake"
	table.game.history[0].loss_cp = 150
	table._begin_lesson(MistakeReview.new(table.game,0,0))
	await available("Postgame retry")
	press_t()
	await redraw()
	verify(not table.show_threats and table.hud._threat_map==null,"Postgame retry accepts T")
	press_t()
	table.personal_entry = {"solves":0}
	await restricted("My mistakes puzzle")
	table.personal_entry = {}
	table._action("lesson_exit")
	await available("Returning to review")
	table._action("new")
	table._action("puzzles")
	table._start_puzzle(["mate","4Q1kr/8/5Bpp/8/8/8/8/2K5 b - - 1 20","g8h7 e8h8",1000,"mateIn1"])
	await restricted("Puzzle")
	await table.execute(table.game.find_uci("e8h8"))
	verify(table.puzzle.solved and table.game.reason=="Checkmate","Completed puzzle has a result")
	await restricted("Solved puzzle")


func run() -> void:
	await test_settings()
	await test_history()
	await test_competitive_modes()
	await test_training()
	table.free()
	DirAccess.remove_absolute(settings)
	print("Threat overlay: ",failures," failures")
	quit(failures)
