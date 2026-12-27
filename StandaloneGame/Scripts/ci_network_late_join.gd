extends SceneTree

const TEST_PORT := 8917
const TIMEOUT_MS := 10000
var network_manager: Node
var rejection_message := ""

func _initialize() -> void:
	call_deferred("_run_late_join_test")

func _on_status_message(message: String) -> void:
	if message.contains("بدأت الجولة بالفعل"):
		rejection_message = message

func _run_late_join_test() -> void:
	network_manager = root.get_node("NetworkManager")
	network_manager.connection_status.connect(_on_status_message)
	var error: Error = network_manager.join_game("127.0.0.1", "Late Join Client", TEST_PORT)
	if error != OK:
		push_error("Could not start late-join test client: %s" % error_string(error))
		quit(1)
		return
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if not rejection_message.is_empty() and network_manager.multiplayer.multiplayer_peer == null:
			print("NETWORK LATE-JOIN CLIENT PASSED: server rejected entry after round start.")
			quit(0)
			return
	push_error("Late-join client did not receive the expected rejection.")
	network_manager.close_connection()
	quit(1)
