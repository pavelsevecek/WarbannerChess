extends RefCounted
## The host accepts moves and adjudicates the clock. Both boards replay the
## same legal moves, including promotions, and determine board endings locally.

const Connection = preload("res://game/lan_connection.gd")
const Chess = preload("res://game/chess.gd")
const MatchClock = preload("res://game/match_clock.gd")
enum State { OFF, CONNECTING, ANIMATING, SYNCING, TURN, SUBMITTED }

signal started
signal move_accepted(move: Dictionary)
signal turn_started
signal finished
signal failed(message: String)

var game: Chess
var clock: MatchClock
var side := 1
var waiting: bool:
	get: return _state==State.CONNECTING
var ready: bool:
	get: return _state==State.TURN
var pending: bool:
	get: return _state==State.SUBMITTED or _resigning!=0
var _connection := Connection.new()
var _state := State.OFF
var _peer_ready := false
var _resigning := 0
var _submitted := ""


func _init() -> void:
	_connection.connected.connect(_connected)
	_connection.received.connect(_receive)
	_connection.failed.connect(_fail)


func host(color: int, preset: String) -> void:
	_state = State.CONNECTING
	side = color
	clock = MatchClock.new(preset)
	_connection.host()


func join(address: String) -> void:
	_state = State.CONNECTING
	_connection.join(address)


func close() -> void:
	_state = State.OFF
	_connection.close()
	game = null
	clock = null
	_peer_ready = false
	_resigning = 0
	_submitted = ""


func poll() -> void:
	if _state!=State.OFF:
		_connection.poll()


func _fail(message: String) -> void:
	close()
	failed.emit(message)


func _connected() -> void:
	if _connection.is_host():
		_connection.send_line("start %d %s" % [-side,clock.preset])
		if waiting:
			_start()


func _start() -> void:
	game = Chess.new()
	_state = State.ANIMATING
	started.emit()
	animated()


# Armies and animation speeds are local choices. Charge neither player until
# both boards have finished setting up or playing the last accepted move.
func animated() -> void:
	if _state!=State.ANIMATING:
		return
	_state = State.SYNCING
	if _connection.is_host():
		_sync()
	else:
		_connection.send_line("ready %d" % game.history.size())


func _sync() -> void:
	if _state!=State.SYNCING or not _peer_ready:
		return
	_peer_ready = false
	if _resigning:
		_end(_resigning)
		return
	_connection.send_line("turn %d" % game.history.size())
	if _state==State.SYNCING:
		_begin_turn()


func _begin_turn() -> void:
	_state = State.TURN
	clock.start()
	turn_started.emit()


func tick() -> bool:
	# The guest displays a local countdown until the host announces the time.
	if _state==State.OFF or not clock.tick(game.turn) or not _connection.is_host():
		return false
	_end(0)
	return true


func submit(move: Dictionary) -> void:
	if not ready or pending or game.turn!=side or not game.moves.has(move) or tick():
		return
	if _connection.is_host():
		_accept(move)
	else:
		_state = State.SUBMITTED
		_submitted = Chess.uci(move)
		_connection.send_line("play %d %s" % [game.history.size(),_submitted])


func _accept(move: Dictionary) -> void:
	_state = State.ANIMATING
	_submitted = ""
	if _connection.is_host():
		_connection.send_line("move %d %s %d" % [game.history.size(),Chess.uci(move),clock.remaining[game.turn]])
	if _state==State.ANIMATING:
		move_accepted.emit(move)


func resign() -> void:
	_resign(side)


func _resign(player: int) -> void:
	# A resignation can cross an accepted move in flight. Apply it after
	# that move on both boards, unless the move itself ends the game.
	if _resigning:
		return
	_resigning = player
	if not _connection.is_host():
		_connection.send_line("resign")
	elif ready:
		_end(player)


func _end(player: int) -> void:
	if _connection.is_host():
		_connection.send_line("end %d %d" % [player,clock.remaining[game.turn]])
		if _state==State.OFF:
			return
	if player==0:
		game.timeout()
	else:
		game.resign(player)
	finished.emit()


func _receive(line: String) -> void:
	if _connection.is_host():
		if _host_message(line.split(" ")):
			return
	elif waiting:
		var start := line.split(" ",true,2)
		if start.size()==3 and start[0]=="start" and start[1] in ["1","-1"] and start[2] in MatchClock.PRESETS:
			side = start[1].to_int()
			clock = MatchClock.new(start[2])
			_start()
			return
	elif _guest_message(line.split(" ")):
		return
	_fail("The games fell out of sync.")


func _host_message(fields: PackedStringArray) -> bool:
	var ply := game.history.size()
	if fields[0]=="resign" and fields.size()==1:
		_resign(-side)
		return true
	if fields[0]=="ready" and fields.size()==2 and not _peer_ready and _state in [State.ANIMATING,State.SYNCING]:
		# The guest may already be one ply ahead of our animation.
		if fields[1]==str(ply+(1 if _state==State.ANIMATING else 0)):
			_peer_ready = true
			_sync()
			return true
	if fields.size()==3 and fields[0]=="play" and ready and game.turn==-side and fields[1]==str(ply):
		var move := game.find_uci(fields[2])
		if not move.is_empty():
			if not tick():
				_accept(move)
			return true
	return false


func _guest_message(fields: PackedStringArray) -> bool:
	var ply := str(game.history.size())
	if fields.size()==2 and fields[0]=="turn" and _state==State.SYNCING and fields[1]==ply:
		_begin_turn()
		return true
	if fields.size()==4 and fields[0]=="move" and fields[1]==ply:
		var expected := (ready and game.turn==-side) or (_state==State.SUBMITTED and fields[2]==_submitted)
		var move := game.find_uci(fields[2])
		if expected and not move.is_empty() and _sync_clock(fields[3]):
			_accept(move)
			return true
	if fields.size()==3 and fields[0]=="end" and _state in [State.SYNCING,State.TURN,State.SUBMITTED]:
		if fields[1]=="0" and fields[2]=="0" and clock.preset!=MatchClock.UNLIMITED:
			clock.remaining[game.turn] = 0
			_end(0)
			return true
		var resigned := fields[1]==str(-side) or (_resigning==side and fields[1]==str(side))
		if resigned and _sync_clock(fields[2]):
			_end(fields[1].to_int())
			return true
	return false


func _sync_clock(value: String) -> bool:
	if clock.preset==MatchClock.UNLIMITED:
		return value=="0"
	if value.length()>10 or not value.is_valid_int() or value.to_int()<=0:
		return false
	clock.remaining[game.turn] = value.to_int()
	return true
