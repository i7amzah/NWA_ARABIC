extends Node

signal connection_status(message: String)
signal lobby_roster_received(roster: Dictionary)

const DEFAULT_PORT := 8910
const MAX_PLAYERS := 15

var peer: ENetMultiplayerPeer

func host_game(player_name: String, port: int = DEFAULT_PORT) -> Error:
	peer = ENetMultiplayerPeer.new()
	var error := peer.create_server(port, MAX_PLAYERS - 1)
	if error != OK:
		connection_status.emit("تعذّر إنشاء الغرفة: %s" % error_string(error))
		return error
	multiplayer.multiplayer_peer = peer
	GameRules.reset_lobby()
	GameRules.register_player(1, player_name)
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	connection_status.emit("الغرفة جاهزة. المنفذ: %d" % port)
	return OK

func join_game(address: String, player_name: String, port: int = DEFAULT_PORT) -> Error:
	var clean_address := address.strip_edges()
	if clean_address.is_empty():
		connection_status.emit("اكتب عنوان المضيف أولاً.")
		return ERR_INVALID_PARAMETER
	peer = ENetMultiplayerPeer.new()
	var error := peer.create_client(clean_address, port)
	if error != OK:
		connection_status.emit("تعذّر الاتصال: %s" % error_string(error))
		return error
	multiplayer.multiplayer_peer = peer
	if not multiplayer.connected_to_server.is_connected(_on_connected_to_server):
		multiplayer.connected_to_server.connect(_on_connected_to_server.bind(player_name))
	if not multiplayer.connection_failed.is_connected(_on_connection_failed):
		multiplayer.connection_failed.connect(_on_connection_failed)
	connection_status.emit("جارٍ الاتصال بالغرفة...")
	return OK

func close_connection() -> void:
	if multiplayer.multiplayer_peer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = null
	peer = null

func _on_peer_connected(_peer_id: int) -> void:
	if multiplayer.is_server():
		_broadcast_roster()

func _on_peer_disconnected(peer_id: int) -> void:
	if multiplayer.is_server():
		GameRules.remove_player(peer_id)
		_broadcast_roster()

func _on_connected_to_server(player_name: String) -> void:
	connection_status.emit("تم الاتصال بالمضيف.")
	request_join.rpc_id(1, player_name)

func _on_connection_failed() -> void:
	connection_status.emit("فشل الاتصال بالغرفة.")

@rpc("any_peer", "reliable")
func request_join(player_name: String) -> void:
	if not multiplayer.is_server() or GameRules.phase != GameRules.Phase.LOBBY:
		return
	var sender_id := multiplayer.get_remote_sender_id()
	GameRules.register_player(sender_id, player_name)
	_broadcast_roster()

func _broadcast_roster() -> void:
	var roster := GameRules.get_public_roster()
	receive_roster.rpc(roster)
	lobby_roster_received.emit(roster)

@rpc("authority", "call_local", "reliable")
func receive_roster(roster: Dictionary) -> void:
	lobby_roster_received.emit(roster)
