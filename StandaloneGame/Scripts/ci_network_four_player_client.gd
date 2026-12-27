extends SceneTree

const TEST_PORT := 8918
const TIMEOUT_MS := 18000
const TEST_POSITION := Vector3(25.57299, 3.1, -3.142944)
const TEST_YAW := 0.5
var network_manager: Node
var received_role := false
var received_tasks := false
var received_playing_state := false
var received_position := false
var received_three_player_roster := false
var received_meeting_state := false
var received_task_progress := false
var completed_own_task := false
var rejection_count := 0
var resumed_after_meeting := false
var assigned_role := -1
var assigned_tasks: Array = []
var public_roster_size := 0
var synced_positions: Dictionary = {}
var local_peer_id := 0
var victory_received := false

func _initialize() -> void:
	call_deferred("_run_test")

func _on_victory(winner: String, _reason: String) -> void:
	victory_received = winner == "CREWMATES" and _reason == "أكمل الطاقم جميع المهام."

func _on_role(role: int) -> void:
	assigned_role = role
	received_role = true

func _on_tasks(tasks: Array) -> void:
	assigned_tasks = tasks.duplicate()
	received_tasks = true

func _on_roster(roster: Dictionary) -> void:
	public_roster_size = roster.size()
	var done := 0
	for player_id in roster:
		done += int(roster[player_id].get("tasks_done", 0))
	if done >= 3:
		received_task_progress = true
	if roster.size() == 3:
		received_three_player_roster = true

func _on_round_state(phase: int, roster: Dictionary) -> void:
	if phase == 2 and roster.size() == 4:
		received_playing_state = true
		public_roster_size = roster.size()
		if _all_players_voted(roster):
			resumed_after_meeting = true
	if phase == 3 and roster.size() == 4:
		received_meeting_state = true
	if roster.size() == 3:
		received_three_player_roster = true

func _all_players_voted(roster: Dictionary) -> bool:
	for player_id in roster:
		if not bool(roster[player_id].get("has_voted", false)):
			return false
	return true

func _on_task_rejected(_reason: String) -> void:
	rejection_count += 1

func _on_task_completed(_task_id: String) -> void:
	completed_own_task = true

func _on_position(peer_id: int, position: Vector3, yaw: float) -> void:
	synced_positions[peer_id] = {"position": position, "yaw": yaw}
	if peer_id == local_peer_id:
		received_position = true

func _run_test() -> void:
	network_manager = root.get_node("NetworkManager")
	network_manager.game_finished_received.connect(_on_victory)
	network_manager.private_role_received.connect(_on_role)
	network_manager.private_tasks_received.connect(_on_tasks)
	network_manager.lobby_roster_received.connect(_on_roster)
	network_manager.round_state_received.connect(_on_round_state)
	network_manager.player_position_received.connect(_on_position)
	network_manager.task_completion_received.connect(_on_task_completed)
	network_manager.task_completion_rejected.connect(_on_task_rejected)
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
			break
	if not (received_role and received_tasks and received_playing_state):
		push_error("FOUR PLAYER CLIENT: timed out waiting for role, tasks, and four-player round state.")
		network_manager.close_connection()
		quit(1)
		return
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
	local_peer_id = network_manager.multiplayer.get_unique_id()
	var test_position := TEST_POSITION
	var test_yaw := TEST_YAW
	network_manager.submit_player_position(test_position, test_yaw)
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if received_position:
			break
	if not received_position:
		push_error("FOUR PLAYER CLIENT: did not receive server echo of local position.")
		network_manager.close_connection()
		quit(1)
		return
	var own_state: Dictionary = synced_positions[local_peer_id]
	var echoed_position: Vector3 = own_state["position"]
	if echoed_position.distance_to(test_position) > 0.02 or absf(float(own_state["yaw"]) - test_yaw) > 0.02:
		push_error("FOUR PLAYER CLIENT: echoed position or yaw did not match.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER CLIENT %d: role, tasks, position, and yaw sync verified." % local_peer_id)
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if synced_positions.size() >= 3:
			break
	if synced_positions.size() < 3:
		push_error("FOUR PLAYER CLIENT: did not receive positions from all three clients.")
		network_manager.close_connection()
		quit(1)
		return
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if received_meeting_state:
			break
	if not received_meeting_state:
		push_error("FOUR PLAYER CLIENT: did not receive meeting state from host.")
		network_manager.close_connection()
		quit(1)
		return
	network_manager.cast_vote(0)
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if resumed_after_meeting:
			break
	if not resumed_after_meeting:
		push_error("FOUR PLAYER CLIENT: did not receive resumed round state after abstaining.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER CLIENT %d: meeting and abstain vote synchronized." % local_peer_id)
	if assigned_role == 0:
		var rules: Node = root.get_node("GameRules")
		var task_id: String = assigned_tasks[0]
		var station: Vector3 = rules.get_task_station_position(task_id) + Vector3.UP
		# Reject a task at a different station while still at the central spawn.
		var distant_task := ""
		for candidate in assigned_tasks:
			if not rules.is_player_near_task_station(str(candidate), TEST_POSITION):
				distant_task = str(candidate)
				break
		if distant_task.is_empty():
			push_error("FOUR PLAYER CLIENT: no distant assigned task found.")
			network_manager.close_connection()
			quit(1)
			return
		network_manager.complete_task(distant_task)
		started = Time.get_ticks_msec()
		while rejection_count < 1 and Time.get_ticks_msec() - started < TIMEOUT_MS:
			await process_frame
		if rejection_count != 1:
			push_error("FOUR PLAYER CLIENT: distant task was not rejected.")
			network_manager.close_connection()
			quit(1)
			return
		var current := TEST_POSITION
		# Move at a valid speed before requesting completion at the station.
		while current.distance_to(station) > 0.01:
			current = current.move_toward(station, 0.4)
			network_manager.submit_player_position(current, TEST_YAW)
			await create_timer(0.1).timeout
		network_manager.submit_player_position(station, TEST_YAW)
		await create_timer(0.2).timeout
		network_manager.complete_task(task_id)
		started = Time.get_ticks_msec()
		while Time.get_ticks_msec() - started < TIMEOUT_MS:
			await process_frame
			if completed_own_task:
				break
		if not completed_own_task:
			push_error("FOUR PLAYER CLIENT: task completion was not acknowledged.")
			network_manager.close_connection()
			quit(1)
			return
		network_manager.complete_task(task_id)
		started = Time.get_ticks_msec()
		while rejection_count < 2 and Time.get_ticks_msec() - started < TIMEOUT_MS:
			await process_frame
		if rejection_count != 2:
			push_error("FOUR PLAYER CLIENT: duplicate task was not rejected.")
			network_manager.close_connection()
			quit(1)
			return
		print("FOUR PLAYER CLIENT %d: distant and duplicate tasks rejected." % local_peer_id)
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if received_task_progress:
			break
	if not received_task_progress:
		push_error("FOUR PLAYER CLIENT: public task progress did not reach three.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER CLIENT %d: public task progress synchronized." % local_peer_id)
	# Finish remaining assigned tasks through the server.
	if assigned_role == 0:
		var rules: Node = root.get_node("GameRules")
		for i in range(1, assigned_tasks.size()):
			var task_id: String = assigned_tasks[i]
			var station: Vector3 = rules.get_task_station_position(task_id) + Vector3.UP
			var current: Vector3 = network_manager.latest_positions[local_peer_id]
			while current.distance_to(station) > 0.01:
				current = current.move_toward(station, 0.2)
				var step_acknowledged := false
				started = Time.get_ticks_msec()
				while Time.get_ticks_msec() - started < 2500:
					network_manager.submit_player_position(current, TEST_YAW)
					await process_frame
					if network_manager.latest_positions.has(local_peer_id):
						var step_echo: Vector3 = network_manager.latest_positions[local_peer_id]
						if step_echo.distance_to(current) <= 0.05:
							step_acknowledged = true
							break
				if not step_acknowledged:
						push_error("FOUR PLAYER CLIENT: server did not acknowledge a movement step.")
						network_manager.close_connection()
						quit(1)
						return
			# Retry the final position until the authoritative echo arrives.
			var final_position_acknowledged := false
			started = Time.get_ticks_msec()
			while Time.get_ticks_msec() - started < 4000:
				network_manager.submit_player_position(station, TEST_YAW)
				await process_frame
				if network_manager.latest_positions.has(local_peer_id):
					var echoed: Vector3 = network_manager.latest_positions[local_peer_id]
					if echoed.distance_to(station) <= 0.05:
						final_position_acknowledged = true
						break
			if not final_position_acknowledged:
					push_error("FOUR PLAYER CLIENT: server did not acknowledge arrival at task station.")
					network_manager.close_connection()
					quit(1)
					return
			var final_echo: Vector3 = network_manager.latest_positions.get(local_peer_id, Vector3.ZERO)
			if not network_manager.latest_positions.has(local_peer_id) or final_echo.distance_to(station) > 0.05:
				push_error("FOUR PLAYER CLIENT: server did not acknowledge arrival at task station.")
				network_manager.close_connection()
				quit(1)
				return
			await create_timer(0.15).timeout
			completed_own_task = false
			network_manager.complete_task(task_id)
			started = Time.get_ticks_msec()
			while not completed_own_task and Time.get_ticks_msec() - started < TIMEOUT_MS:
				await process_frame
			if not completed_own_task:
				push_error("FOUR PLAYER CLIENT: remaining task not acknowledged.")
				network_manager.close_connection()
				quit(1)
				return
	started = Time.get_ticks_msec()
	while not victory_received and Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
	if not victory_received:
		push_error("FOUR PLAYER CLIENT: crew victory not received.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER CLIENT %d: crew victory synchronized." % local_peer_id)
	var selected_disconnect_peer := int(synced_positions.keys().min())
	if local_peer_id == selected_disconnect_peer:
		await create_timer(0.5).timeout
		network_manager.close_connection()
		quit(0)
		return
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if received_three_player_roster:
			break
	if not received_three_player_roster:
		push_error("FOUR PLAYER CLIENT: did not receive roster update after peer disconnect.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER CLIENT %d PASSED: observed roster update after peer disconnect." % local_peer_id)
	await create_timer(1.5).timeout
	network_manager.close_connection()
	quit(0)
