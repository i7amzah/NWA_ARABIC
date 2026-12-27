extends SceneTree

const TEST_PORT := 8917
const TIMEOUT_MS := 12000
var sent_position := false

func _initialize() -> void:
	call_deferred("_run_client_test")

func _run_client_test() -> void:
	var error: Error = NetworkManager.join_game("127.0.0.1", "CI Client", TEST_PORT)
	if error != OK:
		push_error("Could not start ENet test client: %s" % error_string(error))
		quit(1)
		return
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if not sent_position and NetworkManager.latest_roster.size() >= 2:
			sent_position = true
			NetworkManager.submit_player_position(Vector3(25.5, 3.1, -3.1), 0.25)
		if sent_position:
			var local_id: int = NetworkManager.get_multiplayer().get_unique_id()
			if NetworkManager.latest_positions.has(local_id):
				var echoed_position: Vector3 = NetworkManager.latest_positions[local_id]
				if echoed_position.distance_to(Vector3(25.5, 3.1, -3.1)) <= 0.2:
					print("NETWORK CLIENT PASSED: joined lobby and received synchronized position.")
					NetworkManager.close_connection()
					quit(0)
					return
	push_error("Timed out waiting for roster or synchronized position echo.")
	NetworkManager.close_connection()
	quit(1)
