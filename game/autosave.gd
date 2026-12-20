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
	for text in data.moves:
		if not text is String or not game.play(game.find_uci(text)):
			return {}
		if game.history.size()>clock.start_ply and game.turn==computer_side and grades is Dictionary:
			var grade = grades.get(str(game.history.size()))
			if grade in Stockfish.GRADES:
				# Reclassify openings graded by older versions against today's book.
				if OpeningBook.is_book_move(game,game.history.size()-1):
					game.history.back().grade = Stockfish.BOOK
				elif grade!=Stockfish.BOOK:
					game.history.back().grade = grade
	if not game.result.is_empty():
		return {}
	return {"game":game, "clock":clock, "show_opening":data.get("show_opening") is bool and data.show_opening}


static func write(path: String, moves: PackedStringArray, computer_side: int, difficulty: int,
		clock: MatchClock = null, evaluate_moves := false, history: Array = [], show_opening := false,
		opponent_opening := "") -> bool:
	if moves.is_empty():
		return not FileAccess.file_exists(path) or DirAccess.remove_absolute(path)==OK
	var data := encode(moves,clock,show_opening)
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
		for i in range(clock.start_ply if clock else 0,history.size()):
			if history[i].get("grade") in Stockfish.GRADES:
				grades[str(i+1)] = history[i].grade
		if not grades.is_empty():
			data.grades = grades
	return SaveFile.write(path,data)


static func encode(moves: PackedStringArray, clock: MatchClock, show_opening: bool) -> Dictionary:
	var data := {"moves":moves}
	if show_opening:
		data.show_opening = true
	if clock and clock.start_ply>0:
		data.start_ply = clock.start_ply
	if clock and clock.preset!=MatchClock.UNLIMITED:
		data.spent = Array(clock.spent)
	return data
