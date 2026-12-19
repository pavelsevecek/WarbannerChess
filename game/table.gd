extends Node3D

const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
const HUD = preload("res://game/hud.gd")
const Stockfish = preload("res://game/stockfish.gd")
const HistoryHint = preload("res://game/history_hint.gd")
const Autosave = preload("res://game/autosave.gd")
const Campaign = preload("res://game/campaign.gd")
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
# Each slider defaults to the original mix (0 dB on its bus).
const VOLUME_SLIDERS := {"music_volume":45,"effects_volume":80}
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
	&"bow_shot": preload("res://assets/bow_shot.ogg"),
	&"longbow": preload("res://assets/longbow.ogg"),
	&"staff": preload("res://assets/staff.ogg"),
	&"ram": preload("res://assets/ram.ogg"),
	&"greatsword": preload("res://assets/greatsword.ogg"),
	&"scepter": preload("res://assets/scepter.ogg"),
}
var save_path := SaveFile.directory().path_join(SaveFile.AUTOSAVE)
var settings_path := SaveFile.directory().path_join(SaveFile.SETTINGS)
var campaign_path := SaveFile.directory().path_join(SaveFile.CAMPAIGN)
var campaign: Campaign
# Keep the board's game number while reviewing a win. The save already points to the next game.
var campaign_index := -1
var challenge_game := 0
var in_campaign: bool:
	get: return campaign_index>=0
var campaign_level := {}
var campaign_army := ""
var campaign_time := MatchClock.UNLIMITED
var challenge_target := -1
var challenge_from_setup := false
var _campaign_origin := ""
var _regular_visuals := {}
var _show_progress := false
var _campaign_review_pending := false
var _before_archive := {}
var in_archive: bool:
	get: return not _before_archive.is_empty()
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
var menu_show_opening := true
var show_opening := menu_show_opening
var show_coordinates := true
var _openings: JSON
var reviewing := false
var _grade := ""
var _ungraded: Array[int] = []
var _review_position: Chess
var _analysis_failures := 0
var preparing := Thread.new()
var _starting_game := false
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
var music_volume: int = VOLUME_SLIDERS.music_volume
var effects_volume: int = VOLUME_SLIDERS.effects_volume
var pending := -1
var drag_from := -1
var down_pos := Vector2.ZERO
var pressed := ""
var orbiting := false
var panning := false
var audio := AudioStreamPlayer.new()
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


func _load_match(saved: Dictionary) -> void:
	game = saved.game if not saved.is_empty() else Chess.new()
	clock = saved.clock if not saved.is_empty() else MatchClock.new()
	computer_side = saved.get("computer_side",0)
	difficulty = saved.get("difficulty",1)
	evaluate_moves = saved.get("evaluate_moves",false)
	show_opening = saved.get("show_opening",menu_show_opening)
	stage.flipped = computer_side==1


func _ready() -> void:
	var folder := SaveFile.directory()
	if save_path==folder.path_join(SaveFile.AUTOSAVE) and settings_path==folder.path_join(SaveFile.SETTINGS):
		SaveFile.prepare_directory(folder,"user://")
	elif campaign_path==folder.path_join(SaveFile.CAMPAIGN):
		# A table with temporary or disabled saves should never touch the player's campaign.
		campaign_path = "" if save_path.is_empty() else save_path+".campaign"
	campaign = Campaign.read(campaign_path)
	var saved := Autosave.read(save_path)
	if not saved.is_empty():
		_load_match(saved)
		stage.yaw = PI if stage.flipped else 0.
		# Use the match as a starting point for players upgrading from an older save.
		menu_computer = computer_side!=0
		menu_color = -computer_side if menu_computer else 1
		menu_level = difficulty
		menu_time = clock.preset
		menu_evaluate = evaluate_moves
		menu_show_opening = show_opening
	var settings := SaveFile.read(settings_path)
	_apply_setup(settings)
	# Older settings used a single piece set for both colors.
	for team in [1,-1]:
		var choice = settings.get(Chess.side(team).to_lower()+"_piece_set",settings.get("piece_set"))
		if choice is String:
			stage.set_piece_set(team,choice)
	if settings.get("environment") is String:
		stage.environment = settings.environment
	if settings.get("night") is bool:
		stage.night = settings.night
	if settings.get("show_coordinates") is bool:
		show_coordinates = settings.show_coordinates
	if settings.get("sound") is bool:
		sound = settings.sound
	for key in VOLUME_SLIDERS:
		_set_volume(key,_read_volume(settings.get(key),VOLUME_SLIDERS[key]))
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
	# Selecting a reply should let the check drum ring out.
	_add_piece_sound(&"pick",_pick_sound(),1)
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
	if started and clock.preset!=MatchClock.UNLIMITED and (in_campaign or not game.history.is_empty()) \
			and game.result.is_empty() and (not busy or _starting_game):
		if clock.tick(game.turn):
			game.timeout()
		_save()
	if preparing.is_started():
		preparing.wait_to_finish()
	history_hint.clear()
	engine.close()


func computer_turn() -> bool:
	return game.turn==computer_side and game.result.is_empty()


func in_history() -> bool:
	return view_ply<game.history.size()


func allows_analysis() -> bool:
	return not in_campaign or (not game.result.is_empty() and not _campaign_review_pending)


func move_grade(index: int) -> String:
	if not allows_analysis():
		return ""
	var entry := game.history[index]
	if game.result.is_empty():
		return entry.get("grade","") if evaluate_moves else ""
	if _ungraded.has(index):
		return "Analyzing…"
	return entry.get("grade",Stockfish.UNAVAILABLE)


func opening_name() -> String:
	if not show_opening or view_ply==0:
		return ""
	if not _openings:
		_openings = load("res://game/openings.json")
	# Cache each name on its move so undo and review follow the same line.
	# On resume or mid-game activation, catch up only to the displayed move.
	var start := view_ply
	while start>0 and not game.history[start-1].has("opening"):
		start -= 1
	var label: String = game.history[start-1].opening if start>0 else ""
	for i in range(start,view_ply):
		var entry := game.history[i]
		entry.opening = _openings.data.get(entry.position_after,label)
		# A different position can still have the same opening name.
		entry.opening_age = game.history[i-1].opening_age+1 if i>0 and entry.opening==label else 0
		label = entry.opening
	return label


func _view_history(ply: int) -> void:
	if not started or busy or hud.board_blocked:
		return
	ply = clampi(ply,0,game.history.size())
	if ply!=view_ply:
		_refresh(ply)


func live_turn() -> bool:
	return started and not busy and not hud.board_blocked and not in_history() \
		and game.result.is_empty()


func resigning_side() -> int:
	return -computer_side if computer_side!=0 else game.turn


func _can_play() -> bool:
	return live_turn() and not computer_turn()


func _can_select() -> bool:
	return started and (not busy or _after_move!=null) and not hud.board_blocked and not in_history() \
		and input_position.result.is_empty() and premoves.size()<MAX_PREMOVES


func can_hint() -> bool:
	if not allows_analysis():
		return false
	if in_history():
		return started and not busy and not hud.board_blocked
	return computer_side!=0 and _can_play()


func _prepare_hint(state: Chess) -> void:
	if not in_campaign and computer_side!=0 and state.turn!=computer_side and state.result.is_empty():
		_hint_position = state


func _clear_hint() -> void:
	if _hint_position:
		# Discard any unread bestmove before a review or the computer's turn.
		engine.close()
		_hint_position = null
	_cached_hint = {}
	_show_hint = false


func can_undo() -> bool:
	if in_campaign:
		return false
	# When playing Black, the engine's opening alone can't be taken back.
	return not in_history() and game.history.size() > (1 if computer_side==1 else 0)


func _prepare_engine() -> bool:
	# Local history hints and postgame analysis can request the same unpack.
	return preparing.is_started() or preparing.start(Stockfish.executable)==OK


func _process(delta: float) -> void:
	_mix_music(delta)
	_tick_clock()
	if _show_progress and not hud.banner.visible and not hud.board_blocked:
		_open_campaign()
	if preparing.is_started() and not preparing.is_alive():
		var path: String = preparing.wait_to_finish()
		if _starting_game:
			_starting_game = false
			busy = false
			engine_missing = path.is_empty()
			if not engine_missing:
				_start_game(path)
		else:
			engine.path = path
	if not preparing.is_started():
		history_hint.poll(engine.path)
		if not _ungraded.is_empty():
			_poll_analysis()
	# Choosing a promotion for a premove mustn't stop the opponent's clock or search.
	if not _hint_position and (busy or (hud.board_blocked and hud.modal!="promote") or not computer_turn()):
		return
	var state := _hint_position if _hint_position else game
	var level: Dictionary = campaign_level if in_campaign else Stockfish.LEVELS[difficulty]
	if _hint_position:
		level = Stockfish.HINT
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
	_stop_analysis()
	engine.path = path
	if hud.modal=="resume":
		_update_input_position()
	else:
		_previous_setup.clear()
		if hud.modal in ["campaign_setup","campaign","challenge"]:
			_start_campaign_game()
		else:
			computer_side = -menu_color if menu_computer else 0
			difficulty = menu_level
			evaluate_moves = menu_computer and menu_evaluate
			show_opening = menu_show_opening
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


func _open_campaign() -> void:
	if in_archive:
		_close_archive()
		return
	_campaign_origin = hud.modal
	_show_progress = false
	engine_missing = false
	if campaign:
		hud.modal = "campaign"
	else:
		_campaign_setup()


func _campaign_setup() -> void:
	campaign_army = stage.piece_set(menu_color)
	campaign_time = menu_time
	hud.modal = "campaign_setup"


func _campaign_action(key: String) -> void:
	var setup := hud.modal=="campaign_setup"
	if hud.modal=="challenge":
		if key=="cancel":
			engine_missing = false
			hud.modal = "campaign_setup" if challenge_from_setup else "campaign"
		elif key=="campaign_play":
			_request_engine()
	elif not setup and key.begins_with("review_"):
		var number := key.trim_prefix("review_")
		if number.is_valid_int():
			_open_archive(number.to_int())
	elif key.begins_with("challenge_"):
		var index := key.trim_prefix("challenge_").to_int()
		var run := Campaign.new(campaign_army,campaign_time) if setup else campaign
		if run.can_challenge(index):
			challenge_target = index
			challenge_from_setup = setup
			hud.modal = "challenge"
	elif key=="cancel":
		engine_missing = false
		if setup and campaign:
			hud.modal = "campaign"
		else:
			hud.modal = _campaign_origin
			if hud.modal=="" and game.result.is_empty():
				clock.start()
			elif _campaign_review_pending:
				_start_analysis()
	elif key=="campaign_play":
		if setup or (campaign.wins<Campaign.TOTAL and (not in_campaign or not game.result.is_empty())):
			_request_engine()
	elif key=="main_menu" and in_campaign:
		_leave_campaign()
	elif key=="new_campaign" and not setup and not in_campaign:
		_campaign_setup()
	elif setup:
		var army := key.trim_prefix("army_")
		var preset := key.trim_prefix("time_")
		if army in Stage.ARMIES:
			campaign_army = army
		elif preset in MatchClock.PRESETS:
			campaign_time = preset


func _request_engine() -> void:
	# Verify and unpack the bundled engine without stalling rendering.
	_starting_game = _prepare_engine()
	busy = _starting_game
	engine_missing = not busy


func _start_campaign_game() -> void:
	if not in_campaign:
		_regular_visuals = _visuals()
		# Keep the time spent before opening New game in the separate ordinary save.
		if started and game.result.is_empty():
			_save()
	var challenge := hud.modal=="challenge"
	if hud.modal=="campaign_setup" or (challenge and challenge_from_setup):
		campaign = Campaign.new(campaign_army,campaign_time)
	if challenge:
		if in_campaign and game.result.is_empty():
			_save()
		campaign.start_challenge(challenge_target)
	challenge_game = campaign.challenge_game
	if campaign.match_data.is_empty():
		game = Chess.new()
		clock = MatchClock.new(campaign.preset)
		show_opening = menu_show_opening
	else:
		_load_match(campaign.match_data)
	_set_campaign_step(campaign.current)


func _set_campaign_step(index: int) -> void:
	campaign_index = index
	var step := campaign.game_step(index)
	campaign_level = Stockfish.campaign_level(step.elo)
	evaluate_moves = false
	computer_side = -step.side
	stage.set_piece_set(step.side,campaign.army)
	stage.set_piece_set(computer_side,step.army)
	stage.environment = step.environment
	stage.night = step.night


func _open_archive(index: int) -> void:
	var saved := campaign.review(index)
	if saved.is_empty():
		return
	# Keep the paused board, including an unfinished challenge or a different
	# game's postgame review. The campaign save always belongs to that board.
	if started and game.result.is_empty():
		_save()
	_before_archive = {"game":game, "clock":clock, "computer_side":computer_side,
		"difficulty":difficulty, "evaluate_moves":evaluate_moves, "show_opening":show_opening,
		"index":campaign_index, "level":campaign_level, "pending":_campaign_review_pending,
		"analyzing":not _ungraded.is_empty(), "started":started, "ply":view_ply,
		"panel":hud.panel_open, "scroll":hud.scroll, "visuals":_visuals(),
		"flipped":stage.flipped, "yaw":stage.yaw, "elevation":stage.elevation,
		"zoom":stage.zoom, "focus":stage.focus}
	if not in_campaign:
		_regular_visuals = _before_archive.visuals
	_clear_hint()
	_stop_analysis()
	_load_match(saved)
	_set_campaign_step(index)
	started = true
	hud.game = game
	hud.panel_open = true
	hud.modal = ""
	_refresh(game.history.size())
	stage.reset_view()
	_start_analysis()


func _close_archive() -> void:
	_stop_analysis()
	var previous := _before_archive
	_before_archive = {}
	_load_match(previous)
	campaign_index = previous.index
	campaign_level = previous.level
	_campaign_review_pending = previous.pending
	started = previous.started
	hud.game = game
	hud.panel_open = previous.panel
	hud.modal = "campaign"
	_restore_visuals(previous.visuals)
	if not in_campaign:
		_regular_visuals = {}
	_refresh(previous.ply)
	hud.scroll = previous.scroll
	if stage.rotating:
		stage.rotating.kill()
	stage.flipped = previous.flipped
	stage.yaw = previous.yaw
	stage.elevation = previous.elevation
	stage.zoom = previous.zoom
	stage.focus = previous.focus
	stage.frame()
	if previous.analyzing:
		_start_analysis()


func _leave_campaign() -> void:
	clock.pause()
	_save()
	_clear_hint()
	_stop_analysis()
	_show_progress = false
	campaign_index = -1
	challenge_game = 0
	started = false
	engine_missing = false
	var saved := Autosave.read(save_path)
	_load_match(saved)
	hud.game = game
	hud.modal = "new" if saved.is_empty() else "resume"
	_restore_visuals(_regular_visuals)
	_regular_visuals.clear()
	_refresh()
	stage.reset_view()


func _tick_clock() -> bool:
	if not clock.tick(game.turn):
		return false
	game.timeout()
	_finish_game()
	return true


func _finish_game() -> void:
	clock.pause()
	_clear_hint()
	hud.modal = ""
	_save()
	_clear_premoves()
	engine.close()
	# A computer move can finish while an earlier position is on screen.
	if in_history():
		_refresh()
	if game.reason=="Checkmate":
		stage.kneel(game.turn)
	hud.banner.play(game,computer_side)
	_play(RESULT_SOUNDS[hud.banner.outcome])
	if in_campaign:
		_show_progress = true
		# Wait for Review game so advancing or retrying skips the searches.
		_campaign_review_pending = true
	else:
		_start_analysis()


func _start_analysis() -> void:
	_campaign_review_pending = false
	for i in game.history.size():
		if game.history[i].get("grade") not in Stockfish.GRADES:
			_ungraded.append(i)
	if not _ungraded.is_empty() and engine.path.is_empty():
		_prepare_engine()


func _stop_analysis() -> void:
	_campaign_review_pending = false
	_ungraded.clear()
	_review_position = null
	_analysis_failures = 0
	engine.close()


func _poll_analysis() -> void:
	# Finish the current search, then prioritize the displayed move. Otherwise
	# work back from the end, where the player starts reviewing the game.
	if engine.path.is_empty():
		_stop_analysis()
		return
	if not _review_position:
		var index: int = view_ply-1 if _ungraded.has(view_ply-1) else _ungraded.back()
		_review_position = Chess.new(game,index)
	var idx := _review_position.history.size()
	var entry := game.history[idx]
	var grade := engine.poll_grade(_review_position,entry.move)
	if grade.is_empty():
		return
	entry.grade = grade
	entry.postgame = true
	_ungraded.erase(idx)
	_review_position = null
	# A broken executable should not be relaunched for every remaining move.
	_analysis_failures = _analysis_failures+1 if grade==Stockfish.UNAVAILABLE else 0
	if _ungraded.is_empty() or _analysis_failures>=2:
		_stop_analysis()


func _save(accepted: Chess = null) -> void:
	if in_archive:
		return
	var position := accepted if accepted else game
	if in_campaign:
		if position.result.is_empty():
			save_failed = not campaign.save(campaign_path,position,clock,show_opening)
		else:
			campaign.finish(campaign_index,position.winner==-computer_side,position,clock,show_opening)
			save_failed = not campaign.save(campaign_path)
		return
	if save_path.is_empty():
		return
	var moves := position.uci_history() if position.result.is_empty() else PackedStringArray()
	save_failed = not Autosave.write(save_path,moves,computer_side,difficulty,clock,evaluate_moves,
		position.history,show_opening)


func _setup_values() -> Dictionary:
	return {"computer":menu_computer, "color":menu_color, "difficulty":menu_level,
		"time_control":menu_time, "evaluate_moves":menu_evaluate, "show_opening":menu_show_opening}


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
	if options.get("show_opening") is bool:
		menu_show_opening = options.show_opening


func _visuals() -> Dictionary:
	return {"white_piece_set":stage.piece_set(1), "black_piece_set":stage.piece_set(-1),
		"environment":stage.environment, "night":stage.night, "show_coordinates":show_coordinates}


func _restore_visuals(visuals: Dictionary) -> void:
	stage.set_piece_set(1,visuals.white_piece_set)
	stage.set_piece_set(-1,visuals.black_piece_set)
	stage.environment = visuals.environment
	stage.night = visuals.night


func _save_settings() -> void:
	if settings_path.is_empty():
		return
	var settings := _setup_values()
	settings.merge(_regular_visuals if in_campaign else _visuals())
	settings.sound = sound
	settings.music_volume = music_volume
	settings.effects_volume = effects_volume
	if not SaveFile.write(settings_path,settings):
		push_warning("Could not save settings to "+settings_path)


static func _read_volume(value: Variant, fallback: int) -> int:
	if (value is int or value is float) and value>=0 and value<=100:
		return roundi(value)
	return fallback


func _set_volume(key: String, level: int) -> void:
	level = clampi(level,0,100)
	var music := key=="music_volume"
	if music:
		music_volume = level
	else:
		effects_volume = level
	# The quadratic curve gives finer adjustment near silence.
	var index := AudioServer.get_bus_index(&"Music" if music else &"Effects")
	if level>0:
		AudioServer.set_bus_volume_db(index,linear_to_db(pow(float(level)/VOLUME_SLIDERS[key],2)))
	AudioServer.set_bus_mute(index,level==0)


func _pick_sound() -> AudioStreamWAV:
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = 24000
	var frames := roundi(stream.mix_rate*.12)
	var samples := PackedByteArray()
	samples.resize(frames*2)
	# A muted tap with a soft onset and a quickly damped upper tone.
	for i in frames:
		var t := float(i)/stream.mix_rate
		var onset := smoothstep(0.,.003,t)
		var v := onset*(.24*sin(TAU*t*155)*exp(-t*58)+.09*sin(TAU*t*270)*exp(-t*105))
		samples.encode_s16(i*2,clampi(int(v*11500),-32767,32767))
	stream.data = samples
	return stream


func _play_pick() -> void:
	if sound:
		piece_audio.pick.play()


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
	var menu := hud.modal in ["new","resume"] or (not in_campaign and hud.modal in ["campaign","campaign_setup","challenge"])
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
		_play_pick()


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


func _review_move(move: Dictionary) -> void:
	reviewing = true
	while _grade.is_empty():
		_grade = engine.poll_grade(game,move)
		if _grade.is_empty():
			await get_tree().process_frame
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
	_after_move = Chess.new(game)
	_after_move.play(move)
	_save(_after_move)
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
	busy = false
	if live:
		view_ply = game.history.size()
		hud.scroll = 0
	elif game.history.size()%2==1:
		hud.scroll_moves(1)
	if not game.result.is_empty():
		_finish_game()
	else:
		if not _grade.is_empty():
			_save()
		_update_input_position()
		clock.start()
		if live and game.check:
			_play(preload("res://assets/check.ogg"))
		if not premoves.is_empty() and not computer_turn():
			execute(premoves.pop_front())


func _action(key: String) -> void:
	if busy and key=="cancel" and hud.modal in ["","promote"]:
		_clear_premoves()
		return
	if busy and key not in ["reset","flip","sound","volume","panel","day","night"] \
			and not (hud.modal=="promote" and key.is_valid_int()):
		return
	if hud.modal in ["campaign_setup","campaign","challenge"]:
		if not busy:
			_campaign_action(key)
		return
	if in_campaign and key in ["visuals","new"]:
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
	if key=="resign" and not live_turn():
		return
	if key in ["help","new","visuals","resign","campaign"]:
		clock.pause()
		if computer_turn():
			# Don't leave a search waiting on a full pipe while a menu is open.
			engine.close()
	if key in ["help","new","campaign"]:
		_clear_premoves()
		_show_hint = false
		history_hint.shown = false
	match key:
		"campaign":
			_open_campaign()
		"main_menu":
			if in_archive:
				_close_archive()
			elif in_campaign:
				_leave_campaign()
		_ when key.begins_with("history_"):
			_view_history(key.trim_prefix("history_").to_int())
		"latest":
			_view_history(game.history.size())
		"opening":
			if hud.modal=="new":
				menu_show_opening = not menu_show_opening
				_save_settings()
			elif started and hud.modal=="":
				show_opening = not show_opening
				if in_archive:
					return
				menu_show_opening = show_opening
				_save_settings()
				_save()
		"hint":
			if not can_hint():
				return
			if in_history():
				history_hint.toggle(game,view_ply)
				if history_hint.pending and engine.path.is_empty():
					_prepare_engine()
			else:
				_show_hint = not _show_hint
				if hint_pending and not _hint_position:
					_prepare_hint(game)
		"panel":
			hud.panel_open = not hud.panel_open
			hover = -1
		"help","resign":
			hud.modal = key
		"confirm_resign":
			if hud.modal=="resign":
				game.resign(resigning_side())
				_finish_game()
		"cancel":
			if hud.modal=="resign":
				hud.modal = ""
				clock.start()
				return
			if hud.visuals_open:
				hud.visuals_open = false
				hud.hits.clear()
				if hud.modal=="" and game.result.is_empty():
					clock.start()
				return
			if hud.modal=="" and in_history():
				_view_history(game.history.size())
				return
			if hud.modal=="" and in_archive:
				_close_archive()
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
				_play_pick()
			else:
				_mix_music(0.)
				_stop_sounds()
		"undo":
			if can_undo():
				clock.pause()
				_clear_hint()
				if not game.result.is_empty():
					_stop_analysis()
					# Only live grades belong in a resumed match and its autosave.
					for entry in game.history:
						if entry.erase("postgame"):
							entry.erase("grade")
				elif computer_turn():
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
		"retry":
			engine.close()
			engine.path = Stockfish.executable()
			_prepare_hint(game)
			hud.modal = ""
			clock.start()
		_ when not in_campaign:
			_single_match_action(key)


# Only standalone games expose custom rules, appearance and engine assistance.
func _single_match_action(key: String) -> void:
	match key:
		"evaluate":
			if hud.modal=="new" and menu_computer:
				menu_evaluate = not menu_evaluate
				_save_settings()
			elif started and hud.modal=="" and computer_side!=0 and game.result.is_empty():
				evaluate_moves = not evaluate_moves
				menu_evaluate = evaluate_moves
				_save_settings()
				_save()
		_ when key.get_slice("_",0) in ["white","black"] and key.get_slice("_",1) in Stage.ARMIES:
			stage.set_piece_set(1 if key.begins_with("white_") else -1,key.get_slice("_",1))
			_save_settings()
		_ when key.begins_with("environment_"):
			stage.environment = key.trim_prefix("environment_")
			_save_settings()
		"day","night":
			stage.night = key=="night"
			_save_settings()
		"coordinates":
			show_coordinates = not show_coordinates
			_save_settings()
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
				_request_engine()
			else:
				_start_game("")
		"continue_local":
			engine.close()
			_clear_hint()
			computer_side = 0
			_clear_premoves()
			evaluate_moves = false
			_save()
			started = true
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
	var reviewing_mate := ply==game.history.size() and game.reason=="Checkmate"
	stage.populate(view_board,game.turn if reviewing_mate else 0)


func _drag_volume(x: float) -> void:
	var bar: Rect2 = hud.hits[pressed]
	_set_volume(pressed,roundi(100.*(x-bar.position.x)/bar.size.x))


func _finish_volume_drag() -> void:
	# Apply changes live and save once when the user releases the slider.
	_save_settings()
	if pressed=="effects_volume" and effects_volume>0 and not audio.playing:
		_play_pick()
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


