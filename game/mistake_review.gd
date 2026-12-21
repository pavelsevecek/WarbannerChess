extends RefCounted
## Retry the most costly human moves on temporary copies of the finished game.

const Chess = preload("res://game/chess.gd")
const Stockfish = preload("res://game/stockfish.gd")
const LIMIT := 3

var _source: Chess
var plies: Array[int] = []
var index := 0
var completed := 0
var original: Dictionary:
	get: return _source.history[plies[index]]
var original_reply := ""
var attempt := ""
var grade := ""
var reply := ""
var solved: bool:
	get: return grade in [Stockfish.GOOD,Stockfish.BEST,Stockfish.BRILLIANT]


static func eligible(entry: Dictionary, computer_side: int) -> bool:
	return entry.turn!=computer_side and entry.get("grade") in [Stockfish.MISTAKE,Stockfish.BLUNDER] \
		and entry.get("loss_cp",0)>=100


func _init(source: Chess, computer_side: int, start_ply: int) -> void:
	_source = source
	for i in range(start_ply,source.history.size()):
		if eligible(source.history[i],computer_side):
			plies.append(i)
	plies.sort_custom(_larger_loss)
	if plies.size()>LIMIT:
		plies.resize(LIMIT)


func _larger_loss(a: int, b: int) -> bool:
	var left: int = _source.history[a].loss_cp
	var right: int = _source.history[b].loss_cp
	return left>right if left!=right else a<b


func position() -> Chess:
	attempt = ""
	grade = ""
	reply = ""
	var game := Chess.new(_source,plies[index])
	var after := Chess.new(game)
	after.play(original.move)
	original_reply = _reply(after,original.get("reply_uci",""))
	return game


static func _reply(after: Chess, uci: String) -> String:
	# Check the suggested reply and use the board's notation, including check and mate.
	var line := Chess.new(after)
	if uci.is_empty() or not line.play(line.find_uci(uci)):
		return ""
	return line.history.back().san


func record(trial: Chess, result: String, reply_uci: String) -> void:
	attempt = trial.history.back().san
	grade = result
	reply = ""
	if solved:
		completed += 1
	elif grade!=Stockfish.UNAVAILABLE:
		reply = _reply(trial,reply_uci)
