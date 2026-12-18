extends RefCounted
## A separate UCI session lets the live opponent and its next hint keep thinking.

const Chess = preload("res://game/chess.gd")
const Stockfish = preload("res://game/stockfish.gd")

var _engine := Stockfish.new()
var _position: Chess
var _best := {}
var shown := false
var failed := false
var pending: bool:
	get: return shown and _position!=null
var move: Dictionary:
	get: return _best if shown else {}


func toggle(game: Chess, ply: int) -> void:
	shown = not shown
	if not shown or _position or not _best.is_empty():
		return
	failed = false
	_position = Chess.new(game,ply)


func poll(path: String) -> void:
	if not _position:
		return
	_engine.path = path
	_best = _engine.poll_move(_position,Stockfish.HINT,null)
	if not _engine.error.is_empty():
		_engine.close()
		failed = true
		shown = false
	if failed or not _best.is_empty():
		_position = null


func clear() -> void:
	# Drop the old pipe so a late bestmove can never reach the next position.
	_engine.close()
	_position = null
	_best = {}
	shown = false
	failed = false
