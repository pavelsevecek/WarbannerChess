extends SceneTree

const Campaign = preload("res://game/campaign.gd")
const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const SaveFile = preload("res://game/save_file.gd")
var path := "user://campaign-data-test-%d.json" % OS.get_process_id()
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func test_schedule() -> void:
	var opponents := ["celts","egyptians","vikings","romans","knights","japanese"]
	var landscapes := ["forest","desert","tundra","coast","castle","volcanic"]
	verify(Campaign.TOTAL==150,"150 games")
	var elo := 0
	for i in Campaign.TOTAL:
		var step := Campaign.step(i)
		var chapter := floori(i/25.)
		verify(step.army==opponents[chapter] and step.environment==landscapes[chapter],
			"opponent and landscape %d" % i)
		verify(step.side==(1 if i%2==0 else -1),"player color %d" % i)
		verify(step.night==(floori(i/5.)%2==1),"lighting %d" % i)
		verify(step.elo==200 if i==0 else step.elo-elo in [15,16],"Elo %d" % i)
		elo = step.elo
	verify(elo==2500,"final Elo")


func test_progress() -> void:
	var campaign := Campaign.new("eastern","3+2")
	campaign.wins = 25
	verify(campaign.save(path),"save between games")
	var saved: Campaign = Campaign.read(path)
	verify(saved and saved.wins==25 and saved.army=="eastern" and saved.preset=="3+2"
		and saved.match_data.is_empty(),"restore the same setup after a chapter")
	var game := Chess.new()
	var clock := MatchClock.new("3+2")
	clock.start(0)
	clock.tick(1,800)
	verify(campaign.save("",game,clock) and campaign.match_data.game==game
		and Campaign.read(path).match_data.is_empty(),"keep progress in memory without a path")
	verify(campaign.save(path,game,clock),"save before the first move")
	saved = Campaign.read(path)
	verify(saved and saved.match_data.game.history.is_empty() and saved.match_data.computer_side==1
		and saved.match_data.clock.remaining==clock.remaining and not saved.match_data.clock.is_running(),
		"restore White's partial turn before Stockfish opens")
	for move in ["e2e4","e7e5"]:
		clock.finish_move(game.turn)
		game.play(game.find_uci(move))
	verify(campaign.save(path,game,clock,true),"save moves")
	var data := SaveFile.read(path)
	verify(not data.match.has("grades") and not data.match.has("evaluate_moves"),"no saved evaluation")
	data.match.grades = {"2":"Good move"}
	data.match.evaluate_moves = true
	SaveFile.write(path,data)
	saved = Campaign.read(path)
	verify(saved and saved.match_data.game.history==game.history and saved.match_data.show_opening
		and saved.match_data.clock.remaining==clock.remaining and not saved.match_data.has("evaluate_moves"),
		"restore moves, opening display and increments, ignoring injected evaluation")
	verify(not campaign.save(path,game,MatchClock.new("1+1")),"reject a different preset")
	campaign.wins = Campaign.TOTAL
	verify(campaign.save(path) and campaign.match_data.is_empty(),"clear the previous game")
	saved = Campaign.read(path)
	verify(saved and saved.wins==Campaign.TOTAL and saved.match_data.is_empty(),"restore completion")
	verify(not campaign.save(path,game,clock),"no game after the final win")


func test_invalid() -> void:
	var campaign := Campaign.new("celts",MatchClock.UNLIMITED)
	verify(campaign.save(path,Chess.new(),MatchClock.new()) and Campaign.read(path)!=null,
		"untimed campaign")
	var data := SaveFile.read(path)
	for change in [{"version":0},{"army":"other"},{"time_control":"other"},{"wins":-1},{"wins":1.5},
			{"wins":151},{"wins":150},{"match":null},{"match":{"moves":["e2e5"]}},
			{"match":{"moves":["f2f3","e7e5","g2g4","d8h4"]}},{"time_control":"5 min"}]:
		SaveFile.write(path,data.merged(change,true))
		verify(Campaign.read(path)==null,"reject invalid campaign "+str(change))


func _initialize() -> void:
	test_schedule()
	test_progress()
	test_invalid()
	DirAccess.remove_absolute(path)
	print("Campaign data: ",failures," failures")
	quit(failures)
