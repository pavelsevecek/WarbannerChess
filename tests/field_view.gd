extends "res://tests/view.gd"
## Inspect the playable field, the low camera limit and the scenery in Godot.


func angle(yaw: float, pitch: float, zoom: float, focus: Vector3, label: String) -> void:
	var stage = table.stage
	stage.yaw = yaw
	stage.elevation = pitch
	stage.zoom = zoom
	stage.focus = focus
	stage.frame()
	if not stage._fading.is_empty():
		await create_timer(stage.CUTAWAY_SECONDS).timeout
	await snapshot("field_"+label)


func capture() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.preview"))
	table = preload("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = ""
	root.add_child(table)
	table.sound = false
	var show_environments := "--environments" in OS.get_cmdline_user_args()
	if show_environments:
		table._action("visuals")
		await snapshot("field_visuals")
		table._action("cancel")
	else:
		await snapshot("field_menu")
	table._action("local")
	table._action("confirm")
	await create_timer(table.hud.SLIDE_SECONDS).timeout
	if show_environments:
		for landscape: String in table.stage.ENVIRONMENTS:
			table._action("environment_"+landscape)
			if landscape=="garden":
				table._action("white_eastern")
				table._action("black_eastern")
			elif landscape=="volcanic":
				table._action("white_japanese")
				table._action("black_japanese")
			await angle(0.,49.,1.,Vector3.ZERO,landscape)
			table.select(12)
			await snapshot("field_"+landscape+"_select")
			table.select(-1)
			table._action("night")
			await snapshot("field_"+landscape+"_night")
			if landscape=="coast":
				await angle(-.336,45.25,1.,Vector3.ZERO,"forum_west")
			if landscape=="garden":
				await angle(.26,14.,1.,Vector3.ZERO,"garden_lanterns")
			table._action("day")
			await angle(0.,14.,1.,Vector3.ZERO,landscape+"_low")
			await angle(.78,14.,1.,Vector3.ZERO,landscape+"_diagonal")
			if landscape=="coast":
				await angle(-1.31,14.,1.,Vector3.ZERO,"forum_west_low")
			if landscape=="castle":
				await angle(.06,14.,2.6,Vector3(0,0,-3.8),"castle_gate")
			if landscape=="volcanic":
				await angle(PI*.5,14.,1.,Vector3.ZERO,"temple_pagoda")
			if landscape=="garden":
				table._action("panel")
				await create_timer(table.hud.SLIDE_SECONDS).timeout
				await angle(.61,14.,1.,Vector3.ZERO,"garden_panel")
				table._action("panel")
				await create_timer(table.hud.SLIDE_SECONDS).timeout
		quit()
		return
	await snapshot("field_opening")
	table.select(12)
	await snapshot("field_select")
	table.select(-1)
	Engine.time_scale=6.
	await move(12,28)
	await move(51,35)
	Engine.time_scale=1.
	if "--frames" in OS.get_cmdline_user_args():
		await tour()
		quit()
		return
	table._action("night")
	await snapshot("field_night")
	await angle(PI*.5,14.,1.,Vector3.ZERO,"night_flank")
	await angle(.73,78.,1.,Vector3.ZERO,"night_overhead")
	table._action("day")
	await angle(.56,26.,2.7,Vector3(.18,0,.09),"crossing")
	await angle(-.78,34.,4.95,Vector3(1.16,0,1.46),"soil")
	await angle(0.,14.,1.,Vector3.ZERO,"low")
	await angle(PI*.5,14.,1.,Vector3.ZERO,"flank")
	await angle(PI*.27,14.,1.,Vector3.ZERO,"diagonal")
	await angle(-1.15,33.,3.1,Vector3(-3.98,0,1.87),"barricade")
	await angle(PI,49.,1.,Vector3.ZERO,"reverse")
	await angle(.73,78.,1.,Vector3.ZERO,"overhead")
	var lens = table.stage.camera
	lens.set_perspective(37.,.045,55.)
	lens.position=Vector3(-1.62,1.28,2.36)
	lens.look_at(Vector3(-.63,.57,-.71))
	await snapshot("field_ground")
	lens.position=Vector3(-1.1,1.68,-4.69)
	lens.look_at(Vector3(-4.05,.87,-8.58))
	await snapshot("field_camp")
	quit()


# Record the same opening and lighting as a game, at a fixed 30 frames per second.
func tour() -> void:
	var out := "res://.preview/field_frames"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	table.hud.visible = false
	var stage = table.stage
	for i in 330:
		if i<90:
			var t := smoothstep(-.15,1.15,i/90.)
			stage.yaw = lerpf(-1.29,-.81,t)
			stage.elevation = lerpf(38.,29.,t)
			stage.zoom = lerpf(3.22,2.76,t)
			stage.focus = Vector3(-3.95,0,lerpf(.51,2.19,t))
		elif i<180:
			var t := smoothstep(-.12,1.12,(i-90.)/90.)
			stage.yaw = lerpf(.26,.67,t)
			stage.elevation = lerpf(30.,20.,t)
			stage.zoom = lerpf(3.48,2.85,t)
			stage.focus = Vector3(lerpf(.71,.06,t),0,lerpf(.59,.01,t))
		else:
			var t := smoothstep(0.,.95,(i-180.)/150.)
			stage.yaw = lerpf(.69,0.,t)
			stage.elevation = lerpf(14.,49.,smoothstep(.23,1.,t))
			stage.zoom = lerpf(1.21,1.,t)
			stage.focus = Vector3.ZERO
		stage.frame()
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out+"/%04d.jpg"%i,.972)
		await process_frame
