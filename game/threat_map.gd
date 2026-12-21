extends RefCounted
## Square control and threats from one player's perspective at a single ply.

const Chess = preload("res://game/chess.gd")
const COVERED := 1
const ATTACKED := 2
const LOOSE := 4
const PINNED := 8
const NEW_ATTACK := 16

var flags := PackedInt32Array()
var attackers: Array[Array] = []
var defenders: Array[Array] = []
var pinners := {}


func _init(game: Chess, view_ply: int, human_side: int) -> void:
	var position := Chess.new(game,view_ply)
	flags.resize(64)
	for sq in 64:
		attackers.append([])
		defenders.append([])
		position.threatened(sq,-human_side,attackers[sq])
		position.threatened(sq,human_side,defenders[sq])
		if not attackers[sq].is_empty():
			flags[sq] |= COVERED
		var piece := position.board[sq]*human_side
		if piece>0:
			if flags[sq]&COVERED:
				flags[sq] |= ATTACKED
			if piece!=Chess.KING and defenders[sq].is_empty():
				flags[sq] |= LOOSE

	# En passant threatens a pawn without controlling its square. Use legal
	# captures here because removing both pawns can expose the mover's king.
	if position.ep>=0:
		for move in position.moves:
			if move.capture==move.to:
				continue
			if position.turn==-human_side:
				attackers[move.capture].append(move.src)
				flags[move.capture] |= ATTACKED
			else:
				defenders[move.capture].append(move.src)

	_find_pins(position,human_side)
	if view_ply>0 and position.turn==human_side:
		_find_new_attacks(position,human_side)


func _find_pins(position: Chess, side: int) -> void:
	var king := position.board.find(side*Chess.KING)
	# Remove one blocker at a time on our private board. A checker already
	# attacking the king cannot pin the removed piece.
	position.board = position.board.duplicate()
	var checkers: Array[int] = []
	for sq in 64:
		if sq==king or (flags[sq]&ATTACKED)==0:
			continue
		var piece := position.board[sq]
		position.board[sq] = 0
		position.threatened(king,-side,checkers)
		position.board[sq] = piece
		for src in checkers:
			if src not in attackers[king]:
				flags[sq] |= PINNED
				pinners[sq] = src


func _find_new_attacks(position: Chess, side: int) -> void:
	# Track the moving piece, and both pieces when castling. A rook sliding
	# along the same file can keep attacking a target from its new square.
	var move: Dictionary = position.history.back().move
	var origins := {move.to:move.src}
	if move.rook>=0:
		origins[(move.src+move.to)>>1] = move.rook
	position.undo()
	var previous: Array[int] = []
	for sq in 64:
		if (flags[sq]&ATTACKED)==0:
			continue
		position.threatened(sq,-side,previous)
		for src in attackers[sq]:
			if origins.get(src,src) not in previous:
				flags[sq] |= NEW_ATTACK
				break
