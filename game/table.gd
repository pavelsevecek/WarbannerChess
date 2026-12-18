extends Node3D

const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
const HUD = preload("res://game/hud.gd")
const Stockfish = preload("res://game/stockfish.gd")
const Autosave = preload("res://game/autosave.gd")
const MatchClock = preload("res://game/match_clock.gd")
var save_path := "user://autosave.json"
var save_failed := false
var game := Chess.new()
var clock := MatchClock.new()
var stage := Stage.new()
var hud := HUD.new()
var engine := Stockfish.new()
var hint_pending := false
var hint_move := {}
var preparing := Thread.new()
var started := false
var computer_side := 0
var difficulty := 1
var menu_computer := true
var menu_color := 1
var menu_level := 1
var menu_time := MatchClock.UNLIMITED
var engine_missing := false
var selected := -1
var hover := -1
var targets := {}
var busy := false
var sound := true
var pending := -1
var drag_from := -1
var down_pos := Vector2.ZERO
var pressed := ""
var orbiting := false
var panning := false
var audio := AudioStreamPlayer.new()
var effects := {}


func _ready() -> void:
	var saved := Autosave.read(save_path)
	if not saved.is_empty():
		game = saved.game
		clock = saved.clock
		computer_side = saved.computer_side
		difficulty = saved.difficulty
		stage.flipped = computer_side==1
		stage.yaw = PI if stage.flipped else 0.
	add_child(stage)
	stage.populate(game.board)
	hud.table = self
	hud.stage = stage
	hud.game = game
	hud.modal = "new" if saved.is_empty() else "resume"
	add_child(hud)
	add_child(audio)
	for cue in ["pick","move","strike","check"]:
		effects[cue] = _effect(cue)


func _exit_tree() -> void:
	# During an animation the save already contains the accepted move.
	if started and clock.preset!=MatchClock.UNLIMITED and not game.history.is_empty() \
			and game.result.is_empty() and (not busy or preparing.is_started()):
		if clock.tick(game.turn):
			game.timeout()
		_save()
	if preparing.is_started():
		preparing.wait_to_finish()
	engine.close()


func computer_turn() -> bool:
	return game.turn==computer_side and game.result.is_empty()


func can_hint() -> bool:
	return started and computer_side!=0 and game.turn!=computer_side and game.result.is_empty() \
		and not busy and hud.modal==""


func _clear_hint() -> void:
	if hint_pending:
		# Discard any unread bestmove before the computer can start its turn.
		engine.close()
		hint_pending = false
	hint_move = {}


func can_undo() -> bool:
	# When playing Black, the engine's opening alone can't be taken back.
	return game.history.size() > (1 if computer_side==1 else 0)


func _process(_delta: float) -> void:
	_tick_clock()
	if preparing.is_started() and not preparing.is_alive():
		var path: String = preparing.wait_to_finish()
		busy = false
		engine_missing = path.is_empty()
		if not engine_missing:
			_start_game(path)
	if busy or hud.modal!="" or (not hint_pending and not computer_turn()):
		return
	var level: Dictionary = Stockfish.HINT if hint_pending else Stockfish.LEVELS[difficulty]
	var move := engine.poll_move(game,level,clock)
	if not engine.error.is_empty():
		clock.pause()
		hud.modal = "engine_error"
	elif not move.is_empty():
		if hint_pending:
			hint_move = move
			hint_pending = false
		else:
			execute(move)


func _start_game(path: String) -> void:
	engine.close()
	engine.path = path
	if hud.modal!="resume":
		computer_side = -menu_color if menu_computer else 0
		difficulty = menu_level
		game = Chess.new()
		clock = MatchClock.new(menu_time)
		hud.game = game
		_save()
		_refresh()
		stage.flipped = computer_side==1
		stage.reset_view()
	hud.panel_open = false
	hud.modal = ""
	started = true
	clock.start()


func _tick_clock() -> bool:
	if not clock.tick(game.turn):
		return false
	clock.pause()
	game.timeout()
	_clear_hint()
	engine.close()
	hud.modal = ""
	pending = -1
	drag_from = -1
	hover = -1
	select(-1)
	_save()
	return true


func _save(move := {}) -> void:
	if save_path.is_empty():
		return
	var moves := game.uci_history() if game.result.is_empty() else PackedStringArray()
	if not move.is_empty():
		moves.append(Chess.uci(move))
	save_failed = not Autosave.write(save_path,moves,computer_side,difficulty,clock)


func _effect(cue: String) -> AudioStreamWAV:
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = 24000
	var samples := PackedByteArray()
	samples.resize(24000)
	var noise := RandomNumberGenerator.new()
	noise.seed = 51
	var freqs: Array = {"pick":[310,503],"move":[126,238,406],
		"strike":[228,706,1538,2381,3819],"check":[440,660,880]}[cue]
	for i in 12000:
		var t := i/24000.
		var v := 0.
		for f in freqs:
			v += sin(TAU*t*f)*exp(-t*(11 if cue in ["strike","check"] else 40))/freqs.size()
		v += noise.randf_range(-.55,.55)*exp(-t*(65 if cue=="strike" else 152))
		samples.encode_s16(i*2,clampi(int(v*11500),-32767,32767))
	stream.data = samples
	return stream


func _play(name: String) -> void:
	if sound:
		audio.stream = effects[name]
		audio.play()


func select(sq: int) -> void:
	targets.clear()
	selected = -1
	if sq<0 or game.board[sq]*game.turn<=0 or game.result!="" or busy or computer_turn() or hud.modal!="":
		return
	selected = sq
	for m in game.moves:
		if m.src==sq:
			if not targets.has(m.to):
				targets[m.to]=[]
			targets[m.to].append(m)
	_play("pick")


func destination(sq: int) -> void:
	if not targets.has(sq) or computer_turn() or hud.modal!="":
		return
	if targets[sq].size()>1:
		_clear_hint()
		pending = sq
		hud.modal = "promote"
	else:
		execute(targets[sq][0])


func execute(move: Dictionary) -> void:
	if busy or not game.result.is_empty() or not game.moves.has(move) or _tick_clock():
		return
	clock.finish_move(game.turn)
	_clear_hint()
	busy = true
	hover = -1
	drag_from = -1
	select(-1)
	# Lock in the accepted move even if the app closes during the animation.
	_save(move)
	await stage.perform(move,func(): _play("strike" if move.captured else "move"))
	game.play(move)
	busy = false
	hud.scroll = 0
	if not game.result.is_empty():
		engine.close()
	else:
		clock.start()
	if game.check:
		_play("check")


func _action(key: String) -> void:
	if busy and key not in ["reset","flip","sound","panel"]:
		return
	if _tick_clock():
		return
	if key.is_valid_int() and hud.modal=="promote":
		hud.modal = ""
		for m in targets[pending]:
			if m.promote==key.to_int():
				execute(m)
				break
		return
	if key in ["help","new"]:
		clock.pause()
		_clear_hint()
		if computer_turn():
			# Don't leave a search waiting on a full pipe while a menu is open.
			engine.close()
	match key:
		"hint":
			if can_hint():
				if hint_pending or not hint_move.is_empty():
					_clear_hint()
				else:
					hint_pending = true
		"panel":
			hud.panel_open = not hud.panel_open
			hover = -1
		"help":
			hud.modal = "help"
		"cancel":
			if not started and hud.modal=="new" and not game.history.is_empty():
				engine_missing = false
				hud.modal = "resume"
				return
			if not started or hud.modal=="engine_error":
				return
			_clear_hint()
			if hud.modal in ["help","new"] and game.result.is_empty():
				clock.start()
			hud.modal = ""
			pending = -1
			select(-1)
		"reset","flip":
			stage.reset_view(key=="flip")
		"sound":
			sound = not sound
			_play("pick")
		"undo":
			if can_undo():
				clock.pause()
				if computer_turn():
					engine.close()
				for i in 2:
					game.undo()
					clock.undo(game.turn)
					if game.turn!=computer_side:
						break
				_save()
				_refresh()
				clock.start()
		"new":
			menu_computer = computer_side!=0
			menu_color = -computer_side if menu_computer else 1
			menu_level = difficulty
			menu_time = clock.preset
			engine_missing = false
			hud.modal = "new"
		"computer","local":
			menu_computer = key!="local"
			engine_missing = false
		"white","black":
			menu_color = 1 if key=="white" else -1
		"level0","level1","level2","level3":
			menu_level = key.right(1).to_int()
		_ when key.begins_with("time_"):
			menu_time = key.trim_prefix("time_")
		"confirm","resume":
			var needs_engine := computer_side!=0 if key=="resume" else menu_computer
			if needs_engine:
				# Verify and unpack the bundled engine without stalling rendering.
				busy = preparing.start(Stockfish.executable)==OK
				engine_missing = not busy
			else:
				_start_game("")
		"retry","continue_local":
			engine.close()
			if key=="continue_local":
				_clear_hint()
				computer_side = 0
				_save()
				started = true
			else:
				engine.path = Stockfish.executable()
			hud.modal = ""
			clock.start()


func _refresh() -> void:
	_clear_hint()
	select(-1)
	hover = -1
	drag_from = -1
	pending = -1
	hud.scroll = 0
	stage.populate(game.board)


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			_action("cancel")
		elif hud.modal=="":
			match event.keycode:
				KEY_F: _action("flip")
				KEY_R: _action("reset")
				KEY_Z:
					if event.is_command_or_control_pressed():
						_action("undo")
				KEY_F1: _action("help")
	if event is InputEventMouseMotion:
		if orbiting:
			stage.orbit(event.relative)
		elif panning:
			stage.pan(event.position,event.relative)
		hover = -1
		if not (orbiting or panning or busy or computer_turn() or hud.over_panel(event.position) or hud.modal!=""):
			hover = stage.pick(event.position,targets.keys())
		var interactive := hud.action_at(event.position)!="" or (hover>=0 and
			(targets.has(hover) or game.board[hover]*game.turn>0))
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if interactive else Input.CURSOR_ARROW)
	if event is InputEventMouseButton:
		_mouse(event)


func _mouse(event: InputEventMouseButton) -> void:
	var pos := event.position
	var on_panel := hud.over_panel(pos)
	var blocked := on_panel or hud.modal!=""
	match event.button_index:
		MOUSE_BUTTON_RIGHT:
			orbiting = event.pressed and not blocked
		MOUSE_BUTTON_MIDDLE:
			panning = event.pressed and not blocked
		MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
			if not event.pressed or hud.action_at(pos) in ["panel","hint"]:
				return
			var inward := event.button_index==MOUSE_BUTTON_WHEEL_UP
			if on_panel and hud.modal in ["","resume"]:
				hud.scroll_moves(1 if inward else -1)
			elif not blocked:
				stage.magnify(pos,1.15 if inward else 1./1.15)
				hover = -1
		MOUSE_BUTTON_LEFT:
			if event.pressed:
				drag_from = -1
				down_pos = pos
				pressed = hud.action_at(pos)
				if blocked or busy or computer_turn() or orbiting or panning:
					return
				var sq := stage.pick(pos,targets.keys())
				if targets.has(sq):
					destination(sq)
				elif sq==selected:
					select(-1)
				else:
					select(sq)
					drag_from = selected
			else:
				# The moving chevron can slide out from under a stationary click.
				var panel_click := pressed=="panel" and hud.modal=="" and pos.distance_to(down_pos)<=9
				if panel_click or (pressed!="" and pressed==hud.action_at(pos)):
					_action(pressed)
				elif not blocked and not busy and drag_from>=0 and drag_from==selected and pos.distance_to(down_pos)>9:
					destination(stage.pick(pos,targets.keys()))
				pressed = ""
				drag_from = -1


