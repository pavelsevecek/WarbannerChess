extends SceneTree

const Chess = preload("res://game/chess.gd")
const Stage = preload("res://game/stage.gd")
var table
var white_set := "knights"
var black_set := "knights"
var contacts: Array[StringName] = []
const STEPS := [&"", &"boot", &"hoof", &"robe", &"wheel", &"queen_step", &"king_step"]
const STRIKES := [&"", &"slash", &"mounted_cut", &"staff", &"ram", &"greatsword", &"scepter", &"bow_shot", &"longbow"]
const ARCHER_ARMIES := ["vikings","celts","japanese"]
var failures := 0


func _initialize() -> void:
	# Keep --mixed for the original two sets. --black=<id> chooses any opponent.
	var args := OS.get_cmdline_user_args()
	for army: String in Stage.ARMIES:
		if "--"+army in args:
			white_set = army
	black_set = white_set
	if "--mixed" in args:
		black_set = "eastern" if white_set=="knights" else "knights"
	for arg in args:
		if arg.begins_with("--black="):
			black_set = arg.trim_prefix("--black=")
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func click(sq: int, down: bool) -> void:
	click_at(table.stage.project(Stage.center(sq)),down)


func click_at(at: Vector2, down: bool) -> void:
	var mouse := InputEventMouseButton.new()
	mouse.position = at
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.pressed = down
	table._input(mouse)


func press_key(code: Key, echo := false, ctrl := false) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	event.echo = echo
	event.command_or_control_autoremap = ctrl
	table._input(event)


func click_button(action: String) -> void:
	if not table.hud.hits.has(action):
		verify(false,"missing button "+action)
		return
	var at: Vector2 = table.hud.hits[action].get_center()
	click_at(at,true)
	click_at(at,false)


func verify_piece_sets(white: String, black: String) -> void:
	var stage: Stage = table.stage
	var board: PackedInt32Array = table.view_board
	verify(stage.piece_set(1)==white and stage.piece_set(-1)==black,"independent piece sets")
	verify(stage.pieces.size()==64-board.count(0),"piece set preserves occupancy")
	for sq in stage.pieces:
		var model: Node3D = stage.pieces[sq]
		var army := white if board[sq]>0 else black
		var prefix := "" if army=="knights" else army+"_"
		var role: String = Chess.NAMES[absi(board[sq])].to_lower()
		verify(model.get_meta("piece")==board[sq] and model.scene_file_path=="res://assets/"+prefix+role+".glb",
			"visible "+prefix+role+" on "+Chess.square_name(sq))
		verify(model.has_meta("archer")==(absi(board[sq])==Chess.BISHOP and army in ARCHER_ARMIES),
			"archer assignment on "+Chess.square_name(sq))
		verify(model.has_meta("night_piece")==stage.night,"lighting on "+Chess.square_name(sq))


func verify_poses(mated_side := 0, playing := false) -> void:
	for sq in table.stage.pieces:
		var piece: int = table.view_board[sq]
		var model: Node3D = table.stage.pieces[sq]
		var player: AnimationPlayer = model.get_node("AnimationPlayer")
		if signi(piece)==mated_side and absi(piece)!=Chess.ROOK:
			verify(player.assigned_animation=="kneel" and player.is_playing()==playing,
				"defeated piece on "+Chess.square_name(sq))
		else:
			verify(player.assigned_animation=="idle" and player.is_playing()!=table.stage.skip_animations,
				"standing piece on "+Chess.square_name(sq))
		if absi(piece)==Chess.KING and not playing:
			var head := model.find_child("KingPortrait",true,false) as Node3D
			var bowed := model.to_local(head.global_position).y<.7
			verify(bowed==(signi(piece)==mated_side),"king's pose on "+Chess.square_name(sq))


func choose_set(team: int, army: String) -> void:
	var stage: Stage = table.stage
	var before := stage.pieces.duplicate()
	click_button(Chess.side(team).to_lower()+"_"+army)
	for sq in before:
		if table.view_board[sq]*team<0:
			verify(stage.pieces.get(sq)==before[sq],"keep opposing model on "+Chess.square_name(sq))


func verify_army_buttons(hits: Dictionary) -> void:
	verify(Stage.ARMIES.size()==7 and Stage.ARMIES.has("celts"),"seven armies available")
	for side in ["white","black"]:
		var last_x := 0.
		var y: float = hits[side+"_knights"].position.y
		for army: String in Stage.ARMIES:
			var button: Rect2 = hits[side+"_"+army]
			verify(button.position.x>=last_x and button.position.y==y and button.end.x<=table.hud.size.x,
				"separate "+army+" selector for "+side)
			last_x = button.end.x
	verify(hits.white_celts.end.y<=hits.black_celts.position.y
		and hits.black_celts.end.y<=hits.day.position.y,"separate piece selectors above lighting")


func open_visuals() -> void:
	var hud = table.hud
	for army: String in Stage.ARMIES:
		verify(not hud.hits.has("white_"+army) and not hud.hits.has("black_"+army),"sidebar hides "+army)
	for landscape: String in Stage.ENVIRONMENTS:
		verify(not hud.hits.has("environment_"+landscape),"sidebar hides "+landscape)
	verify(not hud.hits.has("day") and not hud.hits.has("night"),"sidebar hides lighting")
	click_button("visuals")
	await process_frame
	await process_frame
	verify(hud.visuals_open and not hud.hits.has("confirm") and not hud.hits.has("credits")
		and not hud.hits.has("volume") and not hud.hits.has("panel") and not hud.hits.has("new"),
		"Visuals blocks menu and match actions")
	verify_army_buttons(hud.hits)
	var previews: Array[Rect2] = []
	for landscape in Stage.ENVIRONMENTS:
		var button: Rect2 = hud.hits["environment_"+landscape]
		verify(button.position.x>=0. and button.end.x<=hud.size.x
			and button.position.y>=hud.hits.black_celts.end.y and button.end.y<=hud.hits.day.position.y,
			"visible environment choice for "+landscape)
		for other in previews:
			verify(not button.intersects(other),"separate environment choice for "+landscape)
		previews.append(button)
	verify(hud.hits.day.position.y==hud.hits.night.position.y
		and hud.hits.night.end.y<=hud.hits.cancel.position.y,"lighting sits above Back")
	var coordinates: Rect2 = hud.hits.coordinates
	verify(coordinates.position.x>=hud.hits.night.end.x and coordinates.end.x<=hud.size.x
		and coordinates.get_center().y==hud.hits.night.get_center().y,"coordinates toggle beside lighting")
	var bar: Rect2 = hud.hits.animation_speed
	verify(bar.position.x-10>=coordinates.end.x and bar.end.x+10<=hud.size.x
		and bar.get_center().y==coordinates.get_center().y,"animation slider beside coordinates")


func test_visuals() -> void:
	var hud = table.hud
	var visuals: Rect2 = hud.hits.visuals
	var credits: Rect2 = hud.hits.credits
	verify(visuals.end.x==credits.position.x and visuals.get_center().y==credits.get_center().y,
		"Visuals immediately left of Credits")
	await open_visuals()
	var bar: Rect2 = hud.hits.animation_speed
	click_at(bar.position,true)
	verify(table.stage.animation_speed==Stage.MIN_ANIMATION_SPEED,"slowest animation speed")
	var drag := InputEventMouseMotion.new()
	drag.position = bar.get_center()
	table._input(drag)
	verify(is_equal_approx(table.stage.animation_speed,1.8),"change animation speed while dragging")
	click_at(bar.end+Vector2(50,0),false)
	verify(table.stage.skip_animations and table.pressed=="","drag past the fastest speed to switch animations off")
	verify_poses()
	var wheel := InputEventMouseButton.new()
	wheel.position = bar.get_center()
	wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN
	wheel.pressed = true
	table._input(wheel)
	verify(not table.stage.skip_animations and table.stage.animation_speed==Stage.MAX_ANIMATION_SPEED,
		"one wheel step from Off restores the fastest animation")
	verify_poses()
	table._input(wheel)
	verify(is_equal_approx(table.stage.animation_speed,2.9) and table.stage.zoom==1.,"wheel adjusts speed without zooming")
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	table._input(wheel)
	table._input(wheel)
	verify(table.stage.skip_animations,"wheel reaches Off")
	var normal := Vector2(hud.hits.animation_normal.get_center().x,bar.get_center().y)
	click_at(normal,true)
	click_at(normal,false)
	verify(not table.stage.skip_animations and table.stage.animation_speed==1.,"restore original animation speed")
	click_button("animation_off")
	verify(table.stage.skip_animations,"click the Off label")
	choose_set(1,white_set)
	verify_piece_sets(white_set,"knights")
	choose_set(-1,black_set)
	verify_piece_sets(white_set,black_set)
	verify_poses()
	click_button("animation_normal")
	verify(not table.stage.skip_animations and table.stage.animation_speed==1.,"click 1× to resume animations")
	verify_poses()
	click_button("night")
	verify(table.stage.night and hud.visuals_open,"night applies immediately in Visuals")
	click_button("cancel")
	await process_frame
	await process_frame
	verify(hud.modal=="new" and hud.hits.has("confirm") and table.stage.night,
		"Back returns to setup with the chosen lighting")
	await open_visuals()
	click_button("day")
	press_key(KEY_ESCAPE)
	verify(not hud.visuals_open and not table.stage.night and hud.modal=="new","Esc closes Visuals")
	await process_frame
	await process_frame


func test_credits() -> void:
	var hud = table.hud
	var credits: Rect2 = hud.hits.credits
	var volume: Rect2 = hud.hits.volume
	verify(credits.end.x==volume.position.x and credits.get_center().y==volume.get_center().y,
		"credits beside volume in the sidebar")
	click_button("credits")
	await process_frame
	await process_frame
	var overview: String = hud.credits.get_parsed_text()
	verify(hud.credits.visible and "Kenney" in overview,"credits overview")
	for label in ["Lichess opening database","Impact Sounds","RPG Audio","CC0 1.0 Universal","asset license"]:
		verify(label in overview,"credit link label "+label)
	verify("](" not in overview and "https://" not in overview,"credits show labels without raw links")
	verify(not hud.hits.has("confirm") and not hud.hits.has("visuals") and not hud.hits.has("volume"),
		"credits block menu actions")
	hud.credits.meta_clicked.emit("assets")
	await process_frame
	await process_frame
	verify(hud.credits.page=="assets" and "Section 8 -- Interpretation." in hud.credits.get_parsed_text(),
		"asset license link opens the bundled license")
	var pages := {"gpl":"END OF TERMS AND CONDITIONS","assets":"Section 8 -- Interpretation.",
		"stockfish":"Stockfish developers","godot":"Godot Engine contributors","libraries":"MIT"}
	for page in pages:
		click_button(page)
		await process_frame
		await process_frame
		var document: String = hud.credits.get_parsed_text()
		verify(pages[page] in document,"license text for "+page)
		verify("](" not in document,"no raw Markdown links on "+page)
		if page=="stockfish" and hud.credits.has_archive:
			verify("Tord Romstad" in document and hud.hits.has("source"),"bundled authors and source")
	press_key(KEY_ESCAPE)
	verify(not hud.credits.visible and hud.modal=="new" and not table.started,"Esc returns to setup")
	await process_frame
	await process_frame


func test_music() -> void:
	var menu: AudioStreamPlayer = table.menu_music
	var music: AudioStreamPlayer = table.match_music
	verify(menu.stream.loop and is_equal_approx(menu.stream.get_length(),80.),"menu loop")
	verify(table.current_track.tags.title=="The Silent Court","menu track title while muted")
	for track in table.MATCH_TRACKS:
		verify(not track.loop and is_equal_approx(track.get_length(),300.),"five-minute playlist track")
		verify(not track.tags.get("title","").is_empty(),"playlist track has a display title")
	verify(not menu.playing and not music.playing,"muted startup")
	click_button("sound")
	table._mix_music(2.)
	verify(menu.playing and not music.playing,"setup music")
	table._action("local")
	table._action("confirm")
	table._mix_music(.6)
	verify(menu.playing and music.playing,"crossfade on start")
	table._mix_music(2.)
	verify(not menu.playing and music.playing,"only match music after fade")
	verify(table.current_track==music.stream,"volume shows the match track")
	table._action("new")
	table._mix_music(2.)
	verify(menu.playing and not music.playing,"new game reopens menu")
	verify(table.current_track==menu.stream,"volume returns to the menu track")
	table._action("cancel")
	table._mix_music(.4)
	table._action("sound")
	verify(not menu.playing and not music.playing,"mute mid-fade")


func test_playlist() -> void:
	# The previous test muted the match. Resume halfway through its last eight seconds.
	var first: AudioStreamPlayer = table.match_music
	var second: AudioStreamPlayer = table.incoming_music
	first.resume_at = first.stream.get_length()-table.TRACK_OVERLAP*.5
	table._action("sound")
	table._mix_music(2.)
	verify(first.playing and second.playing and first.stream!=second.stream,"overlap distinct tracks")
	verify(is_equal_approx(first.volume_linear,second.volume_linear) and
		is_equal_approx(first.volume_linear**2+second.volume_linear**2,1.),"equal power at midpoint")
	first.seek(first.stream.get_length()-table.TRACK_OVERLAP*.25)
	table._mix_music(0.)
	verify(table.current_track==second.stream,"volume follows the louder incoming track")
	table._action("sound")
	verify(not first.playing and not second.playing,"mute stops both sides of overlap")
	verify(table.current_track==second.stream,"mute preserves the track title")
	table._action("sound")
	table._mix_music(2.)
	table._action("new")
	table._mix_music(2.)
	verify(table.menu_music.playing and not first.playing and not second.playing,"setup suspends both tracks")
	table._action("skip_track")
	table._mix_music(2.)
	verify(not table.menu_music.playing and table.current_track==second.stream and table.hud.setup_open,
		"skipping the menu theme resumes the playlist without starting a game")
	table._action("cancel")
	table._mix_music(2.)
	verify(first.playing and second.playing,"resume both tracks")

	var seen := []
	# Play two complete shuffles and check the first handoff into the third.
	for i in 2*table.MATCH_TRACKS.size()+1:
		if seen.size()==table.MATCH_TRACKS.size():
			seen.clear()
		var current: AudioStreamPlayer = table.match_music
		var next: AudioStreamPlayer = table.incoming_music
		verify(current.stream in table.MATCH_TRACKS and not seen.has(current.stream),"shuffle without replacement")
		seen.append(current.stream)
		current.seek(current.stream.get_length()-.24)
		var deadline := Time.get_ticks_msec()+1500
		while table.match_music==current and Time.get_ticks_msec()<deadline:
			await process_frame
		verify(table.match_music==next and next.playing and not current.playing,"handoff without replay")
		verify(table.current_track==next.stream,"volume follows each handoff")
		verify(next.stream!=seen.back(),"no adjacent repeats across shuffle boundaries")
	table._action("sound")


func test_skip_track() -> void:
	var previous: AudioStream = table.current_track
	click_button("skip_track")
	verify(table.current_track!=previous and table.hud.volume_open and table.selected==12,
		"skip changes the title without closing Volume or dropping selection")
	verify(not table.sound and not table.match_music.playing and not table.incoming_music.playing,
		"skipping a muted track stays silent")
	click_button("sound")
	table._mix_music(2.)
	verify(table.match_music.playing and table.match_music.stream==table.current_track,
		"unmute plays the chosen song")
	# A skip midway through a transition applies to the song named in the popup.
	for fraction in [.75,.25]:
		table.match_music.seek(table.match_music.stream.get_length()-table.TRACK_OVERLAP*fraction)
		table._mix_music(0.)
		var incoming: AudioStream = table.incoming_music.stream
		previous = table.current_track
		click_button("skip_track")
		verify(table.current_track!=previous and (table.current_track==incoming)==(fraction>.5),
			"skip follows the displayed title on either side of a crossfade")
		table._mix_music(table.SKIP_FADE_SECONDS)
		verify(table.match_music.playing and table.match_music.stream==table.current_track
			and not table.incoming_music.playing,"skip completes with one player")
	click_button("skip_track")
	previous = table.current_track
	click_button("skip_track")
	verify(table.current_track!=previous,"a second click during the short fade advances again")
	table._mix_music(table.SKIP_FADE_SECONDS)
	click_button("sound")


func test_volume() -> void:
	var music := AudioServer.get_bus_index(&"Music")
	var effects := AudioServer.get_bus_index(&"Effects")
	verify(music>0 and effects>0 and table.menu_music.bus==&"Music" and table.match_music.bus==&"Music"
		and table.incoming_music.bus==&"Music","all tracks use the music bus")
	verify(is_zero_approx(AudioServer.get_bus_volume_db(music)),"default music preserves the original mix")
	verify(table.audio.bus==&"Effects","check and results use effects")
	for player in table.piece_audio.values():
		verify(player.bus==&"Effects","each piece uses effects")
	click_button("volume")
	await process_frame
	await process_frame
	test_skip_track()
	var bar: Rect2 = table.hud.hits.music_volume
	click_at(bar.get_center(),true)
	var drag := InputEventMouseMotion.new()
	drag.position = bar.get_center()+Vector2(bar.size.x*.4,0)
	table._input(drag)
	verify(table.music_volume==90 and is_equal_approx(AudioServer.get_bus_volume_db(music),linear_to_db(4.)),
		"music changes while dragging")
	verify(is_zero_approx(AudioServer.get_bus_volume_db(effects)),"music leaves effects unchanged")
	click_at(Vector2.ZERO,false)
	verify(AudioServer.is_bus_mute(music) and not AudioServer.is_bus_mute(effects),"music alone muted at zero")
	click_at(bar.end-Vector2(0,16),true)
	click_at(bar.end-Vector2(0,16),false)
	verify(table.music_volume==100 and not AudioServer.is_bus_mute(music),"right edge reaches full volume")
	verify(is_equal_approx(AudioServer.get_bus_volume_db(music),linear_to_db((100./45.)**2)),
		"full music volume uses the extended gain range")
	bar = table.hud.hits.effects_volume
	click_at(bar.position,true)
	click_at(bar.position,false)
	verify(AudioServer.is_bus_mute(effects) and not AudioServer.is_bus_mute(music),"effects alone muted at zero")
	press_key(KEY_ESCAPE)
	verify(not table.hud.volume_open and table.selected==12,"Esc closes volume without dropping selection")
	table._set_volume("music_volume",45)
	table._set_volume("effects_volume",80)
	await process_frame
	await process_frame


func test_openings() -> void:
	# Start with the knights to reach the Ruy Lopez by a different move order.
	await play(6,21)
	var game: Chess = table.game
	for move in ["b8c6","e2e4","e7e5","f1b5"]:
		verify(game.play(game.find_uci(move)),"opening fixture "+move)
	table._refresh()
	verify(table.opening_name()=="Ruy Lopez","recognize transposed opening")
	await play(62,45)
	verify(table.opening_name()=="Ruy Lopez: Berlin Defense","identify a more specific variation")
	table._action("undo")
	table._action("undo")
	await play(5,26)
	verify(table.opening_name()=="Italian Game","replace opening after branching from undo")

	# Returning to the exact Italian Game position still counts as four unchanged turns.
	var hud = table.hud
	for move in ["c6b4","f3h4","b4c6"]:
		verify(game.play(game.find_uci(move)),"opening fade fixture "+move)
	table._refresh()
	hud._advance_opening(0.)
	hud._advance_opening(3.)
	verify(hud._opening_fade==0.,"no fade after three unchanged turns")
	verify(game.play(game.find_uci("h4f3")),"return to Italian Game")
	table._refresh()
	hud._advance_opening(1.)
	verify(hud._opening_fade>0. and hud._opening_fade<hud.OPENING_FADE_SECONDS,"fourth turn starts a gradual fade")
	hud._advance_opening(2.)
	verify(hud._opening_fade==hud.OPENING_FADE_SECONDS,"unchanged opening fades away")
	verify(game.play(game.find_uci("g8f6")),"enter Two Knights Defense")
	table._refresh()
	hud._advance_opening(.1)
	verify(hud._opening_text=="Italian Game: Two Knights Defense" and hud._opening_fade==0.,
		"new variation immediately restores the label")


func test_history() -> void:
	table._action("confirm")
	var game: Chess = table.game
	for move in "e2e4 d7d5 e4d5 d8d5 b1c3 d5e5 g1e2 c8g4 d2d4 g4e2 f1e2 e5a5 e1g1".split(" "):
		verify(game.play(game.find_uci(move)),"history fixture "+move)
	table._refresh()
	var position := game.position_key()
	var line := game.uci_history()
	contacts.clear()
	press_key(KEY_RIGHT)
	verify(not table.in_history(),"right stops at latest position")
	table.select(52)
	press_key(KEY_LEFT)
	verify(table.selected==-1 and table.targets.is_empty(),"review clears selection")
	verify(not table.busy and table.stage.pieces.has(4) and table.stage.pieces.has(7),
		"left reverses castling instantly with panel closed")
	click(52,true)
	click(36,false)
	table._action("undo")
	verify(table.selected==-1 and not table.busy and not table.can_undo(),"Black cannot move or undo on White's reviewed turn")
	await play(4,6,true)
	verify(table.view_turn==-1 and table.view_board[6]==Chess.KING and table.view_board[5]==Chess.ROOK
		and contacts.has(&"wheel") and contacts.has(&"king_step"),"drag to animate both castling pieces in a variation")
	await play(32,18) # ...Qxc3
	await process_frame
	await process_frame
	verify(table.view_board[18]==-Chess.QUEEN and table.hud._grade_index()==13
		and not table.hud.hits.has("latest"),"capture the knight on the variation board")
	contacts.clear()
	click_button("continue_review")
	verify(not table.busy and table.view_ply==12 and table.view_board[4]==Chess.KING and table.view_board[7]==Chess.ROOK
		and table.view_board[18]==Chess.KNIGHT and game.uci_history()==line,"return before castling with the sidebar closed")
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await process_frame
	var first: Rect2 = table.hud.hits.history_5
	var next: Rect2 = table.hud.hits.history_7
	verify(first.end.y<=next.position.y and next.position.y-first.position.y<32,
		"compact history rows have separate click targets")
	click_button("history_6")
	await process_frame
	await process_frame
	var cells: PackedInt32Array = table.stage.earth.get_shader_parameter("cells")
	verify(table.view_ply==6 and table.view_turn==1 and table.view_check,"click Black's checking move")
	verify(cells[4]==12 and cells[35]==1 and cells[36]==9,"historical check and last move highlights")
	await open_visuals()
	press_key(KEY_RIGHT)
	verify(table.view_ply==6,"Visuals blocks history navigation")
	click_button("environment_desert")
	verify(table.stage.environment=="desert" and table.stage.earth.get_shader_parameter("cells")==cells
		and table.view_ply==6 and table.view_check,"switch terrain without losing the reviewed check")
	click_button("environment_forest")
	var alternate := "knights" if black_set=="japanese" else "japanese"
	choose_set(-1,alternate)
	verify_piece_sets(white_set,alternate)
	verify(table.view_ply==6 and table.view_check,"piece change preserves the reviewed check")
	choose_set(-1,black_set)
	verify_piece_sets(white_set,black_set)
	press_key(KEY_ESCAPE)
	verify(not table.hud.visuals_open and table.hud.panel_open and table.view_ply==6,
		"Esc closes Visuals without leaving move review")
	for i in 7:
		press_key(KEY_LEFT)
	await process_frame
	await process_frame
	verify(table.view_ply==0 and table.stage.pieces.size()==32 and table.hud.hits.has("history_1"),
		"left stops at the start and scrolls to the first row")
	press_key(KEY_RIGHT)
	verify(not table.busy and table.view_ply==1 and table.stage.pieces.has(28) and not table.stage.pieces.has(12),
		"right advances instantly")
	click_button("history_3")
	verify(not table.busy and contacts.is_empty() and table.view_ply==3 and table.stage.pieces.size()==31
		and table.stage.pieces.has(59),"clicking a recorded capture updates the board instantly and silently")
	click_button("latest")
	verify(not table.in_history() and table.stage.pieces.has(6) and table.stage.pieces.has(5),"return to castled board")
	await process_frame
	await process_frame
	verify(table.hud.scroll==0 and table.hud.hits.has("history_13"),"latest move visible")
	press_key(KEY_LEFT)
	click_button("history_13")
	verify(not table.in_history(),"last move returns to play")
	press_key(KEY_LEFT)
	press_key(KEY_ESCAPE)
	verify(not table.in_history() and contacts.is_empty(),"Esc returns silently")
	verify(game.position_key()==position and game.uci_history()==line,"review preserves game and history")
	table.select(52)
	verify(table.selected==52,"play resumes at the live position")
	await open_visuals()
	press_key(KEY_Z,false,true)
	click_button("cancel")
	verify(table.selected==52 and game.uci_history()==line,"Visuals blocks undo during play")


func test_debug_mode() -> void:
	verify(not table.hud.debug_mode,"FPS counter starts hidden")
	press_key(KEY_F2)
	verify(table.hud.debug_mode,"F2 shows the FPS counter")
	press_key(KEY_F2,true)
	verify(table.hud.debug_mode,"holding F2 does not toggle again")
	press_key(KEY_F1)
	await process_frame
	await process_frame
	press_key(KEY_F2)
	verify(not table.hud.debug_mode and table.hud.modal=="help","F2 hides the counter without closing Controls")
	press_key(KEY_ESCAPE)
	await process_frame
	await process_frame


func test_lighting() -> void:
	var stage: Stage = table.stage
	var hits: Dictionary = table.hud.hits
	verify(hits.help.end.y<=hits.visuals.position.y and hits.visuals.end.x==hits.volume.position.x
		and hits.visuals.get_center().y==hits.volume.get_center().y,"Visuals immediately left of Volume in play")
	await open_visuals()
	var rotation := stage.rotating
	press_key(KEY_F)
	press_key(KEY_R)
	verify(stage.rotating==rotation,"Visuals blocks flip and reset shortcuts")
	click(8,true)
	click(8,false)
	verify(table.selected==12,"Visuals blocks board clicks")
	click_button("coordinates")
	verify(not table.show_coordinates and table.selected==12 and table.hud.visuals_open,
		"hiding coordinates preserves the current selection and keeps Visuals open")
	var daylight := stage.key.light_energy
	var pawn: Node3D = stage.pieces[12]
	var glove := pawn.find_child("LeftGauntlet",true,false) as MeshInstance3D
	var day_mesh := glove.mesh
	var bracer := stage.pieces[1].find_child("LeftRiderVambrace",true,false) as MeshInstance3D
	var mounted_mesh := bracer.mesh if bracer else null
	click_button("night")
	verify(stage.night and not stage.key.visible and not stage.rim.visible,"night disables the daylight rig")
	verify(stage.find_children("*","OmniLight3D",true,false).size()==stage.pieces.size(),
		"no fixed lights around the board")
	for model: Node3D in stage.pieces.values():
		var lights := model.find_children("*","OmniLight3D",true,false)
		verify(lights.size()==1 and lights[0].is_visible_in_tree() and lights[0].light_energy>0.,
			"one light on "+model.scene_file_path)
		var mount: Node3D = model.get_meta("night_piece")
		if model.has_meta("archer") or model.has_meta("camel") or model.has_meta("shot"):
			var release := Stage.BOW_RELEASE if model.has_meta("camel") else Stage.LONGBOW_RELEASE
			var impact := Stage.MOUNTED_IMPACT if model.has_meta("camel") else Stage.LONGBOW_IMPACT
			var spent := 37.
			if model.has_meta("shot"):
				verify(mount.get_parent()==model.get_meta("shot") and mount.has_node("WeaponFire")
					and not mount.has_node("Torch"),"the siege projectile carries the fire")
				release = Stage.SIEGE_RELEASE
				impact = Stage.RAM_IMPACT
				spent = Stage.BOLT_SPENT+1. if model.has_meta("ballista") else Stage.STONE_SPENT+1.
			else:
				verify(mount.get_parent().name=="FlightArrow" and mount.has_node("Flame"),
					"fire travels with the arrow")
			var player: AnimationPlayer = model.get_node("AnimationPlayer")
			player.play("attack",0.)
			player.seek((release-1.)/30.,true)
			player.pause()
			await process_frame
			await process_frame
			verify(not mount.has_node("ProjectileTrail"),"no smoke during wind-up")
			player.seek(impact/30.,true)
			await process_frame
			await process_frame
			var trail := mount.get_node_or_null("ProjectileTrail") as MultiMeshInstance3D
			var samples := trail.multimesh.visible_instance_count if trail else 0
			verify(samples>1 and trail.top_level and trail.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,
				"fire and smoke fill the flight path between frames")
			player.seek(spent/30.,true)
			await process_frame
			await process_frame
			verify(not lights[0].is_visible_in_tree(),"spent projectile goes dark during reload")
			verify(is_instance_valid(trail) and trail.is_visible_in_tree()
				and trail.multimesh.visible_instance_count==samples,"smoke lingers without trailing the reload")
			player.play("idle",0.)
			player.advance(0.)
			await process_frame
			await process_frame
			verify(lights[0].is_visible_in_tree(),"fresh projectile is lit")
		elif model.has_meta("mounted") or model.has_meta("foot_soldier"):
			verify(mount.get_parent().name.ends_with("Gauntlet") and mount.has_node("Torch")
				and mount.has_node("Flame"),"a lit torch in the free hand")
		elif model.has_meta("siege"):
			var torches := mount.find_children("Torch*","MeshInstance3D",false,false)
			var flames := mount.find_children("Flame*","MeshInstance3D",false,false)
			verify(torches.size()==2 and flames.size()==2,"paired torches on the siege engine")
			for i in torches.size():
				var wick: Vector3 = torches[i].transform*(Vector3.UP*.32)
				verify(flames[i].position.is_equal_approx(wick),"fire sits on the angled torch basket")
		else:
			var weapon := "Scepter" if model.has_meta("king") else "BattleStaff"
			if model.has_meta("queen"):
				weapon = "BattleAxe" if model.has_meta("battle_axe") else "Greatsword"
			var fire := mount.get_node_or_null("WeaponFire") as MultiMeshInstance3D
			verify(mount.get_parent().name==weapon and fire!=null and fire.multimesh.instance_count>0
				and not mount.has_node("Gem"),"fire follows the "+weapon)
			if weapon=="Greatsword":
				verify(not model.find_child("BackScabbard",true,false).visible,"exposed blade at night")
			if model.has_meta("queen"):
				verify(mount._swing_points.size()==fire.multimesh.instance_count,
					"every flame on the "+weapon+" contributes to the trail")
				var player: AnimationPlayer = model.get_node("AnimationPlayer")
				player.play("attack",0.)
				player.seek((Stage.GREATSWORD_IMPACT-6.)/30.,true)
				player.pause()
				await process_frame
				await process_frame
				verify(not mount.has_node("SwingTrail"),"no trail while raising the "+weapon)
				player.seek(Stage.GREATSWORD_IMPACT/30.,true)
				await process_frame
				await process_frame
				var trail := mount.get_node_or_null("SwingTrail") as MultiMeshInstance3D
				var at_impact := trail.multimesh.visible_instance_count if trail else 0
				verify(at_impact>1 and trail.top_level
					and trail.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,
					"fire and smoke trace the "+weapon+" swing")
				player.seek(43./30.,true)
				await process_frame
				await process_frame
				var samples := trail.multimesh.visible_instance_count if trail else 0
				verify(samples>at_impact and samples<trail.multimesh.instance_count,
					"the full blade keeps emitting through the follow-through")
				player.seek(55./30.,true)
				await process_frame
				await process_frame
				verify(is_instance_valid(trail) and trail.multimesh.visible_instance_count==samples,
					"no new trail on recovery")
				player.play("idle",0.)
				player.advance(0.)
	verify((glove.mesh==day_mesh)==(white_set=="japanese"),"remove the pawn's shield where present")
	if bracer:
		verify((bracer.mesh==mounted_mesh)==(white_set=="japanese"),"remove the rider's shield where present")
	var torch: Node3D = pawn.get_meta("night_piece")
	var camera := stage.camera.transform
	const SCENERY := {"desert":"Palms","tundra":"Slate","coast":"Debris","castle":"Fortress",
		"volcanic":"TemplePaths","garden":"Palace","forest":"Meadow"}
	for landscape in SCENERY:
		click_button("environment_"+landscape)
		verify(stage.environment==landscape and stage.night and torch.is_visible_in_tree()
			and stage.camera.transform==camera and stage.pieces[12]==pawn and table.selected==12,
			"switch to "+landscape+" at night without resetting the view or selection")
		for light in stage.find_children("*","Light3D",true,false):
			verify(not light.shadow_enabled,"no shadow maps at night in "+landscape)
		for name in SCENERY:
			verify(stage.find_child(SCENERY[name],true,false).visible==(landscape==name),
				"visibility of "+SCENERY[name]+" in "+landscape)
			if name!="forest":
				verify(stage.earth.get_shader_parameter(name)==(landscape==name),
					"field material for "+landscape+" after switching")
		verify(stage.find_child("Outworks",true,false).visible==(landscape in ["desert","tundra","forest"]),
			"camp scenery in "+landscape)
		for part in ["ForumWeeds","Cypress0","ArchWest","ArchEast"]:
			verify(stage.find_child(part,true,false).visible==(landscape=="coast"),
				"visibility of "+part+" in "+landscape)
		for part in ["GardenTrees","GardenBeds","Fountains","FountainJets","GardenWater","PoolEdges"]:
			verify(stage.find_child(part,true,false).visible==(landscape=="garden"),
				"visibility of "+part+" in "+landscape)
		for part in ["Sakura0","CherryPetals","Irises","Azaleas","KoiPonds","GardenStones"]:
			verify(stage.find_child(part,true,false).visible==(landscape=="volcanic"),
				"visibility of "+part+" in "+landscape)
		for side in ["North","West","South","East"]:
			var grove := stage.find_child("Cedars"+side,true,false) as MeshInstance3D
			var hall := stage.find_child("Temple"+side,true,false) as MeshInstance3D
			verify(grove.visible==hall.visible and (landscape=="volcanic" or not grove.visible),
				"cedars follow the "+side+" wall in "+landscape)
	click_button("day")
	verify(not stage.night and stage.key.visible and stage.rim.visible and stage.key.shadow_enabled
		and stage.key.light_energy==daylight,"day restores sunlight")
	verify(glove.mesh==day_mesh and stage.find_children("*","OmniLight3D",true,false).is_empty(),
		"day restores shields and removes the piece lights")
	if bracer:
		verify(bracer.mesh==mounted_mesh,"day restores the rider's original bracer")
	for scabbard in stage.find_children("BackScabbard","Node3D",true,false):
		verify(scabbard.visible,"day restores the queen's scabbard")
	click_button("cancel")
	await process_frame
	await process_frame
	verify(table.hud.panel_open and table.hud.hits.has("visuals"),"Back returns to the open match sidebar")
	verify(table.selected==12 and stage.pieces[12]==pawn,"lighting preserves the selected piece")


func test_forum() -> void:
	const ANGLES := {"West":-1.31,"South":0.,"East":PI/2,"North":PI}
	var stage: Stage = table.stage
	var previous := stage.environment
	var yaw := stage.yaw
	var elevation := stage.elevation
	var focus := stage.focus
	var zoom := stage.zoom
	stage.yaw = 0.
	stage.elevation = Stage.REST_ELEVATION
	stage.focus = Vector3.ZERO
	stage.zoom = 1.
	stage.frame()
	stage.environment = "coast"
	verify(not stage.has_node("Sea") and stage.find_child("ForumNorth",true,false).visible,
		"the Roman forum opens onto city buildings")
	var west := stage.find_child("ArchWest",true,false) as MeshInstance3D
	for pose in [Vector2(-.258,48.5),Vector2(-.336,45.25),Vector2(-1.31,45.)]:
		stage.yaw = pose.x
		stage.elevation = pose.y
		stage.frame()
		stage._process(Stage.CUTAWAY_SECONDS)
		verify(west.visible and west.get_instance_shader_parameter("cutaway_fade")==0.,
			"the west arch clears the board at "+str(pose))
	stage.elevation = 14.
	stage.frame()
	stage._process(.5*Stage.CUTAWAY_SECONDS)
	verify(west.visible and is_equal_approx(west.get_instance_shader_parameter("cutaway_fade"),.5),
		"the obstructing arch fades halfway before disappearing")
	stage.elevation = 45.
	stage.frame()
	stage._process(.25*Stage.CUTAWAY_SECONDS)
	var fading: float = west.get_instance_shader_parameter("cutaway_fade")
	verify(fading>0. and fading<.5,"reversing the camera continues from the current fade")
	stage._process(Stage.CUTAWAY_SECONDS)
	verify(west.visible and west.get_instance_shader_parameter("cutaway_fade")==0.,
		"the arch finishes fading back after the camera stops")
	stage.elevation = 14.
	for direction in ANGLES:
		stage.yaw = ANGLES[direction]
		stage.frame()
		stage._process(Stage.CUTAWAY_SECONDS)
		for name in ANGLES:
			verify(stage.find_child("Arch"+name,true,false).visible==(name!=direction),
				"only the obstructing "+direction+" arch is hidden")
	stage.zoom = 2.
	stage.focus = Vector3(0,0,-4)
	stage.yaw = 2.88
	stage.frame()
	stage._process(Stage.CUTAWAY_SECONDS)
	verify(not stage.find_child("ArchNorth",true,false).visible,
		"panning past the crown still cuts away the arch spanning the board")
	stage.elevation = Stage.REST_ELEVATION
	stage.frame()
	stage._process(.5*Stage.CUTAWAY_SECONDS)
	stage.environment = "volcanic"
	stage._process(Stage.CUTAWAY_SECONDS)
	verify(not stage.find_child("ArchNorth",true,false).visible,
		"changing scenery cancels an unfinished fade")
	stage.yaw = yaw
	stage.elevation = elevation
	stage.focus = focus
	stage.zoom = zoom
	stage.frame()
	stage.environment = previous


func test_panel() -> void:
	var hud = table.hud
	var edge := Vector2(hud.size.x-50,hud.size.y*.5)
	verify(not hud.hits.has("new") and not hud.over_panel(edge),"match starts with panel hidden")
	verify(is_equal_approx(table.stage.project(Vector3.ZERO).x,hud.size.x*.5),"board centered")
	table.select(12)
	for opening in [true,false]:
		if not hud.hits.has("panel"):
			verify(false,"missing panel toggle")
			break
		var button: Vector2 = hud.hits.panel.get_center()
		click_at(button,true)
		click_at(button,false)
		await create_timer(hud.SLIDE_SECONDS*.5).timeout
		var width: float = table.stage.panel_width
		verify(width>0. and width<hud.WIDTH,"panel slides in both directions")
		verify(is_equal_approx(table.stage.project(Vector3.ZERO).x,(hud.size.x-width)*.5),"board follows moving panel")
		verify(not hud.hits.has("new") and hud.hits.has("panel"),"only the chevron is active during the slide")
		await create_timer(hud.SLIDE_SECONDS*.5).timeout
		await process_frame
		verify(hud.hits.has("new")==opening and hud.over_panel(edge)==opening,"panel controls and input area")
		if opening:
			await test_lighting()
			await test_volume()
		verify(table.selected==12,"panel click preserves selection")
		var center: float = (hud.size.x-(hud.WIDTH if opening else 0.))*.5
		verify(is_equal_approx(table.stage.project(Vector3.ZERO).x,center),"board follows panel")
		verify(table.stage.pick(table.stage.project(Stage.center(12)),[])==12,"picking follows panel")
	table._action("panel")
	await create_timer(hud.SLIDE_SECONDS*.3).timeout
	await process_frame
	var moving_button: Vector2 = hud.hits.panel.get_center()
	click_at(moving_button,true)
	await create_timer(hud.SLIDE_SECONDS*.2).timeout
	await process_frame
	verify(not hud.hits.panel.has_point(moving_button),"chevron moved during click")
	var before: float = table.stage.panel_width
	click_at(moving_button,false)
	await create_timer(hud.SLIDE_SECONDS*.2).timeout
	verify(table.stage.panel_width>0. and table.stage.panel_width<before,"chevron reverses a moving panel")
	await create_timer(hud.SLIDE_SECONDS).timeout
	verify(table.stage.panel_width==0.,"reversed slide finishes closed")
	table.select(-1)


func until_idle() -> void:
	for i in 500:
		await process_frame
		if not table.busy:
			return
	verify(false,"animation timeout")


func play(a: int, b: int, drag := false) -> void:
	contacts.clear()
	var model: Node3D = table.stage.pieces[a]
	var camel := model.has_meta("camel")
	var archer := model.has_meta("archer")
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	var check_sync := func(cue: StringName):
		if cue in STRIKES:
			verify(player.current_animation=="attack" and is_zero_approx(player.current_animation_position),
				"start "+cue+" with the attack wind-up")
			verify(is_equal_approx(player.get_playing_speed(),table.stage.animation_speed),"attack follows animation speed")
			if table.sound:
				verify(is_equal_approx(table.piece_audio[cue].pitch_scale,table.stage.animation_speed),"attack sound follows animation")
		if cue==&"longbow" or (cue==&"ram" and model.has_meta("shot")):
			verify(model.position.is_equal_approx(Stage.center(a)),"shoot from the starting square")
	table.stage.piece_sound.connect(check_sync)
	click(a,true)
	if not drag:
		click(a,false)
		click(b,true)
	click(b,false)
	verify(table.busy,"move %s to %s" % [Chess.square_name(a),Chess.square_name(b)])
	table._action("white_knights" if white_set=="japanese" else "white_japanese")
	table._action("black_knights" if black_set=="japanese" else "black_japanese")
	verify(table.stage.piece_set(1)==white_set and table.stage.piece_set(-1)==black_set,
		"neither army changes during a move")
	await until_idle()
	table.stage.piece_sound.disconnect(check_sync)
	var move: Dictionary = table.view_position.history.back().move
	var kind := absi(move.piece)
	var strikes := contacts.filter(func(cue): return cue in STRIKES)
	var expected: StringName = &"bow_shot" if camel else STRIKES[kind]
	if archer:
		expected = &"longbow"
	verify(strikes==([expected] if move.captured else []),"one matching attack per capture")
	verify(contacts.has(&"boot" if archer else STEPS[kind]),"movement matches the piece")
	for sq in 64:
		verify(table.stage.pieces.has(sq)==(table.view_board[sq]!=0),"occupancy %d" % sq)
		if table.stage.pieces.has(sq):
			verify(table.stage.pieces[sq].position.is_equal_approx(Stage.center(sq)),"position %d" % sq)


func setup(position: Dictionary) -> void:
	table._action("confirm")
	table.game.board.fill(0)
	for sq in position:
		table.game.board[sq]=position[sq]
	table.game.refresh()
	table._refresh()
	await process_frame


func test_instant_moves() -> void:
	var stage: Stage = table.stage
	stage.night = true
	table.animation_slider = table.ANIMATION_OFF
	contacts.clear()
	for line in ["e2e4 a7a5 e4e5 d7d5 e5d6", "e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 e1g1",
			"a2a4 h7h5 a4a5 h5h4 a5a6 h4h3 a6b7 h3g2 b7a8n", "f2f3 e7e5 g2g4 d8h4"]:
		table._action("confirm")
		for uci in line.split(" "):
			var move: Dictionary = table.game.find_uci(uci)
			table.execute(move)
			verify(not table.busy and table.game.history.back().move==move,"immediate move "+uci)
			verify_piece_sets(white_set,black_set)
			for sq in stage.pieces:
				var model: Node3D = stage.pieces[sq]
				var facing := Stage.facing(sq,signi(table.game.board[sq]),model.has_meta("mounted"))
				verify(model.position.is_equal_approx(Stage.center(sq)) and is_zero_approx(angle_difference(model.rotation.y,facing)),
					"resting position on "+Chess.square_name(sq)+" after "+uci)
	verify(contacts.is_empty(),"no footsteps or attacks for instant moves")
	verify(table.game.reason=="Checkmate" and table.hud.banner.elapsed==0.,"announce mate without waiting for a bow")
	verify_poses(1)
	table._action("undo")
	verify_poses()
	table.animation_slider = 1.
	verify_poses()
	stage.night = false


func test_battle_axe(model: Node3D, player: AnimationPlayer) -> void:
	var axe := model.find_child("BattleAxe",true,false) as MeshInstance3D
	verify(axe!=null and axe.material_override==table.stage.regalia[1],"Viking queen axe material")
	if axe==null:
		return
	var bounds := axe.get_aabb()
	verify(bounds.position.x<-.2 and bounds.end.x>.2 and bounds.size.y>.92,"two broad axe edges and long haft")
	var left := model.find_child("LeftGauntlet",true,false) as Node3D
	var right := model.find_child("RightGauntlet",true,false) as Node3D
	for clip in ["idle","walk","attack","die"]:
		player.play(clip,0.)
		for frame in range(roundi(player.current_animation_length*30.)+1):
			player.seek(frame/30.,true)
			if clip=="die" and frame>=3:
				continue
			var palm := Vector3(0,-.03508,-.00810)
			var lower := axe.to_local(left.to_global(palm))
			var upper := axe.to_local(right.to_global(palm))
			# Check radial contact separately from travel along the haft.
			verify(Vector2(lower.x,lower.z).length()<.003 and Vector2(upper.x,upper.z).length()<.003
				and absf(lower.y+.158)<.003 and upper.y>=-.061 and upper.y<.081,
				"both hands on the axe %s %d"%[clip,frame])
			if clip=="attack" and frame==Stage.GREATSWORD_IMPACT:
				var toe := model.to_local(axe.to_global(Vector3(.16,.65,0)))
				verify(absf(upper.y+.059)<.003 and absf(toe.x)<.03 and absf(toe.y-.638)<.015
					and absf(toe.z+Stage.BATTLE_AXE_REACH-.03)<.015,"axe swing and sliding grip at contact")
	var dropped := model.to_local(axe.global_position)
	verify(dropped.y<.06 and dropped.x>.28,"queen drops her battle axe")
	player.play("idle",0.)
	player.advance(0.)


func test_queen(model: Node3D, player: AnimationPlayer) -> void:
	var blade := model.find_child("Greatsword",true,false) as MeshInstance3D
	var scabbard := model.find_child("BackScabbard",true,false) as Node3D
	verify(model.find_child("CrownAndLocks",true,false)!=null,"queen crown and hair")
	var hair := model.find_child("LooseHair",true,false) as MeshInstance3D
	verify(hair!=null and hair.skin!=null,"queen loose hair bound to skeleton")
	verify(model.find_child("*Mantle*",true,false)==null,"queen has no cape")
	if white_set=="vikings":
		verify(blade==null and scabbard==null,"Viking queen has no sword or scabbard")
		test_battle_axe(model,player)
		return
	verify(blade!=null and blade.material_override==table.stage.regalia[1],"queen steel")
	verify(not model.has_meta("battle_axe"),"only the Viking queen carries an axe")
	var edge := Vector3(-sin(deg_to_rad(25.)),-cos(deg_to_rad(25.)),0)
	player.play("attack",0.)
	for frame in [0,10,16,22,30,34,38,44,51,62,72,84]:
		player.seek(frame/30.,true)
		if frame in [0,10,72,84]:
			verify(blade.global_transform.is_equal_approx(scabbard.global_transform),"sheathed at %s"%frame)
		if frame==16:
			var pull := scabbard.to_local(blade.global_position)
			verify((pull+.185*edge).length()<.001,"draw along the scabbard")
		if frame==Stage.GREATSWORD_IMPACT:
			var tip := model.to_local(blade.to_global(edge*.665))
			if white_set in ["eastern","japanese","egyptians"]:
				var curve := Vector3(cos(deg_to_rad(25.)),-sin(deg_to_rad(25.)),0)*.09
				tip = model.to_local(blade.to_global(edge*.665+curve))
				verify(absf(tip.x)<.055 and tip.z < -Stage.GREATSWORD_REACH and absf(tip.y-.719)<.015,"curved blade contact")
			else:
				verify(absf(tip.x)<.035 and tip.z < -Stage.GREATSWORD_REACH and absf(tip.y-.636)<.015,"greatsword contact")
		for hand in ["Right","Left"]:
			if frame<10 or frame>72 or (hand=="Left" and (frame<28 or frame>54)):
				continue
			var wrist := model.find_child(hand+"Gauntlet",true,false) as Node3D
			var hold := wrist.to_global(Vector3(0,-.03508,-.00810))
			var grip := blade.to_global(-edge*(.053 if hand=="Right" else .147))
			verify(hold.distance_to(grip)<.003,"%s hand on hilt at %s"%[hand,frame])
	player.play("idle",0.)
	player.advance(0.)


func test_staff(model: Node3D, player: AnimationPlayer) -> void:
	var staff := model.find_child("BattleStaff",true,false) as MeshInstance3D
	verify(staff!=null and staff.get_aabb().size.y>1.4,"bishop carries a long battle staff")
	if staff==null:
		return
	var left := model.find_child("LeftGauntlet",true,false) as Node3D
	var right := model.find_child("RightGauntlet",true,false) as Node3D
	for clip in ["idle","walk","attack","die"]:
		player.play(clip,0.)
		var end := 7 if clip=="die" else roundi(player.current_animation_length*30.)
		for frame in range(end+1):
			player.seek(frame/30.,true)
			for hand: Node3D in [left,right]:
				var grip := staff.to_global(Vector3.UP*(.113 if hand==right else -.113))
				var palm := hand.to_global(Vector3(0,.002,-.041))
				verify(palm.distance_to(grip)<.003,"two-handed grip at %s %s"%[clip,frame])
			if clip=="attack" and frame==Stage.STAFF_IMPACT:
				var hit := model.to_local(staff.to_global(Vector3.UP*.705))
				# Measure from the head of the staff to the opponent's breastplate.
				verify(absf(hit.x)<.02 and absf(hit.y-.657)<.02 and absf(-hit.z+.136-Stage.STAFF_REACH)<.01,
					"bishop strikes with the head of the staff")
	if white_set in ["romans","egyptians"]:
		player.seek(player.current_animation_length,true)
		for side in [-1,1]:
			var tip := model.to_local(staff.to_global(Vector3(side*.176,.76,0)))
			verify(tip.y>0. and tip.y<.13,"both sides of the dropped staff lie above the ground")
	player.play("idle",0.)
	player.advance(0.)


func test_longbow(model: Node3D, player: AnimationPlayer) -> void:
	for part in ["Longbow","Quiver","FlightArrow","UpperLimb","LowerLimb","UpperString","LowerString"]:
		var mesh := model.find_child(part,true,false) as MeshInstance3D
		verify(mesh!=null and mesh.material_override==table.stage.soldier_materials[1],"archer "+part)
		if mesh==null:
			return
	verify(model.find_child("BattleStaff",true,false)==null,"archer carries no staff")
	var bow := model.find_child("Longbow",true,false) as Node3D
	var arrow := model.find_child("FlightArrow",true,false) as Node3D
	var upper := model.find_child("UpperString",true,false) as MeshInstance3D
	var lower := model.find_child("LowerString",true,false) as MeshInstance3D
	verify(upper.get_aabb().size.y+lower.get_aabb().size.y>1.,"longbow spans the archer's height")
	if white_set=="japanese":
		verify(upper.get_aabb().size.y>lower.get_aabb().size.y+.1,"yumi has a longer upper limb")
	var limb := model.find_child("UpperLimb",true,false) as Node3D
	var left := model.find_child("LeftGauntlet",true,false) as Node3D
	var right := model.find_child("RightGauntlet",true,false) as Node3D
	var grip := Vector3(0,.002,-.031)
	for clip in ["idle","walk","kneel","attack"]:
		player.play(clip,0.)
		for frame in range(roundi(player.current_animation_length*30.)+1):
			player.seek(frame/30.,true)
			verify(left.to_global(grip).distance_to(bow.global_position)<.003,"longbow grip at %s %d"%[clip,frame])
			if clip=="attack" and frame>Stage.LONGBOW_RELEASE and frame<64:
				continue
			verify(upper.global_position.distance_to(arrow.global_position)<.003
				and lower.global_position.distance_to(arrow.global_position)<.003,
				"arrow nocked at %s %d"%[clip,frame])
	var rest := limb.quaternion
	player.seek(24./30.,true)
	verify(limb.quaternion.angle_to(rest)>.03 and bow.to_local(arrow.global_position).z>.38,
		"longbow bends at full draw")
	player.seek((Stage.LONGBOW_IMPACT-2.)/30.,true)
	verify(arrow.global_position.distance_to(upper.global_position)>.2,"arrow leaves the string")
	# The baked flight covers one diagonal square. Stage extends it for longer captures.
	player.seek(Stage.LONGBOW_IMPACT/30.,true)
	var tip := model.to_local(arrow.to_global(Vector3.FORWARD*.52))
	verify(tip.distance_to(Vector3(0,.69,-sqrt(2.)))<.04,"longbow arrow at contact")
	var stage: Stage = table.stage
	var flight := stage._extend_shot.bind(player,arrow,6.*sqrt(2.))
	player.mixer_applied.connect(flight)
	player.seek(Stage.LONGBOW_IMPACT/30.,true)
	tip = model.to_local(arrow.to_global(Vector3.FORWARD*.52))
	verify(tip.distance_to(Vector3(0,.69,-7.*sqrt(2.)))<.04,"longbow reaches the opposite corner")
	player.seek(50./30.,true)
	player.mixer_applied.disconnect(flight)
	verify(arrow.scale.x>.99 and right.to_global(grip).distance_to(arrow.global_position)<.003,
		"draw a new arrow from the quiver")
	player.seek(player.current_animation_length,true)
	verify(arrow.scale.x>.99,"archer reloads for the next move")
	player.play("idle",0.)
	player.advance(0.)


func test_king(model: Node3D, player: AnimationPlayer) -> void:
	var rod := model.find_child("Scepter",true,false) as MeshInstance3D
	var hand := model.find_child("RightHand",true,false) as Node3D
	for part in ["StateCrown","KingPortrait","RoyalBeard","DamaskGown","RoyalMantle"]:
		var mesh := model.find_child(part,true,false) as MeshInstance3D
		verify(mesh!=null,"king "+part)
		if mesh and part in ["DamaskGown","RoyalMantle"]:
			verify(mesh.skin!=null and mesh.material_override==table.stage.sovereign[1],"king fabric "+part)
	for old_part in ["Helm","Breastplate","Sword_arm","Guard_arm","Gauntlet"]:
		verify(model.find_child(old_part,true,false)==null,"king without "+old_part)
	verify(rod!=null and hand!=null,"king holds scepter")
	if rod==null or hand==null:
		return
	player.play("attack",0.)
	for frame in range(49):
		player.seek(frame/30.,true)
		var grip := hand.to_global(Vector3(0,.002,-.041))
		verify(grip.distance_to(rod.global_position)<.002,"king grip at %s"%frame)
		if frame==Stage.SCEPTER_IMPACT:
			var orb := model.to_local(rod.to_global(Vector3.UP*.339))
			verify(absf(orb.x)<.02 and absf(orb.y-.679)<.02 and absf(-orb.z+.112-Stage.SCEPTER_REACH)<.015,
				"king scepter contact")
	player.play("die",0.)
	player.seek(50./30.,true)
	verify(model.to_local(rod.global_position).y<.05,"king drops the scepter")
	player.play("idle",0.)
	player.advance(0.)


func test_siege_shot(model: Node3D, player: AnimationPlayer) -> void:
	var stage: Stage = table.stage
	var shot: Node3D = model.get_meta("shot")
	player.play("attack",0.)
	player.seek(0.,true)
	var loaded := model.to_local(shot.global_position)
	player.seek(Stage.SIEGE_RELEASE/30.,true)
	var release := model.to_local(shot.global_position)
	player.seek(Stage.RAM_IMPACT/30.,true)
	var impact := model.to_local(shot.global_position)
	if white_set=="romans":
		verify(release.z-impact.z>.55,"ballista launches its bolt")
	else:
		verify(release.y>1.0 and impact.z<release.z-.6,"catapult launches its stone")
	verify(impact.distance_to(Vector3(0,.61,-Stage.RAM_REACH+.073))<.025,"siege shot at close range")
	var flight := stage._extend_siege_shot.bind(player,model,7.-Stage.RAM_REACH)
	player.mixer_applied.connect(flight)
	player.seek(Stage.SIEGE_RELEASE/30.,true)
	verify(model.to_local(shot.global_position).is_equal_approx(release),"keep the shot loaded until release")
	player.seek(18./30.,true)
	var halfway := model.to_local(shot.global_position)
	verify(halfway.z< -3. and halfway.z> -4. and halfway.y>.61,"projectile in flight across the board")
	player.seek(Stage.RAM_IMPACT/30.,true)
	impact = model.to_local(shot.global_position)
	verify(impact.distance_to(Vector3(0,.61,-7.+.073))<.025,"siege shot reaches the opposite rank")
	player.seek(23./30.,true)
	verify(model.to_local(shot.global_position).z< -6.5,"spent shot stays at the target")
	player.seek(player.current_animation_length,true)
	player.mixer_applied.disconnect(flight)
	verify(shot.scale.x>.99 and model.to_local(shot.global_position).distance_to(loaded)<.005,
		"reload on the carriage after a ranged capture")
	player.play("idle",0.)
	player.advance(0.)


func test_rook(model: Node3D, player: AnimationPlayer) -> void:
	verify(model.get_meta("siege",[]).size()==4,"four carriage wheels")
	if white_set=="romans":
		for part in ["Ballista","Windlass","Vexillum","Arm_Left","Arm_Right","String_Left","String_Right","Shot"]:
			var mesh := model.find_child(part,true,false) as MeshInstance3D
			verify(mesh!=null and mesh.material_override==table.stage.siege_materials[1],"Roman ballista "+part)
		test_siege_shot(model,player)
		return
	if white_set=="vikings":
		for part in ["Trestle_Left","Trestle_Right","Oak_yoke","Raven_pennon","Wolf_head"]:
			var mesh := model.find_child(part,true,false) as MeshInstance3D
			verify(mesh!=null and mesh.material_override==table.stage.siege_materials[1],"Viking ram "+part)
	if white_set=="japanese":
		for part in ["Castle_keep","Nobori","Gatehouse"]:
			var mesh := model.find_child(part,true,false) as MeshInstance3D
			verify(mesh!=null and mesh.material_override==table.stage.siege_materials[1],"castle "+part)
	if white_set=="eastern":
		for part in ["Throwing_arm","Shot","Winding_drum"]:
			var mesh := model.find_child(part,true,false) as MeshInstance3D
			verify(mesh!=null and mesh.material_override==table.stage.siege_materials[1],"catapult "+part)
		verify(model.find_child("Battering_ram",true,false)==null,"catapult replaces the siege tower")
		test_siege_shot(model,player)
		return
	if white_set=="egyptians":
		for part in ["Pylon_Left","Pylon_Right","Sun_gate","Sanctuary","Falcon_head"]:
			var mesh := model.find_child(part,true,false) as MeshInstance3D
			verify(mesh!=null and mesh.material_override==table.stage.siege_materials[1],"Egyptian ram "+part)
	if white_set=="celts":
		for part in ["Palisade_Left","Palisade_Right","Roundhouse","Thatch","Pennon","Boar_head"]:
			var mesh := model.find_child(part,true,false) as MeshInstance3D
			verify(mesh!=null and mesh.material_override==table.stage.siege_materials[1],"Celtic hillfort "+part)
	var ram := model.find_child("Battering_ram",true,false) as MeshInstance3D
	verify(ram!=null and ram.material_override==table.stage.siege_materials[1],"rook ironwork")
	player.play("attack",0.)
	player.seek(14./30.,true)
	var draw := model.to_local(ram.global_position)
	player.seek(Stage.RAM_IMPACT/30.,true)
	var hit := model.to_local(ram.global_position)
	verify(draw.z-hit.z>.446 and absf(hit.y-.513)<.01,"chain suspension travel")
	# From the forward trunnion to the center of the striking face.
	var shoe := model.to_local(ram.to_global(Vector3(0,-.009,-.427)))
	verify(absf(Stage.RAM_REACH+shoe.z-.059)<.01,"ram reach at impact")
	var heads := {"vikings":"Wolf_head","egyptians":"Falcon_head","celts":"Boar_head"}
	if white_set in heads:
		var animal: String = heads[white_set]
		var head := model.find_child(animal,true,false) as MeshInstance3D
		if head:
			verify(head.get_parent()==ram,animal+" moves with the ram")
			var nose := model.to_local(head.to_global(Vector3(0,-.009,head.get_aabb().position.z)))
			verify(nose.distance_to(shoe)<.012,animal+" reaches the target at impact")
	player.play("idle",0.)
	player.advance(0.)


func test_camel(model: Node3D, player: AnimationPlayer) -> void:
	var coat := model.find_child("Dromedary",true,false) as MeshInstance3D
	var camel: Node3D = model.get_meta("camel")
	verify(coat!=null and coat.skin!=null,"skinned dromedary")
	verify(model.to_local(camel.global_position).y>1.12,"full-size camel")
	var reins := model.find_child("Reins",true,false) as MeshInstance3D
	verify(reins!=null and reins.skin!=null,"reins follow the camel's neck")
	var arrow := model.find_child("FlightArrow",true,false) as Node3D
	var string := model.find_child("UpperString",true,false) as Node3D
	for clip in ["idle","walk","attack","die","kneel"]:
		player.play(clip,0.)
		player.seek(8./30.,true)
		verify(string.global_position.distance_to(arrow.global_position)<.003,"arrow nocked in "+clip)
	player.play("walk",0.)
	player.seek(16./30.,true)
	for foot in ["ForePad_Left","HindPad_Left"]:
		var pad := model.find_child(foot,true,false) as Node3D
		verify(model.to_local(pad.global_position).y>.12,"camel paces with same-side legs")
	player.play("attack",0.)
	player.seek(16./30.,true)
	var draw := model.to_local(arrow.global_position)
	verify(draw.y>1.4 and absf(draw.z)<.11 and draw.x>.025,"mounted archer draws to his cheek")
	player.seek(19./30.,true)
	var shaft := model.to_local(arrow.to_global(Vector3.FORWARD*.24))
	verify(shaft.x<model.to_local(camel.global_position).x-.12,"arrow clears the camel's head")
	player.seek(Stage.MOUNTED_IMPACT/30.,true)
	var tip := model.to_local(arrow.to_global(Vector3.FORWARD*.48))
	tip = tip.rotated(Vector3.UP,Stage.BOW_TURN)
	verify(absf(tip.x)<.01 and absf(tip.z+Stage.BOW_REACH)<.02 and absf(tip.y-.72)<.03,
		"mounted archer's arrow on target at impact")
	player.play("idle",0.)
	player.advance(0.)


func test_motion() -> void:
	var archer := white_set in ARCHER_ARMIES
	for sq in [0,1,2,3,4,8]:
		var model: Node3D = table.stage.pieces[sq]
		var player: AnimationPlayer = model.get_node("AnimationPlayer")
		if sq==1:
			verify(model.has_meta("camel")==(white_set=="egyptians"),"only Egyptian knights use camels")
			if model.has_meta("camel"):
				test_camel(model,player)
		if white_set!="knights" and sq in [1,2,8]:
			var norse := white_set=="vikings"
			var face: String = {"romans":"RomanPortrait","vikings":"NorsePortrait",
				"egyptians":"EgyptianPortrait","celts":"CelticPortrait"}.get(white_set,"GuardPortrait")
			var portrait := model.find_child(face,true,false) as MeshInstance3D
			var detail_name := "Turban"
			if norse:
				detail_name = "SeerBraids" if sq==2 else "SpectacleHelmet"
			elif white_set=="japanese":
				detail_name = {1:"Kabuto",2:"MonkHood",8:"Jingasa"}[sq]
			elif white_set=="romans":
				detail_name = {1:"CavalryGalea",2:"LionPelt",8:"Galea"}[sq]
			elif white_set=="egyptians":
				detail_name = {1:"GuardPlumes",2:"PriestSidelock",8:"LinenFillet"}[sq]
			elif white_set=="celts":
				detail_name = {1:"BoarHelm",2:"OakWreath",8:"CopperLocks"}[sq]
			var detail := model.find_child(detail_name,true,false) as MeshInstance3D
			var skin: Material = table.stage.guard_portrait if face in ["GuardPortrait","EgyptianPortrait"] else table.stage.bishop_portrait
			verify(portrait!=null and portrait.material_override==skin,
				"guard portrait on "+Chess.square_name(sq))
			verify(portrait!=null and detail!=null and detail.get_parent()==portrait,
				detail_name+" follows the head on "+Chess.square_name(sq))
			if norse and sq==2:
				verify(detail!=null and detail.get_aabb().end.y<.18,"bareheaded Viking archer")
		if sq==8:
			verify(is_equal_approx(model.scale.x,.94),"smaller foot soldier")
			verify(is_equal_approx(Stage.SWORD_REACH,.965*model.scale.x),"scaled infantry reach")
			if white_set=="vikings":
				var hand := model.find_child("RightGauntlet",true,false) as Node3D
				player.play("attack",0.)
				player.seek(Stage.IMPACT_FRAME/30.,true)
				var edge := model.to_local(hand.to_global(Vector3(-.0428,.4368,-.3133)))
				verify(absf(edge.x)<.03 and absf(edge.y-.8)<.03 and absf(edge.z+.965)<.02,
					"axe edge reaches the target on the contact frame")
				player.play("idle",0.)
				player.advance(0.)
			elif white_set in ["romans","egyptians","celts"]:
				var limbs := model.find_children("*Skin_*","MeshInstance3D",true,false)
				verify(limbs.size()==(4 if white_set=="celts" else 8),"exposed limbs of the light infantry")
				var hem := model.find_child("LinenTunic",true,false) as MeshInstance3D
				verify(hem!=null and hem.skin!=null,"linen hem follows the stride")
				var portrait: Material = table.stage.guard_portrait if white_set=="egyptians" else table.stage.bishop_portrait
				for limb: MeshInstance3D in limbs:
					verify(limb.material_override==portrait,"matching skin on "+limb.name)
				var hand := model.find_child("RightGauntlet",true,false) as Node3D
				player.play("attack",0.)
				player.seek(Stage.IMPACT_FRAME/30.,true)
				var tip := model.to_local(hand.to_global(Stage.SHORT_SWORD_TIP))
				verify(absf(tip.x)<.055 and -tip.z>.85,"short sword reaches the defender")
				player.play("idle",0.)
				player.advance(0.)
			elif white_set in ["eastern","japanese"]:
				var wrist: Node3D = model.get_meta("spear")
				player.play("attack",0.)
				player.seek(Stage.IMPACT_FRAME/30.,true)
				var tip := model.to_local(wrist.to_global(Stage.SPEAR_TIP))
				verify(absf(tip.x)<.02 and absf(tip.y-.62)<.025 and absf(tip.z+.965)<.035,
					"spear thrust lines up with the opponent on the contact frame")
				player.play("idle",0.)
				player.advance(0.)
		if sq==3:
			test_queen(model,player)
		if sq==4:
			test_king(model,player)
		if sq==0:
			test_rook(model,player)
		if sq==2:
			var cloth := model.find_child("Vestments",true,false) as MeshInstance3D
			if archer:
				verify(cloth==null,"archer wears a short tunic")
				test_longbow(model,player)
			else:
				verify(cloth!=null and cloth.material_override==table.stage.vestments[1],"bishop embroidery")
				test_staff(model,player)
			if white_set=="knights":
				var face := model.find_child("BishopPortrait",true,false) as MeshInstance3D
				var hat := model.find_child("Mitre",true,false) as MeshInstance3D
				verify(face!=null and face.material_override==table.stage.bishop_portrait,"exposed bishop face")
				verify(hat!=null and hat.get_parent()==face and hat.get_aabb().position.y>-.02,
						"mitre follows the head without a visor")
			verify(model.find_child("*Mantle*",true,false)==null,"bishop has no cape")
		var clips := ["idle","walk","attack","die"]
		if sq!=0:
			clips.append("kneel")
		else:
			verify(not player.has_animation("kneel"),"siege pieces do not kneel")
		for clip in clips:
			verify(player.has_animation(clip),"missing "+clip)
			var a := player.get_animation(clip)
			if clip=="kneel":
				verify(a.loop_mode==Animation.LOOP_NONE,"kneel holds the final pose")
			if sq==8:
				var frames: int = {"idle":90,"walk":30,"attack":38,"die":38,"kneel":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"pawn timing "+clip)
			if sq==4:
				var frames: int = {"idle":120,"walk":30,"attack":48,"die":50,"kneel":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"king timing "+clip)
				for prefix in ["Train_","Gown_"]:
					var moving := false
					for track in a.get_track_count():
						if prefix in str(a.track_get_path(track)) and a.track_get_key_count(track)>1:
							moving = true
							break
					verify(moving,"king cloth motion "+prefix+clip)
			if sq==3:
				var frames: int = {"idle":120,"walk":30,"attack":84,"die":46,"kneel":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"queen timing "+clip)
				var hair_moves := false
				for track in a.get_track_count():
					if "Lock_6_" in str(a.track_get_path(track)) and a.track_get_key_count(track)>1:
						hair_moves = true
						break
				verify(hair_moves,"missing queen hair motion "+clip)
			if sq==0:
				var frames: int = {"idle":90,"walk":30,"attack":48,"die":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"rook timing "+clip)
			if sq==1:
				var frames: int = {"idle":120,"walk":24,"attack":48,"die":48,"kneel":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"mounted timing "+clip)
				var deforms := false
				for track in a.get_track_count():
					if "Flex_" in str(a.track_get_path(track)):
						deforms = true
				verify(deforms,"missing horse deformation "+clip)
			if sq==2:
				var frames: int = {"idle":120,"walk":30,"attack":68 if archer else 42,"die":44,"kneel":48}[clip]
				verify(is_equal_approx(a.length,frames/30.),"bishop timing "+clip)
				if not archer:
					var robe := false
					for track in a.get_track_count():
						if "LeftFold" in str(a.track_get_path(track)) and a.track_get_key_count(track)>1:
							robe = true
					verify(robe,"missing robe motion "+clip)
			var moved := false
			for track in a.get_track_count():
				for key in a.track_get_key_count(track):
					if a.track_get_key_value(track,key)!=a.track_get_key_value(track,0):
						moved=true
			verify(moved,"static %s %s" % [sq,clip])


func run() -> void:
	Engine.time_scale=6
	Engine.max_fps=90
	table=preload("res://game/table.tscn").instantiate()
	table.save_path=""
	table.settings_path=""
	table.sound=false
	root.add_child(table)
	table.audio.volume_db = -80
	for player in table.piece_audio.values():
		player.volume_db = -80
	table.stage.piece_sound.connect(func(cue: StringName):
		contacts.append(cue)
		verify(table.piece_audio[cue].playing==table.sound,"sound toggle applies to "+cue)
	)
	await process_frame
	verify(table.hud.modal=="new","opens on match setup")
	await test_credits()
	await test_visuals()
	test_music()
	await table.stage.rotating.finished
	Engine.time_scale=1
	await test_playlist()
	await test_debug_mode()
	await test_panel()
	test_forum()
	Engine.time_scale=6
	test_motion()
	for angle in [0.,1.,PI,4.3]:
		table.stage.yaw=angle
		table.stage.frame()
		for i in 64:
			var at: Vector2 = table.stage.project(Stage.center(i))
			verify(table.stage.pick(at,[])==i,"square click %d at angle %s" % [i,angle])
	table.stage.yaw=0.
	table.stage.frame()
	if white_set in ["romans","egyptians","celts"]:
		var sword: Node3D = table.stage.pieces[12].get_meta("short_sword")
		var tip: Vector2 = table.stage.project(sword.to_global(Stage.SHORT_SWORD_TIP))
		verify(table.stage.pick(tip,[])==12,"select the foot soldier by his sword")
		if white_set=="egyptians":
			var curve: Vector2 = table.stage.project(sword.to_global(Stage.KHOPESH_EDGE))
			verify(table.stage.pick(curve,[])==12,"select by the outside curve of the khopesh")
	if white_set in ["romans","egyptians"]:
		var standard: Node3D = table.stage.pieces[2].get_meta("bishop")
		for side in [-1,1]:
			var height := .69 if white_set=="egyptians" else .76
			var point := Vector3(side*.155,height,0)
			var tip_screen: Vector2 = table.stage.project(standard.to_global(point))
			verify(table.stage.pick(tip_screen,[])==2,"select the bishop by either side of the staff")
		if white_set=="egyptians":
			var loop: Vector2 = table.stage.project(standard.to_global(Vector3.UP*.85))
			verify(table.stage.pick(loop,[])==2,"select the priest by the ankh loop")
	if white_set in ["eastern","japanese"]:
		var wrist: Node3D = table.stage.pieces[12].get_meta("spear")
		var point: Vector2 = table.stage.project(wrist.to_global(Stage.SPEAR_TIP))
		verify(table.stage.pick(point,[])==12,"select the spearman by his spearhead")
	if white_set=="vikings":
		var hand: Node3D = table.stage.pieces[12].get_meta("axe")
		var blade: Vector2 = table.stage.project(hand.to_global(Stage.AXE_HEAD))
		verify(table.stage.pick(blade,[])==12,"select the Viking pawn by his axe")
		var axe: Node3D = table.stage.pieces[3].get_meta("battle_axe")
		for side in [-1,1]:
			var bit: Vector2 = table.stage.project(axe.to_global(Vector3(side*.14,.49,0)))
			verify(table.stage.pick(bit,[])==3,"select the Viking queen by either edge of the axe")
	if white_set=="japanese":
		var banner: Node3D = table.stage.pieces[12].get_meta("banner")
		var badge: Vector2 = table.stage.project(banner.to_global(Stage.BANNER_CENTER))
		verify(table.stage.pick(badge,[])==12,"select the Japanese pawn by his back banner")
	# A click on a soldier's head must not also move it to the square behind it.
	var head_click := InputEventMouseButton.new()
	head_click.position=table.stage.project(Stage.center(12)+Vector3.UP*.85)
	head_click.button_index=MOUSE_BUTTON_LEFT
	head_click.pressed=true
	table._mouse(head_click)
	head_click.pressed=false
	table._mouse(head_click)
	verify(table.selected==12 and not table.busy,"single-click body selection")
	table.select(-1)
	await play(12,28,true)
	verify(contacts.size()==5 and contacts.count(&"boot")==5,"five footfalls over two squares")
	table.sound = true
	table.stage.animation_speed = 2.
	await play(51,35)
	verify(contacts.count(&"boot")==5,"double speed preserves the number of footsteps")
	table._action("sound")
	verify(not table.piece_audio.boot.playing,"mute stops the step tail")
	table._action("sound")
	await play(28,35)
	table.stage.animation_speed = 1.
	verify(contacts.front()==&"boot" and contacts.back()==&"boot","footfalls before and after contact")
	verify(table.game.history.back().san=="exd5","capture notation")
	table._action("undo")
	verify(table.stage.pieces.size()==32 and table.game.turn==1,"undo capture")
	verify_piece_sets(white_set,black_set)
	# Ride between both front-rank blockers, then verify the reverse capture.
	await setup({4:6,60:-6,1:2,9:1,10:1,18:-2,27:-1})
	var rider := Stage.center(1)+Vector3.UP*1.28
	verify(table.stage.pick(table.stage.project(rider),[])==1,"select mounted rider")
	if white_set=="egyptians":
		var mounted: Node3D = table.stage.pieces[1]
		for detail in ["EgyptianPortrait","CamelHead"]:
			var part := mounted.find_child(detail,true,false) as Node3D
			verify(table.stage.pick(table.stage.project(part.global_position),[])==1,"select camel rider by "+detail)
	await play(1,18)
	verify(contacts.front()==&"hoof" and contacts.back()==&"hoof" and not contacts.has(&"boot"),
		"trot up to the victim and onto its square")
	verify(table.game.board[18]==2 and table.stage.pieces[18].has_meta("mounted"),"mounted capture")
	await play(27,18)
	verify(table.game.board[18]==-1,"foot soldier takes rider")
	await setup({4:6,60:-6,2:3,29:-3,38:-1})
	var headdress := Stage.center(2)+Vector3.UP*1.06
	verify(table.stage.pick(table.stage.project(headdress),[])==2,"select bishop by headdress")
	var weapon: Node3D = table.stage.pieces[2].get_meta("bishop")
	var weapon_point := Vector3(0,.25,.025) if white_set in ARCHER_ARMIES else Vector3.UP*.705
	verify(table.stage.pick(table.stage.project(weapon.to_global(weapon_point)),[])==2,"select bishop by "+weapon.name)
	await play(2,29)
	verify(table.game.board[29]==3 and table.stage.pieces[29].has_meta("bishop"),"bishop captures")
	if white_set in ARCHER_ARMIES:
		verify(contacts.front()==&"longbow" and contacts.back()==&"boot","shoot then walk to the target")
	await play(38,29)
	verify(table.game.board[29]==-1,"foot soldier takes bishop")
	await setup({4:6,60:-6,3:5,35:-5,44:-1})
	var crown := Stage.center(3)+Vector3.UP*1.06
	verify(table.stage.pick(table.stage.project(crown),[])==3,"select queen by crown")
	var attacker: AnimationPlayer = table.stage.pieces[3].get_node("AnimationPlayer")
	var defender: Node3D = table.stage.pieces[35]
	var facing := defender.rotation.y
	var check_approach := func(clip: StringName):
		if clip==&"idle":
			verify(is_equal_approx(defender.rotation.y,facing),"defender waits for the queen to arrive")
	attacker.animation_started.connect(check_approach)
	defender.get_node("AnimationPlayer").animation_started.connect(func(clip: StringName):
		if clip==&"die":
			attacker.animation_started.disconnect(check_approach)
			verify(not is_equal_approx(defender.rotation.y,facing),"defender turns before impact")
	)
	await play(3,35)
	verify(table.game.board[35]==5 and table.stage.pieces[35].has_meta("queen"),"queen captures")
	await play(44,35)
	verify(table.game.board[35]==-1,"foot soldier takes queen")
	await setup({4:6,60:-6,0:4,32:-4,41:-1})
	for sq in [0,32]:
		var army := white_set if sq==0 else black_set
		var siege_top := Stage.center(sq)+Vector3.UP*(.82 if army=="eastern" else 1.28)
		verify(table.stage.pick(table.stage.project(siege_top),[])==sq,"select rook by upper structure")
		if army=="romans":
			var flag: MeshInstance3D = table.stage.pieces[sq].get_meta("ballista")
			var badge: Vector3 = flag.to_global(flag.get_aabb().get_center())
			verify(table.stage.pick(table.stage.project(badge),[])==sq,"select ballista by its standard")
		if army in ["eastern","romans"]:
			var shot: Node3D = table.stage.pieces[sq].get_meta("shot")
			verify(table.stage.pick(table.stage.project(shot.global_position),[])==sq,"select the loaded projectile")
	await play(0,32)
	verify(contacts.count(&"wheel")>=3 and not contacts.has(&"boot"),"wheel creaks follow the rook")
	if white_set in ["romans","eastern"]:
		verify(contacts.front()==&"ram" and contacts.back()==&"wheel","fire before rolling to the target")
	else:
		verify(contacts.front()==&"wheel" and contacts.back()==&"wheel","roll into ram range before striking")
	verify(table.game.board[32]==4 and table.stage.pieces[32].has_meta("siege"),"rook attacks rook")
	await play(41,32)
	verify(table.game.board[32]==-1,"foot soldier takes rook")
	await setup({4:6,60:-6,0:4,8:-1})
	await play(0,8)
	verify(table.game.board[8]==4,"adjacent rook strike")
	for wheel: Node3D in table.stage.pieces[8].get_meta("siege"):
		var phase := wrapf(wheel.rotation.x+1./Stage.WHEEL_RADIUS,-PI,PI)
		verify(absf(phase)<.01,"wheel preserves rotation after one square")
	await setup({4:6,60:-6,12:-1,56:-4})
	var cross := Stage.center(4)+Vector3.UP*1.18
	verify(table.stage.pick(table.stage.project(cross),[])==4,"select king by crown")
	await play(4,12)
	verify(table.game.board[12]==6 and table.stage.pieces[12].has_meta("king"),"king capture")
	await setup({4:6,60:-6,7:4})
	await play(4,6)
	verify(contacts.has(&"king_step") and contacts.has(&"wheel"),"castling has both movement sounds")
	verify(table.stage.pieces.has(5),"rook castled")
	await setup({4:6,60:-6,56:-4})
	table.game.turn=-1
	table.game.refresh()
	await play(60,58)
	verify(table.stage.pieces.has(59),"black rook castled queenside")
	await setup({4:6,60:-6,36:1,51:-1})
	table.game.turn=-1
	table.game.refresh()
	await play(51,35)
	await play(36,43)
	verify(not table.stage.pieces.has(35),"en passant victim")
	press_key(KEY_LEFT)
	verify(table.stage.pieces.has(35) and table.stage.pieces.has(36),"review restores both en passant pawns")
	press_key(KEY_RIGHT)
	verify(not table.stage.pieces.has(35) and table.stage.pieces.has(43),"review shows en passant capture")
	await setup({4:6,60:-6,48:1,8:-1})
	click(48,true)
	click(56,false)
	verify(table.hud.modal=="promote","promotion dialog")
	table._action("2")
	await until_idle()
	verify(table.game.board[56]==2,"underpromotion")
	verify_piece_sets(white_set,black_set)
	press_key(KEY_LEFT)
	verify(table.stage.pieces[48].has_meta("foot_soldier"),"review before promotion")
	press_key(KEY_RIGHT)
	verify(table.stage.pieces[56].has_meta("mounted"),"review restores promoted knight")
	click(8,true)
	click(0,false)
	table._action("4")
	await until_idle()
	verify(table.game.board[0]==-Chess.ROOK and table.stage.pieces[0].has_meta("shot")==(black_set in ["eastern","romans"]),
		"Black promotes to its own rook")
	verify_piece_sets(white_set,black_set)
	await setup({42:6,50:5,56:-6})
	await play(50,58)
	verify(table.game.check and table.audio.playing and table.audio.stream==preload("res://assets/check.ogg"),
		"ordinary check sounds the drum")
	table.select(56)
	verify(table.piece_audio.pick.playing and table.audio.playing,"selecting a reply lets the drum ring out")
	verify_poses()
	table._action("undo")
	verify(not table.audio.playing,"undo stops the check drum")
	await play(50,49)
	verify(table.game.reason=="Checkmate","White mates the lone black king")
	verify_poses(-1,true)
	table._action("undo")
	verify_poses()
	await play(50,41)
	verify_poses()
	var banner = table.hud.banner
	verify(banner.visible and banner.outcome==banner.Outcome.DRAW and banner.heading=="Draw"
		and banner.subtitle=="Stalemate","neutral stalemate banner")
	verify(table.audio.playing and table.audio.stream==preload("res://assets/draw.ogg"),"stalemate chime")
	table._action("sound")
	verify(not table.audio.playing and banner.visible,"mute stops the cue without hiding the result")
	await create_timer(4.).timeout
	verify(not banner.visible and table.game.result=="Draw","banner fades without clearing the result")
	table._action("sound")
	table._action("confirm")
	await play(13,21)
	await play(52,36)
	await play(14,30)
	await play(59,31)
	verify(table.game.result=="Black wins","finished match")
	verify_poses(1,true)
	verify(banner.visible and banner.outcome==banner.Outcome.VICTORY and banner.heading=="Checkmate"
		and banner.subtitle=="Black wins","celebrate the local winner")
	verify(table.audio.playing and table.audio.stream==preload("res://assets/victory.ogg"),"fanfare replaces check")
	await create_timer(.9).timeout
	verify(banner.modulate.a==0.,"the banner leaves the kneel visible")
	await create_timer(1.).timeout
	verify(banner.modulate.a>0.,"the title appears as the pieces settle")
	var hud = table.hud
	verify(hud._opening_text=="Fool's Mate","mate name takes precedence over the Barnes Opening variation")
	click_button("opening")
	hud._advance_opening(0.)
	verify(hud._opening_text.is_empty() and banner.visible,"hiding named positions leaves the result banner alone")
	click_button("opening")
	verify_poses(1)
	press_key(KEY_LEFT)
	verify(not banner.visible and table.stage.pieces.has(59) and not table.view_check,"review before checkmate")
	hud._advance_opening(0.)
	verify(hud._opening_text=="Barnes Opening","review restores the opening before mate")
	verify_poses()
	press_key(KEY_RIGHT)
	verify(table.game.result=="Black wins" and table.view_check and not banner.visible,"return to mate without replay")
	hud._advance_opening(0.)
	hud._advance_opening(hud.OPENING_FADE_SECONDS)
	verify(hud._opening_text=="Fool's Mate" and hud._opening_fade==0.,"mate name persists on the final board")
	verify_poses(1)
	table.stage.set_piece_set(1,"japanese" if white_set=="knights" else "knights")
	verify_poses(1)
	table.stage.set_piece_set(1,white_set)
	table._action("undo")
	verify_poses()
	verify(not table.audio.playing,"undo stops the fanfare")
	verify(table.game.result.is_empty() and not banner.visible,"undo removes the banner")
	hud._advance_opening(0.)
	verify(hud._opening_text=="Barnes Opening","undo clears the mate name")
	# A live reply can finish the game while a trial move is still in motion.
	table._view_history(1)
	table.computer_side = -1
	table.select(52)
	table.destination(44)
	table.execute(table.game.find_uci("d8h4"))
	verify(table.game.reason=="Checkmate" and table.busy and table.exploring and not banner.visible,
		"record live mate without interrupting the variation animation")
	await until_idle()
	verify(not table.in_history(),"return to the board for the mating move")
	verify_poses(1,true)
	verify(banner.visible and banner.outcome==banner.Outcome.DEFEAT and banner.subtitle=="Black wins",
		"dark banner when the computer wins")
	verify(table.audio.playing and table.audio.stream==preload("res://assets/defeat.ogg"),"defeat cue")
	table._action("cancel")
	verify(not table.audio.playing,"dismissing the banner stops the cue")
	table.sound = false
	verify(not banner.visible and table.game.result=="Black wins","dismiss the banner")
	await create_timer(1.8).timeout
	verify_poses(1)
	table.computer_side = 0
	table._action("undo")
	verify(table.hud.panel_open and not table.hud._show_breakdown,"undo restores the normal sidebar")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	table._action("new")
	verify(table.hud.modal=="new","restart requires confirmation")
	table._action("cancel")
	verify(table.game.history.size()==3 and table.hud.panel_open,"cancel preserves match and panel")
	table._action("new")
	table._action("confirm")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	verify(not table.hud.panel_open and table.stage.panel_width==0.,"new match hides panel again")
	verify(table.stage.pieces.size()==32 and table.game.history.is_empty(),"new match")
	table.stage.reset_view(true)
	await table.stage.rotating.finished
	verify(table.stage.flipped and cos(table.stage.yaw)<-.99,"flip board")
	verify_piece_sets(white_set,black_set)
	await test_openings()
	await test_history()
	test_instant_moves()
	print("Chess scene: ",failures," failures")
	quit(failures)

