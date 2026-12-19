extends RefCounted
## Minutes per player, then seconds added after each completed move.

const UNLIMITED = "Unlimited"
const PRESETS = {
	UNLIMITED: Vector2i.ZERO, "1 min": Vector2i(1,0), "1+1": Vector2i(1,1),
	"2+1": Vector2i(2,1), "3 min": Vector2i(3,0), "3+2": Vector2i(3,2),
	"5 min": Vector2i(5,0), "5+3": Vector2i(5,3), "10 min": Vector2i(10,0),
	"10+5": Vector2i(10,5), "15+10": Vector2i(15,10), "30 min": Vector2i(30,0),
}

var preset: String
var increment_ms: int
var remaining: Dictionary
# Earlier moves establish the starting position and earn no clock increments.
var start_ply: int
var start_side: int:
	get: return 1 if start_ply%2==0 else -1
# One elapsed time per ply from start_ply, including the turn still in progress.
var spent := PackedInt64Array([0])
var _last_tick := -1


func _init(control := UNLIMITED, ply := 0) -> void:
	preset = control
	start_ply = ply
	var settings: Vector2i = PRESETS[preset]
	increment_ms = settings.y*1000
	remaining = {1:settings.x*60000, -1:settings.x*60000}


func start(now := Time.get_ticks_msec()) -> void:
	if preset!=UNLIMITED and _last_tick<0:
		_last_tick = now


func pause() -> void:
	_last_tick = -1


func is_running() -> bool:
	return _last_tick>=0


func tick(side: int, now := Time.get_ticks_msec()) -> bool:
	if not is_running():
		return false
	var elapsed := mini(now-_last_tick,remaining[side])
	_last_tick = now
	remaining[side] -= elapsed
	spent[-1] += elapsed
	return remaining[side]==0


func finish_move(side: int) -> void:
	pause()
	if preset!=UNLIMITED:
		remaining[side] += increment_ms
		spent.append(0)


func undo(mover: int) -> void:
	if preset==UNLIMITED:
		return
	# Discard the current turn, then refund the mover's time minus its increment.
	remaining[-mover] += spent[-1]
	spent.resize(spent.size()-1)
	remaining[mover] += spent[-1]-increment_ms
	spent[-1] = 0


func restore(times: Array, plies: int) -> bool:
	var played := plies-start_ply
	if played<0 or times.size()!=played+1:
		return false
	var side := start_side
	for i in times.size():
		var ms = times[i]
		if not ms is float or ms<0 or ms>=remaining[side] or ms!=floorf(ms):
			return false
		spent[-1] = int(ms)
		remaining[side] -= int(ms)
		if i<played:
			finish_move(side)
			side = -side
	return true


static func display(ms: int) -> String:
	if ms<10000:
		var tenths := ceili(ms/100.)
		return "0:%02d.%d" % [floori(tenths/10.),tenths%10]
	var seconds := ceili(ms/1000.)
	return "%d:%02d" % [floori(seconds/60.),seconds%60]
