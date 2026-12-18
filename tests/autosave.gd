extends SceneTree

const Autosave = preload("res://game/autosave.gd")
const Chess = preload("res://game/chess.gd")
var save_path := "user://autosave-test-%d.json" % OS.get_process_id()
var table
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func open_table() -> void:
	if table:
		table.free()
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = save_path
	table.sound = false
	root.add_child(table)
	await process_frame
	await process_frame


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


func run() -> void:
	Engine.time_scale = 6
	Engine.max_fps = 90
	test_replay()
	await open_table()
	verify(table.hud.modal=="new","broken save falls back to setup")
	table._action("local")
	table._action("confirm")
	for move in ["e2e4","d7d5","e4d5"]:
		table.execute(table.game.find_uci(move))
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
	table._action("undo")
	await open_table()
	verify(table.game.uci_history()==PackedStringArray(["e2e4","d7d5"]) and table.stage.pieces.size()==32,"undo persisted")
	table._action("new")
	table._action("confirm")
	verify(not FileAccess.file_exists(save_path) and table.game.history.is_empty(),"confirmed restart retires save")
	await open_table()
	verify(table.hud.modal=="new","no stale game at next launch")
	print("Autosave: ",failures," failures")
	quit(failures)
