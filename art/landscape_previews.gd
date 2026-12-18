extends SceneTree
## Render the Visuals thumbnails after importing the Blender scenes.

const Stage = preload("res://game/stage.gd")
const SIZE := Vector2i(608,224)


func _initialize() -> void:
	call_deferred("capture")


func capture() -> void:
	root.size = SIZE*2
	var stage := Stage.new()
	root.add_child(stage)
	await process_frame
	# Move in from the play camera to frame the scenery without the armies.
	var requested := OS.get_cmdline_user_args()
	for landscape: String in Stage.ENVIRONMENTS:
		if not requested.is_empty() and landscape not in requested:
			continue
		stage.environment = landscape
		var fov := {"garden":24.5,"coast":27.,"volcanic":27.}
		stage.camera.set_perspective(fov.get(landscape,23.),.045,stage.camera.far)
		stage.env.fog_depth_begin = 10.5
		stage.env.fog_depth_end = 27.
		if landscape=="volcanic":
			stage.camera.position = Vector3(.87,2.09,1.92)
			stage.camera.look_at(Vector3(0,2.47,-10.))
			stage.env.fog_depth_begin = 15.
		elif landscape=="coast":
			# Look down the paved approach past the broken arch to the temple.
			stage.env.fog_depth_begin = 16.
			stage.camera.position = Vector3(-3.2,2.57,1.92)
			stage.camera.look_at(Vector3(.68,2.37,-10.))
		elif landscape=="garden":
			# Include the fountain and the finial above the dome.
			stage.env.fog_depth_begin = 18.
			stage.camera.position = Vector3(0,3.5,6.65)
			stage.camera.look_at(Vector3(0,2.,-8.7))
		else:
			stage.camera.position = Vector3(-1.18,1.28,1.46)
			stage.camera.look_at(Vector3(1.86,1.11,-6.84))
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.resize(SIZE.x,SIZE.y,Image.INTERPOLATE_LANCZOS)
		if picture.save_png("res://assets/"+landscape+"_preview.png")!=OK:
			push_error("Could not save the "+landscape+" preview")
			quit(1)
			return
	# Let pending render work finish before shutting down the scene tree.
	for i in 12:
		await process_frame
	quit()
