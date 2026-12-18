extends SceneTree

const Chess = preload("res://game/chess.gd")
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func perft(state: Chess, depth: int) -> int:
	var moves := state.legal_moves()
	if depth == 1:
		return moves.size()
	var total := 0
	for m in moves:
		var child := Chess.new()
		child.board = state.board
		child.rights = state.rights
		child.turn = state.turn
		child.ep = state.ep
		child.advance(m)
		total += perft(child,depth-1)
	return total


func position(fen: String) -> Chess:
	var state := Chess.new()
	state.board.fill(0)
	var pos := 56
	for c in fen:
		if c == "/":
			pos -= 16
		elif c.is_valid_int():
			pos += c.to_int()
		else:
			state.board[pos] = ("pnbrqk".find(c.to_lower())+1)*(1 if c==c.to_upper() else -1)
			pos += 1
	state.refresh()
	return state


func line(state: Chess, text: String) -> void:
	for uci in text.split(" "):
		verify(state.play(state.find_uci(uci)),uci)


func _init() -> void:
	var state := Chess.new()
	verify(perft(state,3)==8902,"initial perft(3)")
	var kiwi := position("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R")
	verify(perft(kiwi,2)==2039,"Kiwipete perft(2)")
	line(state,"e2e4 a7a5 e4e5 d7d5 e5d6")
	verify(state.board[35]==0 and state.history.back().san=="exd6","en passant")
	state.undo()
	verify(state.ep==43 and state.board[35]==-1,"undo restores en passant")
	state = position("k7/8/8/r4pPK/8/8/8/8")
	state.ep = 45
	state.refresh()
	verify(state.find_uci("g5f6").is_empty(),"en passant cannot expose own king")
	state = position("4k3/8/8/8/8/8/8/R3K2R")
	line(state,"e1c1")
	verify(state.board[3]==4 and state.history.back().san=="O-O-O","castling")
	state.undo()
	verify(not state.find_uci("e1g1").is_empty(),"castling rights restored")
	state = position("5rk1/8/8/8/8/8/8/4K2R")
	verify(state.find_uci("e1g1").is_empty(),"cannot castle through check")
	state = position("7k/P7/8/8/8/8/8/4K3")
	for p in ["n","r","b","q"]:
		line(state,"a7a8"+p)
		verify(Chess.LETTER[state.board[56]]==p.to_upper(),"promote "+p)
		state.undo()
	state = Chess.new()
	line(state,"f2f3 e7e5 g2g4 d8h4")
	verify(state.result=="Black wins" and state.history.back().san=="Qh4#","mate")
	state.undo()
	verify(state.result.is_empty() and state.turn==-1,"undo mate")
	state = Chess.new()
	line(state,"g1f3 g8f6 f3g1 f6g8 g1f3 g8f6 f3g1 f6g8")
	verify(state.reason=="Threefold repetition","repetition")
	state.undo()
	verify(state.result.is_empty(),"undo repetition")
	verify(position("K7/8/1qk5/8/8/8/8/8").reason=="Stalemate","stalemate")
	verify(position("k7/8/8/8/8/3B4/8/K7").reason=="Insufficient material","dead position")
	state = position("k7/8/8/8/8/8/8/K5R1")
	state.halfmove = 99
	line(state,"g1g2")
	verify(state.reason=="Fifty-move rule","fifty moves")
	state.undo()
	verify(state.halfmove==99 and state.result.is_empty(),"restore clock")
	print("Chess rules: ",failures," failures")
	quit(failures)

