extends SceneTree

const TEST_PORT := 8918
const TIMEOUT_MS := 20000
const SPAWN_CENTER := Vector3(25.37299, 3.1, -3.142944)
var network_manager: Node
var game_rules: Node

func _initialize() -> void:
	call_deferred("_run_test")

func _run_test() -> void:
	network_manager = root.get_node("NetworkManager")
	game_rules = root.get_node("GameRules")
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
	for peer_id in [2, 3, 4]:
		if not network_manager.latest_positions.has(peer_id):
			push_error("FOUR PLAYER SERVER: missing position for peer %d." % peer_id)
			network_manager.close_connection()
			quit(1)
			return
		var expected := SPAWN_CENTER + Vector3(float(peer_id) * 0.1, 0.0, 0.0)
		var actual: Vector3 = network_manager.latest_positions[peer_id]
		var expected_yaw := float(peer_id) * 0.1
		if actual.distance_to(expected) > 0.02 or absf(float(network_manager.latest_yaws.get(peer_id, -99.0)) - expected_yaw) > 0.02:
			push_error("FOUR PLAYER SERVER: incorrect position or yaw received for peer %d." % peer_id)
			network_manager.close_connection()
			quit(1)
			return
	print("FOUR PLAYER SERVER: client positions and yaw verified.")
	started = Time.get_ticks_msec()
	while Time.get_ticks_msec() - started < TIMEOUT_MS:
		await process_frame
		if game_rules.players.size() == 3:
			break
	if game_rules.players.size() != 3:
		push_error("FOUR PLAYER SERVER: roster did not shrink to three after a client disconnected.")
		network_manager.close_connection()
		quit(1)
		return
	if not network_manager.latest_roster.has(1) or network_manager.latest_roster.size() != 3:
		push_error("FOUR PLAYER SERVER: updated public roster is incorrect after disconnect.")
		network_manager.close_connection()
		quit(1)
		return
	print("FOUR PLAYER SERVER PASSED: four-player roles/tasks, position and yaw sync, and disconnect roster update.")
	await create_timer(1.0).timeout
	network_manager.close_connection()
	quit(0)
