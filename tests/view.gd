extends SceneTree

var table


func _initialize() -> void:
	call_deferred("capture")


func snapshot(name: String, frames := 4) -> void:
	for i in frames:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://.preview/"+name+".png")


func move(a: int, b: int) -> void:
	table.select(a)
	table.destination(b)
	while table.busy:
		await process_frame


func capture() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = ""
	root.add_child(table)
	table.sound = false
	await snapshot("menu")
	table._action("visuals")
	await snapshot("visuals")
	table._action("cancel")
	table._action("local")
	await snapshot("local")
	table._action("confirm")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	await snapshot("game")
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS*.5).timeout
	await snapshot("panel_slide",0)
	await create_timer(table.hud.SLIDE_SECONDS*.5).timeout
	await snapshot("panel")
	table._action("visuals")
	await snapshot("panel_visuals")
	table._action("cancel")
	table._action("panel")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	table.select(12)
	await snapshot("select")
	table.select(-1)
	Engine.time_scale=3
	await move(12,28)
	await move(51,35)
	table.select(28)
	await snapshot("capture")
	Engine.time_scale=1
	table.destination(35)
	await create_timer(1.05).timeout
	await snapshot("strike")
	while table.busy:
		await process_frame
	await move(59,35)
	await move(1,18)
	await snapshot("match")
	table.stage.flipped = true
	table.stage.yaw=PI
	table.stage.frame()
	await snapshot("flip")
	table.stage.zoom=2.65
	table.stage.elevation=22.
	table.stage.focus=Vector3(-.47,0,-.35)
	table.stage.yaw=.8
	table.stage.frame()
	await snapshot("detail")
	table._action("help")
	await snapshot("help")
	table._action("cancel")
	table._action("confirm")
	table.stage.reset_view(true)
	await create_timer(.6).timeout
	Engine.time_scale=4
	await move(13,21)
	await move(52,36)
	await move(14,30)
	await move(59,31)
	await create_timer(1.8).timeout
	await snapshot("mate",0)
	if not table.engine.executable().is_empty():
		table._action("new")
		table._action("computer")
		table._action("black")
		table._action("level2")
		table._action("evaluate")
		await create_timer(table.hud.SLIDE_SECONDS).timeout
		await snapshot("setup")
		table._action("confirm")
		while table.preparing.is_started():
			await process_frame
		await table.stage.rotating.finished
		await snapshot("thinking")
		while table.computer_turn() and table.hud.modal=="":
			await process_frame
		await snapshot("computer")
		table._action("hint")
		await snapshot("hint_pending")
		while table.hint_pending and table.hud.modal=="":
			await process_frame
		await snapshot("hint")
		if not table.hint_move.is_empty():
			await move(table.hint_move.src,table.hint_move.to)
			await snapshot("evaluation")
			table._action("panel")
			await create_timer(table.hud.SLIDE_SECONDS).timeout
			await snapshot("evaluation_panel")
	quit()


