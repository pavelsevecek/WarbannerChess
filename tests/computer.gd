extends SceneTree
## Exercise the actual menu, Stockfish process and animated turns together.

const Chess = preload("res://game/chess.gd")
const HUD = preload("res://game/hud.gd")
const Stockfish = preload("res://game/stockfish.gd")
var table
var save_path := "user://computer-test-%d.json" % OS.get_process_id()
var settings_path := "user://computer-settings-test-%d.json" % OS.get_process_id()
var failures := 0


# Reproduce a particular random first choice with the real Stockfish process.
# Follow-up searches must still be free to choose another move.
class CandidateEngine extends Stockfish:
	var candidate := ""

	func _send(command: String) -> void:
		if command=="go depth 1" and not candidate.is_empty():
			command += " searchmoves "+candidate
			candidate = ""
		super(command)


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


func press_hint_key(echo := false) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_H
	event.pressed = true
	event.echo = echo
	table._input(event)


func wait_for_turn(plies: int) -> void:
	var deadline := Time.get_ticks_msec()+15000
	while table.busy or table.game.history.size()<plies:
		if not table.hud.modal.is_empty() or Time.get_ticks_msec()>deadline:
			verify(false,"waiting for ply %d: %s" % [plies,table.engine.error])
			return
		await process_frame
	verify(table.game.history.size()==plies,"exactly %d plies" % plies)
	for sq in 64:
		verify(table.stage.pieces.has(sq)==(table.view_board[sq]!=0),"board sync %d" % sq)


func test_hint_path() -> void:
	var game := Chess.new()
	var pawn := HUD.hint_path(game.find_uci("e2e4"))
	verify(pawn==PackedInt32Array([12,20,28]),"pawn crosses e3")
	verify(HUD.hint_path(game.find_uci("g1f3"))==PackedInt32Array([6,14,22,21]),"knight traces an L")
	verify(HUD.hint_path({"src":35,"to":45,"piece":-Chess.KNIGHT})==PackedInt32Array([35,36,37,45]),
		"knight crosses two files")
	verify(HUD.hint_path({"src":4,"to":2,"piece":Chess.KING})==PackedInt32Array([4,3,2]),"queenside castle")
	verify(HUD.hint_path({"src":59,"to":31,"piece":-Chess.QUEEN})==PackedInt32Array([59,52,45,38,31]),
		"Black queen travels down the diagonal")
	for i in pawn.size():
		var lights := HUD.hint_lights(pawn,.0375+i*.095)
		verify(lights.find(1.)==pawn[i],"pulse reaches square %d" % pawn[i])
	var arrival := HUD.hint_lights(pawn,.305)
	verify(arrival[28]>.95 and arrival[20]==0.,"hold destination after trail fades")
	verify(HUD.hint_lights(pawn,.515)[12]>.95,"restart at the source")


func wait_for_hint() -> void:
	var deadline := Time.get_ticks_msec()+15000
	while table.hint_pending and table.hud.modal=="" and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(not table.hint_pending and table.hud.modal=="","hint search finishes without interrupting play")


func wait_for_eval() -> void:
	var deadline := Time.get_ticks_msec()+10000
	while table.eval_pending() and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(not table.eval_pending(),"the displayed position finished analysis")


func wait_for_grades() -> void:
	var deadline := Time.get_ticks_msec()+15000
	for entry in table.game.history:
		while entry.get("grade") not in Stockfish.GRADES:
			if table.hud.modal!="" or Time.get_ticks_msec()>deadline:
				verify(false,"waiting for postgame grade on "+entry.san)
				return
			await process_frame


func wait_for_background_search() -> void:
	var deadline := Time.get_ticks_msec()+10000
	while table._review_engine._state!=Stockfish.State.SEARCHING and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(table._review_position!=null and table._review_engine._level==Stockfish.REVIEW
		and table._review_engine._search_ms==300,"background review runs at the full search budget")


func request_hint(early := false) -> void:
	var position: String = table.game.position_key()
	var history: PackedStringArray = table.game.uci_history()
	var selection: int = table.selected
	var deadline := Time.get_ticks_msec()+15000
	if not early:
		while table._cached_hint.is_empty() and table.hud.modal=="" and Time.get_ticks_msec()<deadline:
			await process_frame
		verify(table.game.moves.has(table._cached_hint),"legal suggestion prepared before clicking")
	verify(not table.hint_pending and table.hint_move.is_empty(),"background hint stays hidden")
	var search = table._hint_position
	await click("hint")
	if early:
		verify(search!=null and search==table._hint_position and table.hint_pending,
			"early click follows the existing search")
	else:
		verify(not table.hint_pending and table.hint_move==table._cached_hint,"instant cached hint")
	verify(not table.busy,"player can still move during analysis")
	await wait_for_hint()
	verify(table.game.moves.has(table.hint_move),"legal hint for current player")
	verify(table.game.position_key()==position and table.game.uci_history()==history,"hint leaves game intact")
	verify(table.selected==selection,"hint preserves selection")


func check_reply(level: int) -> void:
	var deadline := Time.get_ticks_msec()+15000
	while not table.busy and table.hud.modal=="" and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(table.computer_turn() and table.engine._level==Stockfish.LEVELS[level],
		"computer uses "+Stockfish.LEVELS[level].name)
	var next = table._hint_position
	verify(next!=null and next.turn!=table.game.turn and next.history.size()==table.game.history.size()+1,
		"hint starts from the incoming position during the reply animation")
	await process_frame
	verify(table.busy and table.engine._level==Stockfish.HINT,"search overlaps the animation")
	await wait_for_turn(table.game.history.size()+1)
	verify(next!=null and next.uci_history()==table.game.uci_history(),"hint matches the actual reply")


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = save_path
	table.settings_path = settings_path
	table.sound = false
	root.add_child(table)


func campaign_reply(engine: Stockfish, game: Chess, level: Dictionary) -> Dictionary:
	var reply := {}
	var deadline := Time.get_ticks_msec()+15000
	while reply.is_empty() and engine.error.is_empty() and Time.get_ticks_msec()<deadline:
		reply = engine.poll_move(game,level,null)
		await process_frame
	verify(game.moves.has(reply),"legal campaign reply at %d Elo: %s" % [level.elo,engine.error])
	return reply


func test_winning_mate(engine: Stockfish, level: Dictionary) -> void:
	# Scholar's Mate as White and Fool's Mate as Black, on both paths of the random roll.
	for line in ["e2e4 e7e5 f1c4 b8c6 d1h5 g8f6","f2f3 e7e5 g2g4"]:
		var game := Chess.new()
		for move in line.split(" "):
			verify(game.play(game.find_uci(move)),move)
		var position := game.position_key()
		for choice in [level.merged({"random_chance":1.},true),level.merged({"random_chance":0.},true),
				Stockfish.campaign_level(800),Stockfish.campaign_level(2500)]:
			var reply := await campaign_reply(engine,game,choice)
			var after := Chess.new(game)
			verify(after.play(reply) and after.winner==game.turn,
				"%d Elo takes mate in one after %s" % [choice.elo,line])
			verify(game.position_key()==position and game.uci_history()==line.split(" "),
				"finding mate leaves the live game intact")


func test_mate_defense(engine: Stockfish, level: Dictionary) -> void:
	for line in ["e2e4 e7e5 f1c4 b8c6 d1h5","e2e4 e7e5 b1c3 f8c5 a2a3 d8h4"]:
		var game := Chess.new()
		for move in line.split(" "):
			verify(game.play(game.find_uci(move)),move)
		var position := game.position_key()
		var black := game.turn==-1
		var knight := Chess.new(game)
		var pawn := Chess.new(game)
		verify(knight.play(game.find_uci("g8f6" if black else "g1f3")) and not Stockfish.mate_in_one(knight).is_empty(),
			"attacking the queen with the knight allows Scholar's Mate")
		verify(pawn.play(game.find_uci("g7g6" if black else "g2g3")) and Stockfish.mate_in_one(pawn).is_empty(),
			"blocking the queen prevents mate")
		for i in 3:
			var reply := await campaign_reply(engine,game,level)
			var after := Chess.new(game)
			if not after.play(reply):
				break
			for move in after.moves:
				var next := Chess.new(after)
				next.play(move)
				verify(next.winner==0,"%d Elo avoids %s %s#" % [level.elo,Chess.uci(reply),Chess.uci(move)])
		verify(game.position_key()==position and game.uci_history()==line.split(" "),
			"checking for mate leaves the live game intact")

	# In Légal's trap Black must play Ke7 even though Nd5 mates.
	var forced := Chess.new()
	for move in "e2e4 e7e5 g1f3 d7d6 f1c4 c8g4 b1c3 h7h6 f3e5 g4d1 c4f7".split(" "):
		verify(forced.play(forced.find_uci(move)),move)
	var only := await campaign_reply(engine,forced,level)
	verify(forced.play(only) and forced.play(forced.find_uci("c3d5")) and forced.winner==1,
		"return a legal move even when mate is unavoidable")


func test_recaptures(engine: Stockfish) -> void:
	var chance := 0.
	for elo in [400,500,800,1200,Stockfish.MIN_ELO-1]:
		var level := Stockfish.campaign_level(elo)
		verify(level.recapture_chance>chance and level.recapture_chance<1.,
			"recapture preference rises at %d Elo" % elo)
		chance = level.recapture_chance
	verify(not Stockfish.campaign_level(Stockfish.MIN_ELO).has("recapture_chance"),
		"native strength evaluates exchanges normally")

	var first := Stockfish.campaign_level(Stockfish.CAMPAIGN_MIN_ELO)
	first.recapture_chance = 1.
	var cases := {
		"e2e4 d7d5": [], # A pawn push offers a capture, not a recapture.
		"e2e4 f7f5 e4f5": [],
		"e2e4 d7d5 e4d5": ["d8d5"],
		"e2e4 d7d5 b1c3 g8f6 d2d3 d5e4": ["c3e4","d3e4"],
		"e2e4 a7a6 e4e5 d7d5 e5d6": ["c7d6","e7d6","d8d6"],
	}
	for line in cases:
		var game := Chess.new()
		for uci in line.split(" "):
			verify(game.play(game.find_uci(uci)),uci)
		var replies := Stockfish.recaptures(game)
		verify(replies.size()==cases[line].size(),"recapture count after "+line)
		for uci in cases[line]:
			verify(uci in replies,"legal recapture "+uci)
		var reply := await campaign_reply(engine,game,first)
		if not cases[line].is_empty():
			verify(not reply.is_empty() and Chess.uci(reply) in cases[line],"take back after "+line)
		verify(game.uci_history()==line.split(" "),"recapture search preserves the game")

	# Both positions offer Rxh5. In one Black can mate, in the other White threatens mate.
	for line in ["f2f3 e7e5 g2g4 h7h5 g4h5","e2e4 e7e5 f1c4 b8c6 g2g4 h7h5 d1f3 a7a6 g4h5"]:
		var game := Chess.new()
		for uci in line.split(" "):
			verify(game.play(game.find_uci(uci)),uci)
		verify("h8h5" in Stockfish.recaptures(game),"rook can take back")
		var reply := await campaign_reply(engine,game,first)
		if line.begins_with("f2f3"):
			verify(game.play(reply) and game.winner==-1,"mate takes priority over a recapture")
		else:
			verify(game.play(reply) and Stockfish.mate_in_one(game).is_empty(),
				"reject a recapture that allows mate")


func test_queen_safety(engine: CandidateEngine) -> void:
	# Campaign game 63 after 12.Bc7. The queen is already attacked, so
	# 12...Ba8 13.Bxd8 is a loss even though Ba8 creates no new threat.
	var game := Chess.new()
	var line := ("d2d4 b7b6 c1f4 g8f6 e2e3 d7d5 g1f3 b8d7 c2c3 a7a6 f1d3 c7c6 h2h3 c6c5 "+
		"b1d2 a8a7 e1g1 c5d4 c3d4 e7e6 a1c1 c8b7 f4c7")
	for uci in line.split(" "):
		verify(game.play(game.find_uci(uci)),uci)
	for level in [Stockfish.campaign_level(1020),Stockfish.LEVELS[0],Stockfish.LEVELS[1]]:
		engine.candidate = "b7a8"
		var reply := await campaign_reply(engine,game,level)
		var after := Chess.new(game)
		verify(engine.candidate.is_empty() and after.play(reply)
			and after.moves.all(func(m): return m.captured!=-Chess.QUEEN),
			"reconsider 12...Ba8 and save the queen at %d Elo" % level.elo)
	verify(game.uci_history()==line.split(" "),"checking the queen leaves the game intact")

	# For each color the only recapture loses the queen to a knight.
	var level := Stockfish.campaign_level(1000)
	level.recapture_chance = 1.
	for moves in ["e2e4 d7d5 b1c3 a7a6 e4d5","a2a3 e7e5 d2d4 b8c6 a3a4 e5d4"]:
		game = Chess.new()
		for uci in moves.split(" "):
			verify(game.play(game.find_uci(uci)),uci)
		var captures := Stockfish.recaptures(game)
		var reply := await campaign_reply(engine,game,level)
		verify(captures.size()==1 and not reply.is_empty() and Chess.uci(reply) not in captures,
			"decline a losing queen recapture after "+moves)


func test_campaign_strength() -> void:
	var first := Stockfish.campaign_level(Stockfish.CAMPAIGN_MIN_ELO)
	var last := Stockfish.campaign_level(2500)
	verify(first.elo==400 and is_equal_approx(first.random_chance,2./3.)
		and roundi(first.recapture_chance*100)==45,"opening opponent uses 400 Elo move probabilities")
	verify(first.random_chance>Stockfish.campaign_level(500).random_chance
		and not Stockfish.campaign_level(800).has("random_chance"),"fewer random moves up to Easy")
	var middle := Stockfish.campaign_level(1000)
	verify(Stockfish.campaign_level(800).candidates>middle.candidates
		and middle.candidates>Stockfish.campaign_level(1200).candidates,"narrow the depth-one pool")
	for preset in Stockfish.LEVELS:
		var level := Stockfish.campaign_level(preset.elo)
		var key := "ms" if preset.has("ms") else "candidates"
		verify(level[key]==preset[key],"match "+preset.name+" at its target Elo")
	verify(Stockfish.campaign_level(Stockfish.MIN_ELO).ms>0
		and last.ms>Stockfish.LEVELS[3].ms and last.elo==2500,"extend native strength past Expert")

	var engine := CandidateEngine.new()
	engine.path = Stockfish.executable()
	await test_queen_safety(engine)
	await test_winning_mate(engine,first)
	await test_mate_defense(engine,first)
	await test_recaptures(engine)
	var game := Chess.new()
	for level in [first,middle,last]:
		game.play(await campaign_reply(engine,game,level))
	engine.close()


func test_review_variation() -> void:
	# After 1.f3, try 1...e6 instead of the recorded 1...e5, then allow mate.
	await click("history_1")
	await wait_for_eval()
	var game: Chess = table.game
	var line := game.uci_history()
	var grades := game.history.map(func(entry): return entry.grade)
	var counts: Dictionary = table.move_counts()
	var puzzles: int = table.personal.entries.size()
	var board: PackedInt32Array = table.view_board
	var score: Variant = table.review_score()
	table.select(14)
	verify(table.selected==-1 and not table.hud.hits.has("continue_review"),"only Black can move after 1.f3")
	table.select(52)
	table.destination(44)
	await wait_for_turn(line.size())
	await wait_for_eval()
	var after_e6: Variant = table.review_score()
	verify(table.view_board[44]==-Chess.PAWN and table.view_turn==1
		and after_e6 is int and absi(after_e6)<Stockfish.MATE_SCORE,"evaluate the alternative Black move")
	verify(table.hud._grade_index()==1 and table.move_grade(1,table.view_position) in Stockfish.GRADES
		and table.move_grade(1)=="Mistake","show the trial grade for 1...e6 and keep the recorded grade for 1...e5")
	table.select(14)
	table.destination(30)
	await wait_for_turn(line.size())
	await wait_for_eval()
	verify(table.view_turn==-1 and table.review_score()==-Stockfish.MATE_SCORE
		and table.view_position.history.back().get("grade")=="Blunder","2.g4 blunders mate for Black")
	table.select(59)
	table.destination(31)
	await wait_for_turn(line.size())
	await wait_for_eval()
	verify(table.view_position.reason=="Checkmate" and table.view_position.history.back().get("grade")=="Best",
		"grade the mating move 2...Qh4#")
	verify(table.move_counts()==counts and game.history.map(func(entry): return entry.grade)==grades
		and table.personal.entries.size()==puzzles,"trial grades leave the match grades, breakdown and puzzles intact")
	await click("continue_review")
	verify(table.game==game and game.uci_history()==line and game.reason=="Checkmate"
		and table.view_ply==1 and table.view_board==board and table.review_score()==score,
		"Continue review restores the selected position and evaluation without changing the match")


func test_play_from_here() -> void:
	# Black can capture en passant at the selected move, but not at the live position.
	table.Autosave.write(save_path,"a2a3 e7e5 a3a4 e5e4 d2d4 g8f6".split(" "),0,0)
	open_table()
	await click("resume")
	var original: Chess = table.game
	table._view_history(5)
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await process_frame
	verify(not table.hud.hits.has("play_from_here"),"no play button over the board")
	await click("panel")
	await process_frame
	verify(table.hud.hits.play_from_here.end.x<table.hud.hits.new.position.x
		and table.hud.hits.play_from_here.position.x>=table.hud.size.x-table.hud.WIDTH,
		"Play from here sits beside New game in the sidebar")
	await click("play_from_here")
	await click("level0")
	await click("time_3+2")
	verify(table.menu_computer and table.menu_color==-1 and not table.hud.hits.has("local"),
		"review defaults to playing the side to move against Stockfish")
	verify(not table.hud.hits.has("choose_opening"),"no opening choice from a reviewed position")
	await click("confirm")
	verify(table.game!=original and original.history.size()==6 and table.game.board==original.history[5].board
		and table.view_ply==5 and not table.in_history() and table.computer_side==1 and table.stage.flipped,
		"start at the reviewed position with Black at the bottom")
	verify(table.clock.start_ply==5 and table.clock.spent.size()==1 and table.clock.remaining[1]==180000
		and not table.can_undo(),"fresh clocks and no undo past the starting position")
	open_table()
	await click("resume")
	var capture: Dictionary = table.game.find_uci("e4d3")
	verify(not capture.is_empty() and not table.can_undo(),"resume with en passant available")
	table.execute(capture)
	await wait_for_turn(7)
	open_table()
	await click("resume")
	var clock = table.clock
	verify(clock.spent.size()==3 and clock.remaining[-1]==182000-clock.spent[0]-clock.spent[2]
		and clock.remaining[1]==182000-clock.spent[1],"resume only the time played from Black's turn")
	table._action("undo")
	verify(table.game.board==original.history[5].board and not table.can_undo()
		and clock.remaining=={1:180000,-1:180000},"undo back to the selected move")
	table._view_history(4)
	await click("panel")
	await click("play_from_here")
	await click("black")
	await click("time_Unlimited")
	await click("confirm")
	await wait_for_turn(5)
	verify(table.game.history[4].board==original.history[4].board and not table.can_undo(),
		"Stockfish moves first when the player chooses the other side")
	open_table()
	verify(table.clock.start_ply==4 and not table.can_undo(),"untimed games keep the undo limit on reload")


func finish_opening(line: String, continuation: String, level: int) -> void:
	var moves := line.split(" ")
	for i in range(table.game.history.size(),moves.size(),2):
		table.execute(table.game.find_uci(moves[i]))
		await wait_for_turn(i+2)
		if table.game.uci_history()!=moves.slice(0,i+2):
			verify(false,"expected "+moves[i+1]+" in "+table.opponent_opening)
			return
	table.execute(table.game.find_uci(continuation))
	await wait_for_turn(moves.size()+1)
	await check_reply(level)


func test_opponent_openings() -> void:
	await click("new")
	await click("computer")
	await click("white")
	await click("level0")
	if not table.menu_evaluate:
		await click("evaluate")
	if table.menu_show_opening:
		await click("opening")
	await click("choose_opening")
	await click("opening_sicilian")
	verify(table.hud.modal=="new" and table.menu_opponent_opening=="sicilian","choose a Black defense")
	await click("confirm")
	table.execute(table.game.find_uci("e2e4"))
	await wait_for_turn(2)
	verify(not table.show_opening and table.game.uci_history()=="e2e4 c7c5".split(" "),
		"Black plays the Sicilian with opening names hidden")
	verify(table.move_grade(0)=="Book","book grades are independent of opening names")
	open_table()
	verify(table.menu_opponent_opening=="sicilian" and table.opponent_opening=="sicilian",
		"restore the opening preference and saved game")
	await click("new")
	await click("choose_opening")
	await click("cancel")
	verify(table.hud.modal=="new" and table.menu_opponent_opening=="sicilian","back keeps the current defense")
	await click("choose_opening")
	await click("opening_")
	verify(table.menu_opponent_opening.is_empty() and table.opponent_opening=="sicilian",
		"clearing the preference leaves the saved match intact")
	await click("cancel")
	verify(table.menu_opponent_opening=="sicilian","cancel restores the selected defense")
	await click("resume")
	# Leave the line, then undo and follow it to the end.
	table.execute(table.game.find_uci("h2h3"))
	verify(table.reviewing and not table.clock.is_running(),"off-book moves are graded during the animation")
	await wait_for_turn(3)
	verify(table.move_grade(2) in Stockfish.GRADES and table.move_grade(2)!="Book","grade the first deviation normally")
	await check_reply(0)
	table._action("undo")
	await finish_opening("e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 b1c3 a7a6","c1e3",0)

	await click("panel")
	await click("new")
	await click("black")
	verify(table.menu_opponent_opening.is_empty(),"changing sides clears a Black defense")
	await click("level2")
	await click("evaluate")
	await click("choose_opening")
	await process_frame
	await process_frame
	for id: String in table.OpeningBook.OPENINGS:
		verify(table.hud.hits.has("opening_"+id)==(table.OpeningBook.OPENINGS[id].side==1),
			"offer only White openings when the player is Black")
	await click("opening_italian")
	await click("confirm")
	await wait_for_turn(1)
	verify(table.game.uci_history()[0]=="e2e4","White starts the Italian Game")
	await finish_opening("e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3 g8f6 d2d3","d7d6",2)

	await click("panel")
	await click("new")
	await click("level0")
	await click("choose_opening")
	await click("opening_wayward_queen")
	await click("confirm")
	await wait_for_turn(1)
	for move in ["e7e5","b8c6","g8f6"]:
		var ply: int = table.game.history.size()
		table.execute(table.game.find_uci(move))
		await wait_for_turn(ply+2)
	verify(table.game.reason=="Checkmate" and table.game.history.back().san=="Qxf7#",
		"the Wayward Queen Attack punishes 3...Nf6 even on Easy")
	verify(table.move_grade(0)=="Book" and table.move_grade(1)=="Book"
		and table.move_grade(2)!="Book","Qh5 leaves the book even when chosen in setup")
	table._action("undo")
	await finish_opening("e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3 g8f6 g1e2","f8g7",0)


func test_background() -> void:
	# Resume with two off-book moves and a live clock.
	var clock := Stockfish.MatchClock.new("3 min")
	clock.spent = PackedInt64Array([100,200,0])
	table.Autosave.write(save_path,["f2f3","e7e5"],-1,0,clock)
	open_table()
	await click("resume")
	verify(table._hint_position!=null and table._review_position==null,"live hint gets the first search")
	await wait_for_background_search()
	var hint: Dictionary = table.engine.review_hint(table._cached_hint)
	verify(not hint.is_empty() and table.clock.is_running() and table.live_turn(),
		"the player can move while earlier moves are being graded")
	await table.execute(table.game.find_uci("g2g4"))
	verify(table.game.history[2].get("review_hint")==hint and table._review_position==null
		and table._review_engine._state==Stockfish.State.OFF and table.computer_turn(),
		"keep the completed hint and yield to the opponent")
	table._action("undo")
	await wait_for_background_search()
	table._view_history(0)
	table._action("hint")
	await process_frame
	await process_frame
	verify(table.hint_pending and table._review_position==null,"a requested history hint preempts review")
	await wait_for_hint()
	table._view_history(2)
	var deadline := Time.get_ticks_msec()+10000
	while not table.game.history[1].has("review_grade") and Time.get_ticks_msec()<deadline:
		await process_frame
	var first: Dictionary = table.game.history[0]
	var second: Dictionary = table.game.history[1]
	verify(first.get("review_grade") in Stockfish.GRADES and second.get("review_grade") in Stockfish.GRADES
		and first.get("eval_cp") is int and second.get("eval_cp") is int,"resume and grade both sides")
	verify(not table.analyzing and table._review_position==null and table._review_engine._state==Stockfish.State.IDLE
		and not first.has("grade") and not second.has("grade"),"caught up and idle with no live labels")
	table._action("evaluate")
	var saved: Dictionary = table.Autosave.read(save_path)
	verify(table.move_grade(0)=="" and table.move_grade(1)=="" and not saved.game.history[0].has("grade"),
		"turning on live grades does not reveal or save hidden reviews")
	table._action("resign")
	table._action("confirm_resign")
	verify(not table.analyzing and table.move_grade(0)==first.get("review_grade")
		and table.move_grade(1)==second.get("review_grade"),"show cached grades immediately when the game ends")

	# A timeout pauses automatic retries. A working hint lets grading resume.
	table.Autosave.write(save_path,["f2f3","e7e5"],0,0)
	open_table()
	await click("resume")
	await wait_for_background_search()
	table._review_engine._review_deadline = Time.get_ticks_msec()-1
	await process_frame
	await process_frame
	verify(table._background_failed and table._review_position==null and table.live_turn(),
		"a background timeout leaves play available")
	table._view_history(0)
	table._action("hint")
	await wait_for_hint()
	table._view_history(2)
	await wait_for_background_search()
	# Finish a local game with a search in progress. No work should be lost.
	var active: Chess = table._review_position
	table._action("resign")
	table._action("confirm_resign")
	verify(table.analyzing and table._review_position==active,"continue the active search in postgame review")
	await wait_for_grades()

	# The clock can shorten a hint. A fast hint must never lower review accuracy.
	var engine := Stockfish.new()
	engine.path = table.engine.path
	clock.remaining[1] = 6000
	var game := Chess.new()
	var move := {}
	deadline = Time.get_ticks_msec()+10000
	while move.is_empty() and engine.error.is_empty() and Time.get_ticks_msec()<deadline:
		move = engine.poll_move(game,Stockfish.HINT,clock)
		await process_frame
	verify(not move.is_empty() and engine._search_ms==200 and engine.review_hint(move).is_empty(),
		"a clock-limited 200 ms hint cannot replace a 300 ms review")
	engine.close()


func test_forced() -> void:
	var game := Chess.new()
	var engine := Stockfish.new()
	verify(game.load_fen("7k/5K2/8/8/8/8/8/6R1 b - - 0 1") and not game.check
		and engine.poll_grade(game,game.find_uci("h8h7"))=="Forced","the only legal move can be a quiet king move")
	verify(game.load_fen("8/P7/8/8/8/6q1/5k2/7K w - - 0 1"),"promotion fixture")
	var queen := game.find_uci("a7a8q")
	verify(engine.poll_grade(game,queen,{"move":queen,"score":0})=="Best",
		"four promotions to the same square are different legal moves")

	table.Autosave.write(save_path,["e2e4","f7f6","d1h5"],1,0,null,true)
	open_table()
	await click("resume")
	table.execute(table.game.find_uci("g7g6"))
	verify(not table.reviewing and table.Autosave.read(save_path).game.history[3].get("grade")=="Forced",
		"save the only reply to Qh5+ during the animation without waiting for Stockfish")
	await wait_for_turn(4)
	verify(table.move_grade(3)=="Forced" and not table.game.history[3].has("eval_cp"),
		"a live forced reply never inherits a previous score")


func test_brilliant() -> void:
	# 9.Qg8+!! Rxg8 10.Nf7#. Only the queen sacrifice wins.
	var moves := "e2e4 e7e5 g1f3 g8f6 d2d4 f8c5 d4e5 e8g8 f3g5 d7d6 g5f7 f6e4 d1d5 b8c6 f7h6 g8h8".split(" ")
	table.Autosave.write(save_path,moves,-1,0,null,true)
	open_table()
	await click("resume")
	var offer: Dictionary = table.game.find_uci("d5g8")
	verify(Stockfish.brilliant_candidate(table.game,offer,-30,-50)
		and not Stockfish.brilliant_candidate(table.game,offer,-29,-50)
		and not Stockfish.brilliant_candidate(table.game,offer,-51,-51),"sacrifice quality and position thresholds")
	# The same mate is merely Best when White has already won Black's queen.
	var winning := Chess.new(table.game,12)
	for uci in "f7d8 b8c6 d8f7 a7a6 d1d5 b7b6 f7h6 g8h8".split(" "):
		verify(winning.play(winning.find_uci(uci)),"winning alternative fixture "+uci)
	var engine := CandidateEngine.new()
	engine.path = table.engine.path
	engine.candidate = "d5g8"
	var reply := await campaign_reply(engine,table.game,Stockfish.campaign_level(1000))
	verify(reply==offer,"keep the queen sacrifice that forces mate in two")
	var grade := ""
	while grade.is_empty():
		grade = engine.poll_grade(winning,winning.find_uci("d5g8"))
		await process_frame
	verify(grade=="Best" and engine.score==Stockfish.MATE_SCORE and engine.loss_cp==0,
		"an overwhelming alternative rules out Brilliant without replacing the mate score")
	engine.close()
	await table.execute(offer)
	verify(table.move_grade(16)=="Brilliant" and table.game.history[16].get("eval_cp")==Stockfish.MATE_SCORE,
		"checking alternatives preserves the queen sacrifice's mate score")
	var saved: Dictionary = table.Autosave.read(save_path)
	verify(saved.game.history[16].get("grade")=="Brilliant","live Brilliant saves and restores")
	await wait_for_turn(18)
	await table.execute(table.game.find_uci("h6f7"))
	verify(table.game.reason=="Checkmate" and table.move_grade(18)=="Best","the follow-up mate is Best")
	var counts: Dictionary = table.move_counts()
	verify(counts.Brilliant.x>=1 and counts.Best.x>=1 and counts.Book==Vector2i(2,1),
		"include live grades and opening moves alongside completed background reviews")
	await wait_for_grades()
	counts = table.move_counts()
	verify(table.move_grade(17)=="Forced" and counts.Forced.y>=1,"Black's only reply Rxg8 counts as Forced")
	var totals := Vector2i.ZERO
	for category in Stockfish.GRADES:
		totals += counts[category]
	verify(totals==Vector2i(10,9),"all reviewed moves counted once for the correct side")
	table._view_history(17)
	verify(table.hud._show_breakdown and table.move_counts()==counts and table.review_score()==Stockfish.MATE_SCORE,
		"the full game breakdown stays visible on the queen sacrifice")
	table.show_eval_bar = false
	table.stage.skip_animations = true
	table._view_history(16)
	table.select(offer.src)
	table.destination(offer.to)
	verify(table.hud._grade_index()==16 and table.move_grade(16,table.view_position)=="Analyzing…",
		"the new variation starts with its own pending grade")
	var response: Dictionary = table.game.history[17].move
	table.select(response.src)
	table.destination(response.to)
	await wait_for_eval()
	verify(table.move_grade(16,table.view_position)=="Brilliant" and table.hud._grade_index()==17
		and table.move_grade(17,table.view_position)=="Forced",
		"grade the trial sacrifice and immediate reply separately with the bar hidden and animations off")
	await click("continue_review")
	verify(table.move_grade(16)=="Brilliant" and table.move_counts()==counts,"keep the original Brilliant")


func run() -> void:
	test_hint_path()
	verify(Stockfish.parse_score("info depth 14 score cp -25 nodes 123")==-25,"signed centipawns")
	verify(Stockfish.parse_score("info depth 10 score cp 150 lowerbound")==null,"skip search bounds")
	verify(Stockfish.parse_score("info depth 11 score mate -2")==-Stockfish.MATE_SCORE,"forced loss")
	verify(Stockfish.grade(40,-59)=="Good" and Stockfish.grade(40,-60)=="Mistake"
		and Stockfish.grade(40,-159)=="Mistake" and Stockfish.grade(40,-160)=="Blunder","grade thresholds")
	if Stockfish.executable().is_empty():
		printerr("Stockfish is required for this test. See README.md.")
		quit(1)
		return
	Engine.time_scale = 6
	Engine.max_fps = 90
	await test_campaign_strength()
	open_table()
	table._action("cancel")
	table.select(12)
	verify(table.hud.modal=="new" and table.selected==-1,"setup blocks play")
	await click("computer")
	verify(not table.menu_evaluate and table.hud.hits.has("evaluate"),"review defaults off")
	verify(table.menu_opponent_opening.is_empty(),"no opening preference by default")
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
	await request_hint(true)
	table.destination(36)
	verify(table.hint_move.is_empty() and table._cached_hint.is_empty() and not table.can_hint(),
		"moving clears the hint")
	await wait_for_turn(2)
	await check_reply(0)
	await request_hint()
	verify(not table.game.history[1].has("grade"),"disabled review leaves moves ungraded")
	await click("panel")
	await click("undo")
	verify(table.game.board==opening and table.game.turn==-1,"undo Black and reply")
	# A failed speculative search should leave play available and allow a retry.
	var path: String = table.engine.path
	table.engine.close()
	table.engine.path = ""
	await process_frame
	verify(table.can_hint() and table._hint_position==null,"background failure leaves play available")
	table.engine.path = path
	await click("hint")
	verify(table.hint_pending and table._hint_position!=null,"Hint retries a failed search")
	await click("hint")
	await request_hint()

	await click("new")
	await click("white")
	await click("level3")
	await click("evaluate")
	await click("cancel")
	verify(not table.evaluate_moves,"cancel leaves move review off")
	verify(table.computer_side==1 and table.difficulty==0 and table.game.board==opening,"cancel preserves match")
	await click("new")
	await click("white")
	await click("level3")
	await click("time_3+2")
	await click("evaluate")
	await click("confirm")
	verify(table.difficulty==3 and table.computer_side==-1 and not table.stage.flipped,"White on Expert")
	verify(table._hint_position==table.game and not table.hint_pending,"opening hint runs silently")
	table.select(12)
	table.destination(28)
	verify(table.busy and not table.reviewing and not table.clock.is_running(),"book moves skip the engine search")
	verify(table.Autosave.read(save_path).game.history[0].get("grade")=="Book",
		"the accepted opening move already has its grade during the animation")
	await wait_for_turn(1)
	verify(table.game.history[0].get("grade")=="Book","White's opening gets a book grade")
	verify(table.opening_name()=="King's Pawn Game","opening and grade are independent")
	open_table()
	await create_timer(.2,true,false,true).timeout
	verify(table.hud.modal=="resume" and table.computer_turn() and table.engine.path.is_empty(),"wait before searching")
	verify(table.difficulty==3 and table.game.history.size()==1,"restore White on Expert before reply")
	verify(table.clock.preset=="3+2","restore timed computer game")
	verify(table.evaluate_moves and table.game.history[0].get("grade")=="Book","restore review")
	await click("resume")
	table._view_history(0)
	var deadline := Time.get_ticks_msec()+10000
	while table.engine._state!=Stockfish.State.SEARCHING and table.computer_turn() and Time.get_ticks_msec()<deadline:
		await process_frame
	verify(table.engine._level==Stockfish.LEVELS[3],"opponent keeps Expert strength")
	table._action("visuals")
	await process_frame
	await process_frame
	verify(table.engine._state==Stockfish.State.OFF and not table.clock.is_running()
		and table.view_ply==0,"Visuals pauses the computer turn during review")
	await click("cancel")
	verify(table.hint_move.is_empty() and not table.hint_pending,"no suggestion until requested in history")
	table.select(11)
	table.destination(27)
	verify(table.busy and table.eval_pending(),"evaluate the variation during the animation")
	await wait_for_turn(2)
	verify(table.view_position.history.back().get("grade")=="Book","grade the trial 1.d4 as Book")
	await click("hint")
	await wait_for_hint()
	verify(table.view_board[27]==Chess.PAWN and table.game.board[28]==Chess.PAWN
		and table.input_position.moves.has(table.hint_move) and table.hint_move.piece<0,
		"the live reply to e4 leaves Black's trial move and hint after d4 available")
	table.select(52)
	table.destination(36)
	verify(table.eval_pending() and table.hint_move.is_empty(),"a new variation move replaces the hint search")
	await wait_for_turn(2)
	await click("continue_review")
	await click("hint")
	await wait_for_hint()
	verify(table.show_opening and table.opening_name().is_empty(),"review hides the live opening after a reply")
	verify(table.hud._grade_index()==-1,"no grade on the starting position")
	verify(table.can_show_eval_bar() and table.show_eval_bar and table.review_score() is int,
		"history evaluates the starting position while the opponent plays")
	verify(table.view_ply==0 and table.view_board==Chess.new().board and Chess.new().moves.has(table.hint_move),
		"Stockfish replies without changing the reviewed position")
	verify(table._hint_position!=null or not table._cached_hint.is_empty(),
		"prepare the live hint while reviewing history")
	await click("latest")
	verify(table.view_board==table.game.board and table.can_hint() and table.hint_move.is_empty(),
		"return to the live reply without the historical suggestion")
	verify(not table.game.history[1].has("grade"),"opponent receives no grade")
	verify(not table.can_show_eval_bar() and table.hud._grade_index()==0 and table.move_grade(0)=="Book",
		"live label keeps the player's grade through the reply")
	verify(table.game.turn==1 and table.can_undo(),"Stockfish replies to White")
	verify(table.clock.spent[1]>0 and table.clock.remaining[-1]==182000-table.clock.spent[1],
		"charge Stockfish thinking time and add increment")
	await click("panel")
	await click("opening")
	verify(table.opening_name().is_empty() and table.evaluate_moves,"hide opening without disabling reviews")
	await click("evaluate")
	verify(not table.evaluate_moves and table.move_grade(0).is_empty(),"disable review mid-game")
	var before_hint: Dictionary = table.clock.remaining.duplicate()
	await request_hint()
	verify(table.clock.remaining[1]<before_hint[1] and table.clock.remaining[-1]==before_hint[-1],
		"only the player's clock runs during a hint")
	await click("undo")
	verify(table.hint_move.is_empty() and table._cached_hint.is_empty() and table._hint_position==table.game,
		"undo replaces White's hint search")
	verify(table.game.history.is_empty() and table.game.board==Chess.new().board,"undo White and reply")
	verify(table.clock.remaining=={1:180000,-1:180000},"undo restores both clocks")
	await click("hint")
	await create_timer(.15,true,false,true).timeout
	verify(table.hint_pending,"search in progress")
	table.select(11)
	table.destination(27)
	verify(not table.hint_pending and table._hint_position==null,"moving cancels analysis")
	await wait_for_turn(1)
	await click("undo")
	verify(table.game.history.is_empty() and not table.computer_turn(),"undo during search")
	verify(not FileAccess.file_exists(save_path),"undo to opening clears save")
	table.execute(table.game.find_uci("e2e4"))
	await wait_for_turn(1)
	await click("resign")
	verify(table.hud.modal=="resign" and table.engine._state==Stockfish.State.OFF,
		"resignation prompt stops the computer search")
	await click("confirm_resign")
	await process_frame
	await process_frame
	verify(table.game.turn==-1 and table.game.result=="Black wins" and table.game.history.size()==1,
		"White can resign while Stockfish is thinking")
	verify(table.hud.banner.outcome==HUD.ResultBanner.Outcome.DEFEAT and not table.hud.hits.has("resign"),
		"resignation shows defeat and removes the button")
	await wait_for_grades()
	verify(not table.evaluate_moves and table.game.history[0].get("grade")=="Book",
		"resignation grades White's opening with live evaluation off")
	verify(table.hud._grade_index()==0 and table.move_grade(0)=="Book",
		"show the last grade after resignation")
	verify(table.can_show_eval_bar() and table.hud.hits.has("eval_bar") and table.show_eval_bar,
		"show the evaluation bar by default after resignation")
	await click("eval_bar")
	verify(not table.show_eval_bar and not table.history_hint.searching,"hide the bar and cancel its search")
	table._view_history(0)
	verify(not table.eval_pending() and table.review_score()==null,"disabled bar leaves new positions alone")
	await click("latest")
	await click("eval_bar")
	await wait_for_eval()
	var book_score: Variant = table.review_score()
	verify(book_score is int and absi(book_score)<Stockfish.MATE_SCORE and not table.hint_pending,
		"turning the bar on evaluates the book position independently of the resignation")
	table._view_history(0)
	verify(table.review_score()==null and table.eval_pending(),"a different position clears the last evaluation")
	await click("latest")
	verify(not table.eval_pending() and table.review_score()==book_score,"book position has a cached score")
	await click("eval_bar")
	open_table()
	verify(not table.show_eval_bar,"the review bar setting survives a restart")
	verify(table.hud.modal=="new" and not table.menu_evaluate and table.menu_time=="3+2"
		and table.menu_level==3 and table.menu_color==1,"sidebar preference survives undo and restart")

	for i in [1,2]:
		if table.started:
			await click("new")
		await click("black")
		await click("level"+str(i))
		await click("confirm")
		# Black can play e5 against any first move. Let Stockfish reply to it.
		table.select(52)
		table.destination(36)
		verify(table.premoves.size()==1,"queue as Black during the opening")
		await wait_for_turn(3)
		verify(table.game.uci_history()[1]=="e7e5" and table.premoves.is_empty(),"Stockfish answers the premove")
		verify(table.difficulty==i and table.game.turn==-1,"legal opening on "+Stockfish.LEVELS[i].name)
		await click("panel")

	await click("new")
	await click("local")
	await process_frame
	await process_frame
	verify(not table.hud.hits.has("evaluate"),"no review in local setup")
	verify(not table.hud.hits.has("choose_opening"),"no computer opening in local setup")
	await click("confirm")
	await create_timer(1.5,true,false,true).timeout
	verify(table.computer_side==0 and table.game.history.is_empty(),"no late move in local game")
	press_hint_key()
	verify(not table.hud.hits.has("hint") and not table.can_hint() and table._hint_position==null
		and table._cached_hint.is_empty() and not table.hint_pending,"no hints in live local play")
	await click("panel")
	verify(not table.hud.hits.has("evaluate") and not table.hud.hits.has("eval_bar"),"no review in local game")
	await click("new")
	await click("computer")
	var original_path := OS.get_environment("STOCKFISH_PATH")
	OS.set_environment("STOCKFISH_PATH","res://.preview/no-such-engine")
	await click("confirm")
	verify(table.hud.modal=="new" and table.engine_missing,"missing engine keeps setup open")
	await click("cancel")
	verify(table.computer_side==0,"missing engine preserves local play")

	table.Autosave.write(save_path,["e2e4"],-1,2)
	open_table()
	await click("resume")
	verify(table.hud.modal=="resume" and table.engine_missing,"missing engine preserves saved game")
	await click("continue_local")
	open_table()
	verify(table.computer_side==0 and table.game.history.size()==1,"local fallback persists")
	await click("resume")
	table._view_history(0)
	await click("hint")
	await wait_for_hint()
	verify(table.history_hint.failed and table.in_history(),"missing Stockfish leaves local history usable")
	OS.set_environment("STOCKFISH_PATH",original_path)
	await click("hint")
	await wait_for_hint()
	verify(Chess.new().moves.has(table.hint_move),"retry a history hint in a local game")
	await click("latest")
	verify(not table.can_hint() and table.hint_move.is_empty(),"local play stays unassisted")

	# Grade the move itself, regardless of whether Easy will see the mate.
	table.Autosave.write(save_path,["f2f3","e7e5"],-1,0)
	open_table()
	await click("resume")
	await click("panel")
	await click("evaluate")
	table.execute(table.game.find_uci("g2g4"))
	await wait_for_turn(3)
	verify(table.game.history[2].get("grade")=="Blunder","allowing mate is a blunder")
	verify(table.engine.loss_cp>Stockfish.MATE_SCORE/2,"mate threat loses the difference between the two searches")
	verify(table.engine.gap_cp<Stockfish.PUZZLE_GAP and not table.personal.entries.any(
		func(entry): return entry.line=="f2f3 e7e5 g2g4"),
		"Even allowing mate is excluded from personal puzzles when many moves prevent it")
	await wait_for_turn(4)
	await click("undo")
	verify(table.game.history.size()==2 and not table.game.history[0].has("grade"),"undo removes grade")

	# A full-strength hint must find mate even against the weakest opponent.
	# Give e5 a distinctive saved grade so a fresh search can't silently replace it.
	table.Autosave.write(save_path,["f2f3","e7e5","g2g4"],1,0,null,false,[{},{"grade":"Mistake"}])
	open_table()
	await click("resume")
	await request_hint()
	verify(table.hint_move==table.game.find_uci("d8h4"),"Black mate in one on Easy")
	await process_frame
	verify(table.stage.earth.get_shader_parameter("hint_destination")==31,"hint lands on h4 on flipped board")
	press_hint_key()
	verify(table.hint_move.is_empty() and not table.hint_pending,"H dismisses a hint opened by mouse")
	await process_frame
	await process_frame
	verify(table.stage.earth.get_shader_parameter("hint_glow").count(0.)==64,"dismissal clears all pulses")
	press_hint_key()
	verify(not table.hint_pending and table.hint_move==table.game.find_uci("d8h4"),
		"H instantly reopens the cached hint")
	press_hint_key(true)
	verify(not table.hint_move.is_empty(),"holding H does not toggle the hint again")
	table._action("cancel")
	verify(table.hint_move.is_empty() and not table._cached_hint.is_empty(),"Esc hides the cached hint")
	await click("panel")
	await click("evaluate")
	table.execute(table.game.find_uci("d8h4"))
	verify(not table.reviewing and table._grade==Stockfish.BEST,
		"reuse the full-strength hint without another search for the mating move")
	await wait_for_turn(4)
	verify(table.game.reason=="Checkmate" and not table.can_hint() and not table.can_play_from_here(),
		"checkmate cannot be continued")
	verify(table.hud.banner.visible and table.hud.banner.outcome==table.hud.banner.Outcome.VICTORY,
		"player wins as Black with the panel open")
	verify(table.game.history.back().get("grade")=="Best","Black mate receives Best")
	await click("eval_bar")
	verify(table.show_eval_bar and table.review_score()==-Stockfish.MATE_SCORE,
		"checkmate is decisive for Black on a flipped board")

	await click("history_2")
	verify(table.hud._grade_index()==1 and table.move_grade(1)=="Mistake",
		"the label follows the selected move, including saved grades")
	press_hint_key()
	verify(table.hint_pending and table.view_turn==table.computer_side,"H requests a hint for the reviewed side")
	await click("history_3")
	verify(not table.hint_pending and table.hint_move.is_empty(),"moving through history cancels the old search")
	await click("hint")
	await wait_for_hint()
	await process_frame
	verify(table.hint_move==table.game.history[3].move and table.stage.earth.get_shader_parameter("hint_destination")==31,
		"hint finds and highlights Qh4 mate from the position before checkmate")
	verify(not table.hud.hits.hint.intersects(table.hud.hits.latest),"hint and latest have separate buttons")
	await click("hint")
	verify(table.hint_move.is_empty() and table.view_ply==3,"dismiss a hint without leaving review")
	await click("hint")
	verify(not table.hint_pending and table.hint_move==table.game.history[3].move,"reuse the reviewed hint")
	await wait_for_grades()
	verify(table.view_ply==3 and table.game.history[2].get("grade")=="Blunder",
		"postgame review grades Stockfish's move without changing the viewed position")
	verify(table.review_score()==-Stockfish.MATE_SCORE,"evaluation shows the forced mate for Black")
	verify(table.game.history[1].get("grade")=="Mistake","keep the original saved grade")
	await test_review_variation()
	await click("latest")
	verify(table.game.reason=="Checkmate" and table.game.history.size()==4 and table.hint_move.is_empty(),
		"analysis preserves the completed game")
	await click("undo")
	verify(not table.game.history[0].has("grade") and table.game.history[1].get("grade")=="Mistake",
		"undo keeps only grades earned during play")

	table.Autosave.write(save_path,["f2f3","e7e5","g2g4"],0,0)
	open_table()
	await click("resume")
	table.execute(table.game.find_uci("d8h4"))
	await wait_for_turn(4)
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	verify(table.hud.panel_open and table.hud._show_breakdown,"local postgame automatically opens the breakdown")
	await click("history_3")
	await wait_for_grades()
	verify(not table.evaluate_moves and table.view_ply==3 and table.hud._grade_index()==2
		and table.move_grade(2)=="Blunder","local review labels the blunder with live evaluation off")
	verify(table.review_score()==-Stockfish.MATE_SCORE,"a blunder by White gives Black a winning evaluation")
	await click("history_2")
	var cached_score: Variant = table.review_score()
	verify(cached_score is int and absi(cached_score)<Stockfish.MATE_SCORE,
		"selecting an earlier move updates the bar immediately from the grade search")
	await click("history_3")
	verify(table.review_score()==-Stockfish.MATE_SCORE and not table.history_hint.searching,
		"returning to the blunder reuses its evaluation")
	await click("play_from_here")
	await click("cancel")
	verify(table.view_ply==3 and table.move_grade(2)=="Blunder" and not table.menu_computer,
		"cancel keeps the selected position, grades and local setup")
	await click("latest")
	verify(table.hud._grade_index()==3 and table.move_grade(3)=="Best","label the mating move at Latest")
	var original_grade: String = table.move_grade(0)
	await click("undo")
	verify(not table.hud._show_breakdown and table.game.history.all(func(entry): return not entry.has("grade")),
		"undo removes local postgame grades")

	OS.set_environment("STOCKFISH_PATH","res://.preview/no-such-engine")
	table.engine.path = ""
	await table.execute(table.game.find_uci("a7a6"))
	await click("resign")
	await click("confirm_resign")
	verify(table.can_play_from_here(),"a resignation leaves a playable position")
	await click("history_2")
	verify(table.review_score()==cached_score,"unchanged positions retain cached scores without Stockfish")
	table._view_history(0)
	await wait_for_eval()
	verify(table.review_score()==null,"uncached positions show no score without Stockfish")
	await click("history_1")
	verify(table.view_ply==1 and table.move_grade(0)==original_grade and table.move_grade(3)==Stockfish.UNAVAILABLE
		and not table.busy,"missing Stockfish preserves cached grades and leaves the new move unavailable")
	table.select(52)
	table.destination(44)
	await wait_for_turn(4)
	await wait_for_eval()
	verify(table.move_grade(1,table.view_position)==Stockfish.UNAVAILABLE and table.review_score()==null,
		"missing Stockfish leaves the variation playable without a stale grade or score")
	await click("continue_review")
	await click("play_from_here")
	await click("confirm")
	verify(table.engine_missing and table.game.reason=="Resignation" and table.view_ply==1,
		"engine failure leaves the review intact")
	await click("cancel")
	OS.set_environment("STOCKFISH_PATH",original_path)
	await test_play_from_here()
	await test_opponent_openings()
	await test_forced()
	await test_brilliant()
	await test_background()

	DirAccess.remove_absolute(save_path)
	DirAccess.remove_absolute(settings_path)
	DirAccess.remove_absolute(save_path+".personal")
	print("Stockfish integration: ",failures," failures")
	quit(failures)
