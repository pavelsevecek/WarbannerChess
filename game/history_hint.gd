extends RefCounted
## A separate UCI session lets the live opponent and its next hint keep thinking.

const Chess = preload("res://game/chess.gd")
const Stockfish = preload("res://game/stockfish.gd")

var _engine := Stockfish.new()
var _loading := Thread.new()
var _position: Chess
var _best := {}
var shown := false
var failed := false
var pending: bool:
	get: return shown and _position!=null
var move: Dictionary:
	get: return _best if shown else {}


func toggle(game: Chess, ply: int, path: String) -> void:
	shown = not shown
	if not shown or _position or not _best.is_empty():
		return
	failed = false
	if not path.is_empty():
		_engine.path = path
	elif _engine.path.is_empty() and not _loading.is_started():
		# A local game doesn't need Stockfish until the first history hint.
		if _loading.start(Stockfish.executable)!=OK:
			failed = true
			shown = false
			return
	# Stockfish needs the exact line up to this position, including special rights.
	_position = Chess.new(game)
	while _position.history.size()>ply:
		_position.undo()


func poll() -> void:
	if _loading.is_started():
		if _loading.is_alive():
			return
		_engine.path = _loading.wait_to_finish()
	if not _position:
		return
	_best = _engine.poll_move(_position,Stockfish.HINT,null)
	if not _engine.error.is_empty():
		_engine.close()
		_engine.path = ""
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


func close() -> void:
	clear()
	if _loading.is_started():
		_loading.wait_to_finish()
