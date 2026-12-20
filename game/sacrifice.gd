extends RefCounted
## Material offered by a move, independent of whether the opponent accepts.

const Chess = preload("res://game/chess.gd")
const VALUE = [0,1,3,3,5,9,0]
const MIN_LOSS = 2


static func _gain(move: Dictionary) -> int:
	var promotion: int = VALUE[move.promote]-VALUE[Chess.PAWN] if move.promote else 0
	return VALUE[absi(move.captured)]+promotion


# Can the side to move gain at least 'needed' by exchanging on this square
# (or any square for the first capture if target is -1)?
# Either side may stop. A recapture only refutes the gain if it takes back
# more than the surplus, even after the next round of captures.
static func _can_gain(game: Chess, target: int, needed: int) -> bool:
	for capture in game.moves:
		if target>=0 and capture.capture!=target:
			continue
		var surplus := _gain(capture)-needed
		if surplus<0:
			continue
		var reply := Chess.new(game)
		reply.advance(capture)
		if not reply.threatened(capture.to,reply.turn):
			return true
		# Even an insufficient-material draw can be an even exchange if
		# the king defends the last minor piece.
		reply.moves = reply.legal_moves()
		if not _can_gain(reply,capture.to,surplus+1):
			return true
	return false


# Unlike a new sacrifice, a blunder can leave an existing threat unanswered.
static func loses_material(after: Chess, move: Dictionary, minimum: int) -> bool:
	return after.result.is_empty() and _can_gain(after,-1,minimum+_gain(move))


static func is_sacrifice(game: Chess, move: Dictionary) -> bool:
	var after := Chess.new(game)
	if not after.play(move) or not after.result.is_empty():
		return false
	var needed := MIN_LOSS+_gain(move)
	var before: Chess
	for target in 64:
		var piece := after.board[target]*game.turn
		if piece<Chess.KNIGHT or piece>Chess.QUEEN or not _can_gain(after,target,needed):
			continue
		# A move can also uncover an attack or remove a defender. Compare
		# the same piece before the move to exclude existing hanging pieces.
		var origin: int = move.src if target==move.to else target
		if move.rook>=0 and target==(move.src+move.to)>>1:
			origin = move.rook
		if not game.threatened(origin,-game.turn):
			return true
		if not before:
			before = Chess.new(game)
			before.turn = -game.turn
			before.ep = -1
			before.refresh()
		if not _can_gain(before,origin,MIN_LOSS):
			return true
	return false
