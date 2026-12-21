extends SceneTree

const Autosave = preload("res://game/autosave.gd")
const Chess = preload("res://game/chess.gd")
const SaveFile = preload("res://game/save_file.gd")
var save_path := "user://autosave-test-%d.json" % OS.get_process_id()
var settings_path := "user://settings-test-%d.json" % OS.get_process_id()
var table
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func click_at(point: Vector2) -> void:
	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.position = point
	mouse.pressed = true
	table._input(mouse)
	mouse.pressed = false
	table._input(mouse)


func open_visuals() -> void:
	click_at(table.hud.hits.visuals.get_center())
	await process_frame
	await process_frame


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = save_path
	table.settings_path = settings_path
	root.add_child(table)
	await process_frame
	await process_frame


func test_migration() -> void:
	if OS.has_feature("windows"):
		var roaming := OS.get_environment("APPDATA").replace("\\","/")
		verify(SaveFile.directory()==roaming.path_join("Warbanner Chess"),"Windows save directory")
	var legacy := "user://legacy-test-%d" % OS.get_process_id()
	var folder := ProjectSettings.globalize_path("user://profile-test-%d" % OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(legacy)
	var old_save := legacy.path_join("autosave.json")
	var old_settings := legacy.path_join("settings.json")
	var new_save := folder.path_join("autosave.json")
	var new_settings := folder.path_join("settings.json")
	Autosave.write(old_save,["e2e4"],-1,2)
	SaveFile.write(old_settings,{"time_control":"5+3"})
	SaveFile.prepare_directory(folder,legacy)
	verify(Autosave.read(new_save).get("difficulty")==2,"migrate unfinished game")
	verify(SaveFile.read(new_settings).get("time_control")=="5+3","migrate settings")
	verify(not FileAccess.file_exists(old_save) and not FileAccess.file_exists(old_settings),
		"retire old save paths")
	Autosave.write(old_save,["d2d4"],0,1)
	SaveFile.prepare_directory(folder,legacy)
	verify(Autosave.read(new_save).get("difficulty")==2 and Autosave.read(old_save+".bak").get("difficulty")==1,
		"keep current game and back up conflicting legacy save")
	Autosave.write(new_save,[],0,1)
	SaveFile.prepare_directory(folder,legacy)
	verify(not FileAccess.file_exists(new_save),"cleared autosave stays cleared")
	DirAccess.remove_absolute(old_save+".bak")
	DirAccess.remove_absolute(new_settings)
	DirAccess.remove_absolute(legacy)
	DirAccess.remove_absolute(folder)


func test_replay() -> void:
	for line in ["e2e4 a7a5 e4e5 d7d5", "e2e4 e7e5 g1f3 b8c6 f1c4 g8f6 e1g1",
			"a2a4 h7h5 a4a5 h5h4 a5a6 h4h3 a6b7 h3g2 b7a8n", "g1f3 g8f6 f3g1 f6g8 g1f3"]:
		var game := Chess.new()
		for move in line.split(" "):
			verify(game.play(game.find_uci(move)),"fixture "+move)
		verify(Autosave.write(save_path,game.uci_history(),0,1),"write "+line)
		var saved := Autosave.read(save_path)
		verify(not saved.is_empty(),"read "+line)
		if saved.is_empty():
			continue
		verify(saved.game.position_key()==game.position_key() and saved.game.halfmove==game.halfmove,"position "+line)
		verify(saved.game.history==game.history and saved.game.repetitions==game.repetitions,"history "+line)
	verify(Autosave.write(save_path,["f2f3","e7e5","g2g4","d8h4"],0,1),"save mate")
	verify(Autosave.read(save_path).is_empty(),"no unfinished game after checkmate")
	var old := Autosave.replay({"moves":["e2e4","e7e5","d1h5"],"grades":{"1":"Good move","3":"Book move"}},"Unlimited",-1)
	verify(old.game.history[0].grade=="Book" and not old.game.history[2].has("grade"),
		"restore old evaluations using the standard opening list and reject incorrect book labels")
	var legacy := Autosave.replay({"moves":["e2e4","e7e5","d1h5"],"grades":{"1":"Book move","3":"Good move"}},"Unlimited",-1)
	verify(legacy.game.history[0].grade=="Book" and legacy.game.history[2].grade=="Good",
		"keep saved Book and Good grades when shortening their labels")
	var forced := Autosave.replay({"moves":["e2e4","f7f6","d1h5","g7g6"],
		"grades":{"2":"Forced","4":"Best"}},"Unlimited",1)
	verify(not forced.game.history[1].has("grade") and forced.game.history[3].grade=="Forced",
		"restore Forced only when the player had one legal move")
	var grades := [{"grade":"Mistake","loss_cp":143},{},{"grade":"Blunder","loss_cp":99961}]
	verify(Autosave.write(save_path,["f2f3","e7e5","g2g4"],-1,0,null,true,grades),"save move losses")
	var restored: Array = Autosave.read(save_path).game.history
	verify(restored[0].get("loss_cp")==143 and restored[2].get("loss_cp")==99961
		and restored[2].loss_cp is int,"restore centipawn losses including a missed mate threat")
	for invalid in [null,"143",-20.,141.5,99.,201.,300000.]:
		var replay := Autosave.replay({"moves":["f2f3"],"grades":{"1":"Mistake"},"loss_cp":{"1":invalid}},"Unlimited",-1)
		verify(replay.game.history[0].grade=="Mistake" and not replay.game.history[0].has("loss_cp"),
			"ignore missing, malformed or inconsistent loss while preserving the grade")
	for invalid in ["italian","obsolete",42]:
		SaveFile.write(save_path,{"version":1,"moves":["e2e4"],"computer_side":-1,
			"difficulty":2,"opponent_opening":invalid})
		var saved := Autosave.read(save_path)
		verify(saved.get("opponent_opening")=="" and saved.difficulty==2,
			"ignore an invalid or wrong-color opening without losing the match")
	for invalid in [-1.,0.5,2.,"1"]:
		verify(Autosave.replay({"moves":["e2e4"],"start_ply":invalid},"Unlimited").is_empty(),
			"reject invalid starting ply "+str(invalid))
	for invalid in ["{", "null", "{}", '{"version":1,"moves":["e2e4"],"computer_side":1,"difficulty":1.5}',
			'{"version":1,"moves":["e2e4","e7e4"],"computer_side":0,"difficulty":0}']:
		var file := FileAccess.open(save_path,FileAccess.WRITE)
		file.store_string(invalid)
		file.close()
		verify(Autosave.read(save_path).is_empty(),"reject invalid save "+invalid)


func test_settings() -> void:
	await open_table()
	verify(table.sound and table.menu_computer and table.menu_color==1 and table.menu_level==1
		and table.menu_time=="Unlimited" and not table.menu_evaluate and table.menu_show_opening,
		"first launch defaults")
	verify(table.music_volume==45 and table.effects_volume==80,"default levels without a settings file")
	verify(table.stage.animation_speed==1. and not table.stage.skip_animations,"original animation speed without a settings file")
	verify(not table.stage.night and not table.hud.hits.has("night"),"first launch starts in day")
	verify(table.show_coordinates,"board coordinates start visible")
	verify(not table.random_visuals,"random visuals start off")
	verify(table.stage.environment=="forest","first launch defaults to the forest")
	var visuals: Rect2 = table.hud.hits.visuals
	var credits: Rect2 = table.hud.hits.credits
	var volume: Rect2 = table.hud.hits.volume
	var mute: Rect2 = table.hud.hits.sound
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="knights",
		"first launch defaults to knights for both sides")
	verify(table.hud.hits.confirm.end.y<=visuals.position.y and visuals.end.x==credits.position.x
		and visuals.position.y==volume.position.y and mute.position.y==volume.position.y,
		"Visuals sits beside Credits in the footer below Start game")
	table._action("volume")
	await process_frame
	await process_frame
	verify(table.hud.volume_box.end.y<=volume.position.y and table.hud.hits.volume==volume
		and table.hud.hits.sound==mute,"sliders open above the stationary audio controls")
	var bar: Rect2 = table.hud.hits.music_volume
	click_at(bar.position+Vector2(0,bar.size.y*.5))
	await open_table()
	verify(table.music_volume==0 and table.effects_volume==80 and table.sound,
		"slider release alone saves the new mix")
	click_at(table.hud.hits.opening.get_center())
	await open_table()
	verify(not table.menu_show_opening,"remember disabled openings across restarts")
	click_at(table.hud.hits.opening.get_center())
	verify(table.menu_show_opening and not table.menu_evaluate,"opening switch is independent of evaluation")
	table._set_volume("effects_volume",47)
	for action in ["black","level3","time_5+3","evaluate","sound","choose_opening","opening_london"]:
		table._action(action)
	await process_frame
	await process_frame
	await open_visuals()
	var day: Rect2 = table.hud.hits.day
	var white: Rect2 = table.hud.hits.white_eastern
	var black: Rect2 = table.hud.hits.black_eastern
	verify(table.hud.hits.has("night") and not white.intersects(black)
		and not white.intersects(day) and not black.intersects(day),"separate army and lighting controls")
	table._action("night")
	var tower: Node3D = table.stage.pieces[0]
	click_at(black.get_center())
	verify(table.stage.pieces[56].has_meta("shot") and table.stage.pieces[0]==tower,
		"Black gets a catapult while White keeps its tower")
	click_at(table.hud.hits.environment_desert.get_center())
	click_at(table.hud.hits.coordinates.get_center())
	bar = table.hud.hits.animation_speed
	click_at(bar.get_center())
	await open_table()
	verify(is_equal_approx(table.stage.animation_speed,1.8),"restore animation speed after releasing the slider")
	verify(not table.show_coordinates,"restore hidden coordinates before the first move")
	verify(table.stage.environment=="desert","restore desert before the first move")
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="eastern","restore mixed armies before the first move")
	verify(table.stage.night and table.stage.pieces[8].has_meta("night_piece")
		and table.stage.pieces[56].has_meta("night_piece"),"restore both armies' night equipment before the first move")
	verify(not table.sound and not table.menu_music.playing,"restore mute before menu music starts")
	verify(table.music_volume==0 and table.effects_volume==47,"master mute preserves both levels")
	verify(table.menu_computer and table.menu_color==-1 and table.menu_level==3
		and table.menu_time=="5+3" and table.menu_evaluate and table.menu_show_opening
		and table.menu_opponent_opening=="london",
		"remember choices before starting")
	table._action("local")
	table._action("confirm")
	verify(table.show_opening and not table.evaluate_moves and table.opponent_opening.is_empty(),
		"local play can show openings without the engine")
	await open_table()
	verify(table.hud.modal=="new" and not table.menu_computer and table.menu_time=="5+3",
		"local preferences survive without any moves")
	verify(table.hud.hits.has("opening") and not table.hud.hits.has("evaluate"),"local setup switches")
	table._action("computer")
	verify(table.menu_color==-1 and table.menu_level==3 and table.menu_evaluate and table.menu_opponent_opening=="london",
		"local play keeps computer choices")

	# An unfinished game owns its rules, even if the next game's setup differs.
	verify(Autosave.write(save_path,["e2e4"],0,1),"create separate local match")
	await open_table()
	verify(table.hud.modal=="resume" and table.computer_side==0 and table.clock.preset=="Unlimited",
		"preferences leave the saved match intact")
	verify(table.menu_show_opening and not table.show_opening,"saved opening choice is independent of setup")
	verify(table.stage.night and table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="eastern",
		"saved-game screen keeps lighting and both armies")
	var new_game: Rect2 = table.hud.hits.new
	verify(new_game.size.x==table.hud.hits.resume.size.x and new_game.end.y<=visuals.position.y
		and table.hud.hits.visuals==visuals and table.hud.hits.credits==credits
		and table.hud.hits.volume==volume and table.hud.hits.sound==mute,
		"saved-game menu preserves the footer")
	verify(not table.hud.hits.has("day") and not table.hud.hits.has("white_eastern"),
		"saved-game menu keeps appearance controls in Visuals")
	await open_visuals()
	verify(table.hud.hits.day==day and table.hud.hits.white_eastern==white and table.hud.hits.black_eastern==black
		and not table.hud.hits.has("resume"),"same Visuals window blocks saved-game actions")
	click_at(table.hud.hits.environment_tundra.get_center())
	click_at(table.hud.hits.coordinates.get_center())
	click_at(bar.position+Vector2(bar.size.x,bar.size.y*.5))
	verify(table.show_coordinates,"restore coordinates from the saved-game screen")
	verify(table.stage.environment=="tundra" and table.stage.night,"switch to snowy tundra on the saved-game screen")
	table._action("cancel")
	verify(not table.hud.visuals_open and table.hud.modal=="resume" and not table.started,
		"Back returns to the saved-game menu")
	table._action("new")
	await process_frame
	await process_frame
	verify(table.hud.hits.cancel==new_game and table.hud.hits.visuals==visuals,
		"Back to saved game uses the same full-width row above the footer")
	verify(table.menu_computer and table.menu_time=="5+3","new game uses preferences")
	table._set_volume("music_volume",62)
	for action in ["local","time_1+1","opening","sound","visuals","day","black_knights","white_eastern","cancel"]:
		table._action(action)
	verify(table.hud.modal=="new" and not table.menu_computer,"closing Visuals preserves pending setup")
	table._action("cancel")
	await open_table()
	verify(not table.stage.night and table.stage.piece_set(1)=="eastern" and table.stage.piece_set(-1)=="knights",
		"both appearance choices survive cancel and reopening")
	verify(table.stage.environment=="tundra","environment survives changing lighting and cancelling setup")
	verify(table.show_coordinates,"coordinates stay visible after cancelling setup and reopening")
	verify(table.stage.skip_animations and not table.stage.pieces[4].get_node("AnimationPlayer").is_playing(),
		"restore Off before spawning the board")
	verify(table.menu_computer and table.menu_time=="5+3" and table.menu_show_opening and table.sound,
		"cancel restores setup but keeps the sound change")
	verify(table.music_volume==62 and table.effects_volume==47,"volume survives cancel and reopening")
	DirAccess.remove_absolute(save_path)

	for landscape in ["coast","castle","volcanic","garden"]:
		await open_visuals()
		click_at(table.hud.hits["environment_"+landscape].get_center())
		await open_table()
		verify(table.stage.environment==landscape and table.stage.earth.get_shader_parameter(landscape),
			"restore the "+landscape+" terrain on startup")

	SaveFile.write(settings_path,{"piece_set":"eastern"})
	await open_table()
	verify(table.stage.environment=="forest","older settings use the forest")
	verify(table.stage.animation_speed==1. and not table.stage.skip_animations,"older settings keep the original animation speed")
	verify(table.stage.piece_set(1)=="eastern" and table.stage.piece_set(-1)=="eastern","legacy selection applies to both colors")
	table._action("white_knights")
	await open_table()
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="eastern","legacy selection can be split")

	await open_visuals()
	click_at(table.hud.hits.black_japanese.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="japanese"
		and table.stage.pieces[56].scene_file_path=="res://assets/japanese_rook.glb",
		"Japanese preference restores Black's castle")
	await open_visuals()
	click_at(table.hud.hits.white_japanese.get_center())
	click_at(table.hud.hits.black_eastern.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="japanese" and table.stage.piece_set(-1)=="eastern"
		and table.stage.pieces[0].scene_file_path=="res://assets/japanese_rook.glb"
		and table.stage.pieces[56].has_meta("shot"),"Japanese and Middle Eastern preferences restore independently")
	await open_visuals()
	click_at(table.hud.hits.white_vikings.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="vikings" and table.stage.piece_set(-1)=="eastern"
		and table.stage.pieces[0].scene_file_path=="res://assets/vikings_rook.glb","restore White's wolf-headed ram")
	await open_visuals()
	click_at(table.hud.hits.white_japanese.get_center())
	click_at(table.hud.hits.black_vikings.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="japanese" and table.stage.piece_set(-1)=="vikings"
		and table.stage.pieces[56].scene_file_path=="res://assets/vikings_rook.glb","restore Black's wolf-headed ram")
	await open_visuals()
	click_at(table.hud.hits.white_romans.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="romans" and table.stage.piece_set(-1)=="vikings"
		and table.stage.pieces[0].has_meta("ballista"),"restore White's ballista")
	await open_visuals()
	click_at(table.hud.hits.white_knights.get_center())
	click_at(table.hud.hits.black_romans.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="romans"
		and table.stage.pieces[58].has_meta("aquila"),"restore Black's eagle standard")
	await open_visuals()
	click_at(table.hud.hits.white_egyptians.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="egyptians" and table.stage.piece_set(-1)=="romans"
		and table.stage.pieces[8].has_meta("khopesh"),"restore Egyptian infantry against the Romans")
	await open_visuals()
	click_at(table.hud.hits.white_knights.get_center())
	click_at(table.hud.hits.black_egyptians.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="egyptians"
		and table.stage.pieces[58].has_meta("ankh"),"restore Black's ankh priest")
	await open_visuals()
	click_at(table.hud.hits.white_celts.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="celts" and table.stage.piece_set(-1)=="egyptians"
		and table.stage.pieces[2].has_meta("archer"),"restore White's Celtic archer against the Egyptians")
	await open_visuals()
	click_at(table.hud.hits.white_romans.get_center())
	click_at(table.hud.hits.black_celts.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="romans" and table.stage.piece_set(-1)=="celts"
		and table.stage.pieces[58].has_meta("archer"),"restore Black's Celtic archer against the Romans")

	SaveFile.write(settings_path,{"computer":"false","color":0,"difficulty":1.5,"night":"yes","environment":"obsolete",
		"opponent_opening":"obsolete",
		"white_piece_set":"obsolete","black_piece_set":"eastern","show_opening":"false","random_visuals":"yes","animation_speed":0,
		"time_control":"obsolete","evaluate_moves":1,"sound":false,"music_volume":"quiet","effects_volume":120})
	await open_table()
	verify(table.menu_computer and table.menu_color==1 and table.menu_level==1 and table.menu_time=="Unlimited"
		and not table.menu_evaluate and table.menu_show_opening and not table.sound and table.menu_opponent_opening.is_empty(),
		"ignore invalid choices independently")
	verify(table.music_volume==45 and table.effects_volume==80,"invalid volumes fall back safely")
	verify(table.stage.animation_speed==1.,"invalid animation speed cannot stall a move")
	verify(not table.stage.night,"invalid scene falls back to day")
	verify(not table.random_visuals,"invalid random visuals preference stays off")
	verify(table.stage.environment=="forest","unknown environment falls back to forest")
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="eastern","unknown set only resets its own color")
	DirAccess.remove_absolute(settings_path)


func test_random_visuals() -> void:
	await open_table()
	table._action("local")
	await open_visuals()
	click_at(table.hud.hits.night.get_center())
	click_at(table.hud.hits.coordinates.get_center())
	click_at(table.hud.hits.random_visuals.get_center())
	verify(table.random_visuals and table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="knights"
		and table.stage.environment=="forest" and table.stage.night,"enabling random visuals waits for a new game")
	table._action("cancel")
	# A single draw can repeat any of the previous choices.
	var draws: Array[Dictionary] = []
	for i in 5:
		if i:
			table._action("new")
		seed(100+i)
		table._action("confirm")
		draws.append(table._visuals())
		verify(not table.show_coordinates,"random visuals keep the coordinate setting")
	var chosen: Dictionary = draws.back()
	for key in ["white_piece_set","black_piece_set","environment","night"]:
		verify(draws.any(func(draw): return draw[key]!=chosen[key]),key+" varies between games")
	verify(draws.any(func(draw): return draw.white_piece_set!=draw.black_piece_set),"armies can differ")
	await table.execute(table.game.find_uci("e2e4"))
	await open_table()
	verify(table.random_visuals and table._visuals()==chosen,"restore random visuals and the chosen board")
	table._action("resume")
	verify(table.started and table._visuals()==chosen,"resuming keeps the same visuals")
	table._action("random_visuals")
	table._action("new")
	table._action("confirm")
	chosen.random_visuals = false
	verify(table._visuals()==chosen,"turning random visuals off keeps the current selections")
	DirAccess.remove_absolute(settings_path)


func run() -> void:
	Engine.time_scale = 6
	Engine.max_fps = 90
	test_migration()
	await test_settings()
	await test_random_visuals()
	test_replay()
	await open_table()
	verify(table.hud.modal=="new","broken save falls back to setup")
	table._action("sound")
	table._action("local")
	table._action("confirm")
	for move in ["e2e4","d7d5","e4d5"]:
		table.execute(table.game.find_uci(move))
		table._action("white_japanese")
		verify(table.stage.piece_set(1)=="knights","piece change blocked during "+move)
		var saved := Autosave.read(save_path)
		verify(not saved.is_empty() and saved.game.history.size()==table.game.history.size()+1,"saved during "+move)
		while table.busy:
			await process_frame
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await process_frame
	verify(table.opening_name()=="Scandinavian Defense","local play shows openings by default")
	click_at(table.hud.hits.opening.get_center())
	verify(table.opening_name().is_empty(),"sidebar hides the opening")
	click_at(table.hud.hits.opening.get_center())
	verify(table.show_opening and table.opening_name()=="Scandinavian Defense",
		"enabling the sidebar switch identifies moves already played")
	var board: PackedInt32Array = table.game.board
	await open_table()
	verify(table.hud.hits.has("resume") and table.hud.hits.has("new"),"startup choices")
	verify(table.game.board==board and table.stage.pieces.size()==31 and table.game.turn==-1,"capture restored")
	table._action("new")
	table._action("computer")
	table._action("cancel")
	verify(table.hud.modal=="resume" and FileAccess.file_exists(save_path),"cancel keeps save")
	table._action("resume")
	verify(table.started and table.hud.modal=="" and table.computer_side==0,"continue local match")
	verify(table.show_opening and table.menu_show_opening and table.opening_name()=="Scandinavian Defense",
		"sidebar saves the opening choice and resume identifies the line")
	table._view_history(1)
	verify(table.opening_name()=="King's Pawn Game","review shows the opening at the selected move")
	table._view_history(0)
	verify(table.opening_name().is_empty(),"starting position has no opening")
	table._action("white_eastern")
	verify(table.stage.piece_set(1)=="eastern" and table.view_ply==0 and table.stage.pieces.size()==32
		and table.game.board==board,"changing pieces preserves the reviewed and live positions")
	table._action("latest")
	verify(table.opening_name()=="Scandinavian Defense","latest restores the live opening")
	table._action("white_knights")
	verify(table.stage.piece_set(1)=="knights" and table.stage.pieces.size()==31 and table.game.board==board,
		"switching back preserves the capture")
	table._action("undo")
	await open_table()
	verify(table.game.uci_history()==PackedStringArray(["e2e4","d7d5"]) and table.stage.pieces.size()==32,"undo persisted")
	table._action("resume")
	table._action("undo")
	verify(table.opening_name()=="King's Pawn Game","undo restores the previous opening")
	await open_table()
	table._action("new")
	table._action("confirm")
	verify(not FileAccess.file_exists(save_path) and table.game.history.is_empty(),"confirmed restart retires save")
	verify(table.show_opening and table.opening_name().is_empty(),"new game clears the opening but keeps the switch")
	await open_table()
	verify(table.hud.modal=="new","no stale game at next launch")
	DirAccess.remove_absolute(settings_path)
	print("Autosave: ",failures," failures")
	quit(failures)
