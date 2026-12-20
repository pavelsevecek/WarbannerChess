extends RefCounted
## Each line starts at the initial position and ends on the computer's fifth move or checkmate.
## The first line is shown in setup. Alternatives branch on the player's moves.

const Chess = preload("res://game/chess.gd")
const LAST_MOVE = 5
const OPENINGS := {
	"italian":{"side":1, "name":"Italian Game", "lines":[
		"e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3 g8f6 d2d3",
		"e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3 d7d6 d2d4",
		"e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d3 f8c5 c2c3",
		"e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 d2d3 d7d6 e1g1",
		"e2e4 e7e5 g1f3 b8c6 f1c4 f8e7 d2d4 d7d6 b1c3",
	]},
	"ruy_lopez":{"side":1, "name":"Ruy Lopez", "lines":[
		"e2e4 e7e5 g1f3 b8c6 f1b5 a7a6 b5a4 g8f6 e1g1",
		"e2e4 e7e5 g1f3 b8c6 f1b5 a7a6 b5a4 d7d6 e1g1",
		"e2e4 e7e5 g1f3 b8c6 f1b5 g8f6 e1g1 f6e4 d2d4",
		"e2e4 e7e5 g1f3 b8c6 f1b5 g8f6 e1g1 f8c5 c2c3",
		"e2e4 e7e5 g1f3 b8c6 f1b5 d7d6 d2d4 c8d7 b1c3",
	]},
	"scotch":{"side":1, "name":"Scotch Game", "lines":[
		"e2e4 e7e5 g1f3 b8c6 d2d4 e5d4 f3d4 g8f6 d4c6",
		"e2e4 e7e5 g1f3 b8c6 d2d4 e5d4 f3d4 f8c5 c1e3",
		"e2e4 e7e5 g1f3 b8c6 d2d4 e5d4 f3d4 c6d4 d1d4",
	]},
	"wayward_queen":{"side":1, "name":"Wayward Queen Attack", "lines":[
		"e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3 g8f6 g1e2",
		"e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3 d8e7 b1c3",
		"e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3 d8f6 f3f6",
		"e2e4 e7e5 d1h5 b8c6 f1c4 d8e7 b1c3 g8f6 h5f3",
		"e2e4 e7e5 d1h5 b8c6 f1c4 d8f6 b1c3 f8c5 g1f3",
		"e2e4 e7e5 d1h5 d7d6 f1c4 g7g6 h5f3 g8f6 g1e2",
		"e2e4 e7e5 d1h5 d8f6 f1c4 b8c6 b1c3 f8c5 g1f3",
		"e2e4 e7e5 d1h5 d8f6 f1c4 f8c5 g1f3 b8c6 b1c3",
		"e2e4 e7e5 d1h5 d8e7 f1c4 b8c6 b1c3 g8f6 h5f3",
		"e2e4 e7e5 d1h5 d8e7 f1c4 g8f6 h5f3 b8c6 g1e2",
		"e2e4 e7e5 d1h5 g8f6 h5e5 f8e7 b1c3 b8c6 e5g3",
		"e2e4 e7e5 d1h5 g8f6 h5e5 f8e7 b1c3 e8g8 g1f3",
		"e2e4 e7e5 d1h5 g8f6 h5e5 d8e7 e5e7 f8e7 b1c3",
		"e2e4 e7e5 d1h5 g7g6 h5e5 d8e7 e5h8 e7e4 g1e2",
		"e2e4 e7e5 d1h5 g7g6 h5e5 f8e7 e5h8 e8f8 h8h7",
		# Scholar's Mate if Black overlooks the attack on f7, even after chasing the queen.
		"e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7",
		"e2e4 e7e5 d1h5 b8c6 f1c4 f8c5 h5f7",
		"e2e4 e7e5 d1h5 b8c6 f1c4 d7d6 h5f7",
		"e2e4 e7e5 d1h5 b8c6 f1c4 c6d4 h5f7",
		"e2e4 e7e5 d1h5 d7d6 f1c4 g8f6 h5f7",
		"e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3 c6d4 f3f7",
		"e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3 f8g7 f3f7",
	]},
	"queens_gambit":{"side":1, "name":"Queen's Gambit", "lines":[
		"d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 c1g5 f8e7 e2e3",
		"d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 c1g5 b8d7 e2e3",
		"d2d4 d7d5 c2c4 d5c4 g1f3 g8f6 e2e3 e7e6 f1c4",
		"d2d4 d7d5 c2c4 d5c4 g1f3 b7b5 a2a4 c7c6 a4b5",
		"d2d4 d7d5 c2c4 c7c6 g1f3 g8f6 b1c3 d5c4 a2a4",
		"d2d4 d7d5 c2c4 c7c6 g1f3 g8f6 b1c3 e7e6 e2e3",
		"d2d4 g8f6 c2c4 e7e6 b1c3 d7d5 c1g5 f8e7 e2e3",
	]},
	"london":{"side":1, "name":"London System", "lines":[
		"d2d4 d7d5 c1f4 g8f6 e2e3 e7e6 g1f3 c7c5 c2c3",
		"d2d4 d7d5 c1f4 g8f6 e2e3 c7c5 g1f3 b8c6 c2c3",
		"d2d4 d7d5 c1f4 e7e6 e2e3 g8f6 g1f3 f8d6 f4g3",
		"d2d4 g8f6 c1f4 d7d5 e2e3 e7e6 g1f3 c7c5 c2c3",
		"d2d4 g8f6 c1f4 g7g6 e2e3 f8g7 g1f3 e8g8 f1e2",
	]},
	"english":{"side":1, "name":"English Opening", "lines":[
		"c2c4 c7c5 b1c3 b8c6 g2g3 g7g6 f1g2 f8g7 g1f3",
		"c2c4 e7e5 b1c3 g8f6 g2g3 d7d5 c4d5 f6d5 f1g2",
		"c2c4 e7e5 b1c3 b8c6 g2g3 g7g6 f1g2 f8g7 d2d3",
		"c2c4 g8f6 b1c3 e7e5 g2g3 d7d5 c4d5 f6d5 f1g2",
		"c2c4 g8f6 b1c3 g7g6 g2g3 f8g7 f1g2 e8g8 e2e4",
	]},
	"sicilian":{"side":-1, "name":"Sicilian Defense", "lines":[
		"e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 b1c3 a7a6",
		"e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 f2f3 e7e5",
		"e2e4 c7c5 g1f3 d7d6 f1b5 c8d7 b5d7 d8d7 e1g1 b8c6",
		"e2e4 c7c5 g1f3 d7d6 f1c4 e7e6 e1g1 g8f6 d2d3 f8e7",
		"e2e4 c7c5 b1c3 b8c6 g2g3 g7g6 f1g2 f8g7 d2d3 d7d6",
		"e2e4 c7c5 c2c3 d7d5 e4d5 d8d5 d2d4 g8f6 g1f3 c8g4",
		"e2e4 c7c5 d2d4 c5d4 c2c3 d4c3 b1c3 b8c6 g1f3 d7d6",
	]},
	"french":{"side":-1, "name":"French Defense", "lines":[
		"e2e4 e7e6 d2d4 d7d5 e4e5 c7c5 c2c3 b8c6 g1f3 d8b6",
		"e2e4 e7e6 d2d4 d7d5 e4d5 e6d5 g1f3 g8f6 f1d3 f8d6",
		"e2e4 e7e6 d2d4 d7d5 e4d5 e6d5 f1d3 f8d6 g1f3 g8f6",
		"e2e4 e7e6 d2d4 d7d5 b1c3 g8f6 c1g5 f8e7 e4e5 f6d7",
		"e2e4 e7e6 d2d4 d7d5 b1d2 g8f6 e4e5 f6d7 f1d3 c7c5",
		"e2e4 e7e6 g1f3 d7d5 e4e5 c7c5 d2d4 b8c6 c2c3 d8b6",
	]},
	"caro_kann":{"side":-1, "name":"Caro-Kann Defense", "lines":[
		"e2e4 c7c6 d2d4 d7d5 b1c3 d5e4 c3e4 c8f5 e4g3 f5g6",
		"e2e4 c7c6 d2d4 d7d5 e4e5 c8f5 g1f3 e7e6 f1e2 c6c5",
		"e2e4 c7c6 d2d4 d7d5 e4d5 c6d5 f1d3 b8c6 c2c3 g8f6",
		"e2e4 c7c6 d2d4 d7d5 e4d5 c6d5 c2c4 g8f6 b1c3 e7e6",
		"e2e4 c7c6 g1f3 d7d5 b1c3 c8g4 h2h3 g4f3 d1f3 e7e6",
	]},
	"queens_gambit_declined":{"side":-1, "name":"Queen's Gambit Declined", "lines":[
		"d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 c1g5 f8e7 e2e3 e8g8",
		"d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 g1f3 f8e7 c1g5 e8g8",
		"d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 c4d5 e6d5 c1g5 c7c6",
		"d2d4 d7d5 c2c4 e7e6 g1f3 g8f6 b1c3 f8e7 c1g5 e8g8",
		"d2d4 d7d5 c2c4 e7e6 c4d5 e6d5 b1c3 g8f6 c1g5 c7c6",
		"d2d4 d7d5 g1f3 g8f6 c2c4 e7e6 b1c3 f8e7 c1g5 e8g8",
	]},
	"slav":{"side":-1, "name":"Slav Defense", "lines":[
		"d2d4 d7d5 c2c4 c7c6 g1f3 g8f6 b1c3 d5c4 a2a4 c8f5",
		"d2d4 d7d5 c2c4 c7c6 b1c3 g8f6 g1f3 d5c4 a2a4 c8f5",
		"d2d4 d7d5 c2c4 c7c6 c4d5 c6d5 b1c3 g8f6 c1f4 b8c6",
		"d2d4 d7d5 g1f3 g8f6 c2c4 c7c6 b1c3 d5c4 a2a4 c8f5",
	]},
	"kings_indian":{"side":-1, "name":"King's Indian Defense", "lines":[
		"d2d4 g8f6 c2c4 g7g6 b1c3 f8g7 e2e4 d7d6 g1f3 e8g8",
		"d2d4 g8f6 c2c4 g7g6 b1c3 f8g7 e2e4 d7d6 f2f3 e8g8",
		"d2d4 g8f6 c2c4 g7g6 b1c3 f8g7 e2e4 d7d6 f1e2 e8g8",
		"d2d4 g8f6 c2c4 g7g6 g1f3 f8g7 b1c3 e8g8 e2e4 d7d6",
		"d2d4 g8f6 g1f3 g7g6 c2c4 f8g7 b1c3 e8g8 e2e4 d7d6",
	]},
}


static func for_side(id: Variant, side: int) -> String:
	return id if id is String and id in OPENINGS and OPENINGS[id].side==side else ""


static func reply(game: Chess, id: String) -> Dictionary:
	if game.fullmove>LAST_MOVE or for_side(id,game.turn).is_empty():
		return {}
	# Match the whole history so a deviation stays out of book until undone.
	var played := game.uci_history()
	for line: String in OPENINGS[id].lines:
		var moves := line.split(" ")
		if played.size()<moves.size() and moves.slice(0,played.size())==played:
			return game.find_uci(moves[played.size()])
	return {}


static func is_book_move(game: Chess, index: int) -> bool:
	if index<0 or index>=game.history.size() or game.history[index].fullmove>LAST_MOVE:
		return false
	# Grade both sides against the line up to this move, ignoring later deviations.
	var played := PackedStringArray()
	for i in range(index+1):
		played.append(Chess.uci(game.history[i].move))
	var prefix := " ".join(played)
	for id in OPENINGS:
		if id=="wayward_queen":
			continue
		for line: String in OPENINGS[id].lines:
			if line==prefix or line.begins_with(prefix+" "):
				return true
	return false


static func preview(id: String) -> String:
	var game := Chess.new()
	var pairs := PackedStringArray()
	for uci in OPENINGS[id].lines[0].split(" "):
		if game.turn==1:
			pairs.append(str(game.fullmove)+".")
		game.play(game.find_uci(uci))
		pairs[-1] += " "+game.history.back().san
	return "   ".join(pairs)
