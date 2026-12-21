extends SceneTree
## Replay the entire pack with the same rules, setup and scoring as the game.

const Chess = preload("res://game/chess.gd")
const Puzzle = preload("res://game/puzzle.gd")
const PuzzleBook = preload("res://game/puzzle_book.gd")
const MatePatterns = preload("res://game/mate_patterns.gd")
const MATE_TAGS = {
	"anastasiaMate":"Anastasia's Mate", "arabianMate":"Arabian Mate", "backRankMate":"Back Rank Mate",
	"balestraMate":"Balestra Mate", "blindSwineMate":"Blind Swine Mate", "bodenMate":"Boden's Mate",
	"cornerMate":"Corner Mate", "doubleBishopMate":"Double Bishop Mate", "dovetailMate":"Dovetail Mate",
	"epauletteMate":"Epaulette Mate", "hookMate":"Hook Mate", "killBoxMate":"Kill Box Mate",
	"morphysMate":"Morphy's Mate", "operaMate":"Opera Mate", "pillsburysMate":"Pillsbury's Mate",
	"smotheredMate":"Smothered Mate", "swallowstailMate":"Swallow's Tail Mate",
	"triangleMate":"Triangle Mate", "vukovicMate":"Vuković Mate",
}


# Check the final board independently of the name chosen for overlapping patterns.
func _flanked_by_defenders(game: Chess) -> bool:
	var king := game.board.find(game.turn*Chess.KING)
	var at := Vector2i(king%8,king>>3)
	for axis: Vector2i in [Vector2i.RIGHT,Vector2i.UP]:
		var a := Chess.square(at-axis)
		var b := Chess.square(at+axis)
		if a>=0 and b>=0 and game.board[a]*game.turn>0 and game.board[b]*game.turn>0:
			return true
	return false


func _init() -> void:
	var book := PuzzleBook.new("")
	var counts := {}
	var positions := {}
	var failures := 0
	var tagged := 0
	var matched := 0
	var mates := 0
	var named := 0
	var epaulette_tags := 0
	var flanked := 0
	var epaulette_labels := 0
	for i in book.count:
		var row := book.pick()
		var puzzle := Puzzle.new()
		if not puzzle.start(book,row,false) or puzzle.practice:
			printerr("Invalid or repeated puzzle ",row[0])
			failures += 1
			continue
		var position := puzzle.game.position_key()
		if positions.has(position):
			printerr("Duplicate starting position ",positions[position]," and ",row[0])
			failures += 1
		positions[position] = row[0]
		var group := Vector2i(PuzzleBook.level_for(int(row[3])),puzzle.side)
		counts[group] = counts.get(group,0)+1
		for ply in range(1,puzzle.line.size()):
			var move := puzzle.next_move()
			var player := ply%2==1
			if (player and not puzzle.accepts(move)) or not puzzle.game.play(move):
				printerr("Invalid move ",row[0]," at ",ply," ",puzzle.line[ply])
				failures += 1
				break
			if player:
				puzzle.after_player_move()
		if not puzzle.solved or ("mate" in row[4].split(" ") and puzzle.game.reason!="Checkmate"):
			printerr("Unexpected puzzle ending ",row[0])
			failures += 1
		var label := MatePatterns.identify(puzzle.game)
		if puzzle.game.reason=="Checkmate":
			mates += 1
		elif not label.is_empty():
			printerr("Named a non-mate ",row[0])
			failures += 1
		if not label.is_empty():
			named += 1
		var expected := []
		for tag in row[4].split(" "):
			if tag in MATE_TAGS:
				expected.append(MATE_TAGS[tag])
		if label=="Epaulette Mate" and not _flanked_by_defenders(puzzle.game):
			printerr(row[0]," epaulette requires two defending pieces")
			failures += 1
		if not expected.is_empty():
			tagged += 1
			if "Epaulette Mate" in expected:
				epaulette_tags += 1
				if _flanked_by_defenders(puzzle.game):
					flanked += 1
				else:
					# Lichess also tags positions with an attacker on one flank.
					expected.erase("Epaulette Mate")
					if expected.is_empty():
						continue
				if label=="Epaulette Mate":
					epaulette_labels += 1
			# In these two diagrams the second bishop on c1 has no part in the mate.
			if row[0] in ["098RM","03PJo"]:
				if not label.is_empty():
					printerr(row[0]," expected no label, classified as ",label)
					failures += 1
			elif label in expected:
				matched += 1
			else:
				printerr(row[0]," tagged ",expected,", classified as ",label)
				failures += 1
	for level in range(1,6):
		for color in [1,-1]:
			if counts.get(Vector2i(level,color),0)!=1000:
				printerr("Unbalanced level ",level," for side ",color)
				failures += 1
	if book.count!=10000 or book.solved!=10000 or tagged==0:
		failures += 1
	print("Named mates: ",named," / ",mates,", matching a Lichess name: ",matched," / ",tagged)
	print("Lichess epaulette tags: ",epaulette_tags,", flanked by defenders: ",flanked,
		", displayed as Epaulette Mate: ",epaulette_labels)
	print("Lichess solutions completed: ",book.solved," / ",book.count,", failures: ",failures)
	quit(1 if failures else 0)
