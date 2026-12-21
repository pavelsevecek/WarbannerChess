extends SceneTree

const Chess = preload("res://game/chess.gd")
const PersonalPuzzles = preload("res://game/personal_puzzles.gd")
const SaveFile = preload("res://game/save_file.gd")
var path := "user://personal-puzzles-test-%d.json" % OS.get_process_id()
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func play(line: String) -> Chess:
	var game := Chess.new()
	for uci in line.split(" "):
		verify(game.play(game.find_uci(uci)),"fixture "+uci)
	return game


func test_gap() -> void:
	var game := play("f2f3 e7e5 g2g4")
	var book := PersonalPuzzles.new("")
	var move := game.history[2]
	move.loss_cp = 5000
	book.add(game,2,"Blunder")
	verify(book.entries.is_empty(),"a blunder needs a verified gap between the top two moves")
	move.gap_cp = 149
	book.add(game,2,"Blunder")
	verify(book.entries.is_empty(),"a large loss cannot qualify a position with two close choices")
	move.gap_cp = 5001
	book.add(game,2,"Blunder")
	verify(book.entries.is_empty(),"reject a gap larger than the played move's loss")
	move.gap_cp = 150
	book.add(game,2,"Blunder")
	verify(book.entries.size()==1 and book.entries[0].gap_cp==150,"include a gap of exactly 150 centipawns")


func test_collection() -> void:
	var game := play("f2f3 e7e5 g2g4 d8h4")
	game.history[0].loss_cp = 150
	game.history[0].gap_cp = 150
	game.history[2].loss_cp = 99970
	game.history[2].gap_cp = 260
	game.history[2].reply_uci = "d8h4"
	var book := PersonalPuzzles.new(path)
	book.add(game,0,"Mistake")
	book.add(game,1,"Good")
	book.add(game,2,"Blunder")
	book.add(game,2,"Blunder")
	verify(book.entries.size()==2 and not book.save_failed,"save each mistake once")
	var saved := PersonalPuzzles.new(path)
	verify(saved.entries==book.entries,"restore the list in collection order")
	if saved.entries.size()!=2:
		return
	var first := saved.entries[0]
	verify(first.key==Chess.new().position_key() and first.line=="f2f3" and first.solves==0,
		"collect the first ply and exclude subsequent moves")
	var entry := saved.entries[1]
	verify(entry.line=="f2f3 e7e5 g2g4" and entry.key==game.history[1].position_after
		and entry.turn is int and entry.fullmove is int and entry.loss_cp is int and entry.gap_cp is int
		and entry.solves is int,
		"restore typed metadata and the whole prefix through the bad move")
	var replay := saved.replay(entry)
	verify(replay!=null and replay.history.size()==3 and replay.history.back().grade=="Blunder"
		and replay.history.back().loss_cp==99970 and replay.history.back().gap_cp==260
		and replay.history.back().reply_uci=="d8h4",
		"restore grading and engine reply on the original move")
	if replay:
		replay.undo()
		verify(replay.position_key()==entry.key and replay.turn==1 and game.reason=="Checkmate",
			"retry from an independent copy of the original position")


func test_progress() -> void:
	var book := PersonalPuzzles.new(path)
	if book.entries.size()!=2:
		verify(false,"restore both collected puzzles before practicing")
		return
	var game := play("e2e4 e7e5 d1h5 b8c6 f1c4 g8f6")
	game.history[5].loss_cp = 100010
	game.history[5].gap_cp = 300
	book.add(game,5,"Blunder")
	var entry: Dictionary = book.entries.back()
	verify(entry.turn==-1 and entry.fullmove==3 and entry.san=="Nf6","Black's move number and notation")
	book.solve(entry)
	book = PersonalPuzzles.new(path)
	book.add(game,5,"Blunder")
	entry = book.entries.back()
	verify(book.entries.size()==3 and entry.solves==1,"a repeated mistake keeps saved progress")
	book.solve(entry)
	var saved := PersonalPuzzles.new(path)
	verify(saved.entries.size()==3 and saved.entries.back().solves==2,"keep the puzzle for a third solve")
	book.solve(entry)
	verify(entry.solves==3 and book.entries.size()==2 and PersonalPuzzles.new(path).entries==book.entries,
		"third solve retires just that puzzle but preserves the result")
	book.add(game,5,"Blunder")
	book.solve(entry)
	book.discard(entry)
	verify(book.entries.size()==3 and book.entries.back().solves==0 and entry.solves==3,
		"a later mistake starts fresh and ignores stale results")
	var memory := PersonalPuzzles.new("")
	for line in ["g1f3 g8f6 b1c3 b8c6 f3g5","b1c3 b8c6 g1f3 g8f6 f3d4"]:
		var transposed := play(line)
		transposed.history[4].loss_cp = 179
		transposed.history[4].gap_cp = 152
		memory.add(transposed,4,"Mistake")
	verify(memory.entries.size()==1 and not memory.save_failed,"deduplicate by position across move orders")


func test_shuffle() -> void:
	var book := PersonalPuzzles.new("")
	var game := play("e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d3 f8c5")
	for i in game.history.size():
		game.history[i].loss_cp = 200
		game.history[i].gap_cp = 160
		book.add(game,i,"Blunder")
	var original := book.entries.duplicate(true)
	seed(1234)
	var current := book.entries[0]
	book.shuffle(current)
	var first_round := [0]
	for i in range(1,original.size()):
		var index := book.next_index(current)
		verify(index>=0 and index not in first_round,"show each remaining position once")
		first_round.append(index)
		current = book.entries[index]
	verify(first_round!=range(original.size()) and book.entries==original,
		"shuffle playback without reordering the list or changing progress")
	var second_round := []
	for i in original.size():
		var index := book.next_index(current)
		verify(index>=0 and index not in second_round and not is_same(book.entries[index],current),
			"reshuffle without immediate repeats")
		second_round.append(index)
		current = book.entries[index]
	verify(first_round!=second_round,"draw a fresh order on the next pass")

	current = book.entries[0]
	book.shuffle(current)
	for remaining in range(original.size()-1,-1,-1):
		for i in PersonalPuzzles.TARGET:
			book.solve(current)
		verify(book.entries.size()==remaining,"each third solve removes one position")
		var index := book.next_index(current)
		if book.entries.is_empty():
			verify(index==-1,"retiring the last puzzle ends the round")
			break
		verify(index>=0 and index<book.entries.size(),"retiring a puzzle keeps remaining draws valid")
		current = book.entries[index]
		if book.entries.size()==1:
			verify(book.next_index(current)==-1,"the last remaining puzzle only offers replay")


func test_invalid() -> void:
	var book := PersonalPuzzles.new(path)
	if book.entries.size()!=3:
		verify(false,"restore three puzzles before testing damaged data")
		return
	var good: Dictionary = book.entries.back()
	var unverified := book.entries[0].duplicate()
	unverified.erase("gap_cp")
	var rows := [null,{},good,good,unverified]
	for patch in [{"turn":0},{"loss_cp":-5},{"solves":3},{"fullmove":1.5},{"reply_uci":42},{"grade":"Good"},
			{"gap_cp":149},{"gap_cp":151},{"gap_cp":150.5,"loss_cp":170}]:
		var bad := book.entries[0].merged(patch,true)
		rows.append(bad)
	var illegal := book.entries[1].merged({"line":"f2f3 e7e5 g2g5"},true)
	rows.append(illegal)
	verify(SaveFile.write(path,{"version":1,"entries":rows}),"write damaged collection")
	book = PersonalPuzzles.new(path)
	verify(book.entries.size()==2 and book.replay(good)!=null,"skip malformed and duplicate metadata")
	verify(book.replay(illegal)==null and book.replay({})==null
		and book.replay(good.merged({"key":illegal.key},true))==null,"check legality and position on demand")
	book.discard(book.entries.back())
	verify(PersonalPuzzles.new(path).entries==[good],"discard an illegal line without losing valid positions")
	var blocked := PersonalPuzzles.new(path.path_join("blocked.json"))
	var game := play("f2f3")
	game.history[0].loss_cp = 160
	game.history[0].gap_cp = 150
	blocked.add(game,0,"Mistake")
	verify(blocked.save_failed and blocked.entries.size()==1,"keep positions in memory if saving fails")


func _initialize() -> void:
	test_gap()
	test_collection()
	test_progress()
	test_shuffle()
	test_invalid()
	DirAccess.remove_absolute(path)
	print("Personal puzzles: ",failures," failures")
	quit(failures)
