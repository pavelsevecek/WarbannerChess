extends SceneTree

const Chess = preload("res://game/chess.gd")
const OpeningBook = preload("res://game/opening_book.gd")
const Sacrifice = preload("res://game/sacrifice.gd")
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
				var index := state.history.size()-1
				var standard := id!="wayward_queen" or index<2
				verify(OpeningBook.is_book_move(state,index)==standard,id+" book grade for "+uci+" in "+variation)
			if state.reason=="Checkmate":
				verify(state.winner==opening.side and replies<=5,id+" delivers mate during the opening")
				continue
			verify(replies==5 and state.turn!=opening.side,id+" ends after five computer moves")
			state.play(state.moves[0])
			verify(OpeningBook.reply(state,id).is_empty(),id+" releases the next turn")
			if state.history.size()>10:
				verify(not OpeningBook.is_book_move(state,10),id+" ends book grading after five moves")
	verify(OpeningBook.preview("ruy_lopez")=="1. e4 e5   2. Nf3 Nc6   3. Bb5 a6   4. Ba4 Nf6   5. O-O",
		"preview includes move numbers and castling")
	var state := Chess.new()
	line(state,"d2d4")
	for id in ["sicilian","","unknown"]:
		verify(OpeningBook.reply(state,id).is_empty(),"no forced reply to d4 for "+id)
	state = Chess.new()
	line(state,"e2e4 e7e5 e1e2 b8c6")
	verify(OpeningBook.is_book_move(state,0) and OpeningBook.is_book_move(state,1),
		"review keeps the standard moves before a deviation")
	verify(not OpeningBook.is_book_move(state,2) and not OpeningBook.is_book_move(state,3),
		"the Bongcloud and a normal reply to it are out of book")
	state.undo()
	state.undo()
	line(state,"g1f3 b8c6")
	verify(OpeningBook.is_book_move(state,3),"undoing a deviation restores the book line")


func test_sacrifices() -> void:
	var state := Chess.new()
	# Opera Game, 16.Qb8+ Nxb8 17.Rd8#. The material offer is real
	# even though accepting it allows mate on a different square.
	line(state,"e2e4 e7e5 g1f3 d7d6 d2d4 c8g4 d4e5 g4f3 d1f3 d6e5 f1c4 g8f6 f3b3 d8e7 b1c3 c7c6 c1g5 b7b5")
	line(state,"c3b5 c6b5 c4b5 b8d7 e1c1 a8d8 d1d7 d8d7 h1d1 e7e6 b5d7 f6d7")
	var key := state.position_key()
	verify(Sacrifice.is_sacrifice(state,state.find_uci("b3b8")),"queen offer before the forced mate")
	verify(state.position_key()==key and state.history.size()==30,"exchange analysis leaves the game intact")
	line(state,"b3b8 d7b8")
	verify(not Sacrifice.is_sacrifice(state,state.find_uci("d1d8")),"the mating move offers no capture")

	state = Chess.new()
	line(state,"e2e4 e7e5 b1c3 f8c5 a2a3")
	verify(Sacrifice.is_sacrifice(state,state.find_uci("c5f2")),"Black offers a bishop for a pawn")
	for example in [
		["4k3/2p5/3b4/8/8/8/8/3RK3","d1d6",true,"rook for a bishop"],
		["4k3/2p5/3n4/8/8/6B1/8/4K3","g3d6",false,"bishop for a knight"],
		["3rk3/8/3q4/8/8/8/3Q4/4K3","d2d6",false,"queen trade"],
		["4k3/8/5n2/8/1N2B3/8/8/K7","b4d5",false,"defended knight can be exchanged evenly"],
		["7k/8/8/8/4n3/8/1K6/1N6","b1c3",false,"the king defends the last knight in an even exchange"],
		["4r2k/8/5n2/8/1N2B3/8/8/4K3","b4d5",true,"a pinned bishop cannot recapture"],
		["3rk3/8/5n2/8/1N2B3/8/8/K7","b4d5",true,"Nxd5 Bxd5 Rxd5 still wins material"],
		["4k3/8/4b3/3B4/2P5/8/8/K7","c4c5",true,"a pawn move leaves its bishop undefended"],
		["4k3/8/4b3/3B4/8/8/P7/K7","a2a3",false,"bishop was already hanging"],
		["4k3/8/4b3/3B4/8/8/P7/K7","d5c4",false,"moving an already hanging bishop"],
		["4k3/4p3/8/1N6/8/8/8/K3R3","b5d6",false,"a pinned pawn cannot take the knight"],
		["1r2k3/P7/8/8/8/8/8/7K","a7a8q",false,"losing a newly promoted queen costs one pawn"],
		["7k/8/8/1B6/8/8/K5p1/5r2","b5f1",true,"recapturing pawn promotes to a queen"],
	]:
		state = position(example[0])
		var move := state.find_uci(example[1])
		verify(not move.is_empty() and Sacrifice.is_sacrifice(state,move)==example[2],example[3])


func test_material_loss() -> void:
	for example in [
		["4k3/8/3q4/8/8/8/3Q4/3RK3",false,"Qxd4 Rxd4 trades queens"],
		["4k3/8/3r4/8/8/8/3Q4/3RK3",true,"Rxd4 Rxd4 wins four pawns of material"],
		["4k3/8/3r4/8/3p4/8/3Q4/3RK3",false,"count the pawn taken by Qxd4 before the exchange"],
	]:
		var state := position(example[0])
		var move := state.find_uci("d2d4")
		verify(state.play(move) and Sacrifice.loses_material(state,move,4)==example[1],example[2])


func _init() -> void:
	test_fen()
	test_opening_book()
	test_sacrifices()
	test_material_loss()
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

