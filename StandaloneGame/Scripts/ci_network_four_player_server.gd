extends SceneTree

const TEST_PORT := 8918
const TIMEOUT_MS := 20000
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
	var roster := GameRules.get_public_roster()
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
		if int(player.role) == game_rules.Role.IMPOSTOR:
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
	print("FOUR PLAYER SERVER PASSED: four network peers, public roster, 1 impostor, 3 crew, and task assignments.")
	await create_timer(3.0).timeout
	network_manager.close_connection()
	quit(0)
