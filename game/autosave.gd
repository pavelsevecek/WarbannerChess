extends RefCounted
## Replay the line of play and optional turn durations to rebuild undo and draw history.

const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const Stockfish = preload("res://game/stockfish.gd")
const VERSION = 1


static func read(path: String) -> Dictionary:
	if path.is_empty() or not FileAccess.file_exists(path):
		return {}
	var file := FileAccess.open(path,FileAccess.READ)
	if not file or file.get_length()>256*1024:
		return {}
	var json := JSON.new()
	if json.parse(file.get_as_text())!=OK:
		return {}
	var data = json.data
	if not data is Dictionary or not data.get("version") is float or data.version!=VERSION:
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
	for text in data.moves:
		if not text is String or not game.play(game.find_uci(text)):
			return {}
	if not game.result.is_empty():
		return {}
	return {"game":game, "clock":clock, "computer_side":int(data.computer_side), "difficulty":int(level)}


static func write(path: String, moves: PackedStringArray, computer_side: int, difficulty: int,
		clock: MatchClock = null) -> bool:
	if moves.is_empty():
		return not FileAccess.file_exists(path) or DirAccess.remove_absolute(path)==OK
	var data := {"version":VERSION, "moves":moves, "computer_side":computer_side, "difficulty":difficulty}
	if clock and clock.preset!=MatchClock.UNLIMITED:
		data.time_control = clock.preset
		data.spent = Array(clock.spent)
	# Finish writing beside the previous save before replacing it.
	var temp := path+".%d.tmp" % OS.get_process_id()
	var file := FileAccess.open(temp,FileAccess.WRITE)
	if not file:
		return false
	var written := file.store_string(JSON.stringify(data))
	file.flush()
	var error := file.get_error()
	file.close()
	if written and error==OK and DirAccess.rename_absolute(temp,path)==OK:
		return true
	DirAccess.remove_absolute(temp)
	return false
