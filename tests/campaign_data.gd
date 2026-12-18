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
	var opponents := ["celts","egyptians","vikings","romans","knights","eastern","japanese"]
	var landscapes := ["forest","desert","tundra","coast","castle","garden","volcanic"]
	var ratings := [400,700,1000,1300,1600,1900,2200]
	verify(Campaign.TOTAL==175,"175 games")
	var elo := 0
	for i in Campaign.TOTAL:
		var step := Campaign.step(i)
		var chapter := floori(i/25.)
		verify(step.army==opponents[chapter] and step.environment==landscapes[chapter],
			"opponent and landscape %d" % i)
		verify(step.side==(1 if i%2==0 else -1),"player color %d" % i)
		verify(step.night==(floori(i/2.)%2==1),"lighting %d" % i)
		if i%25==0:
			verify(step.elo==ratings[chapter],"starting Elo for "+opponents[chapter])
		if i>0:
			verify(step.elo-elo in [12,13] if i>150 else step.elo-elo==12,"Elo increase at game %d" % (i+1))
		elo = step.elo
	verify(Campaign.step(162).elo==2350,"midpoint of the final chapter")
	verify(elo==2500,"final Elo")


func test_progress() -> void:
	var campaign := Campaign.new("eastern","3+2")
	campaign.wins = 25
	verify(campaign.save(path),"save between games")
	var saved: Campaign = Campaign.read(path)
	verify(saved and saved.wins==25 and saved.army=="eastern" and saved.preset=="3+2"
		and saved.match_data.is_empty(),"restore the same setup after a chapter")
	verify(not saved.can_review(24) and saved.review(24).is_empty(),"older wins have no invented history")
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
	campaign.finish(25,false)
	verify(campaign.wins==25 and campaign.match_data.is_empty(),"normal defeat clears only the game")
	campaign.wins = Campaign.TOTAL-1
	campaign.finish(Campaign.TOTAL-1,true)
	campaign.finish(Campaign.TOTAL-1,true)
	verify(campaign.save(path) and campaign.match_data.is_empty(),"clear the previous game")
	saved = Campaign.read(path)
	verify(saved and saved.wins==Campaign.TOTAL and saved.match_data.is_empty(),"restore completion")
	verify(not campaign.save(path,game,clock),"no game after the final win")


func test_challenge() -> void:
	var campaign := Campaign.new("romans","5+3")
	campaign.wins = 26
	for i in range(-1,Campaign.TOTAL+1):
		verify(campaign.can_challenge(i)==(i in [50,75,100,125,150]),"challenge eligibility %d" % i)
	var game := Chess.new()
	var clock := MatchClock.new("5+3")
	game.play(game.find_uci("d2d4"))
	clock.start(0)
	clock.tick(1,1800)
	clock.finish_move(1)
	clock.start(2000)
	clock.tick(-1,2730)
	verify(campaign.save("",game,clock,true),"ordinary game before challenge")
	campaign.start_challenge(26)
	verify(campaign.challenge==-1 and campaign.match_data.game==game,"ignore an invalid challenge")
	campaign.start_challenge(125)
	campaign.start_challenge(150)
	verify(campaign.current==125 and not campaign.can_challenge(150) and campaign.match_data.is_empty()
		and not clock.is_running(),"pause the ordinary match and block nested challenges")
	verify(campaign.save(path),"save before the challenge opens")
	campaign = Campaign.read(path)
	verify(campaign.challenge==125 and campaign.wins==26 and campaign.match_data.is_empty(),
		"resume challenge before a move")
	var attempt := Chess.new()
	var timer := MatchClock.new("5+3")
	attempt.play(attempt.find_uci("e2e4"))
	timer.finish_move(1)
	timer.start(0)
	timer.tick(-1,4700)
	verify(campaign.save(path,attempt,timer),"save both matches")
	campaign = Campaign.read(path)
	verify(campaign.current==125 and campaign.match_data.computer_side==1
		and campaign.match_data.game.board==attempt.board and campaign.match_data.clock.spent==timer.spent,
		"resume challenge on the correct side with its own clock")
	campaign.finish(26,true)
	verify(campaign.current==125 and campaign.wins==26,"ignore stale result while challenging")
	campaign.finish(125,false)
	campaign.finish(125,false)
	verify(campaign.save(path),"save after failed challenge")
	campaign = Campaign.read(path)
	verify(campaign.current==26 and campaign.challenge==-1 and campaign.match_data.computer_side==-1
		and campaign.match_data.game.board==game.board and campaign.match_data.show_opening
		and campaign.match_data.clock.remaining==clock.remaining and not campaign.match_data.clock.is_running(),
		"restore ordinary match and clock after challenge draw or loss")
	campaign.start_challenge(150)
	campaign.finish(150,true)
	campaign.finish(150,true)
	verify(campaign.save(path),"save after winning a challenge")
	campaign = Campaign.read(path)
	verify(campaign.wins==151 and campaign.current==151 and campaign.challenge==-1
		and campaign.match_data.is_empty() and not SaveFile.read(path).has("paused"),
		"winning skips earlier games and clears both matches exactly once")


func test_archive() -> void:
	var campaign := Campaign.new("romans","3+2")
	var mate := Chess.new()
	var clock := MatchClock.new("3+2")
	for move in ["e2e4","f7f6","d2d4","g7g5","d1h5"]:
		clock.start(0)
		clock.tick(mate.turn,3100)
		clock.finish_move(mate.turn)
		mate.play(mate.find_uci(move))
	campaign.finish(0,true,mate,clock,true)
	campaign.finish(0,true,mate,MatchClock.new("3+2"))
	verify(campaign.can_review(0) and not campaign.can_review(1),"only the played victory has a review")
	campaign.start_challenge(25)
	var timeout := Chess.new()
	var timer := MatchClock.new("3+2")
	timer.start(0)
	timer.tick(1,180000)
	timeout.timeout()
	campaign.finish(25,true,timeout,timer)
	verify(campaign.save(path,Chess.new(),MatchClock.new("3+2")),"save the next game and both wins")
	campaign = Campaign.read(path)
	verify(campaign.can_review(25) and not campaign.can_review(24),"archive challenge win only")
	var saved := campaign.review(0)
	verify(saved.game.history==mate.history and saved.game.reason=="Checkmate" and saved.computer_side==-1
		and saved.show_opening and saved.clock.remaining==clock.remaining and not saved.clock.is_running(),
		"restore checkmate history, opening choice and final clocks")
	saved.game.undo()
	verify(campaign.review(0).game.reason=="Checkmate" and campaign.match_data.game.history.is_empty(),
		"review leaves both the archive and the live game intact")
	saved = campaign.review(25)
	verify(saved.game.reason=="Time expired" and saved.game.winner==-1 and saved.computer_side==1
		and saved.clock.remaining==timer.remaining and not saved.show_opening,
		"review a win on time even before the first move")
	var data := SaveFile.read(path)
	data.archive["0"].line = "e2e5"
	data.archive["1"] = {"line":"", "reason":"Checkmate", "remaining":[1,"2"]}
	data.archive["26"] = data.archive["25"]
	SaveFile.write(path,data)
	campaign = Campaign.read(path)
	verify(campaign.review(0).is_empty() and not campaign.can_review(0) and not campaign.can_review(1)
		and not campaign.can_review(26) and campaign.wins==26 and campaign.can_review(25)
		and not campaign.match_data.is_empty(),"discard bad reviews without losing progress")


func test_full_archive() -> void:
	var campaign := Campaign.new("eastern",MatchClock.UNLIMITED)
	var white := Chess.new()
	for move in ["e2e4","f7f6","d2d4","g7g5","d1h5"]:
		white.play(white.find_uci(move))
	var black := Chess.new()
	for move in ["f2f3","e7e5","g2g4","d8h4"]:
		black.play(black.find_uci(move))
	for index in Campaign.TOTAL:
		campaign.finish(index,true,white if index%2==0 else black)
	verify(campaign.save(path),"save every victory")
	# A campaign can outgrow the normal single-game file limit.
	var data := SaveFile.read(path)
	data.padding = " ".repeat(256*1024)
	SaveFile.write(path,data)
	campaign = Campaign.read(path)
	verify(campaign and campaign.wins==Campaign.TOTAL and SaveFile.read(path).is_empty(),
		"larger campaign size limit applies only to campaigns")
	for index in Campaign.TOTAL:
		verify(campaign.can_review(index),"archive entry %d" % index)
	verify(campaign.review(1).game.winner==-1 and campaign.review(Campaign.TOTAL-1).game.winner==1,
		"untimed wins for both colors remain available after completion")


func test_invalid() -> void:
	var campaign := Campaign.new("celts",MatchClock.UNLIMITED)
	verify(campaign.save(path,Chess.new(),MatchClock.new()) and Campaign.read(path)!=null,
		"untimed campaign")
	var data := SaveFile.read(path)
	for change in [{"version":0},{"army":"other"},{"time_control":"other"},{"wins":-1},{"wins":1.5},
			{"wins":176},{"wins":175},{"match":null},{"match":{"moves":["e2e5"]}},
			{"match":{"moves":["f2f3","e7e5","g2g4","d8h4"]}},{"time_control":"5 min"},
			{"challenge":25.5},{"challenge":"25"},{"challenge":175},{"challenge":21},
			{"wins":25,"challenge":25},{"paused":data.match},{"challenge":25,"paused":{}}]:
		SaveFile.write(path,data.merged(change,true))
		verify(Campaign.read(path)==null,"reject invalid campaign "+str(change))


func _initialize() -> void:
	test_schedule()
	test_progress()
	test_challenge()
	test_archive()
	test_full_archive()
	test_invalid()
	DirAccess.remove_absolute(path)
	print("Campaign data: ",failures," failures")
	quit(failures)
