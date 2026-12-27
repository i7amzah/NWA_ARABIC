extends SceneTree

const TEST_PORT := 8918
const TIMEOUT_MS := 18000
var network_manager: Node
var received_role := false
var received_tasks := false
var received_playing_state := false
var assigned_role := -1
var assigned_tasks: Array = []
var public_roster_size := 0

func _initialize() -> void:
	call_deferred("_run_test")

func _on_role(role: int) -> void:
	assigned_role = role
	received_role = true

func _on_tasks(tasks: Array) -> void:
	assigned_tasks = tasks.duplicate()
	received_tasks = true

func _on_roster(roster: Dictionary) -> void:
	public_roster_size = roster.size()

func _on_round_state(phase: int, roster: Dictionary) -> void:
	if phase == 2 and roster.size() == 4:
		received_playing_state = true
		public_roster_size = roster.size()

func _run_test() -> void:
	network_manager = root.get_node("NetworkManager")
	network_manager.private_role_received.connect(_on_role)
	network_manager.private_tasks_received.connect(_on_tasks)
	network_manager.lobby_roster_received.connect(_on_roster)
	network_manager.round_state_received.connect(_on_round_state)
	var player_name := "CI Player %d" % (OS.get_process_id() % 10000)
	var error: Error = network_manager.join_game("127.0.0.1", player_name, TEST_PORT)
	if error != OK:
		push_error("FOUR PLAYER CLIENT: connection startup failed: %s" % error_string(error))
		quit(1)
		return
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if received_role and received_tasks and received_playing_state:
			if public_roster_size != 4:
				push_error("FOUR PLAYER CLIENT: public roster did not contain four players.")
				network_manager.close_connection()
				quit(1)
				return
			if assigned_role == 0 and assigned_tasks.size() != 5:
				push_error("FOUR PLAYER CLIENT: crew role did not receive five tasks.")
				network_manager.close_connection()
				quit(1)
				return
			if assigned_role == 1 and not assigned_tasks.is_empty():
				push_error("FOUR PLAYER CLIENT: impostor received crew tasks.")
				network_manager.close_connection()
				quit(1)
				return
			if assigned_role < 0 or assigned_role > 1:
				push_error("FOUR PLAYER CLIENT: invalid private role.")
				network_manager.close_connection()
				quit(1)
				return
			print("FOUR PLAYER CLIENT PASSED: private role, task list, and four-player roster received.")
			await create_timer(1.0).timeout
			network_manager.close_connection()
			quit(0)
			return
	push_error("FOUR PLAYER CLIENT: timed out waiting for private role, tasks, and round state.")
	network_manager.close_connection()
	quit(1)
