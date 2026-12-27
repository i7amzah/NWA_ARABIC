extends SceneTree

const TEST_PORT := 8917
const TIMEOUT_MS := 25000
const CLIENT_POSITION := Vector3(25.5, 3.1, -3.1)
const HOST_POSITION := Vector3(26.0, 3.1, -3.1)
const ACK_POSITION := Vector3(25.7, 3.1, -3.1)
var network_manager: Node
var game_rules: Node
var host_update_sent := false
var late_join_peer_disconnected := false

func _on_peer_disconnected(peer_id: int) -> void:
	if peer_id > 2:
		late_join_peer_disconnected = true

func _initialize() -> void:
	call_deferred("_run_server_test")

func _run_server_test() -> void:
	network_manager = root.get_node("NetworkManager")
	game_rules = root.get_node("GameRules")
	network_manager.multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	var error: Error = network_manager.host_game("CI Host", TEST_PORT)
	if error != OK:
		push_error("Could not start ENet test server: %s" % error_string(error))
		quit(1)
		return
	print("NETWORK SERVER READY")
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if game_rules.players.size() >= 2:
			for peer_id in network_manager.latest_positions:
				var remote_position: Vector3 = network_manager.latest_positions[peer_id]
				if remote_position.distance_to(CLIENT_POSITION) <= 0.2 and not host_update_sent:
					network_manager.receive_player_position.rpc_id(int(peer_id), 1, HOST_POSITION, 0.5)
					host_update_sent = true
				if host_update_sent and remote_position.distance_to(ACK_POSITION) <= 0.2:
					game_rules.register_player(100, "CI Bot A")
					game_rules.register_player(101, "CI Bot B")
					if not game_rules.begin_round():
						push_error("Could not start the round before late-join test.")
						network_manager.close_connection()
						quit(1)
						return
					network_manager._broadcast_round_state()
					if game_rules.phase != game_rules.Phase.PLAYING:
						push_error("Could not start the round before late-join test.")
						network_manager.close_connection()
						quit(1)
						return
					print("NETWORK SERVER READY FOR LATE-JOIN REJECTION TEST")
					var reject_started := Time.get_ticks_msec()
					while Time.get_ticks_msec() - reject_started < 8000 and not late_join_peer_disconnected:
						await process_frame
					if not late_join_peer_disconnected or game_rules.phase != game_rules.Phase.PLAYING:
						push_error("Late-joining client was not cleanly rejected after the round began.")
						network_manager.close_connection()
						quit(1)
						return
					print("NETWORK SERVER PASSED: bidirectional sync and late-join rejection.")
					network_manager.close_connection()
					quit(0)
					return
	push_error("Timed out waiting for bidirectional position synchronization.")
	network_manager.close_connection()
	quit(1)
