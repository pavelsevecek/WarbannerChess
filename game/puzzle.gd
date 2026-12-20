extends RefCounted
## A Lichess line starts with the opponent's last move. Keeping it in history
## highlights the move on the board and makes the next index the current ply.

signal wrong_move

const Chess = preload("res://game/chess.gd")
const PuzzleBook = preload("res://game/puzzle_book.gd")

var book: PuzzleBook
var game := Chess.new()
var row: Array
var line: PackedStringArray
var side: int
var daily: bool
var practice: bool
var solved := false
var mistake := ""
var change := 0
var theme_label := ""


func start(source: PuzzleBook, entry: Array, is_daily: bool) -> bool:
	if entry.is_empty() or not game.load_fen(entry[1]):
		return false
	line = entry[2].split(" ")
	if line.size()<2 or line.size()%2 or not game.play(game.find_uci(line[0])):
		return false
	book = source
	row = entry
	side = game.turn
	daily = is_daily
	practice = book.is_rated(row[0])
	# Reveal the motif only when solved. Prefer a tactic to a game phase.
	var tags: PackedStringArray = row[4].split(" ")
	for tag in PuzzleBook.THEMES:
		if tag in tags:
			theme_label = PuzzleBook.THEMES[tag]
			break
	return not next_move().is_empty()


func next_move() -> Dictionary:
	return game.find_uci(line[game.history.size()]) if not solved else {}


func _end_attempt() -> void:
	if not practice:
		change = book.record(row,false)
		practice = true


func hint() -> Dictionary:
	mistake = ""
	_end_attempt()
	return next_move()


func accepts(move: Dictionary) -> bool:
	if solved or game.turn!=side or not game.moves.has(move):
		return false
	if Chess.uci(move)!=line[game.history.size()]:
		# The database gives one line even when several moves give mate.
		var trial := Chess.new(game)
		trial.play(move)
		if trial.reason!="Checkmate":
			mistake = trial.history.back().san
			_end_attempt()
			wrong_move.emit()
			return false
	mistake = ""
	return true


func after_player_move() -> void:
	solved = game.history.size()==line.size() or game.reason=="Checkmate"
	if solved:
		change += book.record(row,true)
