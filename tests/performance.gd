extends SceneTree
## Compare the same opening position in both scenes with a real renderer.

const SAMPLE_USEC := 4_000_000


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	seed(1)
	var table = load("res://game/table.tscn").instantiate()
	table.save_path = ""
	table.settings_path = ""
	table.sound = false
	root.add_child(table)
	table.set_process_input(false)
	table._action("local")
	table._action("confirm")
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	print("Output ",root.size,"  3D scale ",root.scaling_3d_scale,
		"  VSync ",DisplayServer.window_get_vsync_mode())
	for scene in ["day","night"]:
		table._action(scene)
		# Let the opening camera tween finish and the GPU timings settle.
		await create_timer(2.).timeout
		await sample(scene)
	quit()


func sample(scene: String) -> void:
	var viewport := root.get_viewport_rid()
	var frames := PackedFloat64Array()
	var gpu := PackedFloat64Array()
	var cpu := PackedFloat64Array()
	await process_frame
	var start := Time.get_ticks_usec()
	var last := start
	while last-start < SAMPLE_USEC:
		await process_frame
		var now := Time.get_ticks_usec()
		frames.append((now-last)/1000.)
		last = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(viewport))
		cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(viewport))
	frames.sort()
	gpu.sort()
	cpu.sort()
	var n := frames.size()
	print("%s  %.1f FPS  frame p95 %.2f ms  median GPU %.2f ms  median render CPU %.2f ms" % [
		scene,n*1_000_000./(last-start),frames[ceili(.95*n)-1],gpu[n>>1],cpu[n>>1]])
