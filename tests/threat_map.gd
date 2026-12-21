extends SceneTree

const Chess = preload("res://game/chess.gd")
const ThreatMap = preload("res://game/threat_map.gd")
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func sq(name: String) -> int:
	return "abcdefgh".find(name[0])+(name[1].to_int()-1)*8


func position(placement: String, fields := "w - - 0 1") -> Chess:
	var game := Chess.new()
	verify(game.load_fen(placement+" "+fields),"load "+placement)
	return game


func play(game: Chess, line: String) -> void:
	for uci in line.split(" "):
		verify(game.play(game.find_uci(uci)),uci)


func test_control() -> void:
	var threats := ThreatMap.new(Chess.new(),0,1)
	verify(threats.flags.size()==64 and threats.attackers.size()==64 and threats.defenders.size()==64,
		"inspect every square")
	verify(threats.flags[sq("d6")]==ThreatMap.COVERED and threats.attackers[sq("d6")].size()==2
		and sq("c7") in threats.attackers[sq("d6")] and sq("e7") in threats.attackers[sq("d6")],
		"pawns control empty diagonals")
	verify(threats.flags[sq("e7")]==ThreatMap.COVERED and threats.attackers[sq("e7")].size()==4,
		"enemy guards include the king, knight and both sliders")
	verify(threats.defenders[sq("d3")].size()==2 and sq("d1") not in threats.defenders[sq("d3")],
		"the queen cannot defend through a pawn")
	var game := position("k2r4/8/8/8/3R4/8/8/K7")
	var loose := ThreatMap.COVERED|ThreatMap.ATTACKED|ThreatMap.LOOSE
	threats = ThreatMap.new(game,0,1)
	verify(threats.flags[sq("d4")]==loose and threats.flags[sq("a1")]==0,
		"an undefended rook is loose, an undefended king is not")
	threats = ThreatMap.new(game,0,-1)
	verify(threats.flags[sq("d8")]==loose and threats.attackers[sq("d8")]==[sq("d4")]
		and threats.defenders[sq("d4")]==[sq("d8")],"Black's perspective is independent of the turn")


func test_pins() -> void:
	var game := position("k3r3/8/8/8/1b6/2B5/4N3/4K3")
	var threats := ThreatMap.new(game,0,1)
	verify(threats.pinners=={sq("e2"):sq("e8"),sq("c3"):sq("b4")}
		and threats.flags[sq("c3")]&ThreatMap.PINNED and threats.flags[sq("e2")]&ThreatMap.PINNED,
		"find both file and diagonal pins")
	verify(sq("e2") in threats.defenders[sq("c3")],"pinned pieces still control squares geometrically")
	game = position("k3r3/8/8/8/1b6/4P3/4N3/4K3")
	threats = ThreatMap.new(game,0,1)
	verify(threats.flags[sq("e1")]==(ThreatMap.COVERED|ThreatMap.ATTACKED) and threats.pinners.is_empty(),
		"an existing check and two blockers do not cause a pin")
	game = position("4k3/4r3/8/8/8/8/8/K3Q3","b - - 0 1")
	threats = ThreatMap.new(game,0,-1)
	verify(threats.pinners.get(sq("e7"))==sq("e1"),"a rook pinned by a queen can still move along the pin")


func test_changes() -> void:
	var game := Chess.new()
	play(game,"d2d4 e7e5 d4e5")
	var history := game.history.duplicate(true)
	var key := game.position_key()
	var threats := ThreatMap.new(game,2,1)
	verify(threats.attackers[sq("d4")]==[sq("e5")] and threats.flags[sq("d4")]&ThreatMap.NEW_ATTACK,
		"review compares the displayed position with the previous ply")
	threats = ThreatMap.new(game,2,-1)
	verify(threats.flags[sq("e5")]&ThreatMap.ATTACKED and (threats.flags[sq("e5")]&ThreatMap.NEW_ATTACK)==0,
		"moving into danger on one's own turn is not a new opponent attack")
	verify(game.history==history and game.position_key()==key,"review preserves the live game and all snapshots")
	game = position("k2r4/8/8/8/3R4/8/8/K7","b - - 0 1")
	play(game,"d8d6")
	threats = ThreatMap.new(game,1,1)
	verify(threats.attackers[sq("d4")]==[sq("d6")] and (threats.flags[sq("d4")]&ThreatMap.NEW_ATTACK)==0,
		"a relocated attacker targeting the same piece is not new")
	game = position("k2r2n1/8/8/3R4/8/8/8/K7","b - - 0 1")
	play(game,"g8f6")
	threats = ThreatMap.new(game,1,1)
	verify(threats.attackers[sq("d5")].size()==2 and threats.flags[sq("d5")]&ThreatMap.NEW_ATTACK,
		"an extra attacker on an already attacked piece")
	game = position("k2r4/8/3r4/8/3R4/8/8/K7","b - - 0 1")
	play(game,"d6a6")
	threats = ThreatMap.new(game,1,1)
	verify(threats.attackers[sq("d4")]==[sq("d8")] and threats.flags[sq("d4")]&ThreatMap.NEW_ATTACK
		and threats.flags[sq("a1")]&ThreatMap.NEW_ATTACK,"discovered attack replaces a rook and gives check")
	game = position("4k2r/8/8/8/5N2/8/8/K7","b k - 0 1")
	play(game,"e8g8")
	threats = ThreatMap.new(game,1,1)
	verify(threats.attackers[sq("f4")]==[sq("f8")] and threats.flags[sq("f4")]&ThreatMap.NEW_ATTACK,
		"castling brings a rook into play")


func test_en_passant() -> void:
	var game := position("k7/8/8/8/r2pP2R/8/8/7K","b - e3 0 5")
	var threats := ThreatMap.new(game,0,1)
	verify(threats.attackers[sq("e4")]==[sq("d4")] and threats.flags[sq("e4")]==ThreatMap.ATTACKED
		and threats.flags[sq("e3")]==ThreatMap.COVERED,"en passant capture and landing squares are distinct")
	play(game,"d4e3")
	threats = ThreatMap.new(game,1,1)
	verify(threats.attackers[sq("h4")]==[sq("a4")] and threats.flags[sq("h4")]&ThreatMap.NEW_ATTACK,
		"en passant discovers a rook attack")
	game = position("8/8/8/8/k2pP2R/8/8/K7","b - e3 0 5")
	threats = ThreatMap.new(game,0,1)
	verify(threats.attackers[sq("e4")].is_empty(),"an illegal en passant capture is not a threat")


func _initialize() -> void:
	test_control()
	test_pins()
	test_changes()
	test_en_passant()
	print("Threat map: ",failures," failures")
	quit(failures)
