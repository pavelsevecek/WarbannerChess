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
	verify(Campaign.TIERS==["Easy","Medium","Hard"],"three difficulty tiers in order")
	verify(Campaign.TOTAL==210,"210 games")
	var elo := 0
	for i in Campaign.TOTAL:
		var step := Campaign.step(i)
		var chapter := floori((i%70)/10.)
		verify(step.tier==floori(i/70.),"tier %d" % i)
		verify(step.army==opponents[chapter] and step.environment==landscapes[chapter],
			"opponent and landscape %d" % i)
		verify(step.side==(1 if i%2==0 else -1),"player color %d" % i)
		verify(step.night==(floori(i/2.)%2==1),"lighting %d" % i)
		if i%10==0:
			verify(step.elo==400+i*10,"starting Elo for "+Campaign.TIERS[step.tier]+" "+opponents[chapter])
		if i>0:
			verify(step.elo-elo in [11,12] if i>200 else step.elo-elo==10,"Elo increase at game %d" % (i+1))
		elo = step.elo
	verify(Campaign.step(205).elo==2456,"interpolation in the final chapter")
	verify(elo==2500,"final Elo")


func test_progress() -> void:
	var campaign := Campaign.new("eastern","3+2")
	campaign.wins = 70
	verify(campaign.save(path),"save between games")
	var saved: Campaign = Campaign.read(path)
	verify(saved and saved.wins==70 and saved.army=="eastern" and saved.preset=="3+2"
		and saved.match_data.is_empty(),"restore the same setup after a tier")
	verify(not saved.can_review(69) and saved.review(69).is_empty(),"older wins have no invented history")
	var game := Chess.new()
	var clock := MatchClock.new("3+2")
	clock.start(0)
	clock.tick(1,800)
	verify(campaign.save("",game,clock) and campaign.match_data.game==game
		and Campaign.read(path).match_data.is_empty(),"keep progress in memory without a path")
	verify(campaign.save(path,game,clock),"save before the first move")
	saved = Campaign.read(path)
	verify(saved and saved.match_data.game.history.is_empty() and saved.match_data.computer_side==-1
		and saved.match_data.clock.remaining==clock.remaining and not saved.match_data.clock.is_running(),
		"restore White's partial turn before the first move")
	for move in ["e2e4","e7e5"]:
		clock.finish_move(game.turn)
		game.play(game.find_uci(move))
	verify(campaign.save(path,game,clock,true),"save moves")
	var data := SaveFile.read(path)
	verify(not data.match.has("grades") and not data.match.has("evaluate_moves"),"no saved evaluation")
	data.match.grades = {"1":"Good move"}
	data.match.evaluate_moves = true
	SaveFile.write(path,data)
	saved = Campaign.read(path)
	verify(saved and saved.match_data.game.history==game.history and saved.match_data.show_opening
		and saved.match_data.clock.remaining==clock.remaining and not saved.match_data.has("evaluate_moves"),
		"restore moves, opening display and increments, ignoring injected evaluation")
	verify(not campaign.save(path,game,MatchClock.new("1+1")),"reject a different preset")
	campaign.finish(70,false)
	verify(campaign.wins==70 and campaign.match_data.is_empty(),"normal defeat clears only the game")
	campaign.wins = Campaign.TOTAL-1
	campaign.finish(Campaign.TOTAL-1,true)
	campaign.finish(Campaign.TOTAL-1,true)
	verify(campaign.save(path) and campaign.match_data.is_empty(),"clear the previous game")
	saved = Campaign.read(path)
	verify(saved and saved.wins==Campaign.TOTAL and saved.match_data.is_empty(),"restore completion")
	verify(not campaign.save(path,game,clock),"no game after the final win")


func test_challenge() -> void:
	var campaign := Campaign.new("romans","5+3")
	for i in range(-1,Campaign.TOTAL+1):
		verify(campaign.can_challenge(i)==(i in range(10,210,10)),"initial challenge eligibility %d" % i)
	for target in range(10,210,10):
		campaign.start_challenge(target)
		verify(campaign.save(path),"save challenge %d" % target)
		campaign = Campaign.read(path)
		verify(campaign.current==target and campaign.challenge==target and campaign.wins==0,
			"resume challenge %d in the same tier" % target)
		campaign.finish(target,false)
	campaign.wins = 11
	for i in range(-1,Campaign.TOTAL+1):
		verify(campaign.can_challenge(i)==(i in range(20,210,10)),"challenge eligibility %d" % i)
	var game := Chess.new()
	var clock := MatchClock.new("5+3")
	game.play(game.find_uci("d2d4"))
	clock.start(0)
	clock.tick(1,1800)
	clock.finish_move(1)
	clock.start(2000)
	clock.tick(-1,2730)
	verify(campaign.save("",game,clock,true),"ordinary game before challenge")
	campaign.start_challenge(11)
	verify(campaign.challenge==-1 and campaign.match_data.game==game,"ignore an invalid challenge")
	campaign.start_challenge(130)
	campaign.start_challenge(200)
	verify(campaign.current==130 and not campaign.can_challenge(200) and campaign.match_data.is_empty()
		and not clock.is_running(),"pause the ordinary match and block nested challenges")
	verify(campaign.save(path),"save before the challenge opens")
	campaign = Campaign.read(path)
	verify(campaign.challenge==130 and campaign.wins==11 and campaign.match_data.is_empty(),
		"resume challenge before a move")
	var attempt := Chess.new()
	var timer := MatchClock.new("5+3")
	attempt.play(attempt.find_uci("e2e4"))
	timer.finish_move(1)
	timer.start(0)
	timer.tick(-1,4700)
	verify(campaign.save(path,attempt,timer),"save both matches")
	campaign = Campaign.read(path)
	verify(campaign.current==130 and campaign.match_data.computer_side==-1
		and campaign.match_data.game.board==attempt.board and campaign.match_data.clock.spent==timer.spent,
		"resume challenge on the correct side with its own clock")
	campaign.finish(11,true)
	verify(campaign.current==130 and campaign.wins==11,"ignore stale result while challenging")
	campaign.finish(130,false)
	campaign.finish(130,false)
	verify(campaign.save(path),"save after failed challenge")
	campaign = Campaign.read(path)
	verify(campaign.current==11 and campaign.challenge==-1 and campaign.match_data.computer_side==1
		and campaign.match_data.game.board==game.board and campaign.match_data.show_opening
		and campaign.match_data.clock.remaining==clock.remaining and not campaign.match_data.clock.is_running(),
		"restore ordinary match and clock after challenge draw or loss")
	campaign.start_challenge(200)
	var first := Chess.new()
	var first_clock := MatchClock.new("5+3")
	play_line(first,first_clock,"e2e4 f7f6 d2d4 g7g5 d1h5")
	campaign.finish(200,true,first,first_clock)
	campaign.finish(200,true,first,first_clock)
	verify(campaign.wins==11 and campaign.current==201 and campaign.challenge==200,
		"the first win and its duplicate do not skip ahead")
	var second := Chess.new()
	var second_clock := MatchClock.new("5+3")
	play_line(second,second_clock,"f2f3 e7e5 g2g4 d8h4")
	campaign.finish(201,true,second,second_clock)
	campaign.finish(201,true,second,second_clock)
	verify(campaign.save(path),"save after winning a challenge")
	campaign = Campaign.read(path)
	verify(campaign.wins==202 and campaign.current==202 and campaign.challenge==-1
		and campaign.match_data.is_empty() and not SaveFile.read(path).has("paused"),
		"winning skips earlier games and clears both matches exactly once")


func play_line(game: Chess, clock: MatchClock, moves: String) -> void:
	for move in moves.split(" "):
		clock.start(0)
		clock.tick(game.turn,1500)
		clock.finish_move(game.turn)
		verify(game.play(game.find_uci(move)),"legal challenge move "+move)


func test_two_game_challenge() -> void:
	var campaign := Campaign.new("vikings","3+2")
	campaign.wins = 3
	var original := Chess.new()
	var clock := MatchClock.new("3+2")
	play_line(original,clock,"d2d4")
	clock.start(0)
	clock.tick(-1,2400)
	verify(campaign.save(path,original,clock,true),"save the unfinished fourth game")
	for outcome in ["draw","loss","win"]:
		campaign.start_challenge(10)
		verify(campaign.current==10 and campaign.challenge==10 and campaign.match_data.is_empty(),
			"each attempt must start with game 11")
		var first := Chess.new()
		var first_clock := MatchClock.new("3+2")
		play_line(first,first_clock,"e2e4 f7f6 d2d4 g7g5 d1h5")
		verify(first.winner==1,"White wins game 11")
		campaign.finish(10,true,first,first_clock,outcome=="win")
		campaign.finish(10,true,first,MatchClock.new("3+2"))
		verify(campaign.save(path),"save between games 11 and 12")
		verify(not SaveFile.read(path).get("archive",{}).has("10"),"game 11 is provisional")
		campaign = Campaign.read(path)
		verify(campaign.current==11 and campaign.challenge==10 and campaign.wins==3
			and campaign.match_data.is_empty() and not campaign.can_challenge(20)
			and not campaign.can_review(10) and campaign.review(10).is_empty(),
			"resume at game 12 without credit or review for game 11")
		var second := Chess.new()
		var second_clock := MatchClock.new("3+2")
		play_line(second,second_clock,"g1f3" if outcome=="draw" else "f2f3")
		verify(campaign.save(path,second,second_clock),"save during game 12")
		campaign = Campaign.read(path)
		campaign.finish(10,true,first,first_clock)
		verify(campaign.current==11 and campaign.challenge==10 and campaign.wins==3
			and campaign.match_data.game.board==second.board and campaign.match_data.computer_side==1
			and campaign.match_data.clock.remaining==second_clock.remaining and not campaign.can_review(10),
			"restart game 12 as Black and ignore a stale game 11 result")
		second = campaign.match_data.game
		second_clock = campaign.match_data.clock
		if outcome=="draw":
			play_line(second,second_clock,"g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8")
			verify(second.result=="Draw","game 12 drawn by repetition")
		elif outcome=="loss":
			second.resign(-1)
			verify(second.winner==1,"Black loses game 12")
		else:
			play_line(second,second_clock,"e7e5 g2g4 d8h4")
			verify(second.winner==-1,"Black wins game 12")
		campaign.finish(11,second.winner==-1,second,second_clock)
		campaign.finish(11,second.winner==-1,second,second_clock)
		verify(campaign.save(path),"save after game 12 "+outcome)
		campaign = Campaign.read(path)
		verify(campaign.challenge==-1 and not SaveFile.read(path).has("paused"),"clear challenge on "+outcome)
		if outcome!="win":
			verify(campaign.current==3 and campaign.wins==3 and campaign.can_challenge(10)
				and campaign.match_data.game.history==original.history and campaign.match_data.show_opening
				and campaign.match_data.clock.remaining==clock.remaining and not campaign.match_data.clock.is_running(),
				"restore the fourth game and both clocks after "+outcome)
			verify(not campaign.can_review(10) and not campaign.can_review(11)
				and SaveFile.read(path).get("archive",{}).is_empty(),"discard both results on "+outcome)
		else:
			verify(campaign.current==12 and campaign.wins==12 and campaign.match_data.is_empty()
				and not campaign.can_challenge(10) and not campaign.can_review(9),"advance once to game 13")
			var white := campaign.review(10)
			var black := campaign.review(11)
			verify(white.game.history==first.history and white.clock.remaining==first_clock.remaining
				and white.show_opening and black.game.history==second.history
				and black.clock.remaining==second_clock.remaining and not black.show_opening,
				"archive both challenge games with their own final clocks")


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
	var timeout := Chess.new()
	var timer := MatchClock.new("3+2")
	timer.start(0)
	timer.tick(1,180000)
	timeout.timeout()
	campaign.finish(1,true,timeout,timer)
	campaign.start_challenge(140)
	campaign.finish(140,true,mate,clock)
	campaign.finish(141,true,timeout,timer)
	verify(campaign.save(path,Chess.new(),MatchClock.new("3+2")),"save the next game and four wins")
	campaign = Campaign.read(path)
	verify(campaign.wins==142 and campaign.review(140).game.history==mate.history
		and campaign.review(141).game.reason=="Time expired","archive both challenge victories")
	for index in range(2,140):
		verify(not campaign.can_review(index),"no review for skipped game %d" % index)
	var saved := campaign.review(0)
	verify(saved.game.history==mate.history and saved.game.reason=="Checkmate" and saved.computer_side==-1
		and saved.show_opening and saved.clock.remaining==clock.remaining and not saved.clock.is_running(),
		"restore checkmate history, opening choice and final clocks")
	saved.game.undo()
	verify(campaign.review(0).game.reason=="Checkmate" and campaign.match_data.game.history.is_empty(),
		"review leaves both the archive and the live game intact")
	saved = campaign.review(1)
	verify(saved.game.reason=="Time expired" and saved.game.winner==-1 and saved.computer_side==1
		and saved.clock.remaining==timer.remaining and not saved.show_opening,
		"review a win on time even before the first move")
	var data := SaveFile.read(path)
	data.archive["0"].line = "e2e5"
	data.archive["2"] = {"line":"", "reason":"Checkmate", "remaining":[1,"2"]}
	data.archive["142"] = data.archive["140"]
	SaveFile.write(path,data)
	campaign = Campaign.read(path)
	verify(campaign.review(0).is_empty() and not campaign.can_review(0) and not campaign.can_review(2)
		and not campaign.can_review(142) and campaign.wins==142 and campaign.can_review(140)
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
	verify(campaign.review(0).game.winner==1 and campaign.review(Campaign.TOTAL-1).game.winner==-1,
		"untimed wins for both colors remain available after completion")


func test_previous_schedule() -> void:
	# Game 26 used to start the Egyptian section. Keep this in-flight challenge
	# and both of its clocks even though it no longer falls on a section boundary.
	var data := {"version":1,"army":"romans","time_control":"3+2","wins":12,"challenge":25,
		"match":{"moves":["e2e4"],"spent":[1500,80]},
		"paused":{"moves":["d2d4"],"spent":[1300,120]},
		"archive":{"10":{"line":"e2e4 f7f6 d2d4 g7g5 d1h5","reason":"Checkmate","remaining":[1000,2000]}}}
	verify(SaveFile.write(path,data),"write previous schedule")
	var campaign: Campaign = Campaign.read(path)
	verify(campaign and campaign.wins==12 and campaign.current==25 and campaign.game_step(25).elo==700
		and campaign.game_step(25).army=="egyptians" and campaign.match_data.computer_side==1
		and campaign.match_data.clock.remaining[-1]==179920,"preserve legacy challenge and opponent")
	verify(campaign.save(path),"upgrade previous campaign")
	campaign = Campaign.read(path)
	verify(campaign.game_step(10).army=="celts" and campaign.review(10).game.winner==1,
		"review an earlier win against the original army")
	campaign.finish(25,false)
	verify(campaign.current==12 and campaign.match_data.clock.remaining[-1]==179880
		and campaign.game_step(12).army=="celts","failed challenge restores previous match")
	campaign.finish(12,true,campaign.review(10).game,MatchClock.new("3+2"))
	verify(campaign.save(path),"save first win after upgrade")
	campaign = Campaign.read(path)
	verify(campaign.game_step(12).army=="celts" and campaign.game_step(13).army=="egyptians"
		and campaign.game_step(13).elo==530 and campaign.game_step(25).army=="vikings"
		and not campaign.can_challenge(25) and campaign.can_challenge(20),"new games use the new schedule")


func test_invalid() -> void:
	var campaign := Campaign.new("celts",MatchClock.UNLIMITED)
	verify(campaign.save(path,Chess.new(),MatchClock.new()) and Campaign.read(path)!=null,
		"untimed campaign")
	var data := SaveFile.read(path)
	for change in [{"version":0},{"army":"other"},{"time_control":"other"},{"wins":-1},{"wins":1.5},
			{"wins":211},{"wins":210},{"match":null},{"match":{"moves":["e2e5"]}},
			{"match":{"moves":["f2f3","e7e5","g2g4","d8h4"]}},{"time_control":"5 min"},
			{"challenge":20.5},{"challenge":"20"},{"challenge":210},{"challenge":21},
			{"wins":20,"challenge":20},{"paused":data.match},{"challenge":20,"paused":{}}]:
		SaveFile.write(path,data.merged(change,true))
		verify(Campaign.read(path)==null,"reject invalid campaign "+str(change))


func _initialize() -> void:
	test_schedule()
	test_progress()
	test_challenge()
	test_two_game_challenge()
	test_archive()
	test_full_archive()
	test_previous_schedule()
	test_invalid()
	DirAccess.remove_absolute(path)
	print("Campaign data: ",failures," failures")
	quit(failures)
