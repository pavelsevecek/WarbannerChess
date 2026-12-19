extends RefCounted
## One opponent over TCP. Each message is a short line of printable ASCII.

signal connected
signal received(line: String)
signal failed(message: String)

const PORT := 42851
const HELLO := "Warbanner Chess 1"
const MAX_LINE := 256
const CONNECT_MS := 8000
const HEARTBEAT_MS := 5000
const TIMEOUT_MS := 30000

var _server := TCPServer.new()
var _peer: StreamPeerTCP
var _host := false
var _connected := false
var _deadline := 0
var _heartbeat := 0
var _line := ""
var _out := PackedByteArray()


static func local_addresses() -> PackedStringArray:
	var addresses := PackedStringArray()
	for address in IP.get_local_addresses():
		if ":" in address or address.begins_with("127.") or address=="0.0.0.0" or address in addresses:
			continue
		# Show common home network addresses before other interfaces.
		var second := address.get_slice(".",1).to_int()
		if address.begins_with("192.168.") or address.begins_with("10.") \
				or (address.begins_with("172.") and second>=16 and second<=31):
			addresses.insert(0,address)
		else:
			addresses.append(address)
	return addresses


func is_host() -> bool:
	return _host


func is_waiting() -> bool:
	return _server.is_listening() or (_peer!=null and not _connected)


func is_connected_to_peer() -> bool:
	return _connected


func close() -> void:
	_server.stop()
	if _peer:
		_peer.disconnect_from_host()
		_peer = null
	_host = false
	_connected = false
	_line = ""
	_out.clear()


func _fail(message: String) -> void:
	close()
	failed.emit(message)


func host(port := PORT) -> void:
	close()
	_host = true
	if _server.listen(port,"0.0.0.0")!=OK:
		_fail("Could not host on TCP port %d." % port)


func join(address: String, port := PORT) -> void:
	close()
	address = address.strip_edges()
	if not address.is_valid_ip_address() or ":" in address or address=="0.0.0.0":
		_fail("Enter the host’s IPv4 address.")
		return
	_peer = StreamPeerTCP.new()
	if _peer.connect_to_host(address,port)!=OK:
		_fail("Could not connect to the host.")
		return
	_deadline = Time.get_ticks_msec()+CONNECT_MS
	_out = (HELLO+"\n").to_ascii_buffer()


func send_line(line: String) -> void:
	if not _connected:
		return
	if line.length()>MAX_LINE or "\n" in line or _out.size()>1024:
		_fail("Could not send the game update.")
		return
	_out.append_array((line+"\n").to_ascii_buffer())
	_flush()


func _flush() -> void:
	if _out.is_empty():
		return
	var sent := _peer.put_partial_data(_out)
	if sent[0]!=OK:
		_fail("Connection lost.")
	else:
		_out = _out.slice(sent[1])


func poll() -> void:
	if not _peer:
		if not _server.is_listening() or not _server.is_connection_available():
			return
		_peer = _server.take_connection()
		if not _peer:
			return
		_server.stop()
		_deadline = Time.get_ticks_msec()+CONNECT_MS
	var now := Time.get_ticks_msec()
	if _peer.poll()!=OK or _peer.get_status() in [StreamPeerTCP.STATUS_NONE,StreamPeerTCP.STATUS_ERROR]:
		_fail("Opponent disconnected." if _connected else "Could not connect. Check the host address.")
		return
	if now>=_deadline:
		_fail("Connection timed out.")
		return
	if _peer.get_status()!=StreamPeerTCP.STATUS_CONNECTED:
		return
	# Blank lines keep a quiet match alive even during a long think.
	if _connected and now>=_heartbeat:
		_heartbeat = now+HEARTBEAT_MS
		send_line("")
	else:
		_flush()
	if not _peer:
		return
	var available := _peer.get_available_bytes()
	if available>0:
		var packet := _peer.get_partial_data(mini(available,1024))
		if packet[0]!=OK:
			_fail("Connection lost.")
			return
		_read(packet[1],now)


func _read(data: PackedByteArray, now: int) -> void:
	for byte in data:
		if byte==10:
			var line := _line
			_line = ""
			_deadline = now+TIMEOUT_MS
			if not _connected:
				if line!=HELLO:
					_fail("Incompatible game version.")
					return
				_peer.set_no_delay(true)
				_connected = true
				_heartbeat = now+HEARTBEAT_MS
				if _host:
					send_line(HELLO)
				if _connected:
					connected.emit()
			elif not line.is_empty():
				received.emit(line)
			# A signal handler may have closed this connection.
			if not _connected:
				return
		elif byte<32 or byte>126 or _line.length()>=MAX_LINE:
			_fail("Invalid network message.")
			return
		else:
			_line += String.chr(byte)
