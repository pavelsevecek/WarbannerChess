extends SceneTree
## Two independent boards playing through the real host and join screens over loopback.

const Table = preload("res://game/table.tscn")
var host
var guest
var save_path := "user://lan-test-%d.json" % OS.get_process_id()
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func open_table(path: String):
	# Each table installs its own camera and world environment.
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1440,900)
	viewport.own_world_3d = true
	root.add_child(viewport)
	var table = Table.instantiate()
	table.save_path = path
	table.settings_path = ""
	table.sound = false
	viewport.add_child(table)
	return table


func wait_for(condition: Callable, label: String) -> void:
	var deadline := Time.get_ticks_msec()+5000
	while not condition.call():
		if Time.get_ticks_msec()>=deadline:
			verify(false,"waiting for "+label+" ("+host.lan_error+")")
			quit(failures)
		await process_frame


func test_setup() -> void:
	host._action("lan")
	host._action("lan_connect")
	host._action("cancel")
	verify(not host.lan.waiting and host.hud.modal=="lan","cancel hosting")
	host._action("lan_join")
	host.hud.lan_address.text = "invalid"
	host._action("lan_connect")
	verify(not host.lan.waiting and not host.lan_error.is_empty(),"bad address allows retry")
	host._action("cancel")
	verify(not host.in_lan and host.hud.modal=="new","back to new game without connecting")


func start_game(color: int, preset: String) -> void:
	host._action("lan")
	host._action("lan_host")
	host._action("white" if color==1 else "black")
	host._action("time_"+preset)
	guest._action("lan")
	guest._action("lan_join")
	await process_frame
	await process_frame
	verify(guest.hud.lan_address.visible and host.hud.hits.has("lan_connect"),"host and join controls")
	host._action("lan_connect")
	verify(host.lan.waiting and not host.in_lan,"host waits for an opponent")
	guest.hud.lan_address.text = "127.0.0.1"
	guest._action("lan_connect")
	await wait_for(func(): return host.in_lan and guest.in_lan and host.lan.ready and guest.lan.ready,"connection")
	verify(host.lan.side==color and guest.lan.side==-color,"opposite sides")
	verify(host.stage.flipped==(color<0) and guest.stage.flipped==(color>0),"local army at the bottom")
	verify(host.clock.preset==preset and guest.clock.preset==preset,"host chooses the time control")


func move(table, uci: String) -> void:
	var choice: Dictionary = table.input_position.find_uci(uci)
	if choice.is_empty():
		verify(false,"expected move "+uci)
		return
	table.select(choice.src)
	table.destination(choice.to)


func expect_line(line: String) -> void:
	var moves := line.split(" ")
	await wait_for(func():
		return host.game.uci_history()==moves and guest.game.uci_history()==moves \
			and (host.lan.ready and guest.lan.ready or host.game.result!=""),line)
	verify(host.game.position_key()==guest.game.position_key(),"boards agree after "+line)


func leave_game() -> void:
	for table in [host,guest]:
		table._action("lan_leave")
		verify(not table.in_lan and table.hud.modal=="new","back to setup")


func test_timed_game() -> void:
	host._action("local")
	host._action("time_5+3")
	host._action("confirm")
	await host.execute(host.game.find_uci("d2d4"))
	var local_game = host.game
	var local_clock = host.clock
	host._action("new")
	await start_game(-1,"3+2")
	var saved := FileAccess.get_file_as_string(save_path)
	host._action("help")
	verify(host.clock.is_running() and guest.clock.is_running(),"controls cannot pause the match")
	host._action("cancel")
	host.select(12)
	guest.select(52)
	verify(host.selected<0 and guest.selected<0,"neither player can move the other's pieces")
	move(host,"e7e5")
	verify(host.premoves.size()==1 and host.game.history.is_empty(),"Black can queue but cannot move first")
	move(guest,"e2e4")
	await expect_line("e2e4 e7e5")
	verify(host.clock.remaining[-1]==guest.clock.remaining[-1] and host.clock.remaining[-1]>180000,
		"both boards credit Black's increment")
	host._action("undo")
	host._view_history(1)
	verify(host.in_history() and not host.can_hint() and not host.can_play_from_here() and not host._can_select(),
		"LAN history is read-only and unassisted")
	verify(not host.can_show_eval_bar() and not host.history_hint.searching,"no evaluation bar in LAN history")
	verify(host._review_position==null and host._next_review==0,"no background grading in LAN games")
	move(guest,"g1f3")
	await expect_line("e2e4 e7e5 g1f3")
	host._action("latest")
	guest._action("resign")
	verify(guest.clock.is_running() and guest.resigning_side()==1,"resign own side while Black is on the clock")
	guest._action("confirm_resign")
	await wait_for(func(): return host.game.reason=="Resignation" and guest.game.reason=="Resignation","resignation")
	verify(host.game.winner==-1 and guest.game.winner==-1 and not host.clock.is_running()
		and not guest.clock.is_running(),"both boards agree that Black won")
	leave_game()
	verify(host.game==local_game and host.clock==local_clock and not local_clock.is_running()
		and not saved.is_empty() and FileAccess.get_file_as_string(save_path)==saved,"local game and save preserved")


func test_mate() -> void:
	await start_game(1,"Unlimited")
	var line := PackedStringArray()
	for uci in ["f2f3","e7e5","g2g4","d8h4"]:
		move(host if host.game.turn==1 else guest,uci)
		line.append(uci)
		await expect_line(" ".join(line))
	verify(host.game.reason=="Checkmate" and guest.game.reason=="Checkmate"
		and host.hud.banner.outcome==-1 and guest.hud.banner.outcome==1
		and host.hud.modal=="" and guest.hud.modal=="","checkmate from both perspectives")
	leave_game()


func test_timeout() -> void:
	await start_game(-1,"1 min")
	host.clock.remaining[1] = 1
	await wait_for(func(): return host.game.reason=="Time expired" and guest.game.reason=="Time expired","flag")
	verify(host.game.winner==-1 and guest.game.winner==-1 and guest.clock.remaining[1]==0,
		"host reports the guest's timeout")
	leave_game()


func test_promotion() -> void:
	await start_game(-1,"Unlimited")
	for table in [host,guest]:
		table.game.load_fen("4k3/P7/7r/8/8/8/8/4K3 w - - 0 1")
		table._refresh()
	move(guest,"a7a8n")
	verify(guest.hud.modal=="promote","guest chooses a promotion")
	guest._action("2")
	await expect_line("a7a8n")
	verify(host.game.board[56]==host.Chess.KNIGHT,"host applies underpromotion")
	host._action("resign")
	host._action("confirm_resign")
	await wait_for(func(): return guest.game.reason=="Resignation","host resignation")
	leave_game()


func test_invalid_move() -> void:
	for line in ["play 0 e2e4","play 1 e2e4","play 0 e2e5"]:
		# Send a legal move on the wrong turn, a stale ply, then an illegal move.
		await start_game(1 if line=="play 0 e2e4" else -1,"Unlimited")
		guest.lan._connection.send_line(line)
		await wait_for(func(): return host.hud.modal=="lan_lost" and guest.hud.modal=="lan_lost",line)
		verify(host.game.history.is_empty() and guest.game.history.is_empty(),"rejected "+line)
		leave_game()


func run() -> void:
	Engine.time_scale = 8
	Engine.max_fps = 90
	host = open_table(save_path)
	guest = open_table("")
	# An accepted move finishes at different times on each board.
	host.stage.animation_speed = 3.
	guest.stage.animation_speed = .5
	await process_frame
	await process_frame
	verify(host.hud.hits.has("lan"),"new game offers LAN play")
	test_setup()
	await test_timed_game()
	host.stage.skip_animations = true
	await test_mate()
	await test_timeout()
	await test_promotion()
	await test_invalid_move()
	await start_game(1,"1 min")
	guest.free()
	await wait_for(func(): return host.hud.modal=="lan_lost","disconnect")
	verify(not host.clock.is_running(),"disconnect stops play")
	host._action("lan_leave")
	verify(not host.in_lan and host.hud.modal=="new","leave after disconnection")
	host._action("cancel")
	verify(host.clock.is_running() and host.game.uci_history()==PackedStringArray(["d2d4"]),"resume local play")
	host.free()
	DirAccess.remove_absolute(save_path)
	print("LAN play: ",failures," failures")
	quit(failures)
