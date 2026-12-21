extends RefCounted
## Keep one exercise per position and the exact move history Stockfish needs to evaluate it.

const Chess = preload("res://game/chess.gd")
const SaveFile = preload("res://game/save_file.gd")
const Stockfish = preload("res://game/stockfish.gd")
const TARGET := 3
const VERSION := 1
const MAX_SAVE_BYTES := 64*1024*1024

var entries: Array[Dictionary] = []
var save_failed := false
var _path: String
var _positions := {}
var _deck: Array[Dictionary] = []


func _init(path: String) -> void:
	_path = path
	if path.is_empty():
		return
	var data := SaveFile.read(path,MAX_SAVE_BYTES)
	if not data.get("version") is float or data.version!=VERSION or not data.get("entries") is Array:
		return
	for entry in data.entries:
		if not entry is Dictionary or not _valid(entry) or _positions.has(entry.key):
			continue
		# JSON numbers are floats. Expose the same types as a newly collected puzzle.
		for field in ["turn","fullmove","solves","loss_cp","gap_cp"]:
			entry[field] = int(entry[field])
		_append(entry)


static func _whole(value: Variant, low: int, high: int) -> bool:
	return (value is int or value is float) and value>=low and value<=high and value==floorf(value)


# Validate the list without playing thousands of games each time the menu opens.
static func _valid(entry: Dictionary) -> bool:
	if not entry.get("key") is String or entry.key.length()>90 or entry.key.count("/")!=7:
		return false
	if not entry.get("line") is String or entry.line.is_empty() or entry.line.length()>80*1024:
		return false
	if not entry.get("san") is String or entry.san.is_empty() or entry.san.length()>10:
		return false
	var reply = entry.get("reply_uci","")
	if not reply is String or reply.length() not in [0,4,5]:
		return false
	if not _whole(entry.get("turn"),-1,1) or entry.turn==0:
		return false
	return entry.get("grade") in [Stockfish.MISTAKE,Stockfish.BLUNDER] \
		and _whole(entry.get("fullmove"),1,8192) and _whole(entry.get("solves"),0,TARGET-1) \
		and _whole(entry.get("loss_cp"),Stockfish.PUZZLE_GAP,2*Stockfish.MATE_SCORE) \
		and _whole(entry.get("gap_cp"),Stockfish.PUZZLE_GAP,int(entry.loss_cp))


static func _key(game: Chess, index: int) -> String:
	return game.history[index-1].position_after if index>0 else Chess.new(game,0).position_key()


func _append(entry: Dictionary) -> void:
	entries.append(entry)
	_positions[entry.key] = entry


func add(game: Chess, index: int, grade: String) -> void:
	if index<0 or index>=game.history.size() or grade not in [Stockfish.MISTAKE,Stockfish.BLUNDER]:
		return
	var key := _key(game,index)
	if _positions.has(key):
		return
	var move := game.history[index]
	var entry := {"key":key, "line":" ".join(game.uci_history().slice(0,index+1)),
		"grade":grade, "san":move.san, "turn":move.turn, "fullmove":move.fullmove,
		"solves":0, "loss_cp":move.get("loss_cp",0), "gap_cp":move.get("gap_cp",0),
		"reply_uci":move.get("reply_uci","")}
	if _valid(entry):
		_append(entry)
		_save()


func shuffle(first: Dictionary = {}) -> void:
	# Keep the list in collection order. Entry references survive a retirement
	# even when the remaining puzzles change their row numbers.
	_deck = entries.duplicate()
	if not first.is_empty():
		_deck.erase(first)
	_deck.shuffle()


func next_index(current: Dictionary) -> int:
	if _deck.is_empty():
		shuffle()
	var i := _deck.size()-1
	# Don't open a new round with the position we just played.
	if i>=0 and is_same(_deck[i],current):
		i -= 1
	return entries.find(_deck.pop_at(i)) if i>=0 else -1


func solve(entry: Dictionary) -> void:
	if not is_same(_positions.get(entry.get("key","")),entry):
		return
	entry.solves += 1
	if entry.solves==TARGET:
		discard(entry)
	else:
		_save()


func discard(entry: Dictionary) -> void:
	if not is_same(_positions.get(entry.get("key","")),entry):
		return
	_positions.erase(entry.key)
	entries.erase(entry)
	_deck.erase(entry)
	_save()


func _save() -> void:
	if not _path.is_empty():
		save_failed = not SaveFile.write(_path,{"version":VERSION, "entries":entries})


func replay(entry: Dictionary) -> Chess:
	if not _valid(entry):
		return null
	var game := Chess.new()
	for uci in entry.line.split(" "):
		if not game.play(game.find_uci(uci)):
			return null
	var last: Dictionary = game.history.back()
	if last.turn!=entry.turn or last.fullmove!=entry.fullmove or last.san!=entry.san \
			or _key(game,game.history.size()-1)!=entry.key:
		return null
	last.grade = entry.grade
	last.loss_cp = entry.loss_cp
	last.gap_cp = entry.gap_cp
	last.reply_uci = entry.get("reply_uci","")
	return game
