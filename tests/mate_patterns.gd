extends SceneTree
## Test both isolated positions and complete games without using puzzle tags.

const Chess = preload("res://game/chess.gd")
const MatePatterns = preload("res://game/mate_patterns.gd")
const POSITIONS = {
	"Anastasia's Mate":"8/4N1pk/8/7R/8/8/8/K7",
	"Anderssen's Mate":"6kR/6P1/5K2/8/8/8/8/8",
	"Arabian Mate":"6Rk/8/5N2/8/8/8/8/K7",
	"Back Rank Mate":"4R1k1/5ppp/8/8/8/8/8/K7",
	"Balestra Mate":"6k1/8/7Q/3B4/8/8/8/K7",
	"Blind Swine Mate":"5rk1/6RR/8/8/8/8/8/K7",
	"Boden's Mate":"2kr4/3p4/B7/8/5B2/8/8/K7",
	"Corner Mate":"7k/5N1p/8/8/8/8/8/K5R1",
	"Damiano's Mate":"5rk1/7Q/6P1/8/8/8/8/K7",
	"Damiano's Bishop Mate":"5k2/5Q2/6B1/8/8/8/8/K7",
	"David and Goliath Mate":"7k/6Pp/5K2/8/2B5/8/8/8",
	"Double Bishop Mate":"k7/p7/2B5/8/8/6B1/8/1K6",
	"Dovetail Mate":"8/8/5p2/5kp1/4Q3/3K4/8/8",
	"Epaulette Mate":"3rkr2/8/4Q3/8/8/8/8/K7",
	"Greco's Mate":"7k/6p1/8/7Q/2B5/8/8/K7",
	"Hook Mate":"4R3/4kp2/5N2/4P3/8/8/8/K7",
	"Kill Box Mate":"6kR/5p2/5Q2/8/8/8/8/K7",
	"Ladder Mate":"R6k/1R6/8/8/8/8/8/K7",
	"Lolli's Mate":"6k1/6Q1/5P2/8/8/8/8/K7",
	"Morphy's Mate":"7k/7p/5B2/8/8/8/8/K5R1",
	"Opera Mate":"3Rk3/5p2/8/6B1/8/8/8/K7",
	"Pillsbury's Mate":"7k/6p1/8/7R/2B5/8/8/K7",
	"Smothered Mate":"6rk/5Npp/8/8/8/8/8/K7",
	"Swallow's Tail Mate":"8/5p1p/6k1/6Q1/5P2/8/8/K7",
	"Triangle Mate":"6k1/5Q1R/8/8/8/8/8/K7",
	"Vuković Mate":"1k6/1R6/KN6/8/8/8/8/8",
}
const LINES = {
	"Fool's Mate":"f2f3 e7e5 g2g4 d8h4",
	"Scholar's Mate":"e2e4 e7e5 f1c4 b8c6 d1h5 g8f6 h5f7",
	"Légal's Mate":"e2e4 e7e5 g1f3 d7d6 f1c4 c8g4 b1c3 g7g6 f3e5 g4d1 c4f7 e8e7 c3d5",
	# Carlsen–Ernst, 29.Qd7#. Black's rooks on f8 and f6 flank the king on f7.
	"Epaulette Mate":"e2e4 c7c6 d2d4 d7d5 b1c3 d5e4 c3e4 c8f5 e4g3 f5g6 "
		+"h2h4 h7h6 g1f3 b8d7 h4h5 g6h7 f1d3 h7d3 d1d3 e7e6 "
		+"c1f4 g8f6 e1c1 f8e7 g3e4 d8a5 c1b1 e8g8 e4f6 d7f6 "
		+"f3e5 a8d8 d3e2 c6c5 e5g6 f7g6 e2e6 g8h8 h5g6 f6g8 "
		+"f4h6 g7h6 h1h6 g8h6 e6e7 h6f7 g6f7 h8g7 d1d3 d8d6 "
		+"d3g3 d6g6 e7e5 g7f7 e5f5 g6f6 f5d7",
}
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func check_mate(game: Chess, expected: String) -> void:
	for flip in [false,true]:
		var position := Chess.new(game)
		if flip:
			position.board = game.board.duplicate()
			for i in 64:
				position.board[i] = -game.board[i^56]
			position.turn = -game.turn
			position.rights = 0
			position.refresh()
		var before := position.position_key()
		var actual := MatePatterns.identify(position)
		verify(position.reason=="Checkmate" and actual==expected,
			"%s expected %s, got %s %s" % [before,expected,position.reason,actual])
		verify(position.position_key()==before,"recognition changed "+before)


func diagram(placement: String) -> Chess:
	var game := Chess.new()
	verify(game.load_fen(placement+" b - - 0 20"),"load "+placement)
	return game


func _init() -> void:
	for label in POSITIONS:
		check_mate(diagram(POSITIONS[label]),label)
	for label in LINES:
		var game := Chess.new()
		for move in LINES[label].split(" "):
			verify(MatePatterns.identify(game).is_empty(),"premature label before "+move)
			verify(game.play(game.find_uci(move)),move)
		check_mate(game,label)
	check_mate(diagram("7k/6Q1/5P2/8/8/8/8/K7"),"Lolli's Mate")
	check_mate(diagram("1kr5/Q7/1P6/8/8/8/8/7K"),"Damiano's Mate")
	check_mate(diagram("7r/5Q1k/7p/8/8/8/8/K7"),"Epaulette Mate")
	# Lichess 097U6, 42...Kf5 43.Qe5#. The pawn on f4 belongs to White.
	var puzzle := Chess.new()
	verify(puzzle.load_fen("8/2Q5/4prkq/3p4/5P2/8/6R1/6K1 b - - 12 42"),"load 097U6")
	for move in ["g6f5","c7e5"]:
		verify(puzzle.play(puzzle.find_uci(move)),"097U6 "+move)
	check_mate(puzzle,"")
	# No recognized pattern, despite mate. The bishop on c1 is boxed in.
	check_mate(diagram("5bkr/6pp/4B3/8/8/2PP4/8/K1B5"),"")
	check_mate(diagram("k7/1Q6/2K5/8/8/8/8/8"),"")
	var check := diagram("3rkr2/2n5/4Q3/8/8/8/8/K7")
	verify(check.check and check.reason.is_empty() and MatePatterns.identify(check).is_empty(),
		"a knight can take the queen")
	var stalemate := diagram("k7/8/1QK5/8/8/8/8/8")
	verify(stalemate.reason=="Stalemate" and MatePatterns.identify(stalemate).is_empty(),"stalemate")
	print("Mate patterns: ",POSITIONS.merged(LINES).size()," for both sides, ",failures," failures")
	quit(1 if failures else 0)
