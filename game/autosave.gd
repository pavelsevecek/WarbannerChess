extends RefCounted
## Replay the line of play and optional turn durations to rebuild undo and draw history.

const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const OpeningBook = preload("res://game/opening_book.gd")
const SaveFile = preload("res://game/save_file.gd")
const Stockfish = preload("res://game/stockfish.gd")
const VERSION = 1


static func read(path: String) -> Dictionary:
	var data := SaveFile.read(path)
	if not data.get("version") is float or data.version!=VERSION:
		return {}
	# Godot parses JSON numbers as floats. Reject fractional or out-of-range settings.
	if data.get("computer_side") not in [-1.,0.,1.]:
		return {}
	var level = data.get("difficulty")
	if not level is float or level<0 or level>=Stockfish.LEVELS.size() or level!=floorf(level):
		return {}
	var preset = data.get("time_control",MatchClock.UNLIMITED)
	if not preset is String or not MatchClock.PRESETS.has(preset):
		return {}
	var computer_side := int(data.computer_side)
	var saved := replay(data,preset,computer_side)
	if saved.is_empty() or saved.game.history.is_empty():
		return {}
	saved.computer_side = computer_side
	saved.difficulty = int(level)
	saved.opponent_opening = OpeningBook.for_side(data.get("opponent_opening"),computer_side)
	saved.evaluate_moves = computer_side!=0 and data.get("evaluate_moves") is bool and data.evaluate_moves
	return saved


# Campaign matches can be saved before the first move and never load grades.
static func replay(data: Dictionary, preset: String, computer_side := 0) -> Dictionary:
	if not data.get("moves") is Array:
		return {}
	var start = data.get("start_ply",0.)
	if not start is float or start<0 or start>data.moves.size() or start!=floorf(start):
		return {}
	var clock := MatchClock.new(preset,int(start))
	if preset!=MatchClock.UNLIMITED:
		if not data.get("spent") is Array or not clock.restore(data.spent,data.moves.size()):
			return {}
	elif data.has("spent"):
		return {}
	var game := Chess.new()
	var grades = data.get("grades",{})
	var losses = data.get("loss_cp",{})
	for text in data.moves:
		if not text is String or not game.play(game.find_uci(text)):
			return {}
		if game.history.size()>clock.start_ply and game.turn==computer_side and grades is Dictionary:
			var ply := str(game.history.size())
			var grade = grades.get(ply)
			# Older saves used the full display labels as grade names.
			match grade:
				"Book move": grade = Stockfish.BOOK
				"Good move": grade = Stockfish.GOOD
			if grade not in Stockfish.GRADES:
				continue
			# Recheck grades determined by the position when replaying older games.
			var instant := Stockfish.instant_grade(game,game.history.size()-1)
			if not instant.is_empty():
				game.history.back().grade = instant
				continue
			if grade in [Stockfish.BOOK,Stockfish.FORCED]:
				continue
			game.history.back().grade = grade
			# Older saves have only the grade. Ignore malformed losses so review can recalculate them.
			if grade in [Stockfish.MISTAKE,Stockfish.BLUNDER] and losses is Dictionary:
				var loss = losses.get(ply)
				if loss is float and loss>=0 and loss<=2*Stockfish.MATE_SCORE \
						and loss==floorf(loss) and Stockfish.grade(int(loss),0)==grade:
					game.history.back().loss_cp = int(loss)
	if not game.result.is_empty():
		return {}
	# Regrading a resumed game must not bring back an already solved puzzle.
	if data.get("personal_plies") is Array:
		for i in data.personal_plies:
			if i is float and i==floorf(i) and i>=clock.start_ply and i<game.history.size():
				game.history[int(i)].personal_added = true
	return {"game":game, "clock":clock, "show_opening":data.get("show_opening") is bool and data.show_opening}


static func write(path: String, moves: PackedStringArray, computer_side: int, difficulty: int,
		clock: MatchClock = null, evaluate_moves := false, history: Array = [], show_opening := false,
		opponent_opening := "") -> bool:
	if moves.is_empty():
		return not FileAccess.file_exists(path) or DirAccess.remove_absolute(path)==OK
	var data := encode(moves,clock,show_opening,history)
	data.version = VERSION
	data.computer_side = computer_side
	data.difficulty = difficulty
	if clock and clock.preset!=MatchClock.UNLIMITED:
		data.time_control = clock.preset
	if computer_side!=0:
		if not opponent_opening.is_empty():
			data.opponent_opening = opponent_opening
		if evaluate_moves:
			data.evaluate_moves = true
		var grades := {}
		var losses := {}
		for i in range(clock.start_ply if clock else 0,history.size()):
			var entry: Dictionary = history[i]
			if entry.get("grade") in Stockfish.GRADES:
				grades[str(i+1)] = entry.grade
				if entry.grade in [Stockfish.MISTAKE,Stockfish.BLUNDER] and entry.has("loss_cp"):
					losses[str(i+1)] = entry.loss_cp
		if not grades.is_empty():
			data.grades = grades
		if not losses.is_empty():
			data.loss_cp = losses
	return SaveFile.write(path,data)


static func encode(moves: PackedStringArray, clock: MatchClock, show_opening: bool, history: Array = []) -> Dictionary:
	var data := {"moves":moves}
	var added := []
	for i in range(clock.start_ply if clock else 0,history.size()):
		if history[i].get("personal_added",false):
			added.append(i)
	if not added.is_empty():
		data.personal_plies = added
	if show_opening:
		data.show_opening = true
	if clock and clock.start_ply>0:
		data.start_ply = clock.start_ply
	if clock and clock.preset!=MatchClock.UNLIMITED:
		data.spent = Array(clock.spent)
	return data
