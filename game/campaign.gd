extends RefCounted
## The number of victories identifies the next opponent and all its rules.

const Autosave = preload("res://game/autosave.gd")
const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
const SaveFile = preload("res://game/save_file.gd")
const Stage = preload("res://game/stage.gd")
const Stockfish = preload("res://game/stockfish.gd")
const VERSION = 1
const CHAPTERS = [
	{"army":"celts", "environment":"forest"},
	{"army":"egyptians", "environment":"desert"},
	{"army":"vikings", "environment":"tundra"},
	{"army":"romans", "environment":"coast"},
	{"army":"knights", "environment":"castle"},
	{"army":"japanese", "environment":"volcanic"},
]
const PER_CHAPTER = 25
const TOTAL = PER_CHAPTER*len(CHAPTERS)

var army: String
var preset: String
var wins := 0
var match_data := {}


func _init(player_army: String, time_control: String) -> void:
	army = player_army
	preset = time_control


static func step(index: int) -> Dictionary:
	var chapter: Dictionary = CHAPTERS[index/PER_CHAPTER]
	var elo := remap(index,0,TOTAL-1,Stockfish.CAMPAIGN_MIN_ELO,Stockfish.CAMPAIGN_MAX_ELO)
	return {"army":chapter.army, "environment":chapter.environment, "night":index%10>=5,
		"side":1 if index%2==0 else -1, "elo":roundi(elo)}


static func read(path: String) -> RefCounted:
	var data := SaveFile.read(path)
	if not data.get("version") is float or data.version!=VERSION:
		return null
	if not data.get("army") is String or data.army not in Stage.ARMIES:
		return null
	if not data.get("time_control") is String or data.time_control not in MatchClock.PRESETS:
		return null
	var count = data.get("wins")
	if not count is float or count<0 or count>TOTAL or count!=floorf(count):
		return null
	var campaign = new(data.army,data.time_control)
	campaign.wins = int(count)
	if data.has("match"):
		if campaign.wins==TOTAL or not data.match is Dictionary:
			return null
		campaign.match_data = Autosave.replay(data.match,campaign.preset)
		if campaign.match_data.is_empty():
			return null
		campaign.match_data.computer_side = -step(campaign.wins).side
	return campaign


func save(path: String, position: Chess = null, clock: MatchClock = null, show_opening := false) -> bool:
	var data := {"version":VERSION, "army":army, "time_control":preset, "wins":wins}
	if position:
		if wins>=TOTAL or not position.result.is_empty() or not clock or clock.preset!=preset:
			return false
		match_data = {"game":position, "clock":clock, "computer_side":-step(wins).side,
			"show_opening":show_opening}
		data.match = Autosave.encode(position.uci_history(),clock,show_opening)
	else:
		match_data = {}
	return path.is_empty() or SaveFile.write(path,data)
