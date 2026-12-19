extends RefCounted
## Each row holds the Lichess ID, FEN, UCI line, rating and space-separated tags.

const SaveFile = preload("res://game/save_file.gd")
const LEVELS := ["All","Beginner","Easy","Medium","Hard","Expert","Adaptive"]
const ADAPTIVE := len(LEVELS)-1
const RATING_WINDOW := 100
const THEMES := {
	"":"All themes", "mateIn1":"Mate in 1", "mateIn2":"Mate in 2", "mateIn3":"Mate in 3",
	"fork":"Fork", "pin":"Pin", "skewer":"Skewer", "sacrifice":"Sacrifice",
	"discoveredAttack":"Discovered attack", "deflection":"Deflection",
	"middlegame":"Middlegame", "endgame":"Endgame",
}

var level := 0
var theme := ""
var count := 0
var rating := 1200
var streak := 0
var best := 0
var solved := 0
var save_failed := false
var _path: String
var _rows: Array
var _deck := []
var _last := ""
# Missing means unrated. A failed puzzle stays rated even when solved later.
var _results := {}


func _init(path: String) -> void:
	_path = path
	var source: JSON = load("res://game/puzzles.json")
	if source and source.data is Array:
		_rows = source.data
	_restore(SaveFile.read(path))
	filter_by(0,"")


static func level_for(puzzle_rating: int) -> int:
	if puzzle_rating<1000:
		return 1
	if puzzle_rating<1400:
		return 2
	if puzzle_rating<1800:
		return 3
	if puzzle_rating<2200:
		return 4
	return 5


func _matches(row: Array) -> bool:
	return (level==0 or level==ADAPTIVE or level_for(int(row[3]))==level) \
		and (theme=="" or theme in row[4].split(" "))


func has_next(row: Array) -> bool:
	return count>1 or (count==1 and not _matches(row))


func filter_by(new_level: int, new_theme: String) -> void:
	level = new_level
	theme = new_theme
	var fresh := []
	var missed := []
	_deck.clear()
	for row in _rows:
		if not _matches(row):
			continue
		if not is_rated(row[0]):
			fresh.append(row)
		elif not is_solved(row[0]):
			missed.append(row)
		else:
			_deck.append(row)
	# Draw from the back, once per position before reshuffling.
	_deck.shuffle()
	missed.shuffle()
	fresh.shuffle()
	_deck.append_array(missed)
	_deck.append_array(fresh)
	count = _deck.size()


func pick() -> Array:
	if count==0:
		return []
	if _deck.is_empty():
		filter_by(level,theme)
	var index := _deck.size()-1
	if level==ADAPTIVE:
		index = _adaptive_index()
	elif index>0 and _deck[index][0]==_last:
		index -= 1
	var row: Array = _deck.pop_at(index)
	_last = row[0]
	return row


func _adaptive_index() -> int:
	# Use the current rating on every draw, even after a hint or a daily puzzle.
	# The shuffled deck already puts new puzzles ahead of retries and replays.
	var closest := 0
	var smallest_gap := INF
	for i in range(_deck.size()-1,-1,-1):
		var row: Array = _deck[i]
		if row[0]==_last and _deck.size()>1:
			continue
		var gap := absi(int(row[3])-rating)
		if gap<=RATING_WINDOW:
			return i
		if gap<smallest_gap:
			closest = i
			smallest_gap = gap
	return closest


func daily() -> Array:
	if _rows.is_empty():
		return []
	# The import already shuffles the rows. Advance one place at local midnight.
	var day := Time.get_unix_time_from_datetime_dict(Time.get_date_dict_from_system())/86400
	return _rows[day%_rows.size()]


func is_rated(id: String) -> bool:
	return _results.has(id)


func is_solved(id: String) -> bool:
	return _results.get(id,false)


func record(row: Array, success: bool) -> int:
	var id: String = row[0]
	var before := rating
	if is_rated(id):
		if not success or is_solved(id):
			return 0
	else:
		# Elo with K = 32. Keep even a heavily favored win worth one point.
		var expected := 1./(1.+pow(10.,(row[3]-rating)/400.))
		var change := maxi(1,roundi(32.*(1.-expected if success else expected)))
		rating = clampi(rating+(change if success else -change),100,4000)
		streak = streak+1 if success else 0
		best = maxi(best,streak)
	if success:
		solved += 1
	_results[id] = success
	if id!=_last:
		# A daily puzzle may still be waiting in the practice deck.
		_last = id
		_deck.clear()
	if not _path.is_empty():
		save_failed = not SaveFile.write(_path,{"version":1, "rating":rating, "streak":streak,
			"best":best, "results":_results})
	return rating-before


func _restore(data: Dictionary) -> void:
	if not data.get("version") is float or data.version!=1. or not data.get("results") is Dictionary:
		return
	for row in _rows:
		var result = data.results.get(row[0])
		if result is bool:
			_results[row[0]] = result
			if result:
				solved += 1
	if _valid_number(data.get("rating"),100,4000):
		rating = int(data.rating)
	if _valid_number(data.get("best"),0,solved):
		best = int(data.best)
	if _valid_number(data.get("streak"),0,best):
		streak = int(data.streak)


static func _valid_number(value: Variant, low: int, high: int) -> bool:
	return value is float and value>=low and value<=high and value==floorf(value)
