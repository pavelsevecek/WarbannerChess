extends RefCounted
## Replay the line of play and optional turn durations to rebuild undo and draw history.

const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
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
	if not data.get("moves") is Array or data.moves.is_empty():
		return {}
	var preset = data.get("time_control",MatchClock.UNLIMITED)
	if not preset is String or not MatchClock.PRESETS.has(preset):
		return {}
	var clock := MatchClock.new(preset)
	if preset!=MatchClock.UNLIMITED:
		if not data.get("spent") is Array or not clock.restore(data.spent,data.moves.size()):
			return {}
	elif data.has("spent"):
		return {}
	var game := Chess.new()
	var computer_side := int(data.computer_side)
	var evaluate_moves: bool = computer_side!=0 and data.get("evaluate_moves") is bool and data.evaluate_moves
	var grades = data.get("grades",{})
	for text in data.moves:
		if not text is String or not game.play(game.find_uci(text)):
			return {}
		if game.turn==computer_side and grades is Dictionary:
			var grade = grades.get(str(game.history.size()))
			if grade in Stockfish.GRADES:
				game.history.back().grade = grade
	if not game.result.is_empty():
		return {}
	return {"game":game, "clock":clock, "computer_side":computer_side, "difficulty":int(level),
		"evaluate_moves":evaluate_moves}


static func write(path: String, moves: PackedStringArray, computer_side: int, difficulty: int,
		clock: MatchClock = null, evaluate_moves := false, history: Array = []) -> bool:
	if moves.is_empty():
		return not FileAccess.file_exists(path) or DirAccess.remove_absolute(path)==OK
	var data := {"version":VERSION, "moves":moves, "computer_side":computer_side, "difficulty":difficulty}
	if computer_side!=0:
		if evaluate_moves:
			data.evaluate_moves = true
		var grades := {}
		for i in history.size():
			if history[i].get("grade") in Stockfish.GRADES:
				grades[str(i+1)] = history[i].grade
		if not grades.is_empty():
			data.grades = grades
	if clock and clock.preset!=MatchClock.UNLIMITED:
		data.time_control = clock.preset
		data.spent = Array(clock.spent)
	return SaveFile.write(path,data)
