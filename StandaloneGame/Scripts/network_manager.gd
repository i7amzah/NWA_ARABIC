extends Node

signal connection_status(message: String)
signal lobby_roster_received(roster: Dictionary)
signal round_state_received(phase: int, roster: Dictionary)
signal private_role_received(role: int)
signal private_tasks_received(tasks: Array)
signal player_position_received(peer_id: int, position: Vector3, yaw: float)
signal task_completion_received(task_id: String)
signal task_completion_rejected(reason: String)
signal game_finished_received(winner: String, reason: String)

var latest_roster: Dictionary = {}
var latest_positions: Dictionary = {}
var latest_yaws: Dictionary = {}
var last_position_times: Dictionary = {}
var local_private_tasks: Array = []
var local_completed_task_ids: Array[String] = []
var latest_phase: int = 0

const DEFAULT_PORT := 8910
const MAX_PLAYERS := 15
const INITIAL_SPAWN_CENTER := Vector3(25.37299, 2.017519, -3.142944)
const MAX_INITIAL_SPAWN_DISTANCE := 12.0
const TASK_STATION_INTERACTION_DISTANCE := 4.5

var peer: ENetMultiplayerPeer
var is_host := false
var pending_player_name := "Player"

func _ready() -> void:
	GameRules.phase_changed.connect(_on_server_phase_changed)
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected_to_server)
	multiplayer.connection_failed.connect(_on_connection_failed)
	multiplayer.server_disconnected.connect(_on_server_disconnected)

func host_game(player_name: String, port: int = DEFAULT_PORT) -> Error:
	close_connection()
	peer = ENetMultiplayerPeer.new()
	var error := peer.create_server(port, MAX_PLAYERS - 1)
	if error != OK:
		connection_status.emit("تعذّر إنشاء الغرفة: %s" % error_string(error))
		return error
	multiplayer.multiplayer_peer = peer
	is_host = true
	GameRules.reset_lobby()
	GameRules.register_player(1, player_name)
	_broadcast_round_state()
	connection_status.emit("الغرفة جاهزة. المنفذ: %d" % port)
	return OK

func join_game(address: String, player_name: String, port: int = DEFAULT_PORT) -> Error:
	close_connection()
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
	is_host = false
	pending_player_name = player_name.strip_edges().substr(0, 16)
	connection_status.emit("جارٍ الاتصال بالغرفة...")
	return OK

func close_connection() -> void:
	if multiplayer.multiplayer_peer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = null
	peer = null
	is_host = false
	latest_roster.clear()
	latest_positions.clear()
	latest_yaws.clear()
	last_position_times.clear()
	local_private_tasks.clear()
	local_completed_task_ids.clear()
	latest_phase = 0

func start_round() -> void:
	if is_host and multiplayer.is_server():
		_start_round_on_server()
	elif multiplayer.multiplayer_peer:
		request_start_round.rpc_id(1)

func call_meeting() -> void:
	if not multiplayer.multiplayer_peer:
		return
	if multiplayer.is_server():
		_call_meeting_on_server(1)
	else:
		request_call_meeting.rpc_id(1)

func cast_vote(target_peer_id: int) -> void:
	if not multiplayer.multiplayer_peer:
		return
	if multiplayer.is_server():
		_cast_vote_on_server(1, target_peer_id)
	else:
		request_cast_vote.rpc_id(1, target_peer_id)

func complete_task(task_id: String) -> void:
	if not multiplayer.multiplayer_peer:
		return
	if multiplayer.is_server():
		_complete_task_on_server(1, task_id)
	else:
		request_complete_task.rpc_id(1, task_id)

func get_latest_roster() -> Dictionary:
	return latest_roster.duplicate(true)

func submit_player_position(position: Vector3, yaw: float) -> void:
	if not multiplayer.multiplayer_peer:
		return
	if multiplayer.is_server():
		_accept_player_position(1, position, yaw)
	else:
		request_player_position.rpc_id(1, position, yaw)

func _accept_player_position(player_id: int, position: Vector3, yaw: float) -> void:
	if not multiplayer.is_server() or not GameRules.players.has(player_id):
		print("CI POSITION REJECTED: unregistered peer %d" % player_id)
		return
	var now := Time.get_ticks_msec() / 1000.0
	if not latest_positions.has(player_id):
		var initial_distance := Vector2(position.x, position.z).distance_to(Vector2(INITIAL_SPAWN_CENTER.x, INITIAL_SPAWN_CENTER.z))
		if initial_distance > MAX_INITIAL_SPAWN_DISTANCE or absf(position.y - 3.1) > 5.0:
			print("CI POSITION REJECTED: initial bounds peer=%d distance=%s y=%s" % [player_id, initial_distance, position.y])
			return
	if latest_positions.has(player_id):
		var previous: Vector3 = latest_positions[player_id]
		var elapsed := maxf(0.05, now - float(last_position_times.get(player_id, now)))
		var allowed_distance := 5.5 * minf(elapsed, 0.5) + 0.35
		if previous.distance_to(position) > allowed_distance:
			print("CI POSITION REJECTED: speed peer=%d distance=%s allowed=%s" % [player_id, previous.distance_to(position), allowed_distance])
			return
	if not position.is_finite() or not is_finite(yaw):
		print("CI POSITION REJECTED: non-finite peer=%d" % player_id)
		return
	print("CI POSITION ACCEPTED: peer=%d" % player_id)
	latest_positions[player_id] = position
	latest_yaws[player_id] = yaw
	last_position_times[player_id] = now
	player_position_received.emit(player_id, position, yaw)
	receive_player_position.rpc(player_id, position, yaw)

@rpc("any_peer", "unreliable_ordered")
func request_player_position(position: Vector3, yaw: float) -> void:
	if not multiplayer.is_server():
		return
	print("CI POSITION RPC RECEIVED: sender=%d position=%s yaw=%s registered=%s" % [multiplayer.get_remote_sender_id(), position, yaw, GameRules.players.has(multiplayer.get_remote_sender_id())])
	_accept_player_position(multiplayer.get_remote_sender_id(), position, yaw)

@rpc("authority", "unreliable_ordered")
func receive_player_position(player_id: int, position: Vector3, yaw: float) -> void:
	latest_positions[player_id] = position
	latest_yaws[player_id] = yaw
	player_position_received.emit(player_id, position, yaw)

func _complete_task_on_server(player_id: int, task_id: String) -> void:
	if not multiplayer.is_server():
		return
	if not GameRules.players.has(player_id) or not latest_positions.has(player_id):
		receive_task_rejected.rpc_id(player_id, "تعذّر تحديد موقعك. تحرّك قليلاً ثم حاول مجدداً.")
		return
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(last_position_times.get(player_id, 0.0)) > 1.0:
		receive_task_rejected.rpc_id(player_id, "حدّث موقعك بالقرب من المحطة ثم حاول مجدداً.")
		return
	var player_position: Vector3 = latest_positions[player_id]
	if not GameRules.is_player_near_task_station(task_id, player_position, TASK_STATION_INTERACTION_DISTANCE):
		receive_task_rejected.rpc_id(player_id, "اقترب من محطة المهمة أولاً.")
		return
	if GameRules.complete_task(player_id, task_id):
		receive_task_completion.rpc_id(player_id, task_id)
		_broadcast_round_state()
	else:
		receive_task_rejected.rpc_id(player_id, "المهمة غير متاحة أو أُنجزت مسبقاً.")

func _call_meeting_on_server(caller_id: int) -> void:
	if not multiplayer.is_server():
		return
	if GameRules.call_meeting(caller_id):
		_broadcast_round_state()

func _cast_vote_on_server(voter_id: int, target_peer_id: int) -> void:
	if not multiplayer.is_server():
		return
	if GameRules.cast_vote(voter_id, target_peer_id):
		_broadcast_round_state()

func _start_round_on_server() -> void:
	if not multiplayer.is_server():
		return
	if not GameRules.begin_round():
		return
	for peer_id in GameRules.players:
		var player_id := int(peer_id)
		receive_private_role.rpc_id(player_id, GameRules.get_role(player_id))
		receive_private_tasks.rpc_id(player_id, GameRules.get_assigned_tasks(player_id))
	_broadcast_round_state()

func _on_peer_connected(peer_id: int) -> void:
	if not multiplayer.is_server():
		return
	for existing_id in latest_positions:
		var existing_position: Vector3 = latest_positions[existing_id]
		receive_player_position.rpc_id(peer_id, int(existing_id), existing_position, float(latest_yaws.get(existing_id, 0.0)))
	_broadcast_round_state()

func _on_peer_disconnected(peer_id: int) -> void:
	if multiplayer.is_server():
		GameRules.remove_player(peer_id)
		latest_positions.erase(peer_id)
		latest_yaws.erase(peer_id)
		last_position_times.erase(peer_id)
		_broadcast_round_state()

func _on_connected_to_server() -> void:
	connection_status.emit("تم الاتصال بالمضيف. جارٍ التحقق من إمكانية الانضمام...")
	request_join.rpc_id(1, pending_player_name)

func _on_connection_failed() -> void:
	close_connection()
	connection_status.emit("فشل الاتصال بالغرفة. تحقق من العنوان والمنفذ وحاول مجدداً.")

func _on_server_disconnected() -> void:
	close_connection()
	connection_status.emit("انقطع اتصال المضيف. عادت اللعبة إلى شاشة الاتصال.")


func _on_server_phase_changed(_phase: int) -> void:
	if multiplayer.is_server():
		_broadcast_round_state()

@rpc("any_peer", "reliable")
func request_join(player_name: String) -> void:
	if not multiplayer.is_server():
		return
	var sender_id := multiplayer.get_remote_sender_id()
	if sender_id <= 1:
		return
	if GameRules.phase != GameRules.Phase.LOBBY:
		receive_join_rejected.rpc_id(sender_id, "بدأت الجولة بالفعل، ولا يمكن الانضمام حتى تنتهي.")
		return
	if GameRules.players.has(sender_id):
		_broadcast_round_state()
		return
	if GameRules.players.size() >= MAX_PLAYERS:
		receive_join_rejected.rpc_id(sender_id, "الغرفة مكتملة. الحد الأقصى 15 لاعباً.")
		return
	GameRules.register_player(sender_id, player_name)
	if not GameRules.players.has(sender_id):
		receive_join_rejected.rpc_id(sender_id, "تعذّر تسجيلك في الغرفة. حاول مرة أخرى.")
		return
	_broadcast_round_state()

@rpc("authority", "reliable")
func receive_join_rejected(reason: String) -> void:
	connection_status.emit(reason)
	close_connection()

@rpc("any_peer", "reliable")
func request_start_round() -> void:
	if not multiplayer.is_server() or multiplayer.get_remote_sender_id() != 0:
		return
	_start_round_on_server()

@rpc("any_peer", "reliable")
func request_call_meeting() -> void:
	if not multiplayer.is_server():
		return
	_call_meeting_on_server(multiplayer.get_remote_sender_id())

@rpc("any_peer", "reliable")
func request_cast_vote(target_peer_id: int) -> void:
	if not multiplayer.is_server():
		return
	_cast_vote_on_server(multiplayer.get_remote_sender_id(), target_peer_id)

@rpc("any_peer", "reliable")
func request_complete_task(task_id: String) -> void:
	if not multiplayer.is_server():
		return
	_complete_task_on_server(multiplayer.get_remote_sender_id(), task_id)

func _broadcast_round_state() -> void:
	if not multiplayer.is_server():
		return
	var roster := GameRules.get_public_roster()
	receive_roster.rpc(roster)
	receive_round_state.rpc(int(GameRules.phase), roster, GameRules.round_winner, GameRules.round_end_reason)

@rpc("authority", "call_local", "reliable")
func receive_roster(roster: Dictionary) -> void:
	latest_roster = roster.duplicate(true)
	lobby_roster_received.emit(roster)

@rpc("authority", "call_local", "reliable")
func receive_round_state(phase: int, roster: Dictionary, winner: String, reason: String) -> void:
	latest_phase = phase
	round_state_received.emit(phase, roster)
	if phase == GameRules.Phase.ENDED and not winner.is_empty():
		game_finished_received.emit(winner, reason)

@rpc("authority", "call_local", "reliable")
func receive_private_role(role: int) -> void:
	private_role_received.emit(role)

@rpc("authority", "call_local", "reliable")
func receive_private_tasks(tasks: Array) -> void:
	local_private_tasks = tasks.duplicate()
	local_completed_task_ids.clear()
	private_tasks_received.emit(tasks)

@rpc("authority", "call_local", "reliable")
func receive_task_completion(task_id: String) -> void:
	if not local_completed_task_ids.has(task_id):
		local_completed_task_ids.append(task_id)
	task_completion_received.emit(task_id)

@rpc("authority", "call_local", "reliable")
func receive_task_rejected(reason: String) -> void:
	task_completion_rejected.emit(reason)
