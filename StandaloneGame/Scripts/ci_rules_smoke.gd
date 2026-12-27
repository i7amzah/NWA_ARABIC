extends SceneTree

func _initialize() -> void:
	call_deferred("_run_rules_test")

func _run_rules_test() -> void:
	var rules_script = load("res://Scripts/game_rules.gd")
	if rules_script == null:
		push_error("Game rules script could not be loaded.")
		quit(1)
		return
	var rules = rules_script.new()
	root.add_child(rules)

	rules.reset_lobby()
	for index in range(4):
		rules.register_player(index + 1, "Tester %d" % (index + 1))
	if rules.players.size() != 4:
		push_error("Lobby did not register four players.")
		quit(1)
		return
	if not rules.begin_round(1, 1):
		push_error("Round did not start with four registered players.")
		quit(1)
		return

	var impostor_count := 0
	for peer_id in rules.players:
		if rules.get_role(int(peer_id)) == rules.Role.IMPOSTOR:
			impostor_count += 1
	if impostor_count != 1:
		push_error("Expected exactly one impostor in the four-player test.")
		quit(1)
		return

	var public_roster: Dictionary = rules.get_public_roster()
	for peer_id in public_roster:
		if public_roster[peer_id].has("role"):
			push_error("Public roster exposes a private role.")
			quit(1)
			return

	for peer_id in rules.players:
		if rules.get_role(int(peer_id)) == rules.Role.CREWMATE:
			rules.complete_task(int(peer_id))
	if rules.phase != rules.Phase.ENDED:
		push_error("Completing all crew tasks did not end the test round.")
		quit(1)
		return

	print("GAME RULES TEST PASSED: four-player start; one impostor; roles private in public roster; task victory.")
	rules.queue_free()
	quit(0)
