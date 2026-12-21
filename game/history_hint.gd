extends RefCounted
## The review bar and history hint share a search, separate from the live opponent.

const Chess = preload("res://game/chess.gd")
const Stockfish = preload("res://game/stockfish.gd")

var _engine := Stockfish.new()
var _position: Chess
var _next_entry := {}
var _best := {}
var shown := false
var failed := false
var score: Variant = null
var searching: bool:
	get: return _position!=null
var pending: bool:
	get: return shown and searching
var move: Dictionary:
	get: return _best if shown else {}


func toggle(game: Chess, ply: int) -> void:
	shown = not shown
	if shown:
		prepare(game,ply)


func review_hint() -> Dictionary:
	return _engine.review_hint(_best)


func prepare(game: Chess, ply: int) -> void:
	if _position or not _best.is_empty():
		return
	failed = false
	_position = Chess.new(game,ply)
	_next_entry = game.history[ply] if ply<game.history.size() else {}


func poll(path: String) -> void:
	if not _position:
		return
	_engine.path = path
	_best = _engine.poll_move(_position,Stockfish.HINT,null)
	if not _engine.error.is_empty():
		_engine.close()
		failed = true
		shown = false
		score = null
	elif _engine.score!=null:
		# A position search reports the score for the side about to move.
		score = _engine.score*_position.turn
		if not _best.is_empty():
			if not _position.history.is_empty():
				_position.history.back().eval_cp = score
			# The best reply is the baseline for grading the following move.
			if not _next_entry.is_empty():
				_next_entry.review_hint = review_hint()
	if failed or not _best.is_empty():
		_position = null


func clear() -> void:
	# Drop the old pipe so a late bestmove can never reach the next position.
	_engine.close()
	_position = null
	_next_entry = {}
	_best = {}
	score = null
	shown = false
	failed = false
