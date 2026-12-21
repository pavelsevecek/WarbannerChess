extends RefCounted
## One non-blocking UCI session for opponent moves, player hints and move reviews.

const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const OpeningBook = preload("res://game/opening_book.gd")
const Sacrifice = preload("res://game/sacrifice.gd")
const ARCHIVE = "res://bundle/stockfish-19.zip"
const ARCHIVE_SHA256 = "3c8bf1f9ea66a09350a40df4f632288285ac206d99f33ab5842c408fc30b48a7"
const ENGINE_SHA256 = "45bc8e4969147db9c2eb533810637994619bff0eacc81ccfd9854394901bcbd0"
const CACHE = "user://stockfish-19/"
const MIN_ELO = 1320
const CAMPAIGN_MIN_ELO = 400
const CAMPAIGN_MAX_ELO = 2500
# Keep the move probabilities at a given Elo independent of the campaign range.
const RANDOM_PLAY_ELO = 200
const MAJOR_LOSS = 4 # A rook for a pawn, or worse.
const HINT = {"ms":1000}
const REVIEW = {"ms":300}
const MATE_SCORE = 100000
const BRILLIANT = "Brilliant"
const BEST = "Best"
const BOOK = "Book"
const FORCED = "Forced"
const GOOD = "Good"
const MISTAKE = "Mistake"
const BLUNDER = "Blunder"
const GRADES = [BRILLIANT, BEST, BOOK, FORCED, GOOD, MISTAKE, BLUNDER]
const WINNING_CP = 300
const PUZZLE_GAP := 150 # Minimum lead over the second-best legal move, in centipawns.
const UNAVAILABLE = "Review unavailable"
const LEVELS = [
	{"name":"Easy", "elo":800, "candidates":48},
	{"name":"Normal", "elo":1200, "candidates":5},
	{"name":"Hard", "elo":1600, "ms":650},
	{"name":"Expert", "elo":2000, "ms":1200},
]
enum State { OFF, UCI, READY, IDLE, SEARCHING }

var error := ""
var path := ""
var score: Variant = null
var loss_cp := 0
var gap_cp := 0
var reply_uci := ""
var _state := State.OFF
var _level := {}
var _alternatives := PackedStringArray()
var _random_move := false
var _rechecking := false
var _process_info := {}
var _pipe: FileAccess
var _buffer := ""
var _deadline := 0
var _search_ms := 0
var _review_deadline := 0
var _best_score: Variant = null
var _best_move := {}
var _comparison := {}


static func campaign_level(elo: int) -> Dictionary:
	elo = clampi(elo,CAMPAIGN_MIN_ELO,CAMPAIGN_MAX_ELO)
	var level := {"elo":elo, "take_mate":true}
	# Anchor the curve to the four regular opponents. Below Stockfish's
	# minimum, shrink the depth-one pool towards its four-move skill floor.
	var easy := LEVELS[0]
	var normal := LEVELS[1]
	if elo<MIN_ELO:
		# Prefer taking back before the random roll, which becomes rarer with Elo.
		level.recapture_chance = remap(elo,RANDOM_PLAY_ELO,MIN_ELO,.35,.90)
	if elo<easy.elo:
		# A wider pool alone cannot help when Easy already considers every move.
		level.candidates = easy.candidates
		level.random_chance = remap(elo,RANDOM_PLAY_ELO,easy.elo,1.,0.)
	elif elo<normal.elo:
		# Reduce the pool proportionally so it falls below common legal move counts early.
		var fraction := inverse_lerp(easy.elo,normal.elo,elo)
		var candidates: float = easy.candidates*pow(float(normal.candidates)/easy.candidates,fraction)
		level.candidates = roundi(candidates)
	elif elo<MIN_ELO:
		level.candidates = roundi(remap(elo,normal.elo,MIN_ELO,normal.candidates,4))
	else:
		var hard := LEVELS[2]
		var expert := LEVELS[3]
		level.ms = roundi(remap(elo,hard.elo,expert.elo,hard.ms,expert.ms))
	return level


# Reveal an intact copy of the official distribution without starting the engine.
static func source_archive() -> String:
	var path := ProjectSettings.globalize_path(CACHE+ARCHIVE.get_file())
	if FileAccess.file_exists(path):
		return path if FileAccess.get_sha256(path)==ARCHIVE_SHA256 else ""
	if DirAccess.make_dir_recursive_absolute(path.get_base_dir())!=OK:
		return ""
	var temp := path+".%d.tmp" % OS.get_process_id()
	if DirAccess.copy_absolute(ARCHIVE,temp)==OK and FileAccess.get_sha256(temp)==ARCHIVE_SHA256:
		if DirAccess.rename_absolute(temp,path)==OK:
			return path
	DirAccess.remove_absolute(temp)
	return ""


static func executable() -> String:
	var override := OS.get_environment("STOCKFISH_PATH")
	if not override.is_empty():
		return override if FileAccess.file_exists(override) else ""
	if OS.has_feature("editor"):
		var name := "stockfish.exe" if OS.has_feature("windows") else "stockfish"
		var built := ProjectSettings.globalize_path("res://third_party/stockfish/src/"+name)
		if FileAccess.file_exists(built):
			return built
	if not OS.has_feature("windows") or not OS.has_feature("x86_64") or not FileAccess.file_exists(ARCHIVE):
		return ""
	# Windows needs a real path to launch an executable stored in the game pack.
	var cached := ProjectSettings.globalize_path(CACHE+"stockfish.exe")
	if FileAccess.file_exists(cached) and FileAccess.get_sha256(cached)==ENGINE_SHA256:
		return cached
	return cached if _unpack(cached) else ""


static func _unpack(cached: String) -> bool:
	if FileAccess.get_sha256(ARCHIVE)!=ARCHIVE_SHA256:
		return false
	var zip := ZIPReader.new()
	if zip.open(ARCHIVE)!=OK or DirAccess.make_dir_recursive_absolute(cached.get_base_dir())!=OK:
		return false
	var temp := cached+".%d.tmp" % OS.get_process_id()
	var files := {"Copying.txt":CACHE+"Copying.txt", "AUTHORS":CACHE+"AUTHORS",
		"README.md":CACHE+"README.md", "stockfish-windows-x86-64-universal.exe":temp}
	for file in files:
		var output := FileAccess.open(files[file],FileAccess.WRITE)
		if not output or not output.store_buffer(zip.read_file("stockfish/"+file)):
			return false
		output.close()
	zip.close()
	if FileAccess.get_sha256(temp)==ENGINE_SHA256 and DirAccess.rename_absolute(temp,cached)==OK:
		return true
	DirAccess.remove_absolute(temp)
	return false


func close() -> void:
	if not _process_info.is_empty() and OS.is_process_running(_process_info.pid):
		if error.is_empty():
			_pipe.store_line("quit")
		else:
			OS.kill(_process_info.pid)
	_process_info.clear()
	_pipe = null
	_buffer = ""
	_state = State.OFF
	_review_deadline = 0
	_best_score = null
	_best_move = {}
	_comparison = {}
	score = null
	loss_cp = 0
	gap_cp = 0
	reply_uci = ""
	error = ""


func _send(command: String) -> void:
	_pipe.store_line(command)
	if _pipe.get_error()!=OK:
		error = "Could not send a command to Stockfish."
	_deadline = Time.get_ticks_msec()+10000


func _set_strength(level: Dictionary) -> void:
	if level.has("elo"):
		_send("setoption name UCI_LimitStrength value true")
		_send("setoption name UCI_Elo value %d" % maxi(MIN_ELO,level.elo))
	else:
		_send("setoption name UCI_LimitStrength value false")
	_send("setoption name MultiPV value %d" % level.get("candidates",1))


func _configure(level: Dictionary) -> void:
	_level = level
	_set_strength(level)
	_send("ucinewgame")
	_send("isready")
	_state = State.READY


static func instant_grade(game: Chess, index: int) -> String:
	if game.history[index].forced:
		return FORCED
	return BOOK if OpeningBook.is_book_move(game,index) else ""


static func grade(best: int, played: int) -> String:
	# Both searches start on the player's turn. Scores are in centipawns.
	var loss := best-played
	return BLUNDER if loss>=200 else (MISTAKE if loss>=100 else GOOD)


static func brilliant_candidate(game: Chess, move: Dictionary, best: int, played: int) -> bool:
	return played>=-50 and best-played<=20 and Sacrifice.is_sacrifice(game,move)


func _finish_grade(result: String) -> String:
	_best_move = {}
	_comparison = {}
	_best_score = null
	_review_deadline = 0
	return result


# Excluding the best move lets Stockfish search for the strongest runner-up.
# Keep the original move's grade, evaluation and reply through this optional search.
func _compare_alternatives(game: Chess, result: String) -> String:
	var alternatives := PackedStringArray()
	for other in game.moves:
		if other!=_best_move:
			alternatives.append(Chess.uci(other))
	_comparison = {"moves":" ".join(alternatives), "grade":result, "score":score,
		"loss":loss_cp, "reply":reply_uci}
	return ""


func _finish_comparison(saved: Dictionary) -> String:
	score = saved.score
	loss_cp = saved.loss
	reply_uci = saved.reply
	return _finish_grade(saved.grade)


# Only a completed full-strength hint can replace the unrestricted search.
# Short clocks can cut a hint below the normal review budget.
func review_hint(move: Dictionary) -> Dictionary:
	if _state!=State.IDLE or _level!=HINT or _search_ms<REVIEW.ms or score==null or move.is_empty():
		return {}
	return {"move":move, "score":score}


# A second search scores either the played move or, for a winning sacrifice,
# the best alternative. Both searches start on the mover's turn.
func poll_grade(game: Chess, move: Dictionary, hint := {}, check_puzzle := false) -> String:
	var choice := {}
	if _review_deadline==0:
		loss_cp = 0
		gap_cp = 0
		if game.moves.size()==1 and game.moves[0]==move:
			score = hint.get("score")
			reply_uci = ""
			return FORCED
		_review_deadline = Time.get_ticks_msec()+2500
		if not hint.is_empty():
			choice = hint.move
			score = hint.score
	if choice.is_empty():
		var search_moves: String = _comparison.get("moves","")
		if _best_score!=null and search_moves.is_empty():
			search_moves = Chess.uci(move)
		choice = poll_move(game,REVIEW,null,search_moves)
	if not error.is_empty() or Time.get_ticks_msec()>=_review_deadline:
		var confirmed := _comparison
		close()
		return UNAVAILABLE if confirmed.is_empty() else _finish_comparison(confirmed)
	if choice.is_empty():
		return ""
	if not _comparison.is_empty():
		if choice!=_best_move and score!=null:
			if _comparison.grade==BEST:
				if score<WINNING_CP:
					_comparison.grade = BRILLIANT
			else:
				# The played move is itself one of the alternatives.
				gap_cp = clampi(_best_score-score,0,loss_cp)
		return _finish_comparison(_comparison)
	if _best_score!=null:
		if choice!=move or score==null:
			return _finish_grade(UNAVAILABLE)
		# The restricted search can score a move higher than the initial search.
		loss_cp = maxi(0,_best_score-score)
		if _best_score<WINNING_CP and brilliant_candidate(game,move,_best_score,score):
			return _finish_grade(BRILLIANT)
		var result := grade(_best_score,score)
		if check_puzzle and loss_cp>=PUZZLE_GAP:
			return _compare_alternatives(game,result)
		return _finish_grade(result)
	if score==null:
		return _finish_grade(BEST if choice==move else UNAVAILABLE)
	_best_score = score
	_best_move = choice
	if choice!=move:
		return ""
	if not brilliant_candidate(game,move,score,score):
		return _finish_grade(BEST)
	if score<WINNING_CP:
		return _finish_grade(BRILLIANT)
	return _compare_alternatives(game,BEST)


static func parse_score(line: String) -> Variant:
	# Keep the last exact score when the next iteration reports a bound.
	if " score " not in line or "lowerbound" in line or "upperbound" in line:
		return null
	var fields := line.get_slice(" score ",1).split(" ",false,2)
	if fields.size()<2 or not fields[1].is_valid_int():
		return null
	var value := fields[1].to_int()
	if fields[0]=="cp":
		return value
	if fields[0]=="mate":
		return MATE_SCORE if value>0 else -MATE_SCORE
	return null


static func mate_in_one(game: Chess) -> Dictionary:
	# A move ending the game (including repetition) leaves no reply.
	if not game.result.is_empty():
		return {}
	var king := game.board.find(-game.turn*Chess.KING)
	for move in game.moves:
		var position := Chess.new(game)
		position.advance(move)
		# Only generate escapes for moves that actually give check.
		if position.threatened(king,game.turn) and position.legal_moves().is_empty():
			return move
	return {}


static func recaptures(game: Chess) -> PackedStringArray:
	var replies := PackedStringArray()
	if game.history.is_empty():
		return replies
	var last: Dictionary = game.history.back().move
	if last.captured:
		# After en passant the capturing pawn is on last.to, not last.capture.
		for move in game.moves:
			if move.capture==last.to:
				replies.append(Chess.uci(move))
	return replies


func _search(game: Chess, clock: MatchClock, search_moves: String) -> void:
	score = null
	_alternatives.clear()
	_random_move = false
	_rechecking = false
	# Replaying the full line also restores repetitions and special moves after undo.
	var moves := game.uci_history()
	_send("position startpos" if moves.is_empty() else "position startpos moves "+" ".join(moves))
	var mate := mate_in_one(game) if _level.get("take_mate",false) else {}
	if not mate.is_empty():
		_send("go depth 1 searchmoves "+Chess.uci(mate))
	elif not _level.has("ms"):
		var choices := PackedStringArray()
		if _level.has("recapture_chance") and randf()<_level.recapture_chance:
			choices = recaptures(game)
		if choices.is_empty() and _level.has("random_chance") and randf()<_level.random_chance:
			_random_move = true
			choices.append(Chess.uci(game.moves.pick_random()))
		# Let Stockfish choose among all legal ways to take back.
		_send("go depth 1" if choices.is_empty() else "go depth 1 searchmoves "+" ".join(choices))
	else:
		var budget: int = _level.ms
		if clock and clock.preset!=MatchClock.UNLIMITED:
			# Preserve the difficulty cap and leave time to receive a reply in short games.
			var left: int = clock.remaining[game.turn]
			var target := floori(left/30.+clock.increment_ms*.8)
			budget = clampi(mini(target,left-100),1,budget)
		var restrict := " searchmoves "+search_moves if not search_moves.is_empty() else ""
		_search_ms = budget
		_send("go movetime %d" % budget+restrict)
	_state = State.SEARCHING


# Check only the proposed move per poll, including any preferred recapture.
func _retry_candidate(game: Chess, move: Dictionary) -> bool:
	var after := Chess.new(game)
	after.play(move)
	if _level.has("recapture_chance") and not mate_in_one(after).is_empty():
		if _alternatives.is_empty():
			for candidate in game.moves:
				_alternatives.append(Chess.uci(candidate))
		_alternatives.erase(Chess.uci(move))
		if _alternatives.is_empty():
			return false # Mate is unavoidable.
		_random_move = false
	elif _random_move or _rechecking or not Sacrifice.loses_material(after,move,MAJOR_LOSS):
		return false
	else:
		# At 1320 the limiter picks at depth one even during a deeper search.
		# Give Stockfish one short look without that handicap. A forced loss
		# or a sound sacrifice can still be its best move.
		_rechecking = true
		_set_strength({})
	var restrict := "" if _alternatives.is_empty() else " searchmoves "+" ".join(_alternatives)
	_send(("go depth 5" if _rechecking else "go depth 1")+restrict)
	return true


func poll_move(game: Chess, level: Dictionary, clock: MatchClock, search_moves := "") -> Dictionary:
	if _state==State.OFF:
		if not path.is_empty():
			_process_info = OS.execute_with_pipe(path,[],false)
		if _process_info.is_empty():
			error = "Could not start Stockfish."
			return {}
		_pipe = _process_info.stdio
		_send("uci")
		_state = State.UCI
	elif _state==State.IDLE:
		if level!=_level:
			_configure(level)
		else:
			_search(game,clock,search_moves)

	# A read can end halfway through a line, including the bestmove itself.
	var available := _pipe.get_length()
	if available>0:
		_buffer += _pipe.get_buffer(available).get_string_from_ascii()
		var lines := _buffer.split("\n")
		_buffer = lines[lines.size()-1]
		for i in range(lines.size()-1):
			var line := lines[i].strip_edges()
			if _state==State.UCI and line=="uciok":
				_configure(level)
			elif _state==State.READY and line=="readyok":
				_search(game,clock,search_moves)
			elif _state==State.SEARCHING and _level in [REVIEW,HINT] and line.begins_with("info depth "):
				var value: Variant = parse_score(line)
				if value!=null:
					score = value
			elif _state==State.SEARCHING and line.begins_with("bestmove "):
				var uci := line.get_slice(" ",1)
				# In a restricted review search, ponder is the reply to the played move.
				reply_uci = line.get_slice(" ponder ",1)
				var move := game.find_uci(uci)
				if move.is_empty() or (not _alternatives.is_empty() and uci not in _alternatives):
					error = "Stockfish returned an illegal move."
				elif _level.has("candidates") and _retry_candidate(game,move):
					return {}
				if _rechecking:
					_set_strength(_level)
				_state = State.IDLE
				return move
	if not OS.is_process_running(_process_info.pid):
		error = "Stockfish stopped unexpectedly."
	elif Time.get_ticks_msec()>_deadline:
		error = "Stockfish took too long to respond."
	return {}
