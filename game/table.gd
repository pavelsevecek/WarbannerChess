extends Node3D

const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
const HUD = preload("res://game/hud.gd")
const Stockfish = preload("res://game/stockfish.gd")
const HistoryHint = preload("res://game/history_hint.gd")
const Autosave = preload("res://game/autosave.gd")
const SaveFile = preload("res://game/save_file.gd")
const MatchClock = preload("res://game/match_clock.gd")
const MAX_PREMOVES := 5
const MUSIC_FADE_SECONDS := 1.6
const TRACK_OVERLAP := 8.
const MATCH_TRACKS = [
	preload("res://assets/long_watch.ogg"),
	preload("res://assets/lanterns.ogg"),
	preload("res://assets/stone_and_sky.ogg"),
]
const MENU_GAIN := 2.
const DEFAULT_VOLUME := 80
const VOLUME_SLIDERS := ["music_volume","effects_volume"]
const RESULT_SOUNDS = {
	HUD.ResultBanner.Outcome.VICTORY: preload("res://assets/victory.ogg"),
	HUD.ResultBanner.Outcome.DEFEAT: preload("res://assets/defeat.ogg"),
	HUD.ResultBanner.Outcome.DRAW: preload("res://assets/draw.ogg"),
}
const STEP_SOUNDS = {
	&"boot": [preload("res://assets/boot1.ogg"),preload("res://assets/boot2.ogg"),preload("res://assets/boot3.ogg")],
	&"hoof": [preload("res://assets/hoof1.ogg"),preload("res://assets/hoof2.ogg"),preload("res://assets/hoof3.ogg")],
	&"robe": [preload("res://assets/robe1.ogg"),preload("res://assets/robe2.ogg"),preload("res://assets/robe3.ogg")],
	&"wheel": [preload("res://assets/wheel1.ogg"),preload("res://assets/wheel2.ogg"),preload("res://assets/wheel3.ogg")],
	&"queen_step": [preload("res://assets/queen_step1.ogg"),preload("res://assets/queen_step2.ogg"),preload("res://assets/queen_step3.ogg")],
	&"king_step": [preload("res://assets/king_step1.ogg"),preload("res://assets/king_step2.ogg"),preload("res://assets/king_step3.ogg")],
}
const ATTACK_SOUNDS = {
	&"slash": preload("res://assets/steel.ogg"),
	&"mounted_cut": preload("res://assets/mounted_cut.ogg"),
	&"staff": preload("res://assets/staff.ogg"),
	&"ram": preload("res://assets/ram.ogg"),
	&"greatsword": preload("res://assets/greatsword.ogg"),
	&"scepter": preload("res://assets/scepter.ogg"),
}
var save_path := SaveFile.directory().path_join(SaveFile.AUTOSAVE)
var settings_path := SaveFile.directory().path_join(SaveFile.SETTINGS)
var save_failed := false
var game := Chess.new()
# Number of moves shown on the board. The live game always owns the full line.
var view_ply := 0
# Each entry holds the position immediately before its move.
var view_board: PackedInt32Array:
	get: return game.history[view_ply].board if in_history() else game.board
var view_turn: int:
	get: return game.history[view_ply].turn if in_history() else game.turn
var view_check: bool:
	get: return game.history[view_ply].check if in_history() else game.check
var clock := MatchClock.new()
var stage := Stage.new()
var hud := HUD.new()
var engine := Stockfish.new()
var history_hint := HistoryHint.new()
var _hint_position: Chess
var _cached_hint := {}
var _show_hint := false
var hint_pending: bool:
	get: return history_hint.pending if in_history() else _show_hint and _cached_hint.is_empty()
var hint_move: Dictionary:
	get: return history_hint.move if in_history() else (_cached_hint if _show_hint else {})
var evaluate_moves := false
var menu_evaluate := false
var reviewing := false
var _grade := ""
var preparing := Thread.new()
var started := false
var computer_side := 0
var difficulty := 1
var menu_computer := true
var menu_color := 1
var menu_level := 1
var menu_time := MatchClock.UNLIMITED
var _previous_setup := {}
var engine_missing := false
var selected := -1
var hover := -1
var targets := {}
var busy := false
var premoves: Array[Dictionary] = []
var _after_move: Chess
var input_position := game
var sound := true
var music_volume := DEFAULT_VOLUME
var effects_volume := DEFAULT_VOLUME
var pending := -1
var drag_from := -1
var down_pos := Vector2.ZERO
var pressed := ""
var orbiting := false
var panning := false
var audio := AudioStreamPlayer.new()
var effects := {}
var piece_audio: Dictionary[StringName,AudioStreamPlayer] = {}
var menu_music := MusicTrack.new(preload("res://assets/silent_court.ogg"))
var match_music := MusicTrack.new()
var incoming_music := MusicTrack.new()
var _music_queue: Array[AudioStream] = []
var _match_gain := 0.


class MusicTrack extends AudioStreamPlayer:
	var resume_at := 0.

	func _init(clip: AudioStream = null) -> void:
		stream = clip
		bus = &"Music"
		volume_linear = 0.

	func set_level(level: float) -> void:
		if volume_linear==level:
			return
		volume_linear = level
		# Release the silent decoder, but keep the phrase when returning from setup.
		if volume_linear==0. and playing:
			resume_at = get_playback_position()
			stop()
		elif volume_linear>0. and not playing:
			play(resume_at)


func _ready() -> void:
	var folder := SaveFile.directory()
	if save_path==folder.path_join(SaveFile.AUTOSAVE) and settings_path==folder.path_join(SaveFile.SETTINGS):
		SaveFile.prepare_directory(folder,"user://")
	var saved := Autosave.read(save_path)
	if not saved.is_empty():
		game = saved.game
		clock = saved.clock
		computer_side = saved.computer_side
		difficulty = saved.difficulty
		evaluate_moves = saved.evaluate_moves
		stage.flipped = computer_side==1
		stage.yaw = PI if stage.flipped else 0.
		# Use the match as a starting point for players upgrading from an older save.
		menu_computer = computer_side!=0
		menu_color = -computer_side if menu_computer else 1
		menu_level = difficulty
		menu_time = clock.preset
		menu_evaluate = evaluate_moves
	var settings := SaveFile.read(settings_path)
	_apply_setup(settings)
	# Older settings used a single piece set for both colors.
	for team in [1,-1]:
		var choice = settings.get(Chess.side(team).to_lower()+"_piece_set",settings.get("piece_set"))
		if choice is String:
			stage.set_piece_set(team,choice)
	if settings.get("night") is bool:
		stage.night = settings.night
	if settings.get("sound") is bool:
		sound = settings.sound
	for key in VOLUME_SLIDERS:
		_set_volume(key,_read_volume(settings.get(key)))
	if settings.is_empty() and not saved.is_empty():
		_save_settings()
	add_child(stage)
	view_ply = game.history.size()
	stage.populate(game.board)
	hud.table = self
	hud.stage = stage
	hud.game = game
	hud.modal = "new" if saved.is_empty() else "resume"
	add_child(hud)
	audio.bus = &"Effects"
	add_child(audio)
	add_child(menu_music)
	add_child(match_music)
	add_child(incoming_music)
	match_music.stream = _next_track()
	_mix_music(MUSIC_FADE_SECONDS)
	hud.banner.hidden.connect(audio.stop)
	for cue in ["pick","check"]:
		effects[cue] = _effect(cue)
	# Vary only the strides. Pitch changes would move the strike off its frame.
	for cue in STEP_SOUNDS:
		var variations := AudioStreamRandomizer.new()
		variations.random_pitch = 1.04
		variations.random_volume_offset_db = 1.
		for clip in STEP_SOUNDS[cue]:
			variations.add_stream(-1,clip)
		_add_piece_sound(cue,variations,4)
	for cue in ATTACK_SOUNDS:
		_add_piece_sound(cue,ATTACK_SOUNDS[cue],1)
	stage.piece_sound.connect(func(cue: StringName):
		if sound:
			# Steps are scheduled early by the stage. Skip the equivalent amount
			# of attack lead-in so sound and animation can start together.
			piece_audio[cue].play(Stage.sound_lead() if cue in ATTACK_SOUNDS else 0.)
	)


func _add_piece_sound(cue: StringName, stream: AudioStream, polyphony: int) -> void:
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.bus = &"Effects"
	player.max_polyphony = polyphony
	add_child(player)
	piece_audio[cue] = player


func _exit_tree() -> void:
	if pressed in VOLUME_SLIDERS:
		_save_settings()
	menu_music.stop()
	match_music.stop()
	incoming_music.stop()
	# During an animation the save already contains the accepted move.
	if started and clock.preset!=MatchClock.UNLIMITED and not game.history.is_empty() \
			and game.result.is_empty() and (not busy or preparing.is_started()):
		if clock.tick(game.turn):
			game.timeout()
		_save()
	if preparing.is_started():
		preparing.wait_to_finish()
	history_hint.close()
	engine.close()


func computer_turn() -> bool:
	return game.turn==computer_side and game.result.is_empty()


func in_history() -> bool:
	return view_ply<game.history.size()


func _view_history(ply: int) -> void:
	if not started or busy or hud.board_blocked:
		return
	ply = clampi(ply,0,game.history.size())
	if ply!=view_ply:
		_refresh(ply)


func _can_play() -> bool:
	return started and not busy and not hud.board_blocked and not in_history() \
		and game.result.is_empty() and not computer_turn()


func _can_select() -> bool:
	return started and (not busy or _after_move!=null) and not hud.board_blocked and not in_history() \
		and input_position.result.is_empty() and premoves.size()<MAX_PREMOVES


func can_hint() -> bool:
	if in_history():
		return started and not busy and not hud.board_blocked
	return computer_side!=0 and _can_play()


func _prepare_hint(state: Chess) -> void:
	if computer_side!=0 and state.turn!=computer_side and state.result.is_empty():
		_hint_position = state


func _clear_hint() -> void:
	if _hint_position:
		# Discard any unread bestmove before a review or the computer's turn.
		engine.close()
		_hint_position = null
	_cached_hint = {}
	_show_hint = false


func can_undo() -> bool:
	# When playing Black, the engine's opening alone can't be taken back.
	return not in_history() and game.history.size() > (1 if computer_side==1 else 0)


func _process(delta: float) -> void:
	_mix_music(delta)
	_tick_clock()
	history_hint.poll()
	if preparing.is_started() and not preparing.is_alive():
		var path: String = preparing.wait_to_finish()
		busy = false
		engine_missing = path.is_empty()
		if not engine_missing:
			_start_game(path)
	# Choosing a promotion for a premove mustn't stop the opponent's clock or search.
	if not _hint_position and (busy or (hud.board_blocked and hud.modal!="promote") or not computer_turn()):
		return
	var state := _hint_position if _hint_position else game
	var level: Dictionary = Stockfish.HINT if _hint_position else Stockfish.LEVELS[difficulty]
	var move := engine.poll_move(state,level,clock)
	if not engine.error.is_empty():
		if _hint_position:
			_hint_position = null
			if not _show_hint:
				# A failed background search mustn't interrupt play. Hint can retry.
				engine.close()
				return
		clock.pause()
		_clear_premoves()
		hud.modal = "engine_error"
	elif not move.is_empty():
		if _hint_position:
			_cached_hint = move
			_hint_position = null
		else:
			execute(move)


func _start_game(path: String) -> void:
	_clear_hint()
	engine.close()
	engine.path = path
	if hud.modal=="resume":
		_update_input_position()
	else:
		_previous_setup.clear()
		computer_side = -menu_color if menu_computer else 0
		difficulty = menu_level
		evaluate_moves = menu_computer and menu_evaluate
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
	_prepare_hint(game)


func _tick_clock() -> bool:
	if not clock.tick(game.turn):
		return false
	clock.pause()
	game.timeout()
	_clear_hint()
	hud.modal = ""
	_save()
	_finish_game()
	return true


func _finish_game() -> void:
	_clear_premoves()
	engine.close()
	_view_history(game.history.size())
	hud.banner.play(game,computer_side)
	_play(RESULT_SOUNDS[hud.banner.outcome])


func _save(move := {}) -> void:
	if save_path.is_empty():
		return
	var moves := game.uci_history() if game.result.is_empty() else PackedStringArray()
	if not move.is_empty():
		moves.append(Chess.uci(move))
	save_failed = not Autosave.write(save_path,moves,computer_side,difficulty,clock,evaluate_moves,game.history)


func _setup_values() -> Dictionary:
	return {"computer":menu_computer, "color":menu_color, "difficulty":menu_level,
		"time_control":menu_time, "evaluate_moves":menu_evaluate}


func _apply_setup(options: Dictionary) -> void:
	# Validate each field independently so one obsolete option can't break the menu.
	if options.get("computer") is bool:
		menu_computer = options.computer
	var color = options.get("color")
	if (color is int or color is float) and abs(color)==1:
		menu_color = int(color)
	var level = options.get("difficulty")
	if (level is int or level is float) and level>=0 and level<Stockfish.LEVELS.size() and level==int(level):
		menu_level = int(level)
	if options.get("time_control") is String and MatchClock.PRESETS.has(options.time_control):
		menu_time = options.time_control
	if options.get("evaluate_moves") is bool:
		menu_evaluate = options.evaluate_moves


func _save_settings() -> void:
	if settings_path.is_empty():
		return
	var settings := _setup_values()
	for team in [1,-1]:
		settings[Chess.side(team).to_lower()+"_piece_set"] = stage.piece_set(team)
	settings.night = stage.night
	settings.sound = sound
	settings.music_volume = music_volume
	settings.effects_volume = effects_volume
	if not SaveFile.write(settings_path,settings):
		push_warning("Could not save settings to "+settings_path)


static func _read_volume(value: Variant) -> int:
	if (value is int or value is float) and value>=0 and value<=100:
		return roundi(value)
	return DEFAULT_VOLUME


func _set_volume(key: String, level: int) -> void:
	level = clampi(level,0,100)
	var music := key=="music_volume"
	if music:
		music_volume = level
	else:
		effects_volume = level
	# Keep the original mix at 80%, with a finer adjustment near silence.
	var index := AudioServer.get_bus_index(&"Music" if music else &"Effects")
	if level>0:
		AudioServer.set_bus_volume_db(index,linear_to_db(pow(float(level)/DEFAULT_VOLUME,2)))
	AudioServer.set_bus_mute(index,level==0)


func _effect(cue: String) -> AudioStreamWAV:
	const CHECK_TONES := [440,660,880]
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = 24000
	var picking := cue=="pick"
	var frames := roundi(stream.mix_rate*(.12 if picking else .5))
	var samples := PackedByteArray()
	samples.resize(frames*2)
	var noise := RandomNumberGenerator.new()
	noise.seed = 51
	for i in frames:
		var t := float(i)/stream.mix_rate
		var v := 0.
		if picking:
			# A muted tap with a soft onset and a quickly damped upper tone.
			var onset := smoothstep(0.,.003,t)
			v = onset*(.24*sin(TAU*t*155)*exp(-t*58)+.09*sin(TAU*t*270)*exp(-t*105))
		else:
			for f in CHECK_TONES:
				v += sin(TAU*t*f)*exp(-t*11)/CHECK_TONES.size()
			v += noise.randf_range(-.55,.55)*exp(-t*152)
		samples.encode_s16(i*2,clampi(int(v*11500),-32767,32767))
	stream.data = samples
	return stream


func _play(stream: AudioStream) -> void:
	if sound:
		audio.stream = stream
		audio.play()


func _next_track() -> AudioStream:
	if _music_queue.is_empty():
		_music_queue.assign(MATCH_TRACKS)
		_music_queue.shuffle()
		# A new shuffle must not start with the track that just played.
		if _music_queue.size()>1 and _music_queue.back()==match_music.stream:
			return _music_queue.pop_at(randi_range(0,_music_queue.size()-2))
	return _music_queue.pop_back()


func _mix_music(delta: float) -> void:
	var menu := hud.modal in ["new","resume"]
	var step := delta/MUSIC_FADE_SECONDS if sound else 1.
	var menu_target := MENU_GAIN if sound and menu else 0.
	menu_music.set_level(move_toward(menu_music.volume_linear,menu_target,step*MENU_GAIN))
	# Leave space for the result cue, then bring the strings back for review.
	var match_level := .25 if hud.banner.visible else 1.
	_match_gain = move_toward(_match_gain,match_level if sound and not menu else 0.,step)

	# Follow the decoder rather than frame time. Both players keep their
	# positions if the menu or master mute interrupts a transition.
	var pos := match_music.get_playback_position() if match_music.playing else match_music.resume_at
	var left := match_music.stream.get_length()-pos
	var ended := match_music.volume_linear>0. and not match_music.playing
	if (left<TRACK_OVERLAP or ended) and not incoming_music.stream:
		incoming_music.stream = _next_track()
	if left<=0. or ended:
		# The incoming track is already playing. Swap the players without seeking.
		match_music.set_level(0.)
		match_music.stream = null
		match_music.resume_at = 0.
		var old := match_music
		match_music = incoming_music
		incoming_music = old
		left = match_music.stream.get_length()

	# Equal-power crossfade within the shared match volume envelope.
	var angle := maxf(0.,1.-left/TRACK_OVERLAP)*PI*.5
	match_music.set_level(_match_gain*cos(angle))
	incoming_music.set_level(_match_gain*sin(angle))


func _stop_sounds() -> void:
	audio.stop()
	for player in piece_audio.values():
		player.stop()


func _clear_selection() -> void:
	hover = -1
	drag_from = -1
	pending = -1
	selected = -1
	targets.clear()
	if hud.modal=="promote":
		hud.modal = ""


func _clear_premoves() -> void:
	premoves.clear()
	_clear_selection()
	_update_input_position()


func _update_input_position() -> void:
	input_position = _after_move if _after_move else game
	if not input_position.result.is_empty():
		premoves.clear()
		_clear_selection()
		return
	# Once the reply is known, resolve the first move against real legal moves.
	# Its victim or en passant capture square may differ from the prediction.
	if not premoves.is_empty() and input_position.turn!=computer_side:
		var first := premoves[0]
		var actual := input_position.find_uci(Chess.uci(first))
		if actual.is_empty() or actual.piece!=first.piece:
			premoves.clear()
			_clear_selection()
			return
		premoves[0] = actual
	# Pick from the end of the planned line, even if a model is still in transit.
	if not premoves.is_empty() or input_position.turn==computer_side:
		input_position = Chess.new(input_position)
		for move in premoves:
			input_position.turn = signi(move.piece)
			input_position.advance(move)
		if input_position.turn==computer_side:
			# Skip the unknown reply. Only the live board can confirm a capture.
			input_position.turn = -computer_side
			input_position.ep = -1
			input_position.moves = input_position.premove_candidates()
		else:
			input_position.moves = input_position.legal_moves()
	# A click or drag can straddle the end of an animation or search.
	if selected>=0:
		_set_targets(selected)
		if selected<0 or (pending>=0 and not targets.has(pending)):
			_clear_selection()


func _set_targets(sq: int) -> void:
	targets.clear()
	selected = -1
	if sq<0 or input_position.board[sq]*input_position.turn<=0:
		return
	selected = sq
	for m in input_position.moves:
		if m.src==sq:
			if not targets.has(m.to):
				targets[m.to]=[]
			targets[m.to].append(m)


func select(sq: int) -> void:
	_set_targets(sq if _can_select() else -1)
	if selected>=0:
		_play(effects.pick)


func destination(sq: int) -> void:
	if not targets.has(sq) or not _can_select():
		return
	if targets[sq].size()>1:
		_show_hint = false
		pending = sq
		hud.modal = "promote"
	else:
		_submit(targets[sq][0])


func _submit(move: Dictionary) -> void:
	_clear_selection()
	if _can_play():
		execute(move)
	elif _can_select():
		premoves.append(move)
		_update_input_position()


func _review_search(deadline: int, only_move := "") -> Dictionary:
	while Time.get_ticks_msec()<deadline:
		var choice := engine.poll_move(game,Stockfish.REVIEW,null,only_move)
		if not engine.error.is_empty():
			break
		if not choice.is_empty():
			return choice
		await get_tree().process_frame
	return {}


func _review_move(move: Dictionary) -> void:
	# Compare both choices from the player's position while the move animates.
	reviewing = true
	var deadline := Time.get_ticks_msec()+2500
	var best := await _review_search(deadline)
	if best==move:
		_grade = Stockfish.GRADES[0]
	elif not best.is_empty() and engine.score!=null:
		var best_score: int = engine.score
		var played := await _review_search(deadline,Chess.uci(move))
		if played==move and engine.score!=null:
			_grade = Stockfish.grade(best_score,engine.score)
	if _grade.is_empty():
		# A failed optional review must never supply the computer's next move.
		engine.close()
		_grade = "Review unavailable"
	reviewing = false


func execute(move: Dictionary) -> void:
	# Stockfish can finish thinking while an earlier position is on screen.
	var live := not in_history()
	if not live and not computer_turn():
		return
	if busy or not game.result.is_empty() or not game.moves.has(move) or _tick_clock():
		return
	clock.finish_move(game.turn)
	_clear_hint()
	busy = true
	# Lock in the accepted move even if the app closes during the animation.
	_save(move)
	_after_move = Chess.new(game)
	_after_move.play(move)
	_update_input_position()
	_grade = ""
	if computer_turn():
		# Analyze the reply during the animation without advancing the live board.
		_prepare_hint(_after_move)
	elif evaluate_moves and computer_side!=0:
		_review_move(move)
	if live:
		await stage.perform(move)
	while reviewing:
		await get_tree().process_frame
	game.play(move)
	_after_move = null
	if not _grade.is_empty():
		game.history.back().grade = _grade
		_save()
	busy = false
	if live:
		view_ply = game.history.size()
		hud.scroll = 0
	elif game.history.size()%2==1:
		hud.scroll_moves(1)
	if not game.result.is_empty():
		_finish_game()
	else:
		_update_input_position()
		clock.start()
		if live and game.check:
			_play(effects.check)
		if not premoves.is_empty() and not computer_turn():
			execute(premoves.pop_front())


func _action(key: String) -> void:
	if busy and key=="cancel" and hud.modal in ["","promote"]:
		_clear_premoves()
		return
	if busy and key not in ["reset","flip","sound","volume","panel","day","night"] \
			and not (hud.modal=="promote" and key.is_valid_int()):
		return
	if hud.credits.visible or key=="credits":
		hud.hits.clear()
		hud.credits.action(key)
		return
	if _tick_clock():
		return
	if key.is_valid_int() and hud.modal=="promote":
		hud.modal = ""
		for m in targets[pending]:
			if m.promote==key.to_int():
				_submit(m)
				break
		return
	if key in ["help","new","visuals"]:
		clock.pause()
		if computer_turn():
			# Don't leave a search waiting on a full pipe while a menu is open.
			engine.close()
	if key in ["help","new"]:
		_clear_premoves()
		_show_hint = false
		history_hint.shown = false
	match key:
		_ when key.begins_with("history_"):
			_view_history(key.trim_prefix("history_").to_int())
		"latest":
			_view_history(game.history.size())
		"evaluate":
			if hud.modal=="new" and menu_computer:
				menu_evaluate = not menu_evaluate
				_save_settings()
			elif started and hud.modal=="" and computer_side!=0:
				evaluate_moves = not evaluate_moves
				menu_evaluate = evaluate_moves
				_save_settings()
				_save()
		"hint":
			if not can_hint():
				return
			if in_history():
				history_hint.toggle(game,view_ply,engine.path)
			else:
				_show_hint = not _show_hint
				if hint_pending and not _hint_position:
					_prepare_hint(game)
		"panel":
			hud.panel_open = not hud.panel_open
			hover = -1
		"help":
			hud.modal = "help"
		"cancel":
			if hud.visuals_open:
				hud.visuals_open = false
				hud.hits.clear()
				if hud.modal=="" and game.result.is_empty():
					clock.start()
				return
			if hud.modal=="" and in_history():
				_view_history(game.history.size())
				return
			hud.banner.hide()
			if hud.modal=="new" and not _previous_setup.is_empty():
				_apply_setup(_previous_setup)
				_previous_setup.clear()
				_save_settings()
			if not started and hud.modal=="new" and not game.history.is_empty():
				engine_missing = false
				hud.modal = "resume"
				return
			if not started or hud.modal=="engine_error":
				return
			_show_hint = false
			if hud.modal in ["help","new"] and game.result.is_empty():
				clock.start()
			hud.modal = ""
			_clear_premoves()
		"reset","flip":
			stage.reset_view(key=="flip")
		_ when key.get_slice("_",0) in ["white","black"] and key.get_slice("_",1) in Stage.ARMIES:
			stage.set_piece_set(1 if key.begins_with("white_") else -1,key.get_slice("_",1))
			_save_settings()
		"day","night":
			stage.night = key=="night"
			_save_settings()
		"visuals","volume":
			hud.hits.clear()
			hud.visuals_open = key=="visuals"
			hud.volume_open = key=="volume"
			hover = -1
			orbiting = false
			panning = false
		"sound":
			sound = not sound
			_save_settings()
			if sound:
				_play(effects.pick)
			else:
				_mix_music(0.)
				_stop_sounds()
		"undo":
			if can_undo():
				clock.pause()
				_clear_hint()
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
				_prepare_hint(game)
		"new":
			_previous_setup = _setup_values()
			engine_missing = false
			hud.modal = "new"
		"computer","local":
			menu_computer = key!="local"
			engine_missing = false
			_save_settings()
		"white","black":
			menu_color = 1 if key=="white" else -1
			_save_settings()
		"level0","level1","level2","level3":
			menu_level = key.right(1).to_int()
			_save_settings()
		_ when key.begins_with("time_"):
			menu_time = key.trim_prefix("time_")
			_save_settings()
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
				_clear_premoves()
				evaluate_moves = false
				_save()
				started = true
			else:
				engine.path = Stockfish.executable()
				_prepare_hint(game)
			hud.modal = ""
			clock.start()


func _refresh(ply := -1) -> void:
	_stop_sounds()
	hud.banner.hide()
	history_hint.clear()
	_show_hint = false
	_clear_premoves()
	view_ply = game.history.size() if ply<0 else ply
	hud.reveal_move(view_ply)
	stage.populate(view_board)


func _drag_volume(x: float) -> void:
	var bar: Rect2 = hud.hits[pressed]
	_set_volume(pressed,roundi(100.*(x-bar.position.x)/bar.size.x))


func _finish_volume_drag() -> void:
	# Apply changes live and save once when the user releases the slider.
	_save_settings()
	if pressed=="effects_volume" and effects_volume>0 and not audio.playing:
		_play(effects.pick)
	pressed = ""


func _volume_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_ESCAPE:
		if pressed in VOLUME_SLIDERS:
			_finish_volume_drag()
		hud.volume_open = false
		pressed = ""
	elif event is InputEventMouseMotion:
		if pressed in VOLUME_SLIDERS:
			_drag_volume(event.position.x)
		var active := hud.action_at(event.position)!="" or pressed in VOLUME_SLIDERS
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if active else Input.CURSOR_ARROW)
	elif event is InputEventMouseButton:
		var key := hud.action_at(event.position)
		if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			if event.pressed and key in VOLUME_SLIDERS and pressed=="":
				var level := music_volume if key=="music_volume" else effects_volume
				_set_volume(key,level+(5 if event.button_index==MOUSE_BUTTON_WHEEL_UP else -5))
				_save_settings()
			return
		if event.button_index!=MOUSE_BUTTON_LEFT:
			return
		if event.pressed:
			pressed = key
			if key in VOLUME_SLIDERS:
				_drag_volume(event.position.x)
			elif key=="" and not hud.volume_box.has_point(event.position):
				hud.volume_open = false
		elif pressed in VOLUME_SLIDERS:
			_drag_volume(event.position.x)
			_finish_volume_drag()
		else:
			if pressed==key and key in ["volume","close_volume"]:
				hud.volume_open = false
			elif pressed==key and key=="sound":
				_action("sound")
			pressed = ""


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F2:
		hud.debug_mode = not hud.debug_mode
		return
	if hud.volume_open:
		_volume_input(event)
		return
	# Don't scroll history or move the camera through a dialog.
	if (hud.credits.visible or hud.visuals_open) and event is InputEventMouseButton and event.button_index!=MOUSE_BUTTON_LEFT:
		return
	# A timeout or engine startup can close the popup during a drag.
	if pressed in VOLUME_SLIDERS:
		_save_settings()
		pressed = ""
	if event is InputEventKey and event.pressed:
		if event.keycode in [KEY_LEFT,KEY_RIGHT]:
			_view_history(view_ply+(-1 if event.keycode==KEY_LEFT else 1))
		elif event.echo:
			return
		elif event.keycode == KEY_ESCAPE:
			_action("cancel")
		elif not hud.board_blocked:
			match event.keycode:
				KEY_F: _action("flip")
				KEY_H: _action("hint")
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
		if _can_select() and not (orbiting or panning or hud.over_panel(event.position)):
			hover = stage.pick(event.position,targets.keys())
		var interactive := hud.action_at(event.position)!="" or (hover>=0 and
			(targets.has(hover) or input_position.board[hover]*input_position.turn>0))
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if interactive else Input.CURSOR_ARROW)
	if event is InputEventMouseButton:
		_mouse(event)


func _mouse(event: InputEventMouseButton) -> void:
	var pos := event.position
	var on_panel := hud.over_panel(pos)
	var blocked := on_panel or hud.board_blocked
	match event.button_index:
		MOUSE_BUTTON_RIGHT:
			orbiting = event.pressed and not blocked
		MOUSE_BUTTON_MIDDLE:
			panning = event.pressed and not blocked
		MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
			if not event.pressed or hud.action_at(pos) in ["panel","hint","latest"]:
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
				if blocked or orbiting or panning:
					return
				if hud.banner.visible:
					hud.banner.hide()
					return
				if not _can_select():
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
				elif not blocked and drag_from>=0 and drag_from==selected and pos.distance_to(down_pos)>9:
					destination(stage.pick(pos,targets.keys()))
				pressed = ""
				drag_from = -1


