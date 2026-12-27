extends SceneTree

const TEST_PORT := 8918
const TIMEOUT_MS := 90000
const TEST_POSITION := Vector3(25.57299, 3.1, -3.142944)
const TEST_YAW := 0.5
var network_manager: Node
var game_rules: Node
var observed_three_player_roster := false
var three_player_roster: Dictionary = {}

func _on_roster_received(roster: Dictionary) -> void:
	if roster.size() == 3:
		observed_three_player_roster = true
		three_player_roster = roster.duplicate(true)

func _initialize() -> void:
	call_deferred("_run_test")

func _run_test() -> void:
	network_manager = root.get_node("NetworkManager")
	game_rules = root.get_node("GameRules")
	network_manager.lobby_roster_received.connect(_on_roster_received)
	var error: Error = network_manager.host_game("CI Host", TEST_PORT)
	if error != OK:
		push_error("FOUR PLAYER SERVER: host startup failed: %s" % error_string(error))
		quit(1)
		return
	var started := Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if game_rules.players.size() == 4:
			break
	if game_rules.players.size() != 4:
		push_error("FOUR PLAYER SERVER: expected 4 connected players, got %d." % game_rules.players.size())
		network_manager.close_connection()
		quit(1)
		return
	var roster: Dictionary = game_rules.get_public_roster()
	if roster.size() != 4:
		push_error("FOUR PLAYER SERVER: public roster did not contain all four players.")
		network_manager.close_connection()
		quit(1)
		return
	network_manager.start_round()
	if game_rules.phase != game_rules.Phase.PLAYING:
		push_error("FOUR PLAYER SERVER: round did not start.")
		network_manager.close_connection()
		quit(1)
		return
	var impostors := 0
	var crew := 0
	for player_id in game_rules.players:
		var player: Dictionary = game_rules.players[player_id]
		if int(player.role) == 1:
			impostors += 1
			if not player.assigned_tasks.is_empty():
				push_error("FOUR PLAYER SERVER: impostor received tasks.")
				network_manager.close_connection()
				quit(1)
				return
		else:
			crew += 1
			if player.assigned_tasks.size() != 5:
				push_error("FOUR PLAYER SERVER: crew player did not receive five tasks.")
				network_manager.close_connection()
				quit(1)
				return
	if impostors != 1 or crew != 3:
		push_error("FOUR PLAYER SERVER: incorrect role distribution: %d impostors, %d crew." % [impostors, crew])
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER SERVER: roles and task assignments verified.")
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if network_manager.latest_positions.size() >= 3:
			break
	if network_manager.latest_positions.size() < 3:
		push_error("FOUR PLAYER SERVER: did not receive position updates from all three clients.")
		network_manager.close_connection()
		quit(1)
		return
	for peer_id in network_manager.latest_positions:
		var actual: Vector3 = network_manager.latest_positions[peer_id]
		if actual.distance_to(TEST_POSITION) > 0.02 or absf(float(network_manager.latest_yaws.get(peer_id, -99.0)) - TEST_YAW) > 0.02:
			push_error("FOUR PLAYER SERVER: incorrect position or yaw received for peer %d." % int(peer_id))
			network_manager.close_connection()
			quit(1)
			return
	print("FOUR PLAYER SERVER: client positions and yaw verified.")
	network_manager.call_meeting()
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		var remote_votes := 0
		for player_id in game_rules.players:
			if int(player_id) != 1 and int(game_rules.players[player_id].vote) == 0:
				remote_votes += 1
		if remote_votes == 3:
			break
	if game_rules.phase != game_rules.Phase.MEETING:
		push_error("FOUR PLAYER SERVER: meeting did not remain active while clients voted.")
		network_manager.close_connection()
		quit(1)
		return
	var client_vote_count := 0
	for player_id in game_rules.players:
		if int(player_id) != 1 and int(game_rules.players[player_id].vote) == 0:
			client_vote_count += 1
	if client_vote_count != 3:
		push_error("FOUR PLAYER SERVER: did not receive abstain votes from all clients.")
		network_manager.close_connection()
		quit(1)
		return
	network_manager.cast_vote(0)
	if game_rules.phase != game_rules.Phase.PLAYING or game_rules.ejected_player_id != 0:
		push_error("FOUR PLAYER SERVER: unanimous abstain did not resume play without ejection.")
		network_manager.close_connection()
		quit(1)
		return
	for player_id in game_rules.players:
		if int(game_rules.players[player_id].vote) != 0:
			push_error("FOUR PLAYER SERVER: final meeting vote state was inconsistent.")
			network_manager.close_connection()
			quit(1)
			return
	print("FOUR PLAYER SERVER: meeting and unanimous abstain synchronized.")
	# Complete one host task if the host is on the crew.
	if game_rules.get_role(1) == 0:
		var host_tasks: Array = game_rules.get_assigned_tasks(1)
		var task_id: String = host_tasks[0]
		var station: Vector3 = game_rules.get_task_station_position(task_id)
		var current := TEST_POSITION
		network_manager.submit_player_position(current, 0.0)
		while current.distance_to(station + Vector3.UP) > 0.01:
			current = current.move_toward(station + Vector3.UP, 0.4)
			network_manager.submit_player_position(current, 0.0)
			await create_timer(0.1).timeout
		network_manager.complete_task(task_id)
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if game_rules.completed_tasks == 3:
			break
	if game_rules.completed_tasks != 3 or game_rules.total_tasks != 15:
		push_error("FOUR PLAYER SERVER: expected three completed tasks out of fifteen.")
		network_manager.close_connection()
		quit(1)
		return
	var public_roster: Dictionary = game_rules.get_public_roster()
	var done := 0
	for player_id in public_roster:
		done += int(public_roster[player_id].tasks_done)
	if done != 3:
		push_error("FOUR PLAYER SERVER: public task progress mismatch.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER SERVER: network task completion and public progress verified.")
	# Complete the host's remaining tasks; remote clients complete theirs.
	if game_rules.get_role(1) == 0:
		var tasks: Array = game_rules.get_assigned_tasks(1)
		for i in range(1, tasks.size()):
			var task_id: String = tasks[i]
			var station: Vector3 = game_rules.get_task_station_position(task_id) + Vector3.UP
			var current: Vector3 = network_manager.latest_positions[1]
			while current.distance_to(station) > 0.01:
				current = current.move_toward(station, 0.4)
				network_manager.submit_player_position(current, 0.0)
				await create_timer(0.1).timeout
			network_manager.complete_task(task_id)
	started = Time.get_ticks_msec()
	while game_rules.phase != game_rules.Phase.ENDED and Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
	if game_rules.phase != game_rules.Phase.ENDED or game_rules.round_winner != "CREWMATES" or game_rules.completed_tasks != 15:
		push_error("FOUR PLAYER SERVER: crew task victory failed. phase=%s winner=%s completed=%d total=%d roster=%s" % [str(game_rules.phase), game_rules.round_winner, game_rules.completed_tasks, game_rules.total_tasks, str(game_rules.get_public_roster())])
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER SERVER: crew victory verified at 15/15 tasks.")
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if observed_three_player_roster:
			break
	if not observed_three_player_roster:
		push_error("FOUR PLAYER SERVER: did not observe the three-player roster after a client disconnected.")
		network_manager.close_connection()
		quit(1)
		return
	if not three_player_roster.has(1) or three_player_roster.size() != 3:
		push_error("FOUR PLAYER SERVER: updated public roster is incorrect after disconnect.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER SERVER PASSED: four-player roles/tasks, position and yaw sync, and disconnect roster update.")
	await create_timer(1.0).timeout
	network_manager.close_connection()
	quit(0)
