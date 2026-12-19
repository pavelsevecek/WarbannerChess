extends SceneTree

const Chess = preload("res://game/chess.gd")
const OpeningBook = preload("res://game/opening_book.gd")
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


func position(placement: String, fields := "w - - 0 1") -> Chess:
	var state := Chess.new()
	verify(state.load_fen(placement+" "+fields),"load "+placement)
	return state


func line(state: Chess, text: String) -> void:
	for uci in text.split(" "):
		verify(state.play(state.find_uci(uci)),uci)


func test_fen() -> void:
	var state := Chess.new()
	line(state,"f2f3 e7e5 g2g4 d8h4")
	var puzzle := "q3k1nr/1pp1nQpp/3p4/1P2p3/4P3/B1PP1b2/B5PP/5K2 b k -"
	verify(state.load_fen(puzzle+" 0 17"),"load Lichess puzzle 00sHx")
	verify(state.history.is_empty() and state.repetitions=={puzzle:1} and state.check
		and state.result.is_empty() and state.turn==-1,"FEN resets history and result")
	line(state,"e8d7 a2e6 d7d8 f7f8")
	verify(state.reason=="Checkmate" and state.fullmove==19,"solve from a black-to-move FEN")
	var start := Chess.new(state,0)
	verify(start.position_key()==puzzle and start.fullmove==17,"rewind to FEN")
	state = position("r3k2r/8/8/8/8/8/8/R3K2R","b Kq - 17 32")
	verify(state.find_uci("e8g8").is_empty(),"FEN forbids castling without rights")
	line(state,"e8c8")
	verify(state.rights==1 and state.halfmove==18 and state.fullmove==33,"castle from FEN")
	state.undo()
	verify(state.rights==9 and state.halfmove==17 and state.fullmove==32,"restore FEN counters")
	state = position("k7/8/8/8/3pP3/8/8/K7","b - e3 0 5")
	line(state,"d4e3")
	verify(state.board[28]==0,"en passant from FEN")
	var before := state.position_key()
	for fen in ["", "k7/8/8/8/8/8/8/K7 w - -", "k7/8/8/8/8/8/8/K8 w - - 0 1",
			"k7/8/8/8/8/8/8/X6K w - - 0 1", "k7/8/8/8/8/8/8/8 w - - 0 1",
			"k6P/8/8/8/8/8/8/K7 w - - 0 1", "8/8/8/8/8/8/k7/K7 w - - 0 1",
			"k7/8/8/8/8/8/8/K7 x - - 0 1", "k7/8/8/8/8/8/8/K7 w K - 0 1",
			"k7/8/8/8/8/8/8/K7 w - d6 0 1", "k7/8/8/8/8/8/8/K7 w - - -1 1",
			"k7/8/8/8/8/8/8/K7 w - - 0 0"]:
		verify(not state.load_fen(fen),"reject bad FEN "+fen)
	verify(state.position_key()==before and state.history.size()==1
		and state.repetitions[before]==1,"failed FEN load preserves the game")


func test_opening_book() -> void:
	for id: String in OpeningBook.OPENINGS:
		var opening: Dictionary = OpeningBook.OPENINGS[id]
		for variation: String in opening.lines:
			var state := Chess.new()
			var replies := 0
			for uci in variation.split(" "):
				var move := state.find_uci(uci)
				var reply := OpeningBook.reply(state,id)
				if state.turn==opening.side:
					verify(reply==move,id+" replies "+uci+" in "+variation)
					replies += 1
				else:
					verify(reply.is_empty(),id+" never plays for the human")
				verify(state.play(move),"legal "+id+" move "+uci)
			if state.reason=="Checkmate":
				verify(state.winner==opening.side and replies<=5,id+" delivers mate during the opening")
				continue
			verify(replies==5 and state.turn!=opening.side,id+" ends after five computer moves")
			state.play(state.moves[0])
			verify(OpeningBook.reply(state,id).is_empty(),id+" releases the next turn")
	verify(OpeningBook.preview("ruy_lopez")=="1. e4 e5   2. Nf3 Nc6   3. Bb5 a6   4. Ba4 Nf6   5. O-O",
		"preview includes move numbers and castling")
	var state := Chess.new()
	line(state,"d2d4")
	for id in ["sicilian","","unknown"]:
		verify(OpeningBook.reply(state,id).is_empty(),"no forced reply to d4 for "+id)


func _init() -> void:
	test_fen()
	test_opening_book()
	var state := Chess.new()
	verify(state.position_key()=="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -","opening position key")
	verify(perft(state,3)==8902,"initial perft(3)")
	var kiwi := position("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R","w KQkq - 0 1")
	verify(perft(kiwi,2)==2039,"Kiwipete perft(2)")
	line(state,"e2e4 a7a5 e4e5 d7d5 e5d6")
	verify(state.board[35]==0 and state.history.back().san=="exd6","en passant")
	state.undo()
	verify(state.ep==43 and state.board[35]==-1,"undo restores en passant")
	verify(state.position_key().ends_with(" w KQkq d6"),"position includes legal en passant")
	state = position("k7/8/8/r4pPK/8/8/8/8","w - f6 0 1")
	verify(state.find_uci("g5f6").is_empty(),"en passant cannot expose own king")
	verify(state.position_key().ends_with(" w - -"),"position ignores pinned en passant")
	state = position("r3k2r/8/8/8/8/8/8/R3K2R","w KQkq - 0 1")
	line(state,"e1c1")
	verify(state.board[3]==4 and state.history.back().san=="O-O-O","castling")
	verify(state.position_key().ends_with(" b kq -"),"position reflects lost castling rights")
	state.undo()
	verify(not state.find_uci("e1g1").is_empty(),"castling rights restored")
	state = position("5rk1/8/8/8/8/8/8/4K2R","w K - 0 1")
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
	var reviewed := Chess.new(state,3)
	verify(reviewed.result.is_empty() and reviewed.uci_history()=="g1f3 g8f6 f3g1".split(" "),
		"history search starts before the selected move")
	line(reviewed,"f6g8")
	verify(reviewed.result.is_empty() and reviewed.repetitions[reviewed.position_key()]==2
		and state.repetitions[state.position_key()]==3,"review counts only repetitions up to the selected move")
	state.undo()
	verify(state.result.is_empty(),"undo repetition")
	var preview := Chess.new(state)
	line(preview,"f6g8")
	verify(preview.reason=="Threefold repetition","preview recognizes a game-ending reply")
	verify(state.history.size()==7 and state.repetitions[preview.position_key()]==2 and state.turn==-1,
		"preview leaves the live game and repetition counts unchanged")
	verify(position("K7/8/1qk5/8/8/8/8/8").reason=="Stalemate","stalemate")
	verify(position("k7/8/8/8/8/3B4/8/K7").reason=="Insufficient material","dead position")
	verify(position("k1b5/8/8/8/8/3B4/8/K7").result=="Draw","same-color bishops")
	state = position("k1b5/8/8/8/8/2B5/8/K7")
	state.timeout()
	verify(state.result=="Black wins","opposite-color bishops can mate on timeout")
	state = position("kn6/8/8/8/8/8/8/K5Q1")
	state.timeout()
	verify(state.result=="Draw","lone knight cannot mate a king and queen")
	state = position("kn6/8/8/8/8/8/8/K5R1")
	state.timeout()
	verify(state.result=="Black wins","opposing rook can help a knight deliver mate")
	state = position("k7/8/8/8/8/8/8/K5R1")
	state.halfmove = 99
	line(state,"g1g2")
	verify(state.reason=="Fifty-move rule","fifty moves")
	state.undo()
	verify(state.halfmove==99 and state.result.is_empty(),"restore clock")
	print("Chess rules: ",failures," failures")
	quit(failures)

