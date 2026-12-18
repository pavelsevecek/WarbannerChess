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
		verify(SaveFile.directory()==roaming.path_join("Crownfall"),"Windows save directory")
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
	for invalid in ["{", "null", "{}", '{"version":1,"moves":["e2e4"],"computer_side":1,"difficulty":1.5}',
			'{"version":1,"moves":["e2e4","e7e4"],"computer_side":0,"difficulty":0}']:
		var file := FileAccess.open(save_path,FileAccess.WRITE)
		file.store_string(invalid)
		file.close()
		verify(Autosave.read(save_path).is_empty(),"reject invalid save "+invalid)


func test_settings() -> void:
	await open_table()
	verify(table.sound and table.menu_computer and table.menu_color==1 and table.menu_level==1
		and table.menu_time=="Unlimited" and not table.menu_evaluate,"first launch defaults")
	verify(table.music_volume==80 and table.effects_volume==80,"original mix without a settings file")
	verify(not table.stage.night and not table.hud.hits.has("night"),"first launch starts in day")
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
	table._set_volume("effects_volume",47)
	for action in ["black","level3","time_5+3","evaluate","sound"]:
		table._action(action)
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
	await open_table()
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="eastern","restore mixed armies before the first move")
	verify(table.stage.night and table.stage.torches.visible,"restore night before the first move")
	verify(not table.sound and not table.menu_music.playing,"restore mute before menu music starts")
	verify(table.music_volume==0 and table.effects_volume==47,"master mute preserves both levels")
	verify(table.menu_computer and table.menu_color==-1 and table.menu_level==3
		and table.menu_time=="5+3" and table.menu_evaluate,"remember choices before starting")
	table._action("local")
	table._action("confirm")
	await open_table()
	verify(table.hud.modal=="new" and not table.menu_computer and table.menu_time=="5+3",
		"local preferences survive without any moves")
	table._action("computer")
	verify(table.menu_color==-1 and table.menu_level==3 and table.menu_evaluate,
		"local play keeps computer choices")

	# An unfinished game owns its rules, even if the next game's setup differs.
	verify(Autosave.write(save_path,["e2e4"],0,1),"create separate local match")
	await open_table()
	verify(table.hud.modal=="resume" and table.computer_side==0 and table.clock.preset=="Unlimited",
		"preferences leave the saved match intact")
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
	for action in ["local","time_1+1","sound","visuals","day","black_knights","white_eastern","cancel"]:
		table._action(action)
	verify(table.hud.modal=="new" and not table.menu_computer,"closing Visuals preserves pending setup")
	table._action("cancel")
	await open_table()
	verify(not table.stage.night and table.stage.piece_set(1)=="eastern" and table.stage.piece_set(-1)=="knights",
		"both appearance choices survive cancel and reopening")
	verify(table.menu_computer and table.menu_time=="5+3" and table.sound,
		"cancel restores setup but keeps the sound change")
	verify(table.music_volume==62 and table.effects_volume==47,"volume survives cancel and reopening")
	DirAccess.remove_absolute(save_path)

	SaveFile.write(settings_path,{"piece_set":"eastern"})
	await open_table()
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
		and table.stage.pieces[0].scene_file_path=="res://assets/vikings_rook.glb","restore White's longship")
	await open_visuals()
	click_at(table.hud.hits.white_japanese.get_center())
	click_at(table.hud.hits.black_vikings.get_center())
	await open_table()
	verify(table.stage.piece_set(1)=="japanese" and table.stage.piece_set(-1)=="vikings"
		and table.stage.pieces[56].scene_file_path=="res://assets/vikings_rook.glb","restore Black's longship")

	SaveFile.write(settings_path,{"computer":"false","color":0,"difficulty":1.5,"night":"yes",
		"white_piece_set":"obsolete","black_piece_set":"eastern",
		"time_control":"obsolete","evaluate_moves":1,"sound":false,"music_volume":"quiet","effects_volume":120})
	await open_table()
	verify(table.menu_computer and table.menu_color==1 and table.menu_level==1
		and table.menu_time=="Unlimited" and not table.menu_evaluate and not table.sound,
		"ignore invalid choices independently")
	verify(table.music_volume==80 and table.effects_volume==80,"invalid volumes fall back safely")
	verify(not table.stage.night,"invalid scene falls back to day")
	verify(table.stage.piece_set(1)=="knights" and table.stage.piece_set(-1)=="eastern","unknown set only resets its own color")
	DirAccess.remove_absolute(settings_path)


func run() -> void:
	Engine.time_scale = 6
	Engine.max_fps = 90
	test_migration()
	await test_settings()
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
	table._view_history(0)
	table._action("white_eastern")
	verify(table.stage.piece_set(1)=="eastern" and table.view_ply==0 and table.stage.pieces.size()==32
		and table.game.board==board,"changing pieces preserves the reviewed and live positions")
	table._action("latest")
	table._action("white_knights")
	verify(table.stage.piece_set(1)=="knights" and table.stage.pieces.size()==31 and table.game.board==board,
		"switching back preserves the capture")
	table._action("undo")
	await open_table()
	verify(table.game.uci_history()==PackedStringArray(["e2e4","d7d5"]) and table.stage.pieces.size()==32,"undo persisted")
	table._action("new")
	table._action("confirm")
	verify(not FileAccess.file_exists(save_path) and table.game.history.is_empty(),"confirmed restart retires save")
	await open_table()
	verify(table.hud.modal=="new","no stale game at next launch")
	DirAccess.remove_absolute(settings_path)
	print("Autosave: ",failures," failures")
	quit(failures)
