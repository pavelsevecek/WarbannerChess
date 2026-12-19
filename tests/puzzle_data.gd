extends SceneTree
## Replay the entire pack with the same rules, setup and scoring as the game.

const Puzzle = preload("res://game/puzzle.gd")
const PuzzleBook = preload("res://game/puzzle_book.gd")


func _init() -> void:
	var book := PuzzleBook.new("")
	var counts := {}
	var positions := {}
	var failures := 0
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
	for level in range(1,6):
		for color in [1,-1]:
			if counts.get(Vector2i(level,color),0)!=1000:
				printerr("Unbalanced level ",level," for side ",color)
				failures += 1
	if book.count!=10000 or book.solved!=10000:
		failures += 1
	print("Lichess solutions completed: ",book.solved," / ",book.count,", failures: ",failures)
	quit(1 if failures else 0)
