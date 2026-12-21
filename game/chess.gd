extends RefCounted
## A1 is index 0. Positive pieces are White. No node or animation state lives here.

const PAWN = 1
const KNIGHT = 2
const BISHOP = 3
const ROOK = 4
const QUEEN = 5
const KING = 6
const NAMES = ["", "Pawn", "Knight", "Bishop", "Rook", "Queen", "King"]
const LETTER = ["", "", "N", "B", "R", "Q", "K"]
const RANK = [ROOK, KNIGHT, BISHOP, QUEEN, KING, BISHOP, KNIGHT, ROOK]
const PROMOTIONS = [QUEEN, ROOK, BISHOP, KNIGHT]
const RAYS = [Vector2i(1,0), Vector2i(-1,0), Vector2i(0,1), Vector2i(0,-1),
	Vector2i(1,1), Vector2i(-1,1), Vector2i(1,-1), Vector2i(-1,-1)]
const LEAPS = [Vector2i(1,2), Vector2i(2,1), Vector2i(-1,2), Vector2i(-2,1),
	Vector2i(-1,-2), Vector2i(-2,-1), Vector2i(1,-2), Vector2i(2,-1)]
const RIGHTS = {0:2, 7:1, 56:8, 63:4}
const FEN_PIECES = "kqrbnp.PNBRQK"
const FEN_RIGHTS = "KQkq"

var board := PackedInt32Array()
var turn := 1
var rights := 15
var ep := -1
var halfmove := 0
var fullmove := 1
var history: Array[Dictionary] = []
var repetitions := {}
var moves: Array[Dictionary] = []
var check := false
var winner := 0
var reason := ""
var result: String:
	get:
		if winner!=0:
			return side(winner)+" wins"
		return "" if reason.is_empty() else "Draw"


func _init(source = null, ply := -1) -> void:
	if source:
		# Playing a move replaces the board and legal moves. Only the history
		# and repetition counts are updated in place and need their own copies.
		board = source.board
		turn = source.turn
		rights = source.rights
		ep = source.ep
		halfmove = source.halfmove
		fullmove = source.fullmove
		history = source.history.duplicate()
		repetitions = source.repetitions.duplicate()
		moves = source.moves
		check = source.check
		winner = source.winner
		reason = source.reason
		if ply>=0 and ply<history.size():
			_rewind(ply)
		return
	board.resize(64)
	for file in 8:
		board[file] = RANK[file]
		board[8+file] = PAWN
		board[48+file] = -PAWN
		board[56+file] = -RANK[file]
	refresh()
	repetitions[position_key()] = 1


static func square_name(index: int) -> String:
	return "abcdefgh"[index%8] + str((index>>3) + 1)


static func uci(move: Dictionary) -> String:
	return square_name(move.src)+square_name(move.to)+LETTER[move.promote].to_lower()


func uci_history() -> PackedStringArray:
	var line := PackedStringArray()
	for entry in history:
		line.append(uci(entry.move))
	return line


func find_uci(text: String) -> Dictionary:
	for move in moves:
		if uci(move)==text:
			return move
	return {}


static func square(p: Vector2i) -> int:
	if p.x < 0 or p.x > 7 or p.y < 0 or p.y > 7:
		return -1
	return p.x + p.y*8


static func side(color: int) -> String:
	return "White" if color == 1 else "Black"


static func _fen_board(placement: String) -> PackedInt32Array:
	var ranks := placement.split("/")
	if ranks.size()!=8:
		return PackedInt32Array()
	var pieces := PackedInt32Array()
	pieces.resize(64)
	for rank in 8:
		var file := 0
		var gap := false
		for c in ranks[7-rank]:
			if c in "12345678":
				if gap:
					return PackedInt32Array()
				file += c.to_int()
				gap = true
				continue
			var piece := FEN_PIECES.find(c)-KING
			if file>=8 or piece==0 or piece < -KING or (absi(piece)==PAWN and rank in [0,7]):
				return PackedInt32Array()
			pieces[rank*8+file] = piece
			file += 1
			gap = false
		if file!=8:
			return PackedInt32Array()
	if pieces.count(KING)!=1 or pieces.count(-KING)!=1:
		return PackedInt32Array()
	return pieces


## Start a fresh game from all six FEN fields. Invalid input leaves the game untouched.
func load_fen(fen: String) -> bool:
	var fields := fen.strip_edges().split(" ",false)
	if fields.size()!=6 or fields[1] not in ["w","b"]:
		return false
	for counter in [fields[4],fields[5]]:
		if not counter.is_valid_int() or counter[0] in "+-":
			return false
	if fields[5].to_int()<1:
		return false
	var pieces := _fen_board(fields[0])
	if pieces.is_empty():
		return false
	var castling := 0
	if fields[2]!="-":
		for c in fields[2]:
			var i := FEN_RIGHTS.find(c)
			if i<0 or castling & (1<<i):
				return false
			castling |= 1<<i
		for rook in RIGHTS:
			var color := 1 if rook<8 else -1
			var king := 4 if color==1 else 60
			if castling & RIGHTS[rook] and (pieces[rook]!=color*ROOK or pieces[king]!=color*KING):
				return false
	var player := 1 if fields[1]=="w" else -1
	var target := -1
	if fields[3]!="-":
		var name := fields[3]
		if name.length()!=2 or name[0] not in "abcdefgh" or name[1]!=("6" if player==1 else "3"):
			return false
		target = "abcdefgh".find(name[0]) + (40 if player==1 else 16)
		if pieces[target] or pieces[target+player*8] or pieces[target-player*8]!=-player*PAWN:
			return false

	var previous := board
	board = pieces
	if threatened(board.find(-player*KING),player):
		board = previous
		return false
	turn = player
	rights = castling
	ep = target
	halfmove = fields[4].to_int()
	fullmove = fields[5].to_int()
	history.clear()
	refresh()
	repetitions = {position_key():1}
	return true


func position_key() -> String:
	# The first four FEN fields identify a position for both repetition and
	# the opening book, even if the moves were played in a different order.
	var placement := ""
	for rank in range(7,-1,-1):
		if rank<7:
			placement += "/"
		var empty := 0
		for file in 8:
			var piece := board[rank*8+file]
			if piece==0:
				empty += 1
				continue
			if empty:
				placement += str(empty)
				empty = 0
			placement += FEN_PIECES[piece+KING]
		if empty:
			placement += str(empty)
	var castling := ""
	for i in 4:
		if rights & (1<<i):
			castling += FEN_RIGHTS[i]
	# A nominal en passant target only changes the position if it can be used.
	var target := "-"
	if ep >= 0:
		for move in moves:
			if move.capture != move.to:
				target = square_name(ep)
				break
	return str(placement, " w " if turn==1 else " b ", castling if rights else "-", " ", target)


## Mate patterns also need the squares of all attackers. Normal move generation
## stops at the first threat and doesn't allocate a list.
func threatened(index: int, by: int, attackers = null) -> bool:
	if attackers!=null:
		attackers.clear()
	var pos := Vector2i(index%8,index>>3)
	for offset in LEAPS:
		var sq := square(pos+offset)
		if sq >= 0 and board[sq] == by*KNIGHT:
			if attackers==null:
				return true
			attackers.append(sq)
	for i in 8:
		var delta: Vector2i = RAYS[i]
		for distance in range(1,8):
			var sq := square(pos + delta*distance)
			if sq < 0:
				break
			var kind := board[sq]*by
			if kind == 0:
				continue
			var close := distance==1 and (kind==KING or (kind==PAWN and i>=4 and delta.y==-by))
			if close or kind==QUEEN or kind==(ROOK if i<4 else BISHOP):
				if attackers==null:
					return true
				attackers.append(sq)
			break
	return attackers!=null and not attackers.is_empty()


func _candidate(list: Array[Dictionary], src: int, dst: int, capture := -1, castle := -1) -> void:
	if capture < 0:
		capture = dst
	var m := {"src":src, "to":dst, "capture":capture, "captured":board[capture],
		"piece":board[src], "promote":0, "rook":castle}
	if absi(board[src]) == PAWN and dst>>3 in [0,7]:
		for kind in PROMOTIONS:
			m.promote = kind
			list.append(m.duplicate())
	else:
		list.append(m)


func _can_land(dst: int, premove: bool) -> bool:
	# An attacked friendly piece may be captured before our turn.
	return board[dst]*turn<=0 or (premove and board[dst]!=turn*KING and threatened(dst,-turn))


func _pawn_moves(list: Array[Dictionary], src: int, pos: Vector2i, premove: bool) -> void:
	var steps := 2 if pos.y == (1 if turn == 1 else 6) else 1
	for distance in range(1,steps+1):
		var forward := src + turn*8*distance
		if board[forward] and (not premove or board[forward]*turn>0):
			break
		_candidate(list,src,forward)
	for dx in [-1,1]:
		var dst := square(pos + Vector2i(dx,turn))
		if dst < 0:
			continue
		if (premove or board[dst]!=0) and _can_land(dst,premove):
			_candidate(list,src,dst)
		elif dst == ep and board[dst-turn*8] == -turn*PAWN:
			_candidate(list,src,dst,dst-turn*8)


func _castles(list: Array[Dictionary], king: int, premove: bool) -> void:
	if rights == 0 or king != (4 if turn==1 else 60) or (not premove and threatened(king,-turn)):
		return
	for dir in [-1,1]:
		var rook: int = king + (3 if dir==1 else -4)
		if not (rights & RIGHTS[rook]) or board[rook] != turn*ROOK:
			continue
		if board[king+dir] or board[king+dir*2] or (dir == -1 and board[king-3]):
			continue
		if premove or not threatened(king+dir,-turn):
			_candidate(list,king,king+dir*2,-1,rook)


func _candidates(premove: bool) -> Array[Dictionary]:
	var pseudo: Array[Dictionary] = []
	for src in 64:
		var kind := board[src]*turn
		if kind <= 0:
			continue
		var pos := Vector2i(src%8,src>>3)
		if kind == PAWN:
			_pawn_moves(pseudo,src,pos,premove)
			continue
		if kind == KING:
			_castles(pseudo,src,premove)
		var steps := 1 if kind in [KING, KNIGHT] else 7
		for i in 8:
			if (kind == ROOK and i >= 4) or (kind == BISHOP and i < 4):
				continue
			var delta: Vector2i = LEAPS[i] if kind == KNIGHT else RAYS[i]
			var can_move_away := premove
			for d in range(1,steps+1):
				var dst := square(pos + delta*d)
				if dst < 0 or not _can_land(dst,premove):
					break
				_candidate(pseudo,src,dst)
				if board[dst] != 0:
					if not can_move_away or board[dst]*turn>0:
						break
					# Just one enemy piece can vacate this line before our turn.
					can_move_away = false
	return pseudo


# The opponent still has a move. Checks and pawn captures can change before
# this side gets to play, so these candidates are only for planning.
func premove_candidates() -> Array[Dictionary]:
	return _candidates(true)


func legal_moves() -> Array[Dictionary]:
	var king := board.find(turn*KING)
	var legal: Array[Dictionary] = []
	for move in _candidates(false):
		var previous := board
		_place(move)
		if not threatened(move.to if move.src == king else king, -turn):
			legal.append(move)
		board = previous
	return legal


func _place(m: Dictionary) -> void:
	board = board.duplicate()
	board[m.src] = 0
	board[m.capture] = 0
	board[m.to] = turn*m.promote if m.promote else m.piece
	if m.rook >= 0:
		board[m.rook] = 0
		board[(m.src+m.to)>>1] = turn*ROOK


func advance(m: Dictionary) -> void:
	_place(m)
	rights &= ~(RIGHTS.get(m.src,0) | RIGHTS.get(m.to,0))
	if absi(m.piece) == KING:
		rights &= 12 if turn == 1 else 3
	ep = (m.src+m.to)>>1 if absi(m.piece) == PAWN and absi(m.to-m.src)==16 else -1
	halfmove = 0 if m.captured or absi(m.piece)==PAWN else halfmove+1
	if turn==-1:
		fullmove += 1
	turn = -turn


func _notation(m: Dictionary) -> String:
	if m.rook >= 0:
		return "O-O" if m.to > m.src else "O-O-O"
	var tag: String = LETTER[absi(m.piece)]
	var file := square_name(m.src)[0]
	if absi(m.piece)==PAWN:
		if m.captured:
			tag = file
	else:
		var ambiguous := false
		var same_rank := false
		var same_file := false
		for other in moves:
			if other.src != m.src and other.piece == m.piece and other.to == m.to:
				ambiguous = true
				same_rank = same_rank or (other.src>>3 == m.src>>3)
				same_file = same_file or (other.src%8 == m.src%8)
		if ambiguous:
			if not same_file or same_rank:
				tag += file
			if same_file:
				tag += square_name(m.src)[1]
	if m.captured:
		tag += "x"
	tag += square_name(m.to)
	if m.promote:
		tag += "=" + LETTER[m.promote]
	return tag


func play(move: Dictionary) -> bool:
	if result != "" or not moves.has(move):
		return false
	history.append({"board":board,"turn":turn,"check":check,"ep":ep,"rights":rights,"clock":halfmove,
		"fullmove":fullmove,"move":move,"san":_notation(move),"forced":moves.size()==1})
	advance(move)
	refresh()
	if check:
		history.back().san += "#" if moves.is_empty() else "+"
	var key := position_key()
	history.back().position_after = key
	repetitions[key] = repetitions.get(key,0)+1
	if result.is_empty() and repetitions[key] >= 3:
		reason = "Threefold repetition"
	return true


func undo() -> void:
	if not history.is_empty():
		_rewind(history.size()-1)


func _rewind(ply: int) -> void:
	# A history search only needs legal moves for the position it will analyze.
	var prev := history[ply]
	for i in range(ply,history.size()):
		repetitions[history[i].position_after] -= 1
	history.resize(ply)
	turn = prev.turn
	board = prev.board
	ep = prev.ep
	rights = prev.rights
	halfmove = prev.clock
	fullmove = prev.fullmove
	refresh()


func refresh() -> void:
	check = threatened(board.find(turn*KING),-turn)
	moves = legal_moves()
	winner = 0
	reason = ""
	if moves.is_empty():
		winner = -turn if check else 0
		reason = "Checkmate" if check else "Stalemate"
	elif not _has_mating_material(1) and not _has_mating_material(-1):
		reason = "Insufficient material"
	elif halfmove >= 100:
		reason = "Fifty-move rule"


func resign(player: int) -> void:
	if result.is_empty():
		winner = -player
		reason = "Resignation"


func timeout() -> void:
	if not result.is_empty():
		return
	if _has_mating_material(-turn):
		winner = -turn
		reason = "Time expired"
	else:
		reason = "Time · No mating material"


func _has_mating_material(team: int) -> bool:
	for piece in [PAWN,ROOK,QUEEN]:
		if board.has(team*piece):
			return true
	# A lone minor can sometimes mate with help from the opponent's pieces.
	if board.has(team*KNIGHT):
		return board.count(team*KNIGHT)>1 or board.has(team*BISHOP) or board.has(-team*ROOK) \
			or board.has(-team*PAWN) or board.has(-team*KNIGHT) or board.has(-team*BISHOP)
	if not board.has(team*BISHOP):
		return false
	if board.has(-team*PAWN) or board.has(-team*KNIGHT):
		return true
	var colors := 0
	for i in 64:
		if absi(board[i])==BISHOP:
			colors |= 1 << ((i+(i>>3))%2)
	return colors==3

