extends RefCounted
## A chapter challenge temporarily takes the place of the next campaign game.

const Autosave = preload("res://game/autosave.gd")
const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const SaveFile = preload("res://game/save_file.gd")
const Stage = preload("res://game/stage.gd")
const Stockfish = preload("res://game/stockfish.gd")
const VERSION = 2
const TIERS = ["Easy","Medium","Hard"]
const CHAPTERS = [
	{"army":"celts", "environment":"forest"},
	{"army":"egyptians", "environment":"desert"},
	{"army":"vikings", "environment":"tundra"},
	{"army":"romans", "environment":"coast"},
	{"army":"knights", "environment":"castle"},
	{"army":"eastern", "environment":"garden"},
	{"army":"japanese", "environment":"volcanic"},
]
const PER_CHAPTER = 10
const PER_TIER = PER_CHAPTER*len(CHAPTERS)
const TOTAL = PER_TIER*len(TIERS)
const LEGACY_PER_CHAPTER = 25
const LEGACY_TOTAL = LEGACY_PER_CHAPTER*len(CHAPTERS)
# Allow room for every game's UCI line and two unfinished timed games.
const MAX_SAVE_BYTES = 20*1024*1024

var army: String
var preset: String
var wins := 0
var challenge := -1
var current: int:
	get: return challenge if challenge>=0 else wins
var match_data := {}
var _paused := {}
var _archive := {}
var _legacy_games := {}


func _init(player_army: String, time_control: String) -> void:
	army = player_army
	preset = time_control


static func step(index: int, legacy := false) -> Dictionary:
	var length := LEGACY_PER_CHAPTER if legacy else PER_CHAPTER
	var total := LEGACY_TOTAL if legacy else TOTAL
	var section := index/length
	var chapter: Dictionary = CHAPTERS[section%CHAPTERS.size()]
	# Each section spans 100 Elo. The final section reaches the cap on its last game.
	var span := float(Stockfish.CAMPAIGN_MAX_ELO-Stockfish.CAMPAIGN_MIN_ELO)/(total/length)
	var intervals := length-1 if index>=total-length else length
	var elo := Stockfish.CAMPAIGN_MIN_ELO+span*(section+float(index%length)/intervals)
	return {"army":chapter.army, "environment":chapter.environment, "night":index%4>=2,
		"tier":-1 if legacy else index/PER_TIER,
		"side":1 if index%2==0 else -1, "elo":roundi(elo)}


# An archived win or an unfinished match from the previous schedule keeps its opponent.
func game_step(index: int) -> Dictionary:
	return step(index,_legacy_games.has(index))


func can_challenge(index: int) -> bool:
	return challenge<0 and index>wins and index<TOTAL and index%PER_CHAPTER==0


func start_challenge(index: int) -> void:
	if not can_challenge(index):
		return
	if not match_data.is_empty():
		match_data.clock.pause()
	_paused = match_data
	match_data = {}
	challenge = index


func finish(index: int, won: bool, position: Chess = null, clock: MatchClock = null,
		show_opening := false) -> void:
	# Both the accepted move and the end of its animation can report this result.
	if index!=current or index>=TOTAL:
		return
	if won:
		if challenge>=0:
			_legacy_games.erase(wins)
		wins = index+1
		if position and position.winner==step(index).side:
			_record_win(index,position,clock,show_opening)
	else:
		_legacy_games.erase(index)
	match_data = {} if won else _paused
	_paused = {}
	challenge = -1


func _record_win(index: int, game: Chess, clock: MatchClock, show_opening: bool) -> void:
	# A review needs the final clock values only. The line recreates the board,
	# move notation and history on demand without loading every game at startup.
	var record := {"line":" ".join(game.uci_history()), "reason":game.reason}
	if preset!=MatchClock.UNLIMITED:
		if not clock or clock.preset!=preset:
			return
		record.remaining = [clock.remaining[1],clock.remaining[-1]]
	if show_opening:
		record.show_opening = true
	_archive[str(index)] = record


func _load_archive(records: Variant) -> void:
	if not records is Dictionary:
		return
	for index in wins:
		var record = records.get(str(index))
		if not record is Dictionary or not record.get("line") is String or record.line.length()>80*1024:
			continue
		if record.get("reason") not in ["Checkmate","Time expired","Resignation"]:
			continue
		if preset!=MatchClock.UNLIMITED:
			var times = record.get("remaining")
			if not times is Array or times.size()!=2:
				continue
			if not _valid_ms(times[0]) or not _valid_ms(times[1]):
				continue
		_archive[str(index)] = record


static func _valid_ms(ms: Variant) -> bool:
	return ms is float and ms>=0 and ms<=86400000 and ms==floorf(ms)


func can_review(index: int) -> bool:
	return index>=0 and index<wins and _archive.has(str(index))


func review(index: int) -> Dictionary:
	if not can_review(index):
		return {}
	var record: Dictionary = _archive[str(index)]
	var computer_side: int = -step(index).side
	var game := Chess.new()
	for move in record.line.split(" ",false):
		if not game.play(game.find_uci(move)):
			_archive.erase(str(index))
			return {}
	# The move list alone cannot reconstruct an off-board result.
	if record.reason=="Time expired":
		game.timeout()
	elif record.reason=="Resignation":
		game.resign(computer_side)
	if game.winner!=-computer_side or game.reason!=record.reason:
		_archive.erase(str(index))
		return {}
	var clock := MatchClock.new(preset)
	if preset!=MatchClock.UNLIMITED:
		clock.remaining = {1:int(record.remaining[0]), -1:int(record.remaining[1])}
	return {"game":game, "clock":clock, "computer_side":computer_side,
		"show_opening":record.get("show_opening") is bool and record.show_opening}


func _restore_match(data: Variant, index: int) -> Dictionary:
	if not data is Dictionary or index>=TOTAL:
		return {}
	var saved := Autosave.replay(data,preset)
	if not saved.is_empty():
		saved.computer_side = -step(index).side
	return saved


static func read(path: String) -> RefCounted:
	var data := SaveFile.read(path,MAX_SAVE_BYTES)
	if not data.get("version") is float or data.version not in [1.,float(VERSION)]:
		return null
	var legacy: bool = data.version==1
	var limit := LEGACY_TOTAL if legacy else TOTAL
	if not data.get("army") is String or data.army not in Stage.ARMIES:
		return null
	if not data.get("time_control") is String or data.time_control not in MatchClock.PRESETS:
		return null
	var count = data.get("wins")
	if not count is float or count<0 or count>limit or count!=floorf(count):
		return null
	var campaign = new(data.army,data.time_control)
	campaign.wins = int(count)
	campaign._load_archive(data.get("archive"))
	# Preserve the original game numbers and colors. Only games that have
	# actually been played need to retain the old schedule.
	if legacy:
		for key in campaign._archive:
			campaign._legacy_games[int(key)] = true
		if data.has("paused") or (data.has("match") and not data.has("challenge")):
			campaign._legacy_games[campaign.wins] = true
	elif data.get("legacy_games") is Array:
		for index in data.legacy_games:
			if index is float and index>=0 and index<LEGACY_TOTAL and index==floorf(index):
				campaign._legacy_games[int(index)] = true
	if data.has("challenge"):
		var target = data.challenge
		if not target is float or target!=floorf(target) or target<=count or target>=limit:
			return null
		if legacy or campaign._legacy_games.has(int(target)):
			if int(target)%LEGACY_PER_CHAPTER!=0:
				return null
			campaign._legacy_games[int(target)] = true
		elif not campaign.can_challenge(int(target)):
			return null
		campaign.challenge = int(target)
	if data.has("paused"):
		if campaign.challenge<0:
			return null
		campaign._paused = campaign._restore_match(data.paused,campaign.wins)
		if campaign._paused.is_empty():
			return null
	if data.has("match"):
		if campaign.current>=limit:
			return null
		campaign.match_data = campaign._restore_match(data.match,campaign.current)
		if campaign.match_data.is_empty():
			return null
	return campaign


static func _encode_match(saved: Dictionary) -> Dictionary:
	return Autosave.encode(saved.game.uci_history(),saved.clock,saved.show_opening)


func save(path: String, position: Chess = null, clock: MatchClock = null, show_opening := false) -> bool:
	if position:
		if current>=TOTAL or not position.result.is_empty() or not clock or clock.preset!=preset:
			return false
		match_data = {"game":position, "clock":clock, "computer_side":-step(current).side,
			"show_opening":show_opening}
	if path.is_empty():
		return true
	var data := {"version":VERSION, "army":army, "time_control":preset, "wins":wins}
	if not _legacy_games.is_empty():
		data.legacy_games = _legacy_games.keys()
	if not _archive.is_empty():
		data.archive = _archive
	if challenge>=0:
		data.challenge = challenge
		if not _paused.is_empty():
			data.paused = _encode_match(_paused)
	if not match_data.is_empty():
		data.match = _encode_match(match_data)
	return SaveFile.write(path,data)
