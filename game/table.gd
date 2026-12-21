extends Node3D

signal variation_finished

const Stage = preload("res://game/stage.gd")
const Chess = preload("res://game/chess.gd")
const HUD = preload("res://game/hud.gd")
const Stockfish = preload("res://game/stockfish.gd")
const OpeningBook = preload("res://game/opening_book.gd")
const MatePatterns = preload("res://game/mate_patterns.gd")
const HistoryHint = preload("res://game/history_hint.gd")
const MistakeReview = preload("res://game/mistake_review.gd")
const Autosave = preload("res://game/autosave.gd")
const Campaign = preload("res://game/campaign.gd")
const Puzzle = preload("res://game/puzzle.gd")
const PuzzleBook = preload("res://game/puzzle_book.gd")
const PersonalPuzzles = preload("res://game/personal_puzzles.gd")
const SaveFile = preload("res://game/save_file.gd")
const MatchClock = preload("res://game/match_clock.gd")
const LanMatch = preload("res://game/lan_match.gd")
const MAX_PREMOVES := 5
const PUZZLE_ADVANCE_SECONDS := 1.5
const MUSIC_FADE_SECONDS := 1.6
const TRACK_OVERLAP := 8.
const SKIP_FADE_SECONDS := .35
const MATCH_TRACKS = [
	preload("res://assets/long_watch.ogg"),
	preload("res://assets/lanterns.ogg"),
	preload("res://assets/stone_and_sky.ogg"),
	preload("res://assets/orchard_gate.ogg"),
	preload("res://assets/bells_at_dusk.ogg"),
	preload("res://assets/weavers_road.ogg"),
]
const MENU_GAIN := 2.
# Each slider defaults to the original mix (0 dB on its bus).
const VOLUME_SLIDERS := {"music_volume":45,"effects_volume":80}
# The last slider stop is Off. Only numeric speeds reach the animation players.
const ANIMATION_OFF := Stage.MAX_ANIMATION_SPEED+Stage.ANIMATION_SPEED_STEP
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
var puzzle_path := SaveFile.directory().path_join(SaveFile.PUZZLES)
var personal_path := SaveFile.directory().path_join(SaveFile.PERSONAL)
var personal: PersonalPuzzles:
	get:
		if not personal:
			personal = PersonalPuzzles.new(personal_path)
		return personal
var personal_entry := {}
var personal_hinted := false
var personal_page := 0
var personal_error := ""
var _pending_personal := -1
var puzzles: PuzzleBook
var puzzle: Puzzle
var puzzle_auto_advance := false
var puzzle_advance_progress := 0.
var puzzle_error := false
var _puzzle_origin := ""
var _before_puzzle := {}
var lesson: MistakeReview
var _before_lesson := {}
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
var lan := LanMatch.new()
var lan_hosting := true
var lan_color := 1
var lan_time := MatchClock.UNLIMITED
var lan_addresses := PackedStringArray()
var lan_error := ""
var _before_lan := {}
var in_lan: bool:
	get: return not _before_lan.is_empty()
var save_failed := false
var game := Chess.new()
# The cursor stays on the recorded move while a variation grows on a private board.
var view_ply := 0
var _review_board: Chess
var view_position: Chess:
	get: return _review_board if _review_board else game
var exploring: bool:
	get: return _review_board!=null and _review_board.history.size()>view_ply
var view_board: PackedInt32Array:
	get: return view_position.board
var view_turn: int:
	get: return view_position.turn
var view_check: bool:
	get: return view_position.check
var clock := MatchClock.new()
var stage := Stage.new()
var hud := HUD.new()
var engine := Stockfish.new()
var history_hint := HistoryHint.new()
var _hint_position: Chess
var _cached_hint := {}
var _show_hint := false
var hint_pending: bool:
	get: return history_hint.pending if _review_board else _show_hint and _cached_hint.is_empty()
var hint_move: Dictionary:
	get: return history_hint.move if _review_board else (_cached_hint if _show_hint else {})
var evaluate_moves := false
var menu_evaluate := false
var show_eval_bar := true
var show_threats := false
# Keep the existing opening preference in settings, saves and campaign records.
var menu_show_opening := true
var show_opening := menu_show_opening
var show_coordinates := true
var random_visuals := false
var animation_slider: float:
	get: return ANIMATION_OFF if stage.skip_animations else stage.animation_speed
	set(value):
		# A LAN move can arrive while Visuals is open.
		if busy:
			return
		stage.skip_animations = snappedf(value,Stage.ANIMATION_SPEED_STEP)>Stage.MAX_ANIMATION_SPEED
		if not stage.skip_animations:
			stage.animation_speed = value
var _openings: JSON
var reviewing := false
var _grade := ""
var _ungraded: Array[int] = []
var analyzing: bool:
	get: return not _ungraded.is_empty()
var _review_engine := Stockfish.new()
var _review_position: Chess
var _variation_engine := Stockfish.new()
var _variation_position: Chess
var _next_review := 0
var _background_failed := false
var _analysis_failures := 0
var preparing := Thread.new()
var _starting_game := false
var started := false
var computer_side := 0
var difficulty := 1
var opponent_opening := ""
var menu_computer := true
var menu_opponent_opening := ""
var menu_color := 1:
	set(value):
		menu_color = value
		menu_opponent_opening = OpeningBook.for_side(menu_opponent_opening,-menu_color)
var menu_level := 1
var menu_time := MatchClock.UNLIMITED
var _previous_setup := {}
var review_start: Chess
var engine_missing := false
var selected := -1
var hover := -1
var targets := {}
# Review animations lock the board, but the live clock and opponent keep running.
var _match_busy := false
var animating_variation := false
var busy: bool:
	get: return _match_busy or animating_variation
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
var current_track: AudioStreamOggVorbis
var _music_queue: Array[AudioStream] = []
var _match_gain := 0.
var _playlist_in_menu := false
var _skip_left := 0.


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
	opponent_opening = saved.get("opponent_opening","")
	evaluate_moves = saved.get("evaluate_moves",false)
	show_opening = saved.get("show_opening",menu_show_opening)
	stage.flipped = computer_side==1


func _ready() -> void:
	lan.started.connect(_start_lan)
	lan.move_accepted.connect(_play_move)
	lan.turn_started.connect(_play_premove)
	lan.finished.connect(_finish_game)
	lan.failed.connect(_lan_failed)
	var folder := SaveFile.directory()
	if save_path==folder.path_join(SaveFile.AUTOSAVE) and settings_path==folder.path_join(SaveFile.SETTINGS):
		SaveFile.prepare_directory(folder,"user://")
	else:
		# Keep temporary or disabled saves separate from the player's progress.
		if campaign_path==folder.path_join(SaveFile.CAMPAIGN):
			campaign_path = "" if save_path.is_empty() else save_path+".campaign"
		if puzzle_path==folder.path_join(SaveFile.PUZZLES):
			puzzle_path = "" if save_path.is_empty() else save_path+".puzzles"
		if personal_path==folder.path_join(SaveFile.PERSONAL):
			personal_path = "" if save_path.is_empty() else save_path+".personal"
	campaign = Campaign.read(campaign_path)
	var saved := Autosave.read(save_path)
	if not saved.is_empty():
		_load_match(saved)
		stage.yaw = PI if stage.flipped else 0.
		# Use the match as a starting point for players upgrading from an older save.
		menu_computer = computer_side!=0
		menu_color = -computer_side if menu_computer else 1
		menu_level = difficulty
		menu_opponent_opening = opponent_opening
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
	if settings.get("show_eval_bar") is bool:
		show_eval_bar = settings.show_eval_bar
	if settings.get("show_threats") is bool:
		show_threats = settings.show_threats
	if settings.get("random_visuals") is bool:
		random_visuals = settings.random_visuals
	var speed = settings.get("animation_speed")
	if (speed is int or speed is float) and speed>=Stage.MIN_ANIMATION_SPEED and speed<=Stage.MAX_ANIMATION_SPEED:
		stage.animation_speed = speed
	if settings.get("skip_animations") is bool:
		stage.skip_animations = settings.skip_animations
	if settings.get("puzzle_auto_advance") is bool:
		puzzle_auto_advance = settings.puzzle_auto_advance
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
	# Randomize only the strides. Attacks follow the speed of the animation.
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
			if cue in ATTACK_SOUNDS:
				# The strike and its wind-up are baked into a single recording.
				piece_audio[cue].pitch_scale = stage.animation_speed
				piece_audio[cue].play(stage.sound_lead())
			else:
				piece_audio[cue].play()
	)


func _add_piece_sound(cue: StringName, stream: AudioStream, polyphony: int) -> void:
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.bus = &"Effects"
	player.max_polyphony = polyphony
	add_child(player)
	piece_audio[cue] = player


func _exit_tree() -> void:
	lan.close()
	if is_slider(pressed):
		_save_settings()
	menu_music.stop()
	match_music.stop()
	incoming_music.stop()
	# During an animation the save already contains the accepted move.
	if started and not in_lan and clock.preset!=MatchClock.UNLIMITED and (in_campaign or not game.history.is_empty()) \
			and game.result.is_empty() and (not _match_busy or _starting_game):
		if clock.tick(game.turn):
			game.timeout()
		_save()
	if preparing.is_started():
		preparing.wait_to_finish()
	history_hint.clear()
	_review_engine.close()
	_variation_engine.close()
	engine.close()


func computer_turn() -> bool:
	return game.turn==computer_side and game.result.is_empty()


func opponent_side() -> int:
	return -lan.side if in_lan else computer_side


func in_history() -> bool:
	return view_ply<game.history.size()


func allows_analysis() -> bool:
	# Campaign grading runs privately until the player opens the review.
	return not puzzle and not lesson and not in_lan \
		and (not in_campaign or (not game.result.is_empty() and not _campaign_review_pending))


func can_show_eval_bar() -> bool:
	return started and allows_analysis() and (in_history() or not game.result.is_empty())


func can_show_threats() -> bool:
	if not started or puzzle:
		return false
	if lesson:
		# Only postgame retries belong to review. My mistakes uses the same board.
		return personal_entry.is_empty()
	# Browsing history must never expose assistance while a competitive game is live.
	if game.result.is_empty():
		return computer_side!=0 and not in_lan and not in_campaign
	return not in_campaign or not _campaign_review_pending


func threats_visible() -> bool:
	return show_threats and can_show_threats() and not busy and not hud.board_blocked and not hud.banner.visible


func review_score() -> Variant:
	if not allows_analysis():
		return null
	# Scores are always from White's perspective. A resignation or a lost clock
	# still leaves a playable position, unlike mate or a drawn board.
	var position := view_position
	if not position.result.is_empty():
		if position.reason=="Checkmate":
			return position.winner*Stockfish.MATE_SCORE
		if position.winner==0:
			return 0
	if not position.history.is_empty():
		return position.history.back().get("eval_cp",history_hint.score)
	return history_hint.score


func eval_pending() -> bool:
	if exploring:
		return history_hint.searching or not _review_board.history.back().has("grade")
	return history_hint.searching or _ungraded.has(view_ply-1)


func _prepare_review_eval() -> void:
	# Grading already searches the played move. Instant grades, older saves and
	# positions browsed during play may need a separate position search.
	if not show_eval_bar or not can_show_eval_bar() or review_score()!=null or eval_pending():
		return
	history_hint.prepare(view_position if exploring else game,view_position.history.size())
	if engine.path.is_empty():
		_prepare_engine()


func _can_move_in_review() -> bool:
	if not started or busy or hud.board_blocked or not allows_analysis():
		return false
	if _review_board:
		return _review_board.result.is_empty()
	# A resignation or timeout ends the match while the board is still playable.
	return game.reason in ["Resignation","Time expired","Time · No mating material"]


func can_play_from_here() -> bool:
	return not exploring and _can_move_in_review()


func can_learn() -> bool:
	if not started or game.result.is_empty() or not allows_analysis() or analyzing or engine.path.is_empty():
		return false
	for i in range(clock.start_ply,game.history.size()):
		if MistakeReview.eligible(game.history[i],computer_side):
			return true
	return false


func move_grade(index: int, line: Chess = game) -> String:
	if not allows_analysis():
		return ""
	var entry := line.history[index]
	if line==_review_board and index>=view_ply:
		return entry.get("grade","Analyzing…")
	if game.result.is_empty():
		return entry.get("grade","") if evaluate_moves else ""
	if _ungraded.has(index) and entry.get("grade") not in Stockfish.GRADES:
		return "Analyzing…"
	return entry.get("grade",Stockfish.UNAVAILABLE)


func move_counts() -> Dictionary:
	# Each pair counts White and Black across the full game, even when
	# reviewing an earlier move. Pending and unavailable grades stay separate.
	var counts := {}
	for grade in Stockfish.GRADES:
		counts[grade] = Vector2i.ZERO
	for entry in game.history:
		var grade = entry.get("grade")
		if grade in counts:
			counts[grade] += Vector2i.RIGHT if entry.turn==1 else Vector2i.DOWN
	return counts


func opening_name() -> String:
	var history := view_position.history
	if not show_opening or puzzle or lesson or history.is_empty():
		return ""
	if not _openings:
		_openings = load("res://game/openings.json")
	# Cache each name on its move so undo and review follow the same line.
	# On resume or mid-game activation, catch up only to the displayed move.
	var start := history.size()
	while start>0 and not history[start-1].has("opening"):
		start -= 1
	var label: String = history[start-1].opening if start>0 else ""
	for i in range(start,history.size()):
		var entry := history[i]
		entry.opening = _openings.data.get(entry.position_after,label)
		# A different position can still have the same opening name.
		entry.opening_age = history[i-1].opening_age+1 if i>0 and entry.opening==label else 0
		label = entry.opening
	return label


func mate_name() -> String:
	var position := view_position
	if not show_opening or position.reason!="Checkmate" or (puzzle and not puzzle.solved):
		return ""
	# The player can solve a puzzle with a different mate from the recorded line.
	if position.history.is_empty():
		return MatePatterns.identify(position)
	var entry: Dictionary = position.history.back()
	if not entry.has("mate_name"):
		entry.mate_name = MatePatterns.identify(position)
	return entry.mate_name


func _view_history(ply: int) -> void:
	if puzzle or lesson or not started or busy or hud.board_blocked:
		return
	ply = clampi(ply,0,game.history.size())
	if ply!=view_ply or exploring:
		_refresh(ply)
		_prepare_review_eval()


func live_turn() -> bool:
	return started and not busy and not hud.board_blocked and not in_history() \
		and game.result.is_empty() and (not puzzle or not puzzle.solved) and (not lesson or not lesson.solved)


func resigning_side() -> int:
	return -opponent_side() if opponent_side()!=0 else game.turn


func _can_play() -> bool:
	return live_turn() and game.turn!=opponent_side() and (not in_lan or lan.ready)


func _can_select() -> bool:
	if puzzle or lesson:
		return live_turn()
	if _review_board or not game.result.is_empty():
		return _can_move_in_review()
	if in_lan and lan.pending:
		return false
	return started and (not busy or _after_move!=null) and not hud.board_blocked \
		and input_position.result.is_empty() and premoves.size()<MAX_PREMOVES


func can_hint() -> bool:
	if puzzle or lesson:
		return live_turn()
	if _review_board:
		return _can_move_in_review()
	return allows_analysis() and computer_side!=0 and _can_play()


func _prepare_hint(state: Chess) -> void:
	if lesson or (not in_campaign and computer_side!=0 and state.turn!=computer_side and state.result.is_empty()):
		if _review_position:
			_cancel_review()
		_hint_position = state


func _clear_hint() -> void:
	if _hint_position:
		# Discard any unread bestmove before a review or the computer's turn.
		engine.close()
		_hint_position = null
	_cached_hint = {}
	_show_hint = false


func can_undo() -> bool:
	if in_campaign or puzzle or lesson or in_lan or exploring:
		return false
	# Keep the starting position and any opening move made by the computer.
	var first_turn := clock.start_ply + (1 if computer_side==clock.start_side else 0)
	return not in_history() and game.history.size()>first_turn


func _prepare_engine() -> bool:
	# Hints and move grading can request the same unpack in local games.
	return preparing.is_started() or preparing.start(Stockfish.executable)==OK


func _process(delta: float) -> void:
	_mix_music(delta)
	_tick_clock()
	lan.poll()
	if puzzle_auto_advance and not busy and ((puzzle and puzzle.solved and puzzles.has_next(puzzle.row)) \
			or (lesson and lesson.solved and has_next_personal())):
		# Keep the result visible while a dialog is open or a button is held.
		if not hud.board_blocked and not hud.volume_open and pressed.is_empty():
			puzzle_advance_progress += delta/PUZZLE_ADVANCE_SECONDS
			if puzzle_advance_progress>=1.:
				if puzzle:
					_start_puzzle(puzzles.pick())
				else:
					_next_personal()
	if _show_progress and not hud.banner.visible and not hud.board_blocked:
		_open_campaign()
	if preparing.is_started() and not preparing.is_alive():
		var path: String = preparing.wait_to_finish()
		if _starting_game:
			_starting_game = false
			_match_busy = false
			engine_missing = path.is_empty()
			if not engine_missing:
				_start_game(path)
		elif _pending_personal>=0:
			var index := _pending_personal
			_pending_personal = -1
			_match_busy = false
			engine.path = path
			if path.is_empty():
				personal_error = "Stockfish unavailable"
			else:
				_play_personal(index)
		else:
			engine.path = path
			_background_failed = path.is_empty()
	if not preparing.is_started():
		if _variation_position:
			_poll_variation()
		if history_hint.searching:
			if _review_position and (history_hint.pending or game.result.is_empty()):
				_cancel_review()
			history_hint.poll(engine.path)
			if not history_hint.searching and not history_hint.failed:
				_background_failed = false
		if analyzing and not history_hint.pending:
			_poll_analysis()
		elif _next_review<game.history.size() and (game.result.is_empty() or _campaign_review_pending):
			_poll_background()
	# Choosing a promotion for a premove mustn't stop the opponent's clock or search.
	if not _hint_position:
		if _match_busy or (hud.board_blocked and hud.modal!="promote") or not computer_turn():
			return
		if not in_campaign and not opponent_opening.is_empty():
			var reply := OpeningBook.reply(game,opponent_opening)
			if not reply.is_empty():
				execute(reply)
				return
	var state := _hint_position if _hint_position else game
	var level: Dictionary = campaign_level if in_campaign else Stockfish.LEVELS[difficulty]
	if _hint_position:
		level = Stockfish.HINT
	var move := engine.poll_move(state,level,clock)
	if not engine.error.is_empty():
		if _hint_position:
			_hint_position = null
			if lesson:
				lesson.grade = Stockfish.UNAVAILABLE
				_show_hint = false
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
			if not personal_entry.is_empty() and _show_hint:
				personal_hinted = true
			_background_failed = false
			_hint_position = null
		else:
			execute(move)


func _open_setup(from_review: bool) -> void:
	_previous_setup = _setup_values()
	engine_missing = false
	if from_review:
		review_start = Chess.new(game,view_ply)
		if not review_start.result.is_empty():
			# The last position can still have a resignation or timeout attached.
			review_start.refresh()
		# Chess copies share move entries. Keep the original review's grades intact.
		for i in review_start.history.size():
			var entry := review_start.history[i].duplicate()
			entry.erase("grade")
			entry.erase("postgame")
			review_start.history[i] = entry
		menu_computer = true
		menu_color = review_start.turn
	hud.modal = "new"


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
			if in_campaign:
				_reset_campaign_board()
			computer_side = -menu_color if menu_computer else 0
			difficulty = menu_level
			opponent_opening = menu_opponent_opening if menu_computer and not review_start else ""
			evaluate_moves = menu_computer and menu_evaluate
			show_opening = menu_show_opening
			game = review_start if review_start else Chess.new()
			clock = MatchClock.new(menu_time,game.history.size())
			if random_visuals:
				_randomize_visuals()
			if random_visuals or review_start:
				_save_settings()
			review_start = null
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
	elif key in ["cancel","campaign_review"]:
		engine_missing = false
		if setup and campaign:
			hud.modal = "campaign"
		else:
			hud.modal = _campaign_origin
			if hud.modal=="" and game.result.is_empty():
				clock.start()
			elif key=="campaign_review" and _campaign_review_pending:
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
	_match_busy = _starting_game
	engine_missing = not _starting_game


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
	opponent_opening = ""
	evaluate_moves = false
	computer_side = -step.side
	stage.set_piece_set(step.side,campaign.army)
	stage.set_piece_set(computer_side,step.army)
	stage.environment = step.environment
	stage.night = step.night


func _suspend_match() -> Dictionary:
	# Another mode can temporarily take over the same 3D board.
	if started and game.result.is_empty():
		_save()
	var previous := {"game":game, "clock":clock, "computer_side":computer_side,
		"opponent_opening":opponent_opening,
		"difficulty":difficulty, "evaluate_moves":evaluate_moves, "show_opening":show_opening,
		"index":campaign_index, "level":campaign_level, "pending":_campaign_review_pending,
		"analyzing":analyzing, "started":started, "ply":view_ply,
		"panel":hud.panel_open, "scroll":hud.scroll, "visuals":_visuals(),
		"flipped":stage.flipped, "yaw":stage.yaw, "elevation":stage.elevation,
		"zoom":stage.zoom, "focus":stage.focus}
	_clear_hint()
	_stop_analysis()
	return previous


func _open_archive(index: int) -> void:
	var saved := campaign.review(index)
	if saved.is_empty():
		return
	_before_archive = _suspend_match()
	_before_archive.setup = _previous_setup
	if not in_campaign:
		_regular_visuals = _before_archive.visuals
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
	_previous_setup = previous.setup
	hud.modal = "campaign"
	_restore_match(previous)
	if not in_campaign:
		_regular_visuals = {}


func _restore_match(previous: Dictionary) -> void:
	_restore_visuals(previous.visuals)
	_load_match(previous)
	campaign_index = previous.index
	campaign_level = previous.level
	_campaign_review_pending = previous.pending
	started = previous.started
	hud.game = game
	hud.panel_open = previous.panel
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
		_start_analysis(false)
	else:
		_prepare_review_eval()


func _lan_menu(key: String) -> void:
	if key=="cancel":
		if lan.waiting:
			lan.close()
		else:
			hud.modal = "new"
		lan_error = ""
		return
	if lan.waiting:
		return
	lan_error = ""
	match key:
		"lan_host","lan_join":
			lan_hosting = key=="lan_host"
		"white","black":
			lan_color = 1 if key=="white" else -1
		"lan_connect":
			if lan_hosting:
				lan.host(lan_color,lan_time)
			else:
				lan.join(hud.lan_address.text)
		_ when key.begins_with("time_"):
			var preset := key.trim_prefix("time_")
			if preset in MatchClock.PRESETS:
				lan_time = preset


func _start_lan() -> void:
	_before_lan = _suspend_match()
	_before_lan.save_failed = save_failed
	save_failed = false
	_load_match({"game":lan.game,"clock":lan.clock})
	if random_visuals:
		_randomize_visuals()
	started = true
	hud.game = game
	hud.panel_open = false
	hud.modal = ""
	_refresh()
	stage.flipped = lan.side<0
	stage.reset_view()


func _lan_failed(message: String) -> void:
	# A peer with faster animations may have already finished the game.
	if _after_move and not _after_move.result.is_empty():
		return
	lan_error = message
	if not in_lan:
		return
	clock.pause()
	_clear_premoves()
	hud.modal = "lan_lost"


func _leave_lan() -> void:
	lan.close()
	var previous := _before_lan
	_before_lan = {}
	lan_error = ""
	save_failed = previous.save_failed
	hud.modal = "new"
	_restore_match(previous)


func _puzzle_menu(key: String) -> void:
	puzzle_error = false
	if key=="cancel":
		hud.modal = _puzzle_origin
	elif key=="puzzle_personal":
		personal_error = ""
		personal_page = 0
		hud.modal = "personal"
	elif key.begins_with("puzzle_level_"):
		puzzles.filter_by(key.trim_prefix("puzzle_level_").to_int(),puzzles.theme)
	elif key.begins_with("puzzle_theme_"):
		puzzles.filter_by(puzzles.level,key.trim_prefix("puzzle_theme_"))
	elif key=="puzzle_daily":
		_start_puzzle(puzzles.daily(),true)
	elif key=="puzzle_play":
		_start_puzzle(puzzles.pick())


func _start_puzzle(entry: Array, daily := false) -> void:
	var next := Puzzle.new()
	if not next.start(puzzles,entry,daily):
		if puzzle:
			_leave_puzzle()
		puzzle_error = true
		return
	if not puzzle:
		_before_puzzle = _suspend_match()
		hud.panel_open = true
		clock = MatchClock.new()
		computer_side = 0
		opponent_opening = ""
		evaluate_moves = false
		show_opening = menu_show_opening
		started = true
	if random_visuals and (not puzzle or puzzle.row!=entry):
		_randomize_visuals()
	puzzle = next
	puzzle.wrong_move.connect(_play.bind(preload("res://assets/puzzle_mistake.ogg")))
	puzzle_advance_progress = 0.
	game = puzzle.game
	hud.game = game
	hud.modal = ""
	_clear_hint()
	_refresh()
	stage.flipped = puzzle.side<0
	stage.reset_view()


func _leave_puzzle() -> void:
	_clear_hint()
	puzzle = null
	hud.modal = "puzzles"
	_restore_match(_before_puzzle)
	_before_puzzle = {}


func _personal_menu(key: String) -> void:
	personal_error = ""
	if key=="cancel":
		hud.modal = "puzzles"
	elif key=="personal_prev" and personal_page>0:
		personal_page -= 1
	elif key=="personal_next" and (personal_page+1)*HUD.PERSONAL_PAGE_SIZE<personal.entries.size():
		personal_page += 1
	elif key=="personal_random" or key.begins_with("personal_play_"):
		if personal.entries.is_empty():
			return
		var index := randi_range(0,personal.entries.size()-1) if key=="personal_random" \
			else key.trim_prefix("personal_play_").to_int()
		if engine.path.is_empty():
			if _prepare_engine():
				_pending_personal = index
				_match_busy = true
			else:
				personal_error = "Stockfish unavailable"
		else:
			_play_personal(index)


func _play_personal(index: int) -> void:
	if index<0 or index>=personal.entries.size():
		return
	var entry := personal.entries[index]
	var source := personal.replay(entry)
	if not source:
		personal.discard(entry)
		if lesson:
			_leave_lesson()
		_clamp_personal_page()
		personal_error = "Could not load this position"
		return
	if not lesson:
		personal.shuffle(entry)
	personal_page = index/HUD.PERSONAL_PAGE_SIZE
	personal_entry = entry
	# Only the final move is the exercise. The prefix restores the exact position
	# and lets Stockfish see castling rights, en passant and repetitions.
	_begin_lesson(MistakeReview.new(source,0,source.history.size()-1))


func _clamp_personal_page() -> void:
	personal_page = mini(personal_page,maxi(0,personal.entries.size()-1)/HUD.PERSONAL_PAGE_SIZE)


func has_next_personal() -> bool:
	return not personal_entry.is_empty() \
		and personal.entries.size()>(0 if personal_entry.solves>=PersonalPuzzles.TARGET else 1)


func _next_personal() -> void:
	if has_next_personal():
		_play_personal(personal.next_index(personal_entry))


func _begin_lesson(next: MistakeReview) -> void:
	if not lesson:
		_before_lesson = _suspend_match()
	lesson = next
	computer_side = 0
	clock = MatchClock.new()
	started = true
	hud.modal = ""
	hud.panel_open = true
	_load_mistake()


func _load_mistake() -> void:
	_clear_hint()
	personal_hinted = false
	puzzle_advance_progress = 0.
	game = lesson.position()
	hud.game = game
	_refresh()
	stage.flipped = game.turn<0
	stage.reset_view()


func _leave_lesson() -> void:
	_clear_hint()
	engine.close()
	lesson = null
	if not personal_entry.is_empty():
		personal_entry = {}
		personal_hinted = false
		_clamp_personal_page()
		hud.modal = "personal"
	_restore_match(_before_lesson)
	_before_lesson = {}


func _reset_campaign_board() -> void:
	_before_archive = {}
	_show_progress = false
	campaign_index = -1
	campaign_level = {}
	challenge_game = 0
	_restore_visuals(_regular_visuals)
	_regular_visuals.clear()


func _leave_campaign() -> void:
	clock.pause()
	_save()
	_clear_hint()
	_stop_analysis()
	_reset_campaign_board()
	started = false
	engine_missing = false
	var saved := Autosave.read(save_path)
	_load_match(saved)
	hud.game = game
	hud.modal = "new" if saved.is_empty() else "resume"
	_refresh()
	stage.reset_view()


func _tick_clock() -> bool:
	if in_lan:
		return lan.tick()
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
	# A live timeout or mating reply can arrive mid-capture. Let the stage
	# finish using the moving pieces before replacing them with the final board.
	if animating_variation:
		await variation_finished
	# A computer move can finish while an earlier position is on screen.
	if in_history():
		_refresh()
	var mate := game.reason=="Checkmate"
	if mate:
		stage.kneel(game.turn)
	hud.banner.play(game,opponent_side(),mate and not stage.skip_animations)
	_play(RESULT_SOUNDS[hud.banner.outcome])
	if in_lan:
		lan.close()
	elif in_campaign:
		_show_progress = true
		# Keep grading behind the results screen without revealing the scores.
		_campaign_review_pending = true
	else:
		_start_analysis()


func _cached_review(index: int) -> String:
	var entry := game.history[index]
	if not entry.has("review_grade"):
		var grade := Stockfish.instant_grade(game,index)
		if not grade.is_empty():
			entry.review_grade = grade
	return entry.get("review_grade","")


func _start_analysis(open_panel := true) -> void:
	_campaign_review_pending = false
	if open_panel:
		hud.panel_open = true
		hud.reveal_move(view_ply)
	for i in game.history.size():
		var entry := game.history[i]
		if entry.get("grade") in Stockfish.GRADES:
			# Older saves may lack the loss or the comparison with the second-best move.
			if entry.grade in [Stockfish.MISTAKE,Stockfish.BLUNDER] and (not entry.has("loss_cp") \
					or (entry.loss_cp>=Stockfish.PUZZLE_GAP and not entry.has("gap_cp") and _check_puzzle(i))):
				_ungraded.append(i)
			continue
		var grade := _cached_review(i)
		if not grade.is_empty():
			entry.grade = grade
			entry.postgame = true
		else:
			_ungraded.append(i)
	if not analyzing:
		_cancel_review()
	elif engine.path.is_empty():
		_prepare_engine()
	_prepare_review_eval()


func _cancel_review() -> void:
	_review_position = null
	_review_engine.close()


func _stop_analysis() -> void:
	_campaign_review_pending = false
	_ungraded.clear()
	_cancel_review()
	_next_review = 0
	_background_failed = false
	_analysis_failures = 0
	engine.close()


func _check_puzzle(index: int) -> bool:
	var entry := game.history[index]
	return not in_archive and index>=clock.start_ply and entry.turn!=computer_side \
		and not entry.get("personal_added",false)


func _collect_mistake(index: int, grade: String) -> void:
	personal.add(game,index,grade)
	if not personal.save_failed:
		game.history[index].personal_added = true
		# Background grading can finish while the next accepted move is animating.
		# Live grades are already saved by _play_move.
		if game.result.is_empty() and (not _match_busy or _after_move):
			_save(_after_move)


func _record_score(line: Chess, index: int, grade: String, source: Stockfish) -> void:
	# poll_grade finishes with the score of the played move, from the mover's side.
	var entry := line.history[index]
	if grade!=Stockfish.UNAVAILABLE and source.score!=null:
		entry.eval_cp = source.score*entry.turn
		entry.loss_cp = source.loss_cp
		if grade in [Stockfish.MISTAKE,Stockfish.BLUNDER]:
			entry.reply_uci = source.reply_uci
			entry.gap_cp = source.gap_cp
			if line==game and source.gap_cp>=Stockfish.PUZZLE_GAP and _check_puzzle(index):
				_collect_mistake(index,grade)


func _poll_review(index: int) -> String:
	if not _review_position:
		_review_position = Chess.new(game,index)
		_review_engine.path = engine.path
	var entry := game.history[index]
	var grade := _review_engine.poll_grade(_review_position,entry.move,entry.get("review_hint",{}),_check_puzzle(index))
	if not grade.is_empty():
		_review_position = null
		if grade!=Stockfish.UNAVAILABLE:
			# Keep the result with this exact move, out of live labels and autosaves.
			entry.review_grade = grade
			entry.erase("review_hint")
			_record_score(game,index,grade,_review_engine)
	return grade


func _poll_variation() -> void:
	# The player can move again before a search finishes. Grade each move
	# against its own starting position, advancing only after a complete score.
	var index := _variation_position.history.size()
	var entry := _review_board.history[index]
	_variation_engine.path = engine.path
	var grade := _variation_engine.poll_grade(_variation_position,entry.move,entry.review_hint)
	if grade.is_empty():
		return
	entry.grade = grade
	entry.erase("review_hint")
	_record_score(_review_board,index,grade,_variation_engine)
	if index+1<_review_board.history.size():
		_variation_position.play(entry.move)
	else:
		_variation_position = null
		if grade!=Stockfish.UNAVAILABLE:
			_prepare_review_eval()


func _poll_background() -> void:
	if not started or puzzle or lesson or in_lan:
		return
	if _background_failed or computer_turn() or _hint_position or history_hint.searching:
		return
	if not _review_position:
		if _match_busy or (hud.board_blocked and not _campaign_review_pending):
			return
		# Walk the committed line once, including moves restored from a save.
		while _next_review<game.history.size():
			if game.history[_next_review].get("grade") not in Stockfish.GRADES and _cached_review(_next_review).is_empty():
				break
			_next_review += 1
		if _next_review==game.history.size():
			return
		if engine.path.is_empty():
			_background_failed = not _prepare_engine()
			return
	var grade := _poll_review(_next_review)
	if grade==Stockfish.UNAVAILABLE:
		# Wait for a successful hint or postgame review before trying again.
		_background_failed = true
		_cancel_review()
	elif not grade.is_empty():
		_next_review += 1


func _poll_analysis() -> void:
	# Finish the current search, then prioritize the displayed move. Otherwise
	# work back from the end, where the player starts reviewing the game.
	if engine.path.is_empty():
		_stop_analysis()
		return
	var idx: int
	if _review_position:
		idx = _review_position.history.size()
	else:
		idx = view_ply-1 if _ungraded.has(view_ply-1) else _ungraded.back()
	var grade := _poll_review(idx)
	if grade.is_empty():
		return
	var entry := game.history[idx]
	if entry.get("grade") not in Stockfish.GRADES:
		entry.grade = grade
		entry.postgame = true
	_ungraded.erase(idx)
	# A broken executable should not be relaunched for every remaining move.
	_analysis_failures = _analysis_failures+1 if grade==Stockfish.UNAVAILABLE else 0
	if _ungraded.is_empty() or _analysis_failures>=2:
		_stop_analysis()


func _save(accepted: Chess = null) -> void:
	if in_archive or puzzle or lesson or in_lan:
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
		position.history,show_opening,opponent_opening)


func _setup_values() -> Dictionary:
	return {"computer":menu_computer, "color":menu_color, "difficulty":menu_level,
		"opponent_opening":menu_opponent_opening,
		"time_control":menu_time, "evaluate_moves":menu_evaluate, "show_opening":menu_show_opening}


func _apply_setup(options: Dictionary) -> void:
	# Validate each field independently so one obsolete option can't break the menu.
	if options.get("computer") is bool:
		menu_computer = options.computer
	var color = options.get("color")
	if (color is int or color is float) and abs(color)==1:
		menu_color = int(color)
	if options.has("opponent_opening"):
		menu_opponent_opening = OpeningBook.for_side(options.opponent_opening,-menu_color)
	var level = options.get("difficulty")
	if (level is int or level is float) and level>=0 and level<Stockfish.LEVELS.size() and level==int(level):
		menu_level = int(level)
	if options.get("time_control") is String and MatchClock.PRESETS.has(options.time_control):
		menu_time = options.time_control
	if options.get("evaluate_moves") is bool:
		menu_evaluate = options.evaluate_moves
	if options.get("show_opening") is bool:
		menu_show_opening = options.show_opening


func _randomize_visuals() -> void:
	# Spawning pieces also uses randomness for their idle animations.
	var armies := Stage.ARMIES.keys()
	var white: String = armies.pick_random()
	var black: String = armies.pick_random()
	stage.environment = Stage.ENVIRONMENTS.keys().pick_random()
	stage.night = randf()<.5
	stage.set_piece_set(1,white)
	stage.set_piece_set(-1,black)


func _visuals() -> Dictionary:
	return {"white_piece_set":stage.piece_set(1), "black_piece_set":stage.piece_set(-1),
		"environment":stage.environment, "night":stage.night, "show_coordinates":show_coordinates,
		"random_visuals":random_visuals, "animation_speed":stage.animation_speed, "skip_animations":stage.skip_animations}


func _restore_visuals(visuals: Dictionary) -> void:
	stage.set_piece_set(1,visuals.white_piece_set)
	stage.set_piece_set(-1,visuals.black_piece_set)
	stage.environment = visuals.environment
	stage.night = visuals.night


func _save_visual_choice(key: String) -> void:
	# Only explicit choices carry back to the suspended match.
	if puzzle or in_lan:
		var previous := _before_lan if in_lan else _before_puzzle
		previous.visuals[key] = _visuals()[key]
	_save_settings()


func _save_settings() -> void:
	if settings_path.is_empty():
		return
	var settings := _setup_values()
	settings.merge(_regular_visuals if in_campaign else _visuals())
	if puzzle or in_lan:
		var previous := _before_lan if in_lan else _before_puzzle
		for key in ["white_piece_set","black_piece_set","environment","night"]:
			settings[key] = previous.visuals[key]
	settings.puzzle_auto_advance = puzzle_auto_advance
	settings.show_eval_bar = show_eval_bar
	settings.show_threats = show_threats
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
		# If the last song comes up first, swap it into a random later slot.
		if _music_queue.size()>1 and _music_queue.back()==match_music.stream:
			var i := randi_range(0,_music_queue.size()-2)
			_music_queue[-1] = _music_queue[i]
			_music_queue[i] = match_music.stream
	return _music_queue.pop_back()


func _finish_track() -> void:
	# Keep the incoming player's position as it takes over.
	match_music.set_level(0.)
	match_music.stream = null
	match_music.resume_at = 0.
	var old := match_music
	match_music = incoming_music
	incoming_music = old
	_skip_left = 0.


func _skip_track() -> void:
	if current_track==menu_music.stream:
		# Leave the menu loop for the playlist until the next visit to setup.
		_playlist_in_menu = true
	else:
		# Skip the displayed song, even on a second click during a fade.
		if current_track==incoming_music.stream:
			_finish_track()
		_skip_left = SKIP_FADE_SECONDS
	_mix_music(0.)


func _mix_music(delta: float) -> void:
	var menu := hud.setup_open or hud.modal in ["puzzles","personal"] or (not in_campaign and hud.modal in ["campaign","campaign_setup","challenge"])
	if not menu:
		_playlist_in_menu = false
	menu = menu and not _playlist_in_menu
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
	if _skip_left>0.:
		# Run the same crossfade faster, without seeking to the end of the song.
		_skip_left = maxf(0.,_skip_left-delta) if sound and not menu else 0.
		left = minf(left,TRACK_OVERLAP*_skip_left/SKIP_FADE_SECONDS)
	if (left<=TRACK_OVERLAP or ended) and not incoming_music.stream:
		incoming_music.stream = _next_track()
	if left<=0. or ended:
		_finish_track()
		left = match_music.stream.get_length()

	# Equal-power crossfade within the shared match volume envelope.
	var angle := maxf(0.,1.-left/TRACK_OVERLAP)*PI*.5
	match_music.set_level(_match_gain*cos(angle))
	incoming_music.set_level(_match_gain*sin(angle))
	# Show a requested song immediately, or follow the louder half of a natural fade.
	var lead := incoming_music if _skip_left>0. or angle>PI*.25 else match_music
	current_track = menu_music.stream if menu else lead.stream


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
	if _review_board:
		# A live opponent can reply while the player is exploring an earlier move.
		input_position = _review_board
		return
	input_position = _after_move if _after_move else game
	if not input_position.result.is_empty():
		premoves.clear()
		_clear_selection()
		return
	# Once the reply is known, resolve the first move against real legal moves.
	# Its victim or en passant capture square may differ from the prediction.
	var opponent := opponent_side()
	if not premoves.is_empty() and input_position.turn!=opponent:
		var first := premoves[0]
		var actual := input_position.find_uci(Chess.uci(first))
		if actual.is_empty() or actual.piece!=first.piece:
			premoves.clear()
			_clear_selection()
			return
		premoves[0] = actual
	# Pick from the end of the planned line, even if a model is still in transit.
	if not premoves.is_empty() or input_position.turn==opponent:
		input_position = Chess.new(input_position)
		for move in premoves:
			input_position.turn = signi(move.piece)
			input_position.advance(move)
		if input_position.turn==opponent:
			# Skip the unknown reply. Only the live board can confirm a capture.
			input_position.turn = -opponent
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
	elif _can_move_in_review():
		_play_variation(move)
	elif _can_select():
		premoves.append(move)
		_update_input_position()


func _play_variation(move: Dictionary) -> void:
	if not _review_board:
		# Resignation and timeout can leave a playable final position.
		_review_board = Chess.new(game)
		_review_board.refresh()
	if not _review_board.play(move):
		return
	var index := _review_board.history.size()-1
	var entry := _review_board.history[index]
	# Keep rapid replies queued behind a pending search so the variation advances in order.
	var instant := Stockfish.instant_grade(_review_board,index)
	if not instant.is_empty() and not _variation_position:
		entry.grade = instant
	else:
		entry.review_hint = history_hint.review_hint()
		if not _variation_position:
			_variation_position = Chess.new(_review_board,index)
		if engine.path.is_empty():
			_prepare_engine()
	history_hint.clear()
	input_position = _review_board
	animating_variation = true
	_prepare_review_eval()
	await stage.perform(move)
	animating_variation = false
	if _review_board.reason=="Checkmate":
		stage.kneel(view_turn)
	elif view_check:
		_play(preload("res://assets/check.ogg"))
	variation_finished.emit()


func _review_move(move: Dictionary, hint: Dictionary) -> void:
	reviewing = true
	_grade = ""
	while _grade.is_empty():
		_grade = engine.poll_grade(game,move,hint,not lesson)
		if _grade.is_empty():
			await get_tree().process_frame
	reviewing = false


func _retry_mistake(move: Dictionary) -> void:
	if not live_turn() or not game.moves.has(move):
		return
	_match_busy = true
	var hint := engine.review_hint(_cached_hint)
	_clear_hint()
	var trial := Chess.new(game)
	trial.play(move)
	# Keep the position in place on a miss. Grade alternatives at full strength,
	# using the same comparison as the original review.
	if move==lesson.original.move and hint.get("move")!=move:
		lesson.record(trial,lesson.original.grade,lesson.original.get("reply_uci",""))
	else:
		await _review_move(move,hint)
		lesson.record(trial,_grade,engine.reply_uci)
	if lesson.solved:
		if not personal_entry.is_empty() and not personal_hinted:
			personal.solve(personal_entry)
		await stage.perform(move)
		game = trial
		hud.game = game
		view_ply = game.history.size()
		input_position = game
		if game.reason=="Checkmate":
			stage.kneel(game.turn)
		_play(preload("res://assets/puzzle_success.ogg"))
	elif lesson.grade!=Stockfish.UNAVAILABLE:
		_play(preload("res://assets/puzzle_mistake.ogg"))
	_match_busy = false


func _play_puzzle_move(move: Dictionary) -> void:
	if not live_turn() or not puzzle.accepts(move):
		return
	_match_busy = true
	_clear_hint()
	await stage.perform(move)
	game.play(move)
	view_ply = game.history.size()
	puzzle.after_player_move()
	if puzzle.solved:
		if game.reason=="Checkmate":
			stage.kneel(game.turn)
		_play(preload("res://assets/puzzle_success.ogg"))
	else:
		var reply := puzzle.next_move()
		await stage.perform(reply)
		game.play(reply)
		view_ply = game.history.size()
		if game.check:
			_play(preload("res://assets/check.ogg"))
	_match_busy = false


func execute(move: Dictionary) -> void:
	if lesson:
		await _retry_mistake(move)
	elif puzzle:
		await _play_puzzle_move(move)
	elif in_lan:
		if not busy and not in_history() and game.result.is_empty():
			lan.submit(move)
	else:
		await _play_move(move)


func _play_premove() -> void:
	if not premoves.is_empty() and game.turn!=opponent_side():
		execute(premoves.pop_front())


func _play_move(move: Dictionary) -> void:
	# The opponent can reply while an earlier position is on screen.
	var live := not in_history()
	if not live and not computer_turn() and not in_lan:
		return
	if _match_busy or not game.result.is_empty() or not game.moves.has(move) or (not in_lan and _tick_clock()):
		return
	clock.finish_move(game.turn)
	var hint := engine.review_hint(_cached_hint)
	_clear_hint()
	# Yield immediately to a live grade or the computer's reply. In local play
	# an earlier committed move can finish grading during the animation.
	if computer_side!=0 and _review_position:
		_cancel_review()
	_match_busy = true
	# Lock in the accepted move even if the app closes during the animation.
	_after_move = Chess.new(game)
	_after_move.play(move)
	var grade_move := evaluate_moves and computer_side!=0 and not computer_turn()
	_grade = Stockfish.instant_grade(_after_move,game.history.size()) if grade_move else ""
	var needs_review := grade_move and _grade.is_empty()
	if not _grade.is_empty():
		_after_move.history.back().grade = _grade
	_save(_after_move)
	_update_input_position()
	if computer_turn():
		# Analyze the reply during the animation without advancing the live board.
		_prepare_hint(_after_move)
	elif needs_review:
		_review_move(move,hint)
	if live:
		await stage.perform(move)
	while reviewing:
		await get_tree().process_frame
	game.play(move)
	_after_move = null
	if not _grade.is_empty():
		game.history.back().grade = _grade
		if needs_review:
			_record_score(game,game.history.size()-1,_grade,engine)
	elif not hint.is_empty():
		game.history.back().review_hint = hint
	_match_busy = false
	if live:
		view_ply = game.history.size()
		hud.scroll = 0
	elif game.history.size()%2==1:
		hud.scroll_moves(1)
	if not game.result.is_empty():
		_finish_game()
	else:
		if needs_review:
			_save()
		_update_input_position()
		if live and game.check:
			_play(preload("res://assets/check.ogg"))
		if in_lan:
			lan.animated()
		else:
			clock.start()
			_play_premove()


func _action(key: String) -> void:
	if hud.modal=="lan":
		_lan_menu(key)
		return
	if in_lan:
		if hud.modal=="lan_lost":
			if not busy and key in ["lan_leave","cancel"]:
				_leave_lan()
			return
		if key=="lan_leave":
			if not game.result.is_empty():
				_leave_lan()
			return
		if key in ["new","confirm","resume","continue_local","campaign","puzzles","retry"]:
			return
	if busy and key=="cancel" and hud.modal in ["","promote"]:
		_clear_premoves()
		return
	if busy and key not in ["reset","flip","sound","volume","skip_track","panel","day","night"] \
			and not (hud.modal=="promote" and key.is_valid_int()):
		return
	if hud.modal in ["campaign_setup","campaign","challenge"]:
		if not busy:
			_campaign_action(key)
		return
	if key=="puzzle_auto_advance" and (hud.modal=="puzzles" or ((puzzle or not personal_entry.is_empty()) and not hud.board_blocked)):
		puzzle_auto_advance = not puzzle_auto_advance
		puzzle_advance_progress = 0.
		_save_settings()
		return
	if hud.modal=="puzzles":
		_puzzle_menu(key)
		return
	if hud.modal=="personal":
		_personal_menu(key)
		return
	if hud.modal=="openings":
		if key.begins_with("opening_"):
			menu_opponent_opening = OpeningBook.for_side(key.trim_prefix("opening_"),-menu_color)
			_save_settings()
		hud.modal = "new"
		return
	if in_campaign and key in ["visuals","new","puzzles"]:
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
	if lesson:
		match key:
			"lesson_next":
				if not personal_entry.is_empty():
					_next_personal()
				elif not hud.board_blocked and lesson.index+1<lesson.plies.size():
					lesson.index += 1
					_load_mistake()
				return
			"personal_replay":
				if not personal_entry.is_empty() and personal_entry.solves<PersonalPuzzles.TARGET:
					_load_mistake()
				return
			"lesson_exit":
				_leave_lesson()
				return
			"cancel":
				if not hud.board_blocked and selected<0 and not _show_hint:
					_leave_lesson()
					return
			"hint","threats","help","flip","reset","volume","sound","skip_track":
				pass
			_:
				return
	if puzzle and not hud.board_blocked:
		match key:
			"puzzle_menu":
				_leave_puzzle()
				return
			"puzzle_next":
				if puzzles.has_next(puzzle.row):
					_start_puzzle(puzzles.pick())
				return
			"puzzle_replay":
				_start_puzzle(puzzle.row,puzzle.daily)
				return
			"cancel":
				if selected<0 and not _show_hint:
					_leave_puzzle()
					return
			"hint":
				if can_hint():
					_show_hint = not _show_hint
					if _show_hint:
						_cached_hint = puzzle.hint()
				return
			"resign","new","campaign","evaluate":
				return
	if key=="resign" and not live_turn():
		return
	if key=="play_from_here" and not can_play_from_here():
		return
	if key in ["help","new","play_from_here","visuals","resign","campaign"]:
		if not in_lan:
			clock.pause()
		if computer_turn():
			# Don't leave a search waiting on a full pipe while a menu is open.
			engine.close()
	if key in ["help","new","play_from_here","campaign"]:
		_clear_premoves()
		_show_hint = false
		history_hint.shown = false
	match key:
		"learn":
			if not hud.board_blocked and can_learn():
				_begin_lesson(MistakeReview.new(game,computer_side,clock.start_ply))
		"new","play_from_here":
			_open_setup(key=="play_from_here")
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
		"continue_review":
			_view_history(view_ply)
		"threats":
			if not hud.board_blocked and can_show_threats():
				show_threats = not show_threats
				if not _can_select():
					hover = -1
				_save_settings()
		"eval_bar":
			if hud.modal=="" and can_show_eval_bar():
				show_eval_bar = not show_eval_bar
				if show_eval_bar:
					_prepare_review_eval()
				elif history_hint.searching and not history_hint.shown:
					history_hint.clear()
				_save_settings()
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
			if _review_board:
				history_hint.toggle(view_position if exploring else game,view_position.history.size())
				if history_hint.pending and engine.path.is_empty():
					_prepare_engine()
			else:
				_show_hint = not _show_hint
				if not personal_entry.is_empty() and _show_hint and not _cached_hint.is_empty():
					personal_hinted = true
				if hint_pending and not _hint_position:
					_prepare_hint(game)
		"panel":
			hud.panel_open = not hud.panel_open
			hover = -1
		"help","resign":
			hud.modal = key
		"confirm_resign":
			if hud.modal=="resign":
				if in_lan:
					hud.modal = ""
					lan.resign()
				else:
					game.resign(resigning_side())
					_finish_game()
		"cancel":
			if hud.modal=="resign":
				hud.modal = ""
				if not in_lan:
					clock.start()
				return
			if hud.visuals_open:
				hud.visuals_open = false
				hud.hits.clear()
				if not in_lan and hud.modal=="" and game.result.is_empty():
					clock.start()
				return
			if hud.modal=="" and selected>=0 and can_show_eval_bar():
				_clear_selection()
				return
			if hud.modal=="" and exploring:
				_view_history(view_ply)
				return
			if hud.modal=="" and in_history():
				_view_history(game.history.size())
				return
			if hud.modal=="" and in_archive and not lesson:
				_close_archive()
				return
			hud.banner.hide()
			if hud.modal=="new" and not _previous_setup.is_empty():
				review_start = null
				engine_missing = false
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
			if not in_lan and hud.modal in ["help","new"] and game.result.is_empty():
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
		"skip_track":
			_skip_track()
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
				_cancel_review()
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
				_next_review = mini(_next_review,game.history.size())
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
		_ when not in_campaign or review_start:
			_single_match_action(key)


# Only standalone games expose custom rules, appearance and engine assistance.
func _single_match_action(key: String) -> void:
	match key:
		"lan":
			if hud.modal=="new" and not review_start:
				lan_addresses = LanMatch.Connection.local_addresses()
				lan_error = ""
				hud.modal = "lan"
		"choose_opening":
			if hud.modal=="new" and menu_computer and not review_start:
				hud.modal = "openings"
		"puzzles":
			if hud.modal in ["new","resume"]:
				if not puzzles:
					puzzles = PuzzleBook.new(puzzle_path)
				_puzzle_origin = hud.modal
				puzzle_error = false
				hud.modal = "puzzles"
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
			_save_visual_choice(key.get_slice("_",0)+"_piece_set")
		_ when key.begins_with("environment_"):
			stage.environment = key.trim_prefix("environment_")
			_save_visual_choice("environment")
		"day","night":
			stage.night = key=="night"
			_save_visual_choice("night")
		"coordinates":
			show_coordinates = not show_coordinates
			_save_settings()
		"random_visuals":
			random_visuals = not random_visuals
			_save_settings()
		"animation_normal","animation_off":
			animation_slider = ANIMATION_OFF if key=="animation_off" else 1.
			_save_settings()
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
			opponent_opening = ""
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
	_variation_engine.close()
	_variation_position = null
	_show_hint = false
	view_ply = game.history.size() if ply<0 else ply
	_review_board = Chess.new(game,view_ply) if in_history() else null
	_clear_premoves()
	hud.reveal_move(view_ply)
	var reviewing_mate := ply==game.history.size() and game.reason=="Checkmate"
	stage.populate(view_board,game.turn if reviewing_mate else 0)


static func is_slider(key: String) -> bool:
	return key=="animation_speed" or key in VOLUME_SLIDERS


func _drag_slider(x: float) -> void:
	var bar: Rect2 = hud.hits[pressed]
	var fraction := clampf((x-bar.position.x)/bar.size.x,0.,1.)
	if pressed=="animation_speed":
		animation_slider = lerpf(Stage.MIN_ANIMATION_SPEED,ANIMATION_OFF,fraction)
	else:
		_set_volume(pressed,roundi(100.*fraction))


func _finish_slider_drag() -> void:
	# Apply changes live and save once when the user releases the slider.
	_save_settings()
	if pressed=="effects_volume" and effects_volume>0 and not audio.playing:
		_play_pick()
	pressed = ""


func _settings_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_ESCAPE:
		if is_slider(pressed):
			_finish_slider_drag()
		if hud.visuals_open:
			_action("cancel")
		else:
			hud.volume_open = false
		pressed = ""
	elif event is InputEventMouseMotion:
		if is_slider(pressed):
			_drag_slider(event.position.x)
		var active := hud.action_at(event.position)!="" or is_slider(pressed)
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if active else Input.CURSOR_ARROW)
	elif event is InputEventMouseButton:
		var key := hud.action_at(event.position)
		if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			if event.pressed and is_slider(key) and pressed=="":
				var direction := 1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else -1
				if key=="animation_speed":
					animation_slider += direction*Stage.ANIMATION_SPEED_STEP
				else:
					var level := music_volume if key=="music_volume" else effects_volume
					_set_volume(key,level+direction*5)
				_save_settings()
			return
		if event.button_index!=MOUSE_BUTTON_LEFT:
			return
		if event.pressed:
			pressed = key
			if is_slider(key):
				_drag_slider(event.position.x)
			elif hud.volume_open and key=="" and not hud.volume_box.has_point(event.position):
				hud.volume_open = false
		elif is_slider(pressed):
			_drag_slider(event.position.x)
			_finish_slider_drag()
		else:
			if pressed==key and key in ["volume","close_volume"]:
				hud.volume_open = false
			elif pressed==key and key!="":
				_action(key)
			pressed = ""


func _input(event: InputEvent) -> void:
	if hud.modal=="lan" and event is InputEventKey:
		if event.pressed and not event.echo and event.keycode==KEY_ESCAPE:
			_action("cancel")
			get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F2:
		hud.debug_mode = not hud.debug_mode
		return
	if hud.volume_open or hud.visuals_open:
		_settings_input(event)
		return
	# Don't scroll history or move the camera through a dialog.
	if hud.credits.visible and event is InputEventMouseButton and event.button_index!=MOUSE_BUTTON_LEFT:
		return
	# A timeout or engine startup can close the popup during a drag.
	if is_slider(pressed):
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
				KEY_T: _action("threats")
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
		var selectable := _can_select()
		if (selectable or threats_visible()) and not (orbiting or panning or hud.over_panel(event.position)):
			hover = stage.pick(event.position,targets.keys())
		var interactive := hud.action_at(event.position)!="" or (selectable and hover>=0 and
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
			if not event.pressed or hud.action_at(pos) in ["panel","hint","puzzle_next","latest","continue_review"]:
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


