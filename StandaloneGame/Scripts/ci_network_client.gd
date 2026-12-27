extends SceneTree

const TEST_PORT := 8917
const TIMEOUT_MS := 12000
const CLIENT_POSITION := Vector3(25.5, 3.1, -3.1)
const HOST_POSITION := Vector3(26.0, 3.1, -3.1)
const ACK_POSITION := Vector3(25.7, 3.1, -3.1)
var network_manager: Node
var sent_position := false
var received_host_position := false
var ack_flush_frames := 0

func _initialize() -> void:
	call_deferred("_run_client_test")

func _on_player_position_received(peer_id: int, position: Vector3, _yaw: float) -> void:
	if peer_id == 1 and position.distance_to(HOST_POSITION) <= 0.2 and not received_host_position:
		received_host_position = true
		network_manager.submit_player_position(ACK_POSITION, 0.25)

func _run_client_test() -> void:
	network_manager = root.get_node("NetworkManager")
	network_manager.player_position_received.connect(_on_player_position_received)
	var error: Error = network_manager.join_game("127.0.0.1", "CI Client", TEST_PORT)
	if error != OK:
		push_error("Could not start ENet test client: %s" % error_string(error))
		quit(1)
		return
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if not sent_position and network_manager.latest_roster.size() >= 2:
			sent_position = true
			network_manager.submit_player_position(CLIENT_POSITION, 0.25)
		if received_host_position:
			ack_flush_frames += 1
			if ack_flush_frames >= 20:
				print("NETWORK CLIENT PASSED: roster, client-to-server position, and server-to-client position.")
				network_manager.close_connection()
				quit(0)
				return
	push_error("Timed out waiting for roster or server-to-client position.")
	network_manager.close_connection()
	quit(1)
