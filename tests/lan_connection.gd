extends SceneTree

const Connection = preload("res://game/lan_connection.gd")
var host := Connection.new()
var guest := Connection.new()
var errors: Array[String] = []
var messages: Array[String] = []
var failures := 0


func verify(condition: bool, label: String) -> void:
	if not condition:
		failures += 1
		printerr("FAILED ",label)


func wait_for(condition: Callable) -> bool:
	var deadline := Time.get_ticks_msec()+2000
	while Time.get_ticks_msec()<deadline:
		host.poll()
		guest.poll()
		if condition.call():
			return true
		OS.delay_msec(1)
	return false


func connect_pair() -> bool:
	errors.clear()
	messages.clear()
	host.host(0)
	verify(host.is_waiting() and host.is_host(),"host listening")
	guest.join("127.0.0.1",host._server.get_local_port())
	verify(guest.is_waiting() and not guest.is_host(),"guest joining")
	if not wait_for(guest.is_connected_to_peer):
		verify(false,"loopback connection: "+str(errors))
		return false
	verify(host.is_connected_to_peer() and not host.is_waiting() and not guest.is_waiting(),
		"both peers ready after handshake")
	return true


func _initialize() -> void:
	host.failed.connect(errors.append)
	guest.failed.connect(errors.append)
	host.received.connect(messages.append)
	guest.received.connect(messages.append)
	host.connected.connect(func(): host.send_line("welcome"))
	host.host(0)
	host.close()
	verify(not host.is_waiting() and not host._server.is_listening(),"cancel hosting")
	guest.join("bad address")
	verify(errors.size()==1 and not guest.is_waiting(),"invalid address")
	if connect_pair():
		verify(wait_for(func(): return messages==["welcome"]),"first message with handshake")
		var deadline := Time.get_ticks_msec()+1000
		host._deadline = deadline
		guest._heartbeat = 0
		verify(wait_for(func(): return host._deadline>deadline) and messages.size()==1,
			"heartbeat keeps the connection alive")
		guest._peer.put_data("move e2".to_ascii_buffer())
		verify(wait_for(func(): return host._line=="move e2") and messages.size()==1,"partial line")
		guest._peer.put_data("e4\n\nready\n".to_ascii_buffer())
		verify(wait_for(func(): return messages==["welcome","move e2e4","ready"]),
			"ordered messages and invisible heartbeat")
		host.send_line("last move")
		host.close()
		verify(wait_for(func(): return not errors.is_empty()) and messages.back()=="last move"
			and not guest.is_connected_to_peer(),"final message before disconnect")
	if connect_pair():
		guest._peer.put_data("a".repeat(Connection.MAX_LINE+1).to_ascii_buffer())
		verify(wait_for(func(): return not errors.is_empty()) and not host.is_connected_to_peer(),
			"reject oversized message without a newline")
	if connect_pair():
		guest._deadline = Time.get_ticks_msec()
		guest.poll()
		verify(errors.size()==1 and not guest.is_connected_to_peer(),"silent peer timeout")
	messages.clear()
	errors.clear()
	host.host(0)
	guest.join("127.0.0.1",host._server.get_local_port())
	guest._out = "other version\n".to_ascii_buffer()
	verify(wait_for(func(): return not host.is_host()) and messages.is_empty() and not errors.is_empty(),
		"incompatible version")
	host.close()
	guest.close()
	print("LAN connection: ",failures," failures")
	quit(failures)
