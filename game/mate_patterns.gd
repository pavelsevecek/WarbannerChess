extends RefCounted
## Describe an already confirmed mate. All offsets are relative to the losing
## king. Positive pieces give mate, negative pieces belong to the defender.

const Chess = preload("res://game/chess.gd")
const P = Chess.PAWN
const N = Chess.KNIGHT
const B = Chess.BISHOP
const R = Chess.ROOK
const Q = Chess.QUEEN

var _board: PackedInt32Array
var _side: int
var _king: Vector2i
var _guards := {}


static func identify(game: Chess) -> String:
	if game.reason!="Checkmate":
		return ""
	return new(game)._name(game.fullmove)


func _init(game: Chess) -> void:
	_board = game.board
	_side = game.winner
	var king := _board.find(-_side*Chess.KING)
	_king = Vector2i(king%8,king>>3)
	# Look through the vacated king square when inspecting possible escapes.
	# This also finds the real checkers in discovered and double checks.
	var probe := Chess.new(game)
	probe.board = _board.duplicate()
	probe.board[king] = 0
	var sources: Array[int] = []
	for offset: Vector2i in [Vector2i.ZERO]+Chess.RAYS:
		var square := Chess.square(_king+offset)
		if square<0:
			continue
		probe.threatened(square,_side,sources)
		var guards: Array[Vector2i] = []
		for src in sources:
			guards.append(Vector2i(src%8,src>>3)-_king)
		_guards[offset] = guards


func _piece(offset: Vector2i) -> int:
	var sq := Chess.square(_king+offset)
	return _board[sq]*_side if sq>=0 else 0


func _guarded_by(target: Vector2i, kind: int) -> bool:
	for source in _guards[target]:
		if _piece(source)==kind:
			return true
	return false


func _name(fullmove: int) -> String:
	var back := Vector2i(0,_side)
	var fallback := ""
	for checker: Vector2i in _guards[Vector2i.ZERO]:
		var piece := _piece(checker)
		var label := ""
		match piece:
			N:
				if _smothered():
					return "Smothered Mate"
				if _king==Vector2i(4,6 if _side==1 else 1) and _piece(Vector2i.RIGHT)==B \
						and _piece(-2*back)==N and _piece(Vector2i.LEFT-2*back)==N:
					return "Légal's Mate"
				if _corner_net(checker):
					return "Corner Mate"
			B:
				label = _bishop(checker)
			Q:
				label = _queen(checker,back,fullmove)
			R:
				label = _straight(checker,R,back)
				if label.is_empty() and _cuts_off_escape(B):
					fallback = "Pillsbury's Mate"
			P:
				if _guards[Vector2i.ZERO].size()==1:
					return "David and Goliath Mate"
		if not label.is_empty():
			return label
	return fallback


func _straight(checker: Vector2i, piece: int, back: Vector2i) -> String:
	# d points towards the checker, t runs across the line of check.
	var d := checker.sign()
	var t := Vector2i(-d.y,d.x)
	var home := not _guards.has(back)
	var corner := _guards.size()==4
	var interior := _guards.size()==9
	if home and d.y==0 and _back_rank(back):
		return "Back Rank Mate"
	if home and d.y==0 and checker==d and _piece(-back)==P:
		return "Anderssen's Mate"
	if piece==R and checker==d:
		var label := _contact_rook(d,t,corner,interior)
		if not label.is_empty():
			return label
	# One shoulder can be a protected attacker in the broader Lichess theme.
	if _piece(t) and _piece(-t) and (_piece(t)<0 or _piece(-t)<0):
		return "Epaulette Mate"
	if piece==Q and interior and checker==d and _piece(-d+t)<0 and _piece(-d-t)<0:
		return "Swallow's Tail Mate"
	for flank: Vector2i in [t,-t]:
		# The king can also occupy the third corner of the 3-by-3 box.
		if checker==2*d and _piece(2*flank)==(R if piece==Q else Q) and not _piece(d+flank):
			return "Kill Box Mate"
		if _guards.has(-flank):
			continue
		if not corner and _piece(flank)<0 and _piece(3*flank)==N:
			return "Anastasia's Mate"
		if piece==Q and home and corner and d==-back and _piece(flank+d)==-P and _guarded_by(flank,B):
			return "Greco's Mate"
		if _ladder(flank):
			return "Ladder Mate"
	return ""


func _smothered() -> bool:
	for square in _guards:
		if _piece(square)>=0:
			return false
	return true


static func _dot(a: Vector2i, b: Vector2i) -> int:
	return a.x*b.x+a.y*b.y


func _corner_net(knight: Vector2i) -> bool:
	# A knight on f7 checks h8 while a rook or queen cuts off the g-file.
	var across := knight-knight.sign()
	for flight: Vector2i in Chess.RAYS:
		if not _guards.has(flight) or _piece(flight)<0 or _dot(flight,across)!=1:
			continue
		for source: Vector2i in _guards[flight]:
			if _dot(source,across)==1 and _piece(source) in [R,Q]:
				return true
	return false


func _cuts_off_escape(kind: int) -> bool:
	# Require a contribution to the net, even on a crowded board.
	for flight in _guards:
		if _piece(flight)<0 or flight in _guards[Vector2i.ZERO]:
			continue
		if _guards[flight].size()==1 and _guarded_by(flight,kind):
			return true
	return false


func _bishop(checker: Vector2i) -> String:
	var d := checker.sign()
	for inward: Vector2i in [Vector2i(d.x,0),Vector2i(0,d.y)]:
		if not _guards.has(-inward) and _piece(3*inward-d)==Q:
			return "Balestra Mate"
	if _cuts_off_escape(R):
		return "Morphy's Mate"
	if _guards[Vector2i.ZERO].size()>1:
		return ""
	# Two bishops cover the escape squares along crossed or parallel lines.
	for flight: Vector2i in Chess.RAYS:
		if not _guards.has(flight) or _piece(flight)<0:
			continue
		for other: Vector2i in _guards[flight]:
			if other==checker or _piece(other)!=B:
				continue
			var ray := other-flight
			return "Boden's Mate" if _dot(ray,checker)==0 else "Double Bishop Mate"
	return ""


func _queen(checker: Vector2i, back: Vector2i, fullmove: int) -> String:
	var home := not _guards.has(back)
	var right := Vector2i.RIGHT
	if home and _king.x==4 and fullmove<=5:
		if checker==3*(right-back) and _piece(2*right-3*back)==-P:
			return "Fool's Mate"
		if checker==right-back and _guarded_by(checker,B):
			return "Scholar's Mate"
	# Distinguish the h7/g6 and g7/f6 nets, including their reflections.
	if home and checker.y==-back.y:
		var file := _king.x+checker.x
		if file in [0,7] and _guarded_by(checker,P):
			return "Damiano's Mate"
		if file in [1,6] and _guarded_by(checker,P):
			return "Lolli's Mate"
		var bishop := Vector2i(1 if file<4 else 6,_king.y-2*_side)
		if file in [0,2,5,7] and _piece(bishop-_king)==B:
			return "Damiano's Bishop Mate"
	if not checker.x or not checker.y:
		return _straight(checker,Q,back)
	if checker!=checker.sign():
		return ""
	var x := Vector2i(checker.x,0)
	var y := Vector2i(0,checker.y)
	if _piece(-x)<0 and _piece(-y)<0 and _guards.size()==9:
		return "Dovetail Mate"
	if (_piece(x-y)==R and not _piece(x)) or (_piece(y-x)==R and not _piece(y)):
		return "Triangle Mate"
	if _piece(-checker)==R:
		return "Kill Box Mate"
	return ""


func _back_rank(back: Vector2i) -> bool:
	for file in [-1,0,1]:
		var flight := Vector2i(file,0)-back
		if _guards.has(flight) and _piece(flight)>=0:
			return false
	return true


func _contact_rook(d: Vector2i, t: Vector2i, corner: bool, interior: bool) -> String:
	for flank: Vector2i in [t,-t]:
		if corner and _piece(2*(d+flank))==N:
			return "Arabian Mate"
		var knight := flank-d
		if interior and _piece(knight)==N and _guarded_by(knight,P):
			for flight in _guards:
				if _piece(flight)==-P:
					return "Hook Mate"
		if _piece(2*flank-d)==Q and not _piece(flank):
			return "Kill Box Mate"
		if _piece(d+flank)==R:
			return "Blind Swine Mate"
	if _guarded_by(d,B):
		return "Opera Mate"
	if _piece(2*d)==N:
		return "Vuković Mate"
	return ""


func _ladder(inward: Vector2i) -> bool:
	# The second heavy piece must cover the whole adjacent rank or file.
	for source: Vector2i in _guards[inward]:
		if _dot(source,inward)!=1 or _piece(source) not in [R,Q]:
			continue
		var covers := true
		for flight: Vector2i in _guards:
			if _dot(flight,inward)==1 and source not in _guards[flight]:
				covers = false
		if covers:
			return true
	return false
